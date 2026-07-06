import streamlit as st
import os
from datetime import datetime
from database import (
    add_note, 
    get_all_notes, 
    delete_note, 
    rename_note, 
    toggle_favorite
)
from utils.parser import parse_file

# Directory to save uploads
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

def render_notes():
    st.markdown("""
    <div style="margin-bottom: 2rem;">
        <h1 style="font-size: 2.2rem; font-weight: 700; color: var(--text-color); margin-bottom: 0.25rem;">
            📂 Smart Notes
        </h1>
        <p style="font-size: 1rem; color: var(--subtitle-color); margin-top: 0px;">
            Upload and organize your textbooks, lecture slides, and transcripts.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Note Upload Form Section
    col_upload, col_search = st.columns([1, 2])
    
    with col_upload:
        st.markdown('<div class="card-title">Upload Documents</div>', unsafe_allow_html=True)
        with st.form("notes_upload_form", clear_on_submit=True):
            uploaded_file = st.file_uploader(
                "Select a PDF, DOCX, PPTX, or TXT file", 
                type=["pdf", "docx", "pptx", "txt"],
                label_visibility="collapsed"
            )
            subject = st.text_input("Subject", placeholder="e.g. Computer Science, History")
            submit_btn = st.form_submit_button("Upload File", use_container_width=True)
            
            if submit_btn:
                if not uploaded_file:
                    st.error("Please select a file to upload.")
                elif not subject.strip():
                    st.error("Please specify a subject for the note.")
                else:
                    # Save file locally
                    filename = uploaded_file.name
                    file_ext = filename.split(".")[-1]
                    file_path = os.path.join(UPLOAD_DIR, f"{int(datetime.now().timestamp())}_{filename}")
                    
                    with open(file_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    
                    # Parse contents
                    with st.spinner("Extracting contents and generating pages..."):
                        content_text, page_count = parse_file(file_path, file_ext)
                        
                    if content_text:
                        note_id = add_note(
                            subject=subject.strip(),
                            filename=filename,
                            file_path=file_path,
                            file_type=file_ext.upper(),
                            page_count=page_count,
                            content_text=content_text
                        )
                        st.success(f"Successfully uploaded {filename} ({page_count} pages) under {subject}!")
                        st.rerun()
                    else:
                        st.error("Unable to extract text from this file. It might be empty or corrupted.")

    with col_search:
        st.markdown('<div class="card-title">Manage Study Materials</div>', unsafe_allow_html=True)
        search_query = st.text_input("🔍 Search notes by filename, subject or text content...", value="", placeholder="Search...")

        # Fetch and filter notes
        all_notes = get_all_notes()
        filtered_notes = all_notes
        if search_query.strip():
            q = search_query.lower()
            filtered_notes = [
                n for n in all_notes 
                if q in n['filename'].lower() or q in n['subject'].lower() or q in n['content_text'].lower()
            ]

        if not filtered_notes:
            st.markdown("""
            <div style="font-size:0.95rem; color:var(--subtitle-color); text-align:center; padding:3rem; background-color:var(--card-bg-color); border:1px dashed var(--border-color); border-radius:12px; margin-top:1rem;">
                 No notes found matching your search. Try uploading a new document!
            </div>
            """, unsafe_allow_html=True)
            return

        # Show Note List Cards
        for note in filtered_notes:
            # Custom styled document card
            fav_icon = "❤️" if note['is_favorite'] == 1 else "🤍"
            
            st.markdown(f"""
            <div style="background-color:var(--card-bg-color); border:1px solid var(--border-color); border-radius:12px; padding:1.25rem; margin-bottom:1rem; display:flex; justify-content:space-between; align-items:center;">
                <div>
                    <span style="font-size:0.75rem; color:var(--nav-active-text-color); background-color:var(--nav-active-bg-color); padding:0.2rem 0.5rem; border-radius:6px; font-weight:600; text-transform:uppercase;">
                        {note['subject']}
                    </span>
                    <h3 style="font-size:1.05rem; font-weight:600; color:var(--text-color); margin: 0.5rem 0 0.25rem 0;">
                        📄 {note['filename']}
                    </h3>
                    <div style="font-size:0.75rem; color:var(--subtitle-color);">
                        Type: {note['file_type']} &nbsp;|&nbsp; Pages: {note['page_count']} &nbsp;|&nbsp; Uploaded: {note['upload_date']}
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Row of buttons under card using streamlit columns
            btn_col1, btn_col2, btn_col3, btn_col4, btn_col5 = st.columns([1.2, 1.5, 1.5, 1.5, 2.3])
            
            with btn_col1:
                # Favorite
                if st.button(f"{fav_icon} Fav", key=f"fav_{note['id']}", use_container_width=True):
                    toggle_favorite(note['id'])
                    st.rerun()
            
            with btn_col2:
                # Preview Text
                if st.button("👁️ Preview", key=f"prev_{note['id']}", use_container_width=True):
                    st.session_state.selected_note_id = note['id']
                    
            with btn_col3:
                # Rename Form Trigger
                st.session_state[f"rename_mode_{note['id']}"] = st.session_state.get(f"rename_mode_{note['id']}", False)
                if st.button("✏️ Rename", key=f"ren_trig_{note['id']}", use_container_width=True):
                    st.session_state[f"rename_mode_{note['id']}"] = not st.session_state[f"rename_mode_{note['id']}"]
                    st.rerun()
            
            with btn_col4:
                # Delete
                if st.button("🗑️ Delete", key=f"del_{note['id']}", use_container_width=True):
                    delete_note(note['id'])
                    st.toast("Document deleted successfully.", icon="🗑️")
                    # Clear session selection if deleted note was selected
                    if st.session_state.selected_note_id == note['id']:
                        st.session_state.selected_note_id = None
                    st.rerun()
                    
            # Rename expanded edit area
            if st.session_state.get(f"rename_mode_{note['id']}", False):
                with st.container():
                    st.markdown("<div style='background-color:#FFFFFF; padding:0.75rem; border-radius:8px; border:1px solid #EAE6DF; margin-bottom:0.5rem;'>", unsafe_allow_html=True)
                    new_name = st.text_input("New Filename", value=note['filename'], key=f"new_val_{note['id']}")
                    if st.button("Save Name", key=f"save_name_{note['id']}", use_container_width=True):
                        if new_name.strip():
                            rename_note(note['id'], new_name.strip())
                            st.session_state[f"rename_mode_{note['id']}"] = False
                            st.rerun()
                    st.markdown("</div>", unsafe_allow_html=True)

        # File Preview Dialog / Sidebar area
        if st.session_state.selected_note_id:
            # Find the selected note details
            preview_note = next((n for n in filtered_notes if n['id'] == st.session_state.selected_note_id), None)
            if preview_note:
                st.markdown("<hr style='border:1px solid #E2E8F0; margin: 2rem 0;'>", unsafe_allow_html=True)
                st.markdown(f"""
                <div style="background-color:#FFFFFF; border:1px solid #EAE6DF; border-radius:12px; padding:1.5rem;">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:1rem;">
                        <h2 style="font-size:1.4rem; font-weight:700; color:#1E293B; margin:0;">👁️ Document Preview: {preview_note['filename']}</h2>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Close button
                if st.button("Close Preview", key="close_preview_btn"):
                    st.session_state.selected_note_id = None
                    st.rerun()
                
                # Render text body
                st.markdown(f"""
                <div style="background-color:#FAF8F5; border:1px solid #EAE6DF; border-radius:8px; padding:1.25rem; font-family:monospace; font-size:0.875rem; max-height:400px; overflow-y:auto; white-space:pre-wrap; color:#475569; margin-top:0.5rem;">{preview_note['content_text']}</div>
                """, unsafe_allow_html=True)
