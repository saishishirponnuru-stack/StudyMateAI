import streamlit as st
import os
from database import (
    get_all_notes, 
    save_ai_note, 
    get_ai_notes_by_parent
)
from utils.gemini import generate_notes
from utils.pdf_exporter import generate_notes_pdf

def render_ai_notes():
    st.markdown("""
    <div style="margin-bottom: 2rem;">
        <h1 style="font-size: 2.2rem; font-weight: 700; color: var(--text-color); margin-bottom: 0.25rem;">
            📚 AI Notes
        </h1>
        <p style="font-size: 1rem; color: var(--subtitle-color); margin-top: 0px;">
            Automatically generate high-yield summaries, cheat sheets, bullet lists, and mind maps from your documents.
        </p>
    </div>
    """, unsafe_allow_html=True)

    notes = get_all_notes()
    if not notes:
        st.markdown("""
        <div style="font-size:0.95rem; color:var(--subtitle-color); text-align:center; padding:3rem; background-color:var(--card-bg-color); border:1px dashed var(--border-color); border-radius:12px;">
            No study materials uploaded. Please upload a file in the <b>My Notes</b> tab first.
        </div>
        """, unsafe_allow_html=True)
        return

    # Document & Type selection form
    col_sel, col_type = st.columns(2)
    
    with col_sel:
        note_map = {f"{n['subject']} - {n['filename']}": n for n in notes}
        selected_label = st.selectbox("Select Study Document:", list(note_map.keys()))
        selected_note = note_map[selected_label]
        
    with col_type:
        note_types = [
            "Summary", 
            "Detailed Notes", 
            "Revision Notes", 
            "One Page Summary", 
            "Last Minute Revision Sheet", 
            "Bullet Notes", 
            "Mind Map Text"
        ]
        selected_type = st.selectbox("Select Generation Style:", note_types)

    # Check if this type of generated note already exists for this document
    existing_generated = get_ai_notes_by_parent(selected_note['id'])
    matched_note = next((n for n in existing_generated if n['note_type'] == selected_type), None)

    # Control buttons
    col_gen, col_regen = st.columns([1, 1])
    
    triggered_generation = False
    
    with col_gen:
        if matched_note:
            st.info(f"A pre-generated {selected_type} is available. Click 'Regenerate' to rebuild it.")
        else:
            if st.button("✨ Generate Notes", key="gen_ai_note_btn", use_container_width=True):
                triggered_generation = True

    with col_regen:
        if matched_note:
            if st.button("🔄 Regenerate", key="regen_ai_note_btn", use_container_width=True):
                triggered_generation = True

    # Run AI note generation if triggered
    if triggered_generation:
        with st.spinner(f"Generating {selected_type} from your document with Gemini..."):
            result_text = generate_notes(selected_note['content_text'], selected_type)
            if result_text and not result_text.startswith("Error"):
                save_ai_note(selected_note['id'], selected_type, result_text)
                st.success("Successfully generated and saved notes!")
                st.rerun()
            else:
                st.error(result_text or "Failed to generate notes. Please check your Gemini connection.")

    # Render notes if present
    display_content = matched_note['content'] if matched_note else None
    
    if display_content:
        st.markdown("<hr style='border:1px solid #E2E8F0; margin:2rem 0;'>", unsafe_allow_html=True)
        st.markdown(f"""
        <div style="background-color:var(--card-bg-color); border:1px solid var(--border-color); border-radius:12px; padding:1.5rem; margin-bottom:1.5rem;">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:1rem;">
                <h3 style="font-size:1.2rem; font-weight:700; color:var(--text-color); margin:0;">
                    📝 {selected_type}: {selected_note['filename']}
                </h3>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Export PDF button
        with st.spinner("Preparing PDF export..."):
            try:
                pdf_title = f"{selected_type} - {selected_note['filename'].split('.')[0]}"
                pdf_path = generate_notes_pdf(pdf_title, display_content)
                if os.path.exists(pdf_path):
                    with open(pdf_path, "rb") as f:
                        st.download_button(
                            label="📥 Download as PDF",
                            data=f,
                            file_name=f"{pdf_title.replace(' ', '_')}.pdf",
                            mime="application/pdf",
                            use_container_width=True
                        )
            except Exception as e:
                st.error(f"Error compiling PDF exporter: {e}")

        # Render markdown content
        st.markdown(display_content)
