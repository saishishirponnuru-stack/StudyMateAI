import streamlit as st
from database import (
    get_user_profile, 
    update_user_profile, 
    get_settings, 
    update_settings, 
    reset_all_data,
    clear_quiz_history
)

def render_settings():
    st.markdown("""
    <div style="margin-bottom: 2rem;">
        <h1 style="font-size: 2.2rem; font-weight: 700; color: var(--text-color); margin-bottom: 0.25rem;">
            ⚙ Settings
        </h1>
        <p style="font-size: 1rem; color: var(--subtitle-color); margin-top: 0px;">
            Customize your workspace settings, adjust AI configurations, and manage your data.
        </p>
    </div>
    """, unsafe_allow_html=True)

    profile = get_user_profile() or {"name": "Student Name"}
    settings = get_settings()

    # Split into sections
    left_col, right_col = st.columns(2)
    
    with left_col:
        # Profile Settings Card
        st.markdown('<div class="card-title">👤 Profile Settings</div>', unsafe_allow_html=True)
        with st.form("profile_settings_form"):
            new_name = st.text_input("Student Name", value=profile['name'])
            submit_profile = st.form_submit_button("Save Profile Settings", use_container_width=True)
            if submit_profile:
                if new_name.strip():
                    update_user_profile(name=new_name.strip())
                    st.success("Profile updated successfully!")
                    st.rerun()
                else:
                    st.error("Name cannot be empty.")

        # AI Model Configuration
        st.markdown('<div class="card-title" style="margin-top:2rem;">🤖 AI Settings</div>', unsafe_allow_html=True)
        with st.form("ai_settings_form"):
            model_options = ["gemini-2.5-flash", "gemini-2.5-pro"]
            current_model = settings.get("ai_model", "gemini-2.5-flash")
            selected_model = st.selectbox(
                "Change Gemini AI Model:", 
                model_options, 
                index=model_options.index(current_model) if current_model in model_options else 0
            )
            submit_ai = st.form_submit_button("Save AI Config", use_container_width=True)
            if submit_ai:
                update_settings(ai_model=selected_model)
                st.success(f"AI configuration saved. Using {selected_model}.")
                st.rerun()

    with right_col:
        # Preferences Card
        st.markdown('<div class="card-title">🎨 Workspace Preferences</div>', unsafe_allow_html=True)
        with st.form("prefs_settings_form"):
            langs = ["English", "Spanish", "French", "German", "Hindi"]
            current_lang = settings.get("language", "English")
            selected_lang = st.selectbox(
                "Language:", 
                langs, 
                index=langs.index(current_lang) if current_lang in langs else 0
            )
            
            theme_mode = "Dark Mode" if settings.get("dark_mode", 0) == 1 else "Light Mode"
            theme_choice = st.selectbox("Workspace Theme:", ["Light Mode", "Dark Mode"], index=0 if theme_mode == "Light Mode" else 1)
            
            submit_prefs = st.form_submit_button("Save Preferences", use_container_width=True)
            if submit_prefs:
                dark_flag = 1 if theme_choice == "Dark Mode" else 0
                update_settings(language=selected_lang, dark_mode=dark_flag)
                st.success("Preferences saved successfully!")
                st.rerun()

        # Data Management (Dangerous Actions)
        st.markdown('<div class="card-title" style="margin-top:2rem;">⚠️ Danger Zone</div>', unsafe_allow_html=True)
        st.markdown("""
        <div style="background-color:var(--danger-bg-color); border:1px solid var(--danger-border-color); border-radius:12px; padding:1.25rem; margin-bottom:1rem;">
            <div style="font-weight:600; color:var(--danger-text-color); font-size:0.9rem; margin-bottom:0.25rem;">Factory Reset Data</div>
            <div style="font-size:0.75rem; color:var(--danger-text-color);">
                Deleting notes removes all uploaded files, quizzes, flashcards, generated notes, and reset study analytics logs. This action is irreversible.
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Confirmation flag inside session state to prevent accidental deletes
        if "confirm_factory_reset" not in st.session_state:
            st.session_state.confirm_factory_reset = False
            
        if not st.session_state.confirm_factory_reset:
            if st.button("Delete All Workspace Data", key="delete_all_btn", use_container_width=True):
                st.session_state.confirm_factory_reset = True
                st.rerun()
        else:
            st.warning("Are you absolutely sure? This will delete all notes, flashcards, and history.")
            col_cancel, col_confirm = st.columns(2)
            with col_cancel:
                if st.button("Cancel", key="cancel_reset_btn", use_container_width=True):
                    st.session_state.confirm_factory_reset = False
                    st.rerun()
            with col_confirm:
                if st.button("Yes, Clear Everything", key="confirm_reset_btn", use_container_width=True):
                    reset_all_data()
                    st.session_state.confirm_factory_reset = False
                    st.session_state.current_page = "Dashboard"
                    st.toast("Workspace has been reset successfully.", icon="🗑️")
                    st.rerun()

        # Quiz Scores deletion card
        st.markdown("""
        <div style="background-color:var(--warn-bg-color); border:1px solid var(--warn-border-color); border-radius:12px; padding:1.25rem; margin-top:2rem; margin-bottom:1rem;">
            <div style="font-weight:600; color:var(--warn-text-color); font-size:0.9rem; margin-bottom:0.25rem;">Delete Quiz History</div>
            <div style="font-size:0.75rem; color:var(--warn-text-color);">
                Clears all previous quiz evaluation sheets and resets quiz score statistics in analytics.
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if "confirm_quiz_reset" not in st.session_state:
            st.session_state.confirm_quiz_reset = False
            
        if not st.session_state.confirm_quiz_reset:
            if st.button("Delete Quiz Scores", key="delete_quizzes_btn", use_container_width=True):
                st.session_state.confirm_quiz_reset = True
                st.rerun()
        else:
            st.warning("Delete all quiz records?")
            col_q_cancel, col_q_confirm = st.columns(2)
            with col_q_cancel:
                if st.button("Cancel Delete", key="cancel_q_reset_btn", use_container_width=True):
                    st.session_state.confirm_quiz_reset = False
                    st.rerun()
            with col_q_confirm:
                if st.button("Confirm Delete Scores", key="confirm_q_reset_btn", use_container_width=True):
                    clear_quiz_history()
                    st.session_state.confirm_quiz_reset = False
                    st.toast("Quiz history deleted successfully.", icon="🗑️")
                    st.rerun()
