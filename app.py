import streamlit as st
import os
from database import init_db, get_user_profile, get_settings

# Initialize the database at startup
init_db()

# Page config
st.set_page_config(
    page_title="StudyMateAI - Your Personal AI Learning Companion",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load global configuration/settings
db_settings = get_settings()
is_dark = db_settings.get("dark_mode", 0) == 1

# Initialize session state variables
if "current_page" not in st.session_state:
    st.session_state.current_page = "Dashboard"

if "selected_note_id" not in st.session_state:
    st.session_state.selected_note_id = None

if is_dark:
    variables_css = """
    :root {
        --bg-color: #090B11;
        --dot-color: #1E293B;
        --margin-color: rgba(244, 63, 94, 0.15);
        --card-bg-color: #111827;
        --border-color: #1F2937;
        --text-color: #F8FAFC;
        --subtitle-color: #94A3B8;
        --sidebar-bg-color: #0D111C;
        --nav-active-bg-color: #1E1B4B;
        --nav-active-text-color: #C084FC;
        --nav-inactive-text-color: #94A3B8;
        --button-bg-color: #1F2937;
        --button-border-color: #374151;
        --button-text-color: #D1D5DB;
        --input-bg-color: #1F2937;
        --input-border-color: #374151;
        --input-text-color: #F8FAFC;
        --chat-user-bg-color: #374151;
        --chat-user-text-color: #F8FAFC;
        --chat-assistant-bg-color: #1E1B4B;
        --chat-assistant-text-color: #F8FAFC;
        --chat-assistant-border-color: #A78BFA;
        --warn-bg-color: #1E150B;
        --warn-border-color: #D97706;
        --warn-text-color: #FBBF24;
        --danger-bg-color: #200B0B;
        --danger-border-color: #C53030;
        --danger-text-color: #F87171;
        --accent-purple-bright: #C084FC;
    }
    """
else:
    variables_css = """
    :root {
        --bg-color: #F9F6F0;
        --dot-color: #E5E0D5;
        --margin-color: rgba(225, 29, 72, 0.18);
        --card-bg-color: #FFFFFF;
        --border-color: #EAE6DF;
        --text-color: #1E293B;
        --subtitle-color: #64748B;
        --sidebar-bg-color: #FAF8F5;
        --nav-active-bg-color: #F5F3FF;
        --nav-active-text-color: #7C3AED;
        --nav-inactive-text-color: #64748B;
        --button-bg-color: #FFFFFF;
        --button-border-color: #EAE6DF;
        --button-text-color: #475569;
        --input-bg-color: #FAF8F5;
        --input-border-color: #EAE6DF;
        --input-text-color: #1E293B;
        --chat-user-bg-color: #EFECE6;
        --chat-user-text-color: #1E293B;
        --chat-assistant-bg-color: #F5F3FF;
        --chat-assistant-text-color: #1E293B;
        --chat-assistant-border-color: #7C3AED;
        --warn-bg-color: #FFFBEB;
        --warn-border-color: #F59E0B;
        --warn-text-color: #B45309;
        --danger-bg-color: #FFF5F5;
        --danger-border-color: #FEB2B2;
        --danger-text-color: #9B2C2C;
        --accent-purple-bright: #7C3AED;
    }
    """

# Base64 background encoder helper
import base64

def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

bg_filename = "dark_bg.jpg" if is_dark else "light_bg.jpg"
bg_path = os.path.join(os.path.dirname(__file__), "assets", bg_filename)

if os.path.exists(bg_path):
    try:
        bg_base64 = get_base64_of_bin_file(bg_path)
        if is_dark:
            bg_css = f"background-image: linear-gradient(rgba(9, 11, 17, 0.65), rgba(9, 11, 17, 0.65)), url('data:image/jpeg;base64,{bg_base64}') !important;"
        else:
            bg_css = f"background-image: linear-gradient(rgba(249, 246, 240, 0.72), rgba(249, 246, 240, 0.72)), url('data:image/jpeg;base64,{bg_base64}') !important;"
        bg_css += " background-size: cover !important; background-position: center !important; background-attachment: fixed !important;"
    except Exception:
        bg_css = """
            background-image: 
                linear-gradient(90deg, var(--margin-color) 1.5px, transparent 1.5px),
                linear-gradient(var(--dot-color) 1px, transparent 1px),
                linear-gradient(90deg, var(--dot-color) 1px, transparent 1px) !important;
            background-size: 100% 100%, 26px 26px, 26px 26px !important;
            background-position: 45px 0, 0 0, 0 0 !important;
            background-repeat: no-repeat, repeat, repeat !important;
        """
else:
    bg_css = """
        background-image: 
            linear-gradient(90deg, var(--margin-color) 1.5px, transparent 1.5px),
            linear-gradient(var(--dot-color) 1px, transparent 1px),
            linear-gradient(90deg, var(--dot-color) 1px, transparent 1px) !important;
        background-size: 100% 100%, 26px 26px, 26px 26px !important;
        background-position: 45px 0, 0 0, 0 0 !important;
        background-repeat: no-repeat, repeat, repeat !important;
    """

# Append main content background styling directly to variables_css
variables_css += f"""
[data-testid="stAppViewContainer"] {{
    background-color: var(--bg-color) !important;
    {bg_css}
}}
.main, section.main {{
    background-color: transparent !important;
    background: transparent !important;
}}
"""

# Inject dynamic theme variables and global styles
st.markdown(f"<style>{variables_css}</style>", unsafe_allow_html=True)
st.markdown("""
<style>

    /* Import Inter Font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    /* Global Body Overrides */
    html, body, [data-testid="stAppViewBlockContainer"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
        background-color: var(--bg-color) !important;
        color: var(--text-color) !important;
    }

    /* Force high-contrast text color on all core content blocks */
    .stMarkdown, .stMarkdown p, .stMarkdown span, .stMarkdown li,
    [data-testid="stWidgetLabel"] p, label, 
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4, .stMarkdown h5, .stMarkdown h6 {
        color: var(--text-color) !important;
    }
    
    /* Remove default Streamlit header padding */
    [data-testid="stHeader"] {
        background-color: transparent !important;
        height: 0px !important;
    }
    
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 2rem !important;
        max-width: 1200px !important;
    }

    /* Custom Sidebar Layout */
    [data-testid="stSidebar"] {
        background-color: var(--sidebar-bg-color) !important;
        border-right: 1px solid var(--border-color) !important;
        padding-top: 1.5rem;
    }
    
    [data-testid="stSidebarUserContent"] {
        padding-top: 0.5rem !important;
    }

    /* Sidebar Navigation Styling */
    .nav-header {
        font-size: 1.1rem;
        font-weight: 700;
        color: var(--accent-purple-bright);
        padding: 0.5rem 1rem;
        margin-bottom: 1.5rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        border-bottom: 1px solid var(--border-color);
    }
    
    /* Navigation Wrapper Styles */
    .active-nav button {
        background-color: var(--nav-active-bg-color) !important;
        color: var(--nav-active-text-color) !important;
        font-weight: 600 !important;
        border-left: 4px solid var(--accent-purple-bright) !important;
        border-radius: 0px 8px 8px 0px !important;
        padding-left: 12px !important;
    }
    
    .inactive-nav button {
        background-color: transparent !important;
        color: var(--nav-inactive-text-color) !important;
        border-left: 4px solid transparent !important;
        border-radius: 8px !important;
        padding-left: 12px !important;
    }
    
    /* Clean Sidebar Buttons */
    [data-testid="stSidebar"] button {
        text-align: left !important;
        justify-content: flex-start !important;
        font-size: 0.95rem !important;
        border: none !important;
        box-shadow: none !important;
        transition: all 0.2s ease !important;
        height: 2.5rem !important;
        margin-bottom: 0.25rem !important;
        width: 100% !important;
    }
    
    [data-testid="stSidebar"] button:hover {
        background-color: var(--border-color) !important;
        color: var(--text-color) !important;
    }

    /* Profile / Streak Widget in Sidebar */
    .sidebar-footer {
        margin-top: 1.5rem;
        margin-bottom: 1.5rem;
        padding: 1rem;
        background-color: var(--card-bg-color);
        border-radius: 12px;
        border: 1px solid var(--border-color);
        box-shadow: 0 4px 12px -2px rgba(0, 0, 0, 0.02) !important;
    }
    
    .streak-badge {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        font-weight: 600;
        color: #F59E0B;
    }

    /* Premium Notion/Apple-like Cards with accent border styling */
    .saas-card {
        background-color: var(--card-bg-color) !important;
        border-radius: 12px !important;
        padding: 1.5rem !important;
        border: 1px solid var(--border-color) !important;
        border-left: 4px solid var(--accent-purple-bright) !important;
        box-shadow: 0 4px 20px -2px rgba(124, 58, 237, 0.05), 0 2px 8px -1px rgba(0, 0, 0, 0.02) !important;
        transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
        margin-bottom: 1.5rem !important;
    }
    
    .saas-card:hover {
        box-shadow: 0 10px 25px -3px rgba(124, 58, 237, 0.1), 0 4px 12px -4px rgba(124, 58, 237, 0.1) !important;
        transform: translateY(-3px) !important;
        border-left-color: #06B6D4 !important;
    }
    
    /* Custom headers in cards */
    .card-title {
        font-size: 1.15rem;
        font-weight: 600;
        color: var(--text-color);
        margin-bottom: 0.5rem;
    }
    
    .card-subtitle {
        font-size: 0.875rem;
        color: var(--subtitle-color);
        margin-bottom: 1rem;
    }

    /* Large Premium Buttons styling */
    .stButton > button p,
    .stButton > button span,
    .stButton > button {
        border-radius: 8px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease !important;
        color: var(--button-text-color) !important;
    }
    .stButton > button {
        padding: 0.5rem 1.25rem !important;
        border: 1px solid var(--button-border-color) !important;
        background-color: var(--button-bg-color) !important;
    }
    
    .stButton > button:hover p,
    .stButton > button:hover span,
    .stButton > button:hover {
        color: var(--accent-purple-bright) !important;
    }
    .stButton > button:hover {
        border-color: var(--accent-purple-bright) !important;
        background-color: var(--nav-active-bg-color) !important;
    }
    
    /* Highlight core actions with linear gradients */
    [data-testid="stFormSubmitButton"] button,
    div[data-testid="stFormSubmitButton"] button,
    [data-testid="stDownloadButton"] button,
    div[data-testid="stDownloadButton"] button,
    .primary-btn button,
    [key*="gen_"] button,
    [key*="submit_"] button,
    [key*="start_"] button,
    [key*="confirm_"] button {
        background: linear-gradient(135deg, #7C3AED 0%, #8B5CF6 100%) !important;
        border: none !important;
        box-shadow: 0 4px 10px rgba(124, 58, 237, 0.2) !important;
    }
    
    /* Force white text labels inside primary actions */
    [data-testid="stFormSubmitButton"] button p,
    [data-testid="stFormSubmitButton"] button span,
    div[data-testid="stFormSubmitButton"] button p,
    div[data-testid="stFormSubmitButton"] button span,
    [data-testid="stDownloadButton"] button p,
    [data-testid="stDownloadButton"] button span,
    div[data-testid="stDownloadButton"] button p,
    div[data-testid="stDownloadButton"] button span,
    .primary-btn button p,
    .primary-btn button span,
    [key*="gen_"] button p,
    [key*="gen_"] button span,
    [key*="submit_"] button p,
    [key*="submit_"] button span,
    [key*="start_"] button p,
    [key*="start_"] button span,
    [key*="confirm_"] button p,
    [key*="confirm_"] button span {
        color: #FFFFFF !important;
    }
    
    [data-testid="stFormSubmitButton"] button:hover,
    div[data-testid="stFormSubmitButton"] button:hover,
    [data-testid="stDownloadButton"] button:hover,
    div[data-testid="stDownloadButton"] button:hover,
    .primary-btn button:hover,
    [key*="gen_"] button:hover,
    [key*="submit_"] button:hover,
    [key*="start_"] button:hover,
    [key*="confirm_"] button:hover {
        background: linear-gradient(135deg, #6D28D9 0%, #7C3AED 100%) !important;
        box-shadow: 0 6px 14px rgba(124, 58, 237, 0.3) !important;
        transform: translateY(-1px) !important;
    }

    /* Clean forms */
    [data-testid="stForm"] {
        border: 1px solid var(--border-color) !important;
        border-top: 4px solid var(--accent-purple-bright) !important;
        border-radius: 12px !important;
        background-color: var(--card-bg-color) !important;
        padding: 1.5rem !important;
        box-shadow: 0 4px 12px -2px rgba(0, 0, 0, 0.03) !important;
    }
    
    /* Form labels color adjustment */
    [data-testid="stForm"] label, [data-testid="stWidgetLabel"] p {
        color: var(--subtitle-color) !important;
        font-weight: 500;
    }
    
    /* Input elements style customization */
    input, textarea, select, div[data-baseweb="select"] {
        background-color: var(--input-bg-color) !important;
        color: var(--input-text-color) !important;
        border-color: var(--input-border-color) !important;
        caret-color: var(--text-color) !important;
    }
    input, textarea {
        cursor: text !important;
    }

    /* File Uploader styling overrides */
    [data-testid="stFileUploader"],
    [data-testid="stFileUploaderDropzone"],
    [data-testid="stFileUploaderDropzone"] > div {
        background-color: var(--input-bg-color) !important;
        background: var(--input-bg-color) !important;
        border-radius: 12px !important;
    }
    [data-testid="stFileUploader"] {
        border: 1px dashed var(--border-color) !important;
        padding: 1rem !important;
    }
    [data-testid="stFileUploaderDropzone"] {
        border: 1px dashed var(--border-color) !important;
    }
    [data-testid="stFileUploader"] section,
    [data-testid="stFileUploaderDropzone"] section {
        background-color: transparent !important;
        background: transparent !important;
        border: none !important;
    }
    [data-testid="stFileUploader"] label, 
    [data-testid="stFileUploader"] p, 
    [data-testid="stFileUploader"] > span,
    [data-testid="stFileUploaderDropzone"] label,
    [data-testid="stFileUploaderDropzone"] p,
    [data-testid="stFileUploaderDropzone"] span {
        color: var(--text-color) !important;
    }
    
    /* File Uploader Browse Button */
    [data-testid="stFileUploader"] button {
        background-color: var(--button-bg-color) !important;
        border: 1px solid var(--button-border-color) !important;
        border-radius: 8px !important;
        color: var(--button-text-color) !important;
        padding: 0.25rem 0.75rem !important;
    }
    [data-testid="stFileUploader"] button:hover {
        border-color: var(--accent-purple-bright) !important;
        background-color: var(--nav-active-bg-color) !important;
    }
    [data-testid="stFileUploader"] button p,
    [data-testid="stFileUploader"] button span {
        color: var(--button-text-color) !important;
    }
    [data-testid="stFileUploader"] button:hover p,
    [data-testid="stFileUploader"] button:hover span {
        color: var(--accent-purple-bright) !important;
    }
    
    /* Chat Input Container legibility and theme integration */
    [data-testid="stBottom"],
    div[data-testid="stBottom"],
    [data-testid="stBottom"] > div,
    [data-testid="stChatInput"], 
    .stChatInput,
    [data-testid="stChatInput"] > div,
    .stChatInput > div,
    [data-testid="stChatInput"] > div > div,
    .stChatInput > div > div {
        background-color: var(--bg-color) !important;
        background: var(--bg-color) !important;
        border: none !important;
        box-shadow: none !important;
    }
    [data-testid="stChatInput"] textarea {
        background-color: var(--input-bg-color) !important;
        color: var(--input-text-color) !important;
        border: 1px solid var(--input-border-color) !important;
        border-radius: 24px !important;
        caret-color: var(--text-color) !important;
        cursor: text !important;
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: var(--subtitle-color) !important;
        font-style: italic !important;
        opacity: 0.8 !important;
    }
    [data-testid="stChatInput"] button {
        background-color: transparent !important;
        color: var(--accent-purple-bright) !important;
    }
    
    /* Chat bubbles styling for Tutor */
    .chat-bubble {
        padding: 1rem 1.25rem;
        border-radius: 12px;
        margin-bottom: 0.75rem;
        max-width: 80%;
        line-height: 1.5;
    }
    
    .chat-user {
        background-color: var(--chat-user-bg-color);
        color: var(--chat-user-text-color);
        margin-left: auto;
        border-bottom-right-radius: 2px;
    }
    
    .chat-assistant {
        background-color: var(--chat-assistant-bg-color);
        color: var(--chat-assistant-text-color);
        border-left: 4px solid var(--chat-assistant-border-color);
        margin-right: auto;
        border-bottom-left-radius: 2px;
    }

    /* Style Streamlit Tabs for legibility */
    button[data-baseweb="tab"] {
        color: var(--subtitle-color) !important;
        font-size: 0.95rem !important;
        font-weight: 500 !important;
        background-color: transparent !important;
        border: none !important;
    }
    button[data-baseweb="tab"]:hover {
        color: var(--text-color) !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: var(--accent-purple-bright) !important;
        font-weight: 700 !important;
        border-bottom: 2px solid var(--accent-purple-bright) !important;
    }

    /* Expanders legibility overrides */
    [data-testid="stExpander"] {
        background-color: var(--card-bg-color) !important;
        border: 1px solid var(--border-color) !important;
        border-radius: 8px !important;
        margin-bottom: 0.5rem !important;
    }
    [data-testid="stExpander"] summary {
        color: var(--text-color) !important;
        font-weight: 600 !important;
    }

    /* Dropdown popups, select menus, listboxes legibility overrides */
    [data-baseweb="popover"],
    [data-baseweb="popover"] ul,
    [data-baseweb="menu"],
    [data-baseweb="menu"] ul,
    ul[role="listbox"],
    [data-baseweb="select"] + div div,
    [data-baseweb="select"] + div ul,
    div[role="listbox"] {
        background-color: var(--card-bg-color) !important;
        background: var(--card-bg-color) !important;
        border: 1px solid var(--border-color) !important;
    }
    [data-baseweb="popover"] li,
    [data-baseweb="menu"] li,
    li[role="option"],
    [role="option"],
    [role="option"] span,
    [role="option"] div {
        color: var(--text-color) !important;
        background-color: transparent !important;
    }
    [data-baseweb="popover"] li:hover,
    [data-baseweb="menu"] li:hover,
    li[role="option"]:hover,
    [role="option"]:hover {
        background-color: var(--nav-active-bg-color) !important;
        color: var(--nav-active-text-color) !important;
    }
</style>
""", unsafe_allow_html=True)

# ----------------- SIDEBAR NAVIGATION -----------------

user_profile = get_user_profile() or {"name": "Student Name", "streak": 0, "study_hours": 0.0}

# Onboarding Name Selector (If name is still default 'Student Name')
if user_profile['name'] == 'Student Name':
    st.markdown("""
    <div style="max-width: 500px; margin: 6rem auto 1.5rem auto; padding: 2.5rem; background-color: var(--card-bg-color); border: 1px solid var(--border-color); border-radius: 16px; box-shadow: 0 20px 40px -15px rgba(0,0,0,0.3); text-align: center;">
        <div style="font-size: 3.5rem; margin-bottom: 1rem;">🎓</div>
        <h1 style="font-size: 1.8rem; font-weight: 700; color: var(--text-color); margin-bottom: 0.5rem;">Welcome to StudyMate AI</h1>
        <p style="font-size: 0.95rem; color: var(--subtitle-color); margin-bottom: 1.5rem;">Let's customize your personalized smart learning workspace. What is your name?</p>
    </div>
    """, unsafe_allow_html=True)
    
    with st.container():
        col_space1, col_form, col_space2 = st.columns([1, 2, 1])
        with col_form:
            with st.form("onboarding_name_form", clear_on_submit=True):
                new_student_name = st.text_input("Enter your name:", placeholder="e.g. Sai Shishir")
                submit_onboarding = st.form_submit_button("Let's Get Started! 🚀", use_container_width=True)
                
                if submit_onboarding:
                    if new_student_name.strip():
                        from database import update_user_profile
                        update_user_profile(name=new_student_name.strip())
                        st.success(f"Welcome aboard, {new_student_name.strip()}!")
                        st.rerun()
                    else:
                        st.error("Please enter a valid name to proceed.")
    st.stop()

with st.sidebar:
    # Sidebar Header with Logo
    logo_path = os.path.join(os.path.dirname(__file__), "assets", "logo.jpg")
    if os.path.exists(logo_path):
        # Render a clean, appropriately sized logo icon
        st.image(logo_path, width=64)
    st.markdown('<div class="nav-header">🎓 StudyMateAI</div>', unsafe_allow_html=True)
    
    # Navigation items helper
    def nav_item(label, page_name, icon):
        is_active = st.session_state.current_page == page_name
        container_class = "active-nav" if is_active else "inactive-nav"
        st.markdown(f"<div class='{container_class}'>", unsafe_allow_html=True)
        if st.button(f"{icon}   {label}", key=f"nav_{page_name.lower().replace(' ', '_')}", use_container_width=True):
            st.session_state.current_page = page_name
            # If changing page, clear note selection if leaving specific contexts
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    # Render Sidebar Pages
    nav_item("Dashboard", "Dashboard", "🏠")
    nav_item("My Notes", "My Notes", "📂")
    nav_item("AI Tutor", "AI Tutor", "🤖")
    nav_item("AI Notes", "AI Notes", "📚")
    nav_item("Quiz Generator", "Quiz Generator", "📝")
    nav_item("Flashcards", "Flashcards", "🃏")
    nav_item("Important Questions", "Important Questions", "🎯")
    nav_item("Study Planner", "Study Planner", "📅")
    nav_item("Analytics", "Analytics", "📈")
    nav_item("Settings", "Settings", "⚙")
    
    # Sidebar Footer (User details and Streak info)
    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
    st.markdown(f"""
    <div class="sidebar-footer">
        <div style="font-weight:600; font-size:0.9rem; color:var(--text-color);">{user_profile['name']}</div>
        <div style="font-size:0.75rem; color:var(--subtitle-color); margin-bottom:0.5rem;">Premium Student</div>
        <div class="streak-badge">
            🔥 <span>{user_profile['streak']} Day Streak</span>
        </div>
        <div style="font-size:0.75rem; color:var(--subtitle-color); margin-top:0.25rem;">
            ⏱️ {user_profile['study_hours']:.1f} Total Study Hours
        </div>
    </div>
    """, unsafe_allow_html=True)


# ----------------- PAGE ROUTER (SPA) -----------------

# Dynamic routing based on st.session_state.current_page
if st.session_state.current_page == "Dashboard":
    from pages.dashboard import render_dashboard
    render_dashboard()

elif st.session_state.current_page == "My Notes":
    from pages.notes import render_notes
    render_notes()

elif st.session_state.current_page == "AI Tutor":
    from pages.tutor import render_tutor
    render_tutor()

elif st.session_state.current_page == "AI Notes":
    from pages.ai_notes import render_ai_notes
    render_ai_notes()

elif st.session_state.current_page == "Quiz Generator":
    from pages.quiz import render_quiz
    render_quiz()

elif st.session_state.current_page == "Flashcards":
    from pages.flashcards import render_flashcards
    render_flashcards()

elif st.session_state.current_page == "Important Questions":
    from pages.questions import render_questions
    render_questions()

elif st.session_state.current_page == "Study Planner":
    from pages.planner import render_planner
    render_planner()

elif st.session_state.current_page == "Analytics":
    from pages.analytics import render_analytics
    render_analytics()

elif st.session_state.current_page == "Settings":
    from pages.settings import render_settings
    render_settings()
