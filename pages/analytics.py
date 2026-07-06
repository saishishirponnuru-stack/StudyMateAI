import streamlit as st
import pandas as pd
from datetime import datetime
import plotly.graph_objects as go
from database import (
    get_user_profile,
    get_all_notes,
    get_quizzes,
    get_daily_analytics
)

def render_analytics():
    st.markdown("""
    <div style="margin-bottom: 2rem;">
        <h1 style="font-size: 2.2rem; font-weight: 700; color: var(--text-color); margin-bottom: 0.25rem;">
            📈 Analytics & Progress
        </h1>
        <p style="font-size: 1rem; color: var(--subtitle-color); margin-top: 0px;">
            Monitor your study hours, trace your exam quiz scores, check subject proficiencies, and review earned achievements.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Fetch stats
    profile = get_user_profile() or {"name": "Student", "streak": 0, "study_hours": 0.0, "last_study_date": None}
    notes = get_all_notes()
    quizzes = get_quizzes()
    analytics_logs = get_daily_analytics(limit=10)
    analytics_logs.reverse() # Oldest to newest

    # 1. Main Stat Cards Row
    col_streak, col_hours, col_quizzes = st.columns(3)
    
    with col_streak:
        st.markdown(f"""
        <div class="saas-card" style="text-align:center;">
            <div style="font-size:2rem;">🔥</div>
            <div style="font-size:1.8rem; font-weight:800; color:#F59E0B; margin:0.25rem 0;">{profile['streak']} Days</div>
            <div style="font-size:0.75rem; color:#64748B; font-weight:600; text-transform:uppercase;">Current Study Streak</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col_hours:
        st.markdown(f"""
        <div class="saas-card" style="text-align:center;">
            <div style="font-size:2rem;">⏱️</div>
            <div style="font-size:1.8rem; font-weight:800; color:#7C3AED; margin:0.25rem 0;">{profile['study_hours']:.1f}h</div>
            <div style="font-size:0.75rem; color:#64748B; font-weight:600; text-transform:uppercase;">Total Study Time Logged</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col_quizzes:
        valid_scores = [q['score'] for q in quizzes if q['score'] is not None]
        avg_score = sum(valid_scores) / len(valid_scores) if valid_scores else 0.0
        
        st.markdown(f"""
        <div class="saas-card" style="text-align:center;">
            <div style="font-size:2rem;">🎯</div>
            <div style="font-size:1.8rem; font-weight:800; color:#22C55E; margin:0.25rem 0;">{avg_score:.1f}%</div>
            <div style="font-size:0.75rem; color:#64748B; font-weight:600; text-transform:uppercase;">Average Test Performance</div>
        </div>
        """, unsafe_allow_html=True)

    # 2. Plotly Visualizations Row
    col_chart1, col_chart2 = st.columns(2)
    
    with col_chart1:
        st.markdown('<div class="card-title">📅 Study Hours History</div>', unsafe_allow_html=True)
        # Fetch log arrays
        if analytics_logs:
            dates = []
            hours = []
            for item in analytics_logs:
                try:
                    dt = datetime.strptime(item['date'], "%Y-%m-%d")
                    dates.append(dt.strftime("%b %d"))
                except Exception:
                    dates.append(item['date'])
                hours.append(item['study_hours'])
        else:
            dates = [datetime.now().strftime("%b %d")]
            hours = [0.0]
            
        from database import get_settings
        is_dark = get_settings().get("dark_mode", 0) == 1
        text_color = '#94A3B8' if is_dark else '#64748B'
        grid_color = '#1F2937' if is_dark else '#E2E8F0'
        accent_purple = '#C084FC' if is_dark else '#7C3AED'

        fig_hours = go.Figure()
        fig_hours.add_trace(go.Scatter(
            x=dates,
            y=hours,
            mode='lines+markers',
            line=dict(color=accent_purple, width=3),
            marker=dict(size=7, color=accent_purple),
            hovertemplate="Hours: %{y}<extra></extra>"
        ))
        fig_hours.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=10, r=10, t=10, b=10),
            height=240,
            dragmode=False,
            xaxis=dict(showgrid=False, fixedrange=True, tickfont=dict(family='Inter', color=text_color)),
            yaxis=dict(showgrid=True, gridcolor=grid_color, fixedrange=True, tickfont=dict(family='Inter', color=text_color))
        )
        st.plotly_chart(fig_hours, use_container_width=True, config={'displayModeBar': False, 'scrollZoom': False})

    with col_chart2:
        st.markdown('<div class="card-title">🎯 Quiz Score History</div>', unsafe_allow_html=True)
        if quizzes:
            # Score dates and actual scores
            quiz_dates = []
            quiz_scores = []
            for i, q in enumerate(reversed(quizzes)):
                if q['score'] is not None:
                    quiz_dates.append(f"Quiz {i+1}")
                    quiz_scores.append(q['score'])
            
            if not quiz_scores:
                quiz_dates = ["No Quizzes Taken"]
                quiz_scores = [0.0]
        else:
            quiz_dates = ["No Quizzes Taken"]
            quiz_scores = [0.0]
            
        is_dark = get_settings().get("dark_mode", 0) == 1
        text_color = '#94A3B8' if is_dark else '#64748B'
        grid_color = '#1F2937' if is_dark else '#E2E8F0'
        accent_green = '#4ADE80' if is_dark else '#22C55E'

        fig_quiz = go.Figure()
        fig_quiz.add_trace(go.Scatter(
            x=quiz_dates,
            y=quiz_scores,
            mode='lines+markers',
            line=dict(color=accent_green, width=3),
            marker=dict(size=7, color=accent_green),
            hovertemplate="Score: %{y}%<extra></extra>"
        ))
        fig_quiz.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=10, r=10, t=10, b=10),
            height=240,
            dragmode=False,
            xaxis=dict(showgrid=False, fixedrange=True, tickfont=dict(family='Inter', color=text_color)),
            yaxis=dict(showgrid=True, gridcolor=grid_color, fixedrange=True, tickfont=dict(family='Inter', color=text_color), range=[0, 100])
        )
        st.plotly_chart(fig_quiz, use_container_width=True, config={'displayModeBar': False, 'scrollZoom': False})

    # 3. Subject-wise performance analysis (horizontal bars)
    st.markdown('<div class="card-title" style="margin-top:2rem;">📚 Subject Performance Analytics</div>', unsafe_allow_html=True)
    
    if notes:
        # Group quiz score by subject
        subject_scores = {}
        for q in quizzes:
            if q['score'] is not None and q['subject']:
                sub = q['subject']
                if sub not in subject_scores:
                    subject_scores[sub] = []
                subject_scores[sub].append(q['score'])
                
        # Generate average scores for each subject
        subjects = list(set([n['subject'] for n in notes]))
        avg_scores = []
        for sub in subjects:
            if sub in subject_scores:
                avg_scores.append(sum(subject_scores[sub]) / len(subject_scores[sub]))
            else:
                avg_scores.append(0.0) # default to zero if no quizzes taken yet
                
        is_dark = get_settings().get("dark_mode", 0) == 1
        text_color = '#94A3B8' if is_dark else '#64748B'
        grid_color = '#1F2937' if is_dark else '#E2E8F0'
        accent_cyan = '#22D3EE' if is_dark else '#06B6D4'

        fig_sub = go.Figure()
        fig_sub.add_trace(go.Bar(
            y=subjects,
            x=avg_scores,
            orientation='h',
            marker_color=accent_cyan,
            hovertemplate="Avg: %{x}%<extra></extra>"
        ))
        fig_sub.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=10, r=10, t=10, b=10),
            height=220,
            dragmode=False,
            xaxis=dict(showgrid=True, gridcolor=grid_color, fixedrange=True, range=[0, 100], tickfont=dict(family='Inter', color=text_color)),
            yaxis=dict(showgrid=False, fixedrange=True, tickfont=dict(family='Inter', color=text_color))
        )
        st.plotly_chart(fig_sub, use_container_width=True, config={'displayModeBar': False, 'scrollZoom': False})
    else:
        st.markdown("""
        <div style="font-size:0.85rem; color:#94A3B8; text-align:center; padding:1.5rem; background-color:#FFFFFF; border:1px dashed #CBD5E1; border-radius:10px;">
            Upload notes to generate subject analytics reports.
        </div>
        """, unsafe_allow_html=True)

    # 4. Achievements / milestones
    st.markdown('<div class="card-title" style="margin-top:2rem;">🏆 Student Achievements & Badges</div>', unsafe_allow_html=True)
    
    ach_col1, ach_col2, ach_col3, ach_col4 = st.columns(4)
    
    # helper for rendering badges
    def render_badge(title, desc, is_unlocked, emoji):
        opacity = "1.0" if is_unlocked else "0.35"
        border = "1px solid #EAE6DF" if is_unlocked else "1px dashed #CBD5E1"
        bg = "#FFFFFF" if is_unlocked else "#FAF8F5"
        badge_status = "<span style='color:#22C55E; font-size:0.7rem; font-weight:700;'>UNLOCKED</span>" if is_unlocked else "<span style='color:#94A3B8; font-size:0.7rem; font-weight:700;'>LOCKED</span>"
        
        st.markdown(f"""
        <div style="background-color:{bg}; border:{border}; border-radius:12px; padding:1rem; opacity:{opacity}; text-align:center; height:100%;">
            <div style="font-size:1.8rem; margin-bottom:0.25rem;">{emoji}</div>
            <div style="font-weight:600; font-size:0.85rem; color:#1E293B; margin-bottom:0.25rem;">{title}</div>
            <div style="font-size:0.7rem; color:#64748B; margin-bottom:0.75rem; min-height:35px;">{desc}</div>
            {badge_status}
        </div>
        """, unsafe_allow_html=True)

    with ach_col1:
        render_badge("First Step", "Upload your very first study document notes.", len(notes) >= 1, "📂")
    with ach_col2:
        render_badge("Dedicated", "Reach a total logged study time of 10 hours.", profile['study_hours'] >= 10.0, "⏱️")
    with ach_col3:
        render_badge("Habit Builder", "Maintain a daily study streak of 3 days.", profile['streak'] >= 3, "🔥")
    with ach_col4:
        render_badge("Top Scholar", "Maintain an average quiz score above 80%.", avg_score >= 80.0, "🎓")
