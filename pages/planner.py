import streamlit as st
import json
import os
from datetime import datetime
from database import (
    save_study_plan, 
    get_latest_study_plan, 
    update_plan_completion,
    get_all_notes
)
from utils.gemini import generate_study_plan
from utils.pdf_exporter import generate_study_plan_pdf

def render_planner():
    st.markdown("""
    <div style="margin-bottom: 2rem;">
        <h1 style="font-size: 2.2rem; font-weight: 700; color: var(--text-color); margin-bottom: 0.25rem;">
            📅 Study Planner
        </h1>
        <p style="font-size: 1rem; color: var(--subtitle-color); margin-top: 0px;">
            Set your target exam date, specify your subjects, and receive a customized study schedule, revision plan, and milestones list.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Check if there is an active study plan
    active_plan = get_latest_study_plan()
    
    # State control to toggle between "Form Input" and "Display Plan"
    if "show_plan_form" not in st.session_state:
        st.session_state.show_plan_form = (active_plan is None)

    # STATE 1: Generate Plan Form
    if st.session_state.show_plan_form:
        st.markdown('<div class="card-title">Setup Study Planner</div>', unsafe_allow_html=True)
        
        # Get list of existing subjects from database as suggestions
        notes = get_all_notes()
        default_subs = ", ".join(list(set([n['subject'] for n in notes]))) if notes else "Calculus, Physics, Algorithms"
        
        with st.form("study_plan_generation_form"):
            subjects_input = st.text_input("Subjects to cover (comma-separated):", value=default_subs)
            exam_date = st.date_input("Target Exam Date:", min_value=datetime.today().date())
            hours_per_day = st.slider("Daily Study Hour Budget (Hours):", min_value=1.0, max_value=12.0, value=3.0, step=0.5)
            
            submit_btn = st.form_submit_button("✨ Generate Study Plan", use_container_width=True)
            
            if submit_btn:
                subjects_list = [s.strip() for s in subjects_input.split(",") if s.strip()]
                if not subjects_list:
                    st.error("Please specify at least one subject.")
                else:
                    with st.spinner("AI is calculating optimal schedules and revision phases..."):
                        plan_data = generate_study_plan(
                            subjects_list=subjects_list,
                            exam_date=str(exam_date),
                            hours_per_day=hours_per_day
                        )
                        
                    if plan_data and plan_data.get('daily_schedule'):
                        plan_id = save_study_plan(
                            subjects=subjects_list,
                            exam_date=str(exam_date),
                            hours_per_day=hours_per_day,
                            schedule=plan_data
                        )
                        st.session_state.show_plan_form = False
                        st.success("Study plan generated successfully!")
                        st.rerun()
                    else:
                        st.error("Could not construct a study plan. Please verify inputs.")
                        
        if active_plan:
            if st.button("Cancel & View Active Plan", key="cancel_new_plan_btn", use_container_width=True):
                st.session_state.show_plan_form = False
                st.rerun()

    # STATE 2: Display Study Plan Dashboard
    else:
        plan_id = active_plan['id']
        exam_date_str = active_plan['exam_date']
        hours_per_day = active_plan['hours_per_day']
        subjects = json.loads(active_plan['subjects_json'])
        schedule_data = json.loads(active_plan['schedule_json'])
        completion_percent = active_plan['completion_percentage']

        # Header card with stats
        days_left = 0
        try:
            exam_dt = datetime.strptime(exam_date_str, "%Y-%m-%d").date()
            today_dt = datetime.today().date()
            days_left = max(0, (exam_dt - today_dt).days)
        except Exception:
            pass
            
        st.markdown(f"""
<div style="background-color:var(--card-bg-color); border:1px solid var(--border-color); border-radius:12px; padding:1.5rem; margin-bottom:1.5rem;">
    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:1rem;">
        <div>
            <span style="font-size:0.75rem; color:var(--nav-active-text-color); background-color:var(--nav-active-bg-color); padding:0.2rem 0.5rem; border-radius:6px; font-weight:600; text-transform:uppercase;">
                Active Study Plan
            </span>
            <h2 style="font-size:1.35rem; font-weight:700; color:var(--text-color); margin: 0.5rem 0 0.25rem 0;">
                Target: {', '.join(subjects)}
            </h2>
            <div style="font-size:0.8rem; color:var(--subtitle-color);">
                Deadline: {exam_date_str} &nbsp;|&nbsp; Daily Budget: {hours_per_day} hours
            </div>
        </div>
        <div style="text-align:right;">
            <div style="font-size:1.5rem; font-weight:800; color:#E11D48;">{days_left}</div>
            <div style="font-size:0.75rem; color:var(--subtitle-color); font-weight:600; text-transform:uppercase;">Days Remaining</div>
        </div>
    </div>
    <div style="margin-top:1.5rem;">
        <div style="display:flex; justify-content:space-between; font-size:0.8rem; color:var(--subtitle-color); font-weight:600; margin-bottom:0.4rem;">
            <span>Schedule Completion Rate</span>
            <span>{completion_percent:.0f}% Completed</span>
        </div>
        <div style="background-color:var(--border-color); border-radius:9999px; height:8px; width:100%;">
            <div style="background-color:#22C55E; border-radius:9999px; height:8px; width:{completion_percent}%;"></div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

        col_left, col_right = st.columns([2, 1])

        with col_left:
            st.markdown('<div class="card-title">📅 Day-by-Day Agenda</div>', unsafe_allow_html=True)
            
            # Render schedule
            for i, day in enumerate(schedule_data.get('daily_schedule', [])):
                with st.expander(f"✨ {day.get('day', f'Day {i+1}')}"):
                    for task in day.get('tasks', []):
                        st.markdown(f"""
                        <div style="background-color:var(--bg-color); border:1px solid var(--border-color); border-radius:8px; padding:0.75rem 1rem; margin-bottom:0.5rem; display:flex; align-items:center; gap:0.75rem;">
                            <div style="font-size:0.75rem; background-color:var(--accent-purple-bright); color:#FFFFFF; padding:0.2rem 0.5rem; border-radius:4px; font-weight:600;">{task.get('time', 'Session')}</div>
                            <div>
                                <div style="font-weight:600; font-size:0.875rem; color:var(--text-color);">{task.get('subject', 'General')}</div>
                                <div style="font-size:0.8rem; color:var(--subtitle-color);">{task.get('topic', 'General Revision')}</div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

        with col_right:
            # Plan adjustments & PDF Export
            st.markdown('<div class="card-title">⚙️ Plan Progress Tracker</div>', unsafe_allow_html=True)
            
            new_pct = st.slider("Update Completion Rate (%)", min_value=0.0, max_value=100.0, value=float(completion_percent), step=5.0)
            if new_pct != completion_percent:
                update_plan_completion(plan_id, new_pct)
                st.toast("Completion rate updated!", icon="📈")
                st.rerun()

            # Weekly Goals list
            st.markdown('<div class="card-title" style="margin-top:1.5rem;">🎯 Weekly Objectives</div>', unsafe_allow_html=True)
            for g in schedule_data.get('weekly_goals', []):
                st.markdown(f"""
                <div style="background-color:var(--card-bg-color); border:1px solid var(--border-color); border-radius:10px; padding:0.75rem; font-size:0.85rem; color:var(--text-color); margin-bottom:0.5rem; border-left:3px solid #06B6D4;">
                    {g}
                </div>
                """, unsafe_allow_html=True)

            # Revision Plan milestones list
            st.markdown('<div class="card-title" style="margin-top:1.5rem;">🏁 Revision Milestones</div>', unsafe_allow_html=True)
            for m in schedule_data.get('revision_plan', []):
                st.markdown(f"""
                <div style="background-color:var(--card-bg-color); border:1px solid var(--border-color); border-radius:10px; padding:0.75rem; font-size:0.85rem; color:var(--text-color); margin-bottom:0.5rem; border-left:3px solid #22C55E;">
                    {m}
                </div>
                """, unsafe_allow_html=True)

        # PDF Download Button
        st.markdown("<hr style='border:1px solid #E2E8F0; margin:1.5rem 0;'>", unsafe_allow_html=True)
        col_dl, col_new = st.columns(2)
        
        with col_dl:
            try:
                pdf_path = generate_study_plan_pdf(schedule_data)
                if os.path.exists(pdf_path):
                    with open(pdf_path, "rb") as f:
                        st.download_button(
                            label="📥 Download Study Plan PDF",
                            data=f,
                            file_name=f"Study_Plan_{datetime.now().strftime('%Y%m%d')}.pdf",
                            mime="application/pdf",
                            use_container_width=True
                        )
            except Exception as e:
                st.error(f"Error compiling Study Plan PDF: {e}")
                
        with col_new:
            if st.button("🔄 Create New Study Plan", key="create_new_plan_switch_btn", use_container_width=True):
                st.session_state.show_plan_form = True
                st.rerun()
