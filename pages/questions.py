import streamlit as st
import json
import os
from database import (
    get_all_notes, 
    save_important_questions, 
    get_important_questions
)
from utils.gemini import generate_important_questions
from utils.pdf_exporter import generate_notes_pdf

def render_questions():
    st.markdown("""
    <div style="margin-bottom: 2rem;">
        <h1 style="font-size: 2.2rem; font-weight: 700; color: var(--text-color); margin-bottom: 0.25rem;">
            🎯 Important Questions
        </h1>
        <p style="font-size: 1rem; color: var(--subtitle-color); margin-top: 0px;">
            Generate crucial examination and interview questions based on your notes to focus your study strategy.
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

    # Category inputs
    col_note, col_cat = st.columns(2)
    
    with col_note:
        note_map = {f"{n['subject']} - {n['filename']}": n for n in notes}
        selected_note_label = st.selectbox("Select Study Document:", list(note_map.keys()))
        selected_note = note_map[selected_note_label]
        
    with col_cat:
        categories = [
            "2 Marks Questions", 
            "5 Marks Questions", 
            "10 Marks Questions", 
            "Viva Questions", 
            "Interview Questions", 
            "Previous Year Style Questions"
        ]
        selected_cat = st.selectbox("Select Question Category:", categories)

    # Check if pre-generated in database
    existing_sets = get_important_questions(selected_note['id'])
    matched_set = next((s for s in existing_sets if s['category'] == selected_cat), None)

    # Control buttons
    col_gen, col_regen = st.columns(2)
    triggered_generation = False
    
    with col_gen:
        if matched_set:
            st.info(f"Pre-generated {selected_cat} set is available. Re-run to update.")
        else:
            if st.button("✨ Generate Question Bank", key="gen_q_bank_btn", use_container_width=True):
                triggered_generation = True
                
    with col_regen:
        if matched_set:
            if st.button("🔄 Regenerate", key="regen_q_bank_btn", use_container_width=True):
                triggered_generation = True

    # Generation logic
    if triggered_generation:
        with st.spinner(f"AI is preparing {selected_cat} bank from material..."):
            raw_data = generate_important_questions(selected_note['content_text'], selected_cat)
            
        if raw_data and raw_data.get('questions'):
            save_important_questions(
                note_id=selected_note['id'],
                category=selected_cat,
                questions_json=json.dumps(raw_data['questions'])
            )
            st.success("Successfully generated question bank!")
            st.rerun()
        else:
            st.error("Failed to generate questions. Please verify document length.")

    # Render questions
    if matched_set:
        questions = json.loads(matched_set['questions_json'])
        
        st.markdown("<hr style='border:1px solid #E2E8F0; margin:2rem 0;'>", unsafe_allow_html=True)
        st.markdown(f"""
        <div style="background-color:var(--card-bg-color); border:1px solid var(--border-color); border-radius:12px; padding:1.5rem; margin-bottom:1.5rem;">
            <h3 style="font-size:1.2rem; font-weight:700; color:var(--text-color); margin:0;">
                🎯 {selected_cat}: {selected_note['filename']}
            </h3>
        </div>
        """, unsafe_allow_html=True)
        
        # Format markdown for PDF rendering
        pdf_markdown = f"# {selected_cat}\n"
        pdf_markdown += f"### Study Material: {selected_note['filename']}\n\n"
        
        for i, q in enumerate(questions):
            pdf_markdown += f"**Q{i+1}. {q.get('question', '')}**\n"
            pdf_markdown += f"**Key concepts to include:**\n{q.get('points_to_include', '')}\n\n"
            
            st.markdown(f"""
            <div style="background-color:var(--card-bg-color); border:1px solid var(--border-color); border-radius:12px; padding:1.25rem; margin-bottom:1rem;">
                <div style="font-weight:600; color:var(--text-color); font-size:1rem; margin-bottom:0.5rem;">Q{i+1}. {q.get('question', '')}</div>
                <div style="font-size:0.85rem; color:var(--nav-active-text-color); background-color:var(--nav-active-bg-color); padding:0.75rem; border-radius:8px; border-left:3px solid var(--accent-purple-bright);">
                    🔑 <b>Answering Checklist:</b> {q.get('points_to_include', '')}
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Download PDF Action
        try:
            pdf_title = f"{selected_cat.replace(' ', '_')}_{selected_note['filename'].split('.')[0]}"
            pdf_path = generate_notes_pdf(selected_cat, pdf_markdown)
            if os.path.exists(pdf_path):
                with open(pdf_path, "rb") as f:
                    st.download_button(
                        label="📥 Download Questions PDF",
                        data=f,
                        file_name=f"{pdf_title}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
        except Exception as e:
            st.error(f"Error compiling Questions PDF: {e}")
