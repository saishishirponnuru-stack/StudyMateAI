import streamlit as st
import json
import os
from database import (
    get_all_notes, 
    save_quiz, 
    submit_quiz_score
)
from utils.gemini import generate_quiz, evaluate_written_answers
from utils.pdf_exporter import generate_quiz_pdf

def render_quiz():
    st.markdown("""
    <div style="margin-bottom: 2rem;">
        <h1 style="font-size: 2.2rem; font-weight: 700; color: var(--text-color); margin-bottom: 0.25rem;">
            📝 Quiz Generator
        </h1>
        <p style="font-size: 1rem; color: var(--subtitle-color); margin-top: 0px;">
            Test your knowledge by generating customized quizzes (MCQs, short and long answers) based on your notes.
        </p>
    </div>
    """, unsafe_allow_html=True)

    notes = get_all_notes()
    if not notes:
        st.markdown("""
        <div style="font-size:0.95rem; color:#94A3B8; text-align:center; padding:3rem; background-color:#FFFFFF; border:1px dashed #CBD5E1; border-radius:12px;">
            No study materials uploaded. Please upload a file in the <b>My Notes</b> tab first.
        </div>
        """, unsafe_allow_html=True)
        return

    # Initialize quiz state variables
    if "quiz_active" not in st.session_state:
        st.session_state.quiz_active = False
    if "quiz_graded" not in st.session_state:
        st.session_state.quiz_graded = False
    if "quiz_questions" not in st.session_state:
        st.session_state.quiz_questions = []
    if "quiz_answers" not in st.session_state:
        st.session_state.quiz_answers = {}
    if "active_quiz_id" not in st.session_state:
        st.session_state.active_quiz_id = None
    if "quiz_graded_results" not in st.session_state:
        st.session_state.quiz_graded_results = None

    # STATE 1: Generation Form (If quiz is neither active nor graded)
    if not st.session_state.quiz_active and not st.session_state.quiz_graded:
        st.markdown('<div class="card-title">Generate a New Test</div>', unsafe_allow_html=True)
        
        with st.form("quiz_gen_form"):
            note_map = {f"{n['subject']} - {n['filename']}": n for n in notes}
            selected_note_label = st.selectbox("Select Context Note:", list(note_map.keys()))
            selected_note = note_map[selected_note_label]
            
            col_type, col_diff, col_num = st.columns(3)
            with col_type:
                q_type = st.selectbox("Question Type:", ["MCQs", "Short Answers", "Long Answers", "Mixed"])
            with col_diff:
                q_diff = st.selectbox("Difficulty:", ["Easy", "Medium", "Hard"])
            with col_num:
                q_num = st.slider("Number of Questions:", min_value=3, max_value=10, value=5)
                
            submit_btn = st.form_submit_button("✨ Generate Quiz", use_container_width=True)
            
            if submit_btn:
                with st.spinner("Generating quiz questions using Gemini..."):
                    quiz_data = generate_quiz(selected_note['content_text'], q_type, q_diff, q_num)
                    
                if quiz_data and quiz_data.get("questions"):
                    # Save quiz metadata to db
                    quiz_id = save_quiz(
                        note_id=selected_note['id'],
                        quiz_type=q_type,
                        difficulty=q_diff,
                        questions_json=json.dumps(quiz_data['questions'])
                    )
                    
                    st.session_state.quiz_questions = quiz_data['questions']
                    st.session_state.active_quiz_id = quiz_id
                    st.session_state.quiz_active = True
                    st.session_state.quiz_answers = {}
                    st.session_state.quiz_graded = False
                    st.rerun()
                else:
                    st.error("Failed to generate a valid quiz. Please verify notes text content.")

    # STATE 2: Taking the Quiz
    elif st.session_state.quiz_active:
        st.markdown(f'<div class="card-title">📝 Active Test — {len(st.session_state.quiz_questions)} Questions</div>', unsafe_allow_html=True)
        
        # Display each question
        for i, q in enumerate(st.session_state.quiz_questions):
            st.markdown(f"""
            <div style="background-color:var(--card-bg-color); border:1px solid var(--border-color); border-radius:12px; padding:1.25rem; margin-bottom:1rem;">
                <div style="font-weight:600; font-size:1rem; color:var(--text-color); margin-bottom:0.75rem;">Q{i+1}. {q['question']}</div>
            </div>
            """, unsafe_allow_html=True)
            
            q_id = str(q['id'])
            q_type = q.get('type', 'mcq').lower()
            
            if q_type == 'mcq':
                # radio for mcqs
                options = q.get('options', [])
                st.session_state.quiz_answers[q_id] = st.radio(
                    f"Select answer for Q{i+1}:", 
                    options, 
                    key=f"ans_widget_{q_id}",
                    label_visibility="collapsed"
                )
            else:
                # text area for short/long answers
                st.session_state.quiz_answers[q_id] = st.text_area(
                    f"Write answer for Q{i+1}:", 
                    placeholder="Type your response here...",
                    key=f"ans_widget_{q_id}",
                    label_visibility="collapsed"
                )
        
        col_cancel, col_submit = st.columns(2)
        with col_cancel:
            if st.button("Cancel Quiz", key="cancel_quiz_btn", use_container_width=True):
                st.session_state.quiz_active = False
                st.session_state.quiz_graded = False
                st.rerun()
                
        with col_submit:
            if st.button("Submit Answers & Grade", key="submit_answers_btn", use_container_width=True):
                with st.spinner("AI is evaluating and grading your answers..."):
                    graded_result = evaluate_written_answers(
                        questions=st.session_state.quiz_questions,
                        student_answers=st.session_state.quiz_answers
                    )
                if graded_result:
                    submit_quiz_score(
                        quiz_id=st.session_state.active_quiz_id,
                        score=graded_result.get('score', 0.0),
                        suggestions=graded_result.get('suggestions', '')
                    )
                    st.session_state.quiz_graded_results = graded_result
                    st.session_state.quiz_active = False
                    st.session_state.quiz_graded = True
                    st.toast("Quiz graded successfully!", icon="✅")
                    st.rerun()
                else:
                    st.error("Evaluation error. Please try submitting again.")

    # STATE 3: Quiz Graded Results
    elif st.session_state.quiz_graded:
        results = st.session_state.quiz_graded_results
        score = results.get('score', 0.0)
        suggestions = results.get('suggestions', 'Keep studying!')
        
        # Display Score Card
        color = "#22C55E" if score >= 70 else ("#F59E0B" if score >= 40 else "#EF4444")
        st.markdown(f"""
        <div style="background-color:var(--card-bg-color); border:1px solid var(--border-color); border-radius:12px; padding:2rem; margin-bottom:1.5rem; text-align:center;">
            <div style="font-size:0.9rem; font-weight:600; color:var(--subtitle-color); text-transform:uppercase;">Overall Score</div>
            <div style="font-size:4rem; font-weight:800; color:{color}; margin: 0.5rem 0;">{score:.0f}%</div>
            <div style="font-weight:600; font-size:1.1rem; color:var(--text-color); margin-bottom:1rem;">Suggestions</div>
            <p style="font-size:0.95rem; color:var(--subtitle-color); max-width:600px; margin:0 auto; line-height:1.6;">{suggestions}</p>
        </div>
        """, unsafe_allow_html=True)

        # Question breakdowns
        st.markdown('<div class="card-title">Detailed Evaluation</div>', unsafe_allow_html=True)
        
        eval_list = {str(e['id']): e for e in results.get('evaluations', [])}
        
        for i, q in enumerate(st.session_state.quiz_questions):
            q_id = str(q['id'])
            q_eval = eval_list.get(q_id, {"is_correct": False, "score": 0, "feedback": "No feedback available."})
            is_correct = q_eval.get('is_correct', False)
            q_score = q_eval.get('score', 0)
            
            badge_color = "var(--badge-completed-bg)" if is_correct else "var(--badge-failed-bg)"
            badge_text_color = "var(--badge-completed-text)" if is_correct else "var(--badge-failed-text)"
            status_text = "Correct" if is_correct else "Incorrect"
            
            st.markdown(f"""
            <div style="background-color:var(--card-bg-color); border:1px solid var(--border-color); border-radius:12px; padding:1.25rem; margin-bottom:1rem;">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.75rem;">
                    <span style="font-weight:600; color:var(--text-color);">Question {i+1}</span>
                    <span style="font-size:0.75rem; background-color:{badge_color}; color:{badge_text_color}; font-weight:600; padding:0.2rem 0.5rem; border-radius:6px;">
                        {status_text} ({q_score} pts)
                    </span>
                </div>
                <div style="font-size:0.95rem; color:var(--text-color); margin-bottom:0.75rem;"><b>Q:</b> {q['question']}</div>
                <div style="font-size:0.875rem; color:var(--subtitle-color); margin-bottom:0.5rem;"><b>Your Answer:</b> {st.session_state.quiz_answers.get(q_id, 'Not answered')}</div>
                <div style="font-size:0.875rem; color:var(--badge-completed-text); margin-bottom:0.75rem;"><b>Expected Answer:</b> {q.get('correct_answer', '')}</div>
                <div style="font-size:0.85rem; color:var(--nav-active-text-color); background-color:var(--nav-active-bg-color); padding:0.75rem; border-radius:8px; border-left:3px solid var(--accent-purple-bright);">
                    💡 <b>AI Feedback:</b> {q_eval.get('feedback', '')}
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Download PDF action
        try:
            pdf_path = generate_quiz_pdf(f"Quiz - Results", st.session_state.quiz_questions)
            if os.path.exists(pdf_path):
                with open(pdf_path, "rb") as f:
                    st.download_button(
                        label="📥 Download Quiz PDF",
                        data=f,
                        file_name=f"Quiz_Grade_Report.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
        except Exception as e:
            st.error(f"Error compiling Quiz PDF: {e}")

        # Start New Quiz Button
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Start New Quiz", key="reset_quiz_completed_btn", use_container_width=True):
            st.session_state.quiz_active = False
            st.session_state.quiz_graded = False
            st.session_state.quiz_questions = []
            st.session_state.quiz_answers = {}
            st.session_state.active_quiz_id = None
            st.session_state.quiz_graded_results = None
            st.rerun()
