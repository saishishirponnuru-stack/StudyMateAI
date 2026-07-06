import streamlit as st
import random
from datetime import datetime
import plotly.graph_objects as go
from database import (
    get_user_profile, 
    get_all_notes, 
    get_quizzes, 
    log_study_hours, 
    get_daily_analytics,
    get_settings
)

# A list of premium motivational quotes for students
MOTIVATIONAL_QUOTES = [
    "“The only place where success comes before work is in the dictionary.” – Vidal Sassoon",
    "“Focus on being productive instead of busy.” – Tim Ferriss",
    "“It always seems impossible until it's done.” – Nelson Mandela",
    "“Start where you are. Use what you have. Do what you can.” – Arthur Ashe",
    "“Success is the sum of small efforts, repeated day in and day out.” – Robert Collier",
    "“There are no shortcuts to any place worth going.” – Beverly Sills",
    "“Believe you can and you're halfway there.” – Theodore Roosevelt",
    "“Your talent determines what you can do. Your motivation determines how much you are willing to do.” – Lou Holtz"
]

def get_greeting():
    hour = datetime.now().hour
    if hour < 12:
        return "Good Morning"
    elif hour < 17:
        return "Good Afternoon"
    else:
        return "Good Evening"

def render_dashboard():
    # Header Hero section
    greeting = get_greeting()
    profile = get_user_profile() or {"name": "Student Name"}
    
    st.markdown(f"""
    <div style="margin-bottom: 2rem;">
        <h1 style="font-size: 2.2rem; font-weight: 700; color: var(--text-color); margin-bottom: 0.25rem;">
            {greeting}, {profile['name']} 👋
        </h1>
        <p style="font-size: 1rem; color: var(--subtitle-color); margin-top: 0px; font-style: italic;">
            {random.choice(MOTIVATIONAL_QUOTES)}
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Fetch stats
    notes = get_all_notes()
    quizzes = get_quizzes()
    
    notes_count = len(notes)
    subjects_count = len(set([n['subject'] for n in notes]))
    
    valid_scores = [q['score'] for q in quizzes if q['score'] is not None]
    avg_quiz_score = sum(valid_scores) / len(valid_scores) if valid_scores else 0.0
    
    total_hours = profile.get('study_hours', 0.0)

    # 4 Column Stat Cards Layout
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="saas-card">
            <div style="font-size: 1.5rem;">📂</div>
            <div style="color: var(--subtitle-color); font-size: 0.8rem; font-weight: 500; text-transform: uppercase; margin-top: 0.5rem;">Notes Uploaded</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: var(--text-color); margin-top: 0.25rem;">{notes_count}</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown(f"""
        <div class="saas-card">
            <div style="font-size: 1.5rem;">📚</div>
            <div style="color: var(--subtitle-color); font-size: 0.8rem; font-weight: 500; text-transform: uppercase; margin-top: 0.5rem;">Subjects</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: var(--text-color); margin-top: 0.25rem;">{subjects_count}</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col3:
        st.markdown(f"""
        <div class="saas-card">
            <div style="font-size: 1.5rem;">🎯</div>
            <div style="color: var(--subtitle-color); font-size: 0.8rem; font-weight: 500; text-transform: uppercase; margin-top: 0.5rem;">Avg Quiz Score</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: var(--accent-purple-bright); margin-top: 0.25rem;">{avg_quiz_score:.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col4:
        st.markdown(f"""
        <div class="saas-card">
            <div style="font-size: 1.5rem;">⏱️</div>
            <div style="color: var(--subtitle-color); font-size: 0.8rem; font-weight: 500; text-transform: uppercase; margin-top: 0.5rem;">Study Hours</div>
            <div style="font-size: 1.8rem; font-weight: 700; color: var(--text-color); margin-top: 0.25rem;">{total_hours:.1f}h</div>
        </div>
        """, unsafe_allow_html=True)

    # Main Body split
    left_col, right_col = st.columns([2, 1])
    
    with left_col:
        st.markdown('<div class="card-title">📈 Weekly Study Progress</div>', unsafe_allow_html=True)
        # Fetch last 7 days of logs
        analytics_data = get_daily_analytics(limit=7)
        analytics_data.reverse() # chronologically oldest to newest
        
        # Ensure we fill empty days if there isn't enough data
        dates = [datetime.now().strftime("%a")]
        hours = [0.0]
        if analytics_data:
            dates = []
            hours = []
            for item in analytics_data:
                # Format to short day names
                try:
                    dt = datetime.strptime(item['date'], "%Y-%m-%d")
                    dates.append(dt.strftime("%a"))
                except Exception:
                    dates.append(item['date'])
                hours.append(item['study_hours'])
        
        # Plotly chart
        is_dark = get_settings().get("dark_mode", 0) == 1
        text_color = '#94A3B8' if is_dark else '#64748B'
        grid_color = '#1F2937' if is_dark else '#E2E8F0'
        accent_color = '#C084FC' if is_dark else '#7C3AED'
        
        fig = go.Figure(data=[
            go.Bar(
                x=dates,
                y=hours,
                marker_color=accent_color,
                marker_line_width=0,
                hoverinfo="y",
                opacity=0.9
            )
        ])
        
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=10, r=10, t=10, b=10),
            height=250,
            dragmode=False,
            xaxis=dict(
                showgrid=False,
                fixedrange=True,
                tickfont=dict(family='Inter', size=11, color=text_color)
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor=grid_color,
                fixedrange=True,
                tickfont=dict(family='Inter', size=11, color=text_color),
                title=dict(text="Hours Logged", font=dict(family='Inter', size=11, color=text_color))
            )
        )
        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False, 'scrollZoom': False})
        
        # Quick Actions
        st.markdown('<div class="card-title" style="margin-top:2rem;">⚡ Quick Actions</div>', unsafe_allow_html=True)
        qa_col1, qa_col2, qa_col3 = st.columns(3)
        
        with qa_col1:
            st.markdown("""
            <div style="background-color:#FFFFFF; border:1px solid #EAE6DF; border-radius:12px; padding:1.25rem; text-align:center; height:100%;">
                <div style="font-size:2rem; margin-bottom:0.5rem;">📂</div>
                <div style="font-weight:600; font-size:0.95rem; color:#1E293B; margin-bottom:0.25rem;">Smart Notes</div>
                <div style="font-size:0.75rem; color:#64748B; margin-bottom:1rem;">Upload & manage your PDFs, DOCX, slides.</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Upload Notes", key="qa_notes", use_container_width=True):
                st.session_state.current_page = "My Notes"
                st.rerun()
                
        with qa_col2:
            st.markdown("""
            <div style="background-color:#FFFFFF; border:1px solid #EAE6DF; border-radius:12px; padding:1.25rem; text-align:center; height:100%;">
                <div style="font-size:2rem; margin-bottom:0.5rem;">🤖</div>
                <div style="font-weight:600; font-size:0.95rem; color:#1E293B; margin-bottom:0.25rem;">Ask AI Tutor</div>
                <div style="font-size:0.75rem; color:#64748B; margin-bottom:1rem;">Chat with AI restricted to uploaded notes.</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Start Chat", key="qa_tutor", use_container_width=True):
                st.session_state.current_page = "AI Tutor"
                st.rerun()
                
        with qa_col3:
            st.markdown("""
            <div style="background-color:#FFFFFF; border:1px solid #EAE6DF; border-radius:12px; padding:1.25rem; text-align:center; height:100%;">
                <div style="font-size:2rem; margin-bottom:0.5rem;">📝</div>
                <div style="font-weight:600; font-size:0.95rem; color:#1E293B; margin-bottom:0.25rem;">Generate Quiz</div>
                <div style="font-size:0.75rem; color:#64748B; margin-bottom:1rem;">Create interactive tests from material.</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("Generate Test", key="qa_quiz", use_container_width=True):
                st.session_state.current_page = "Quiz Generator"
                st.rerun()

    with right_col:
        # Today's Study Goal Log
        st.markdown('<div class="card-title">🎯 Today\'s Study Goal</div>', unsafe_allow_html=True)
        st.markdown("""
        <div style="background-color:#FFFFFF; border:1px solid #EAE6DF; border-radius:12px; padding:1.25rem; margin-bottom: 1.5rem;">
            <div style="font-weight:600; color:#1E293B; font-size:0.95rem; margin-bottom:0.5rem;">Log Study Time</div>
            <div style="font-size:0.8rem; color:#64748B; margin-bottom:1rem;">Record study sessions to maintain your daily streak!</div>
        </div>
        """, unsafe_allow_html=True)
        
        with st.form("study_goal_form"):
            study_hrs = st.number_input("Hours studied today", min_value=0.1, max_value=24.0, value=1.0, step=0.5)
            submit_log = st.form_submit_button("Log Session", use_container_width=True)
            if submit_log:
                log_study_hours(study_hrs)
                st.toast(f"Logged {study_hrs} study hours. Keep it up!", icon="🔥")
                st.rerun()

        # Recent Subjects Organized
        st.markdown('<div class="card-title" style="margin-top:1.5rem;">📚 Recent Subjects</div>', unsafe_allow_html=True)
        if notes:
            subjects = list(set([n['subject'] for n in notes]))[:5] # top 5 subjects
            st.markdown('<div style="display:flex; flex-direction:column; gap:0.5rem;">', unsafe_allow_html=True)
            for sub in subjects:
                sub_notes = [n for n in notes if n['subject'] == sub]
                st.markdown(f"""
                <div style="background-color:#FFFFFF; border:1px solid #EAE6DF; border-radius:10px; padding:0.75rem 1rem; display:flex; justify-content:space-between; align-items:center;">
                    <div style="font-weight:500; font-size:0.9rem; color:#1E293B;">📖 {sub}</div>
                    <div style="font-size:0.75rem; color:#7C3AED; background-color:#F5F3FF; padding:0.2rem 0.5rem; border-radius:6px; font-weight:600;">{len(sub_notes)} files</div>
                </div>
                """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="font-size:0.85rem; color:#94A3B8; text-align:center; padding:1.5rem; background-color:#FFFFFF; border:1px dashed #CBD5E1; border-radius:10px;">
                No subjects organized yet. Upload some notes in <b>My Notes</b> to get started!
            </div>
            """, unsafe_allow_html=True)
