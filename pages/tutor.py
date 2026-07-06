import streamlit as st
from database import (
    get_all_notes, 
    get_chat_history, 
    add_chat_message, 
    clear_chat_history
)
from utils.gemini import stream_tutor_response

def render_tutor():
    st.markdown("""
    <div style="margin-bottom: 1.5rem; display: flex; justify-content: space-between; align-items: center;">
         <div>
             <h1 style="font-size: 2.2rem; font-weight: 700; color: var(--text-color); margin-bottom: 0.25rem;">
                 🤖 AI Tutor
             </h1>
             <p style="font-size: 1rem; color: var(--subtitle-color); margin-top: 0px;">
                 Chat with your personal AI study assistant. The tutor answers questions using your uploaded notes.
             </p>
         </div>
    </div>
    """, unsafe_allow_html=True)

    # Fetch notes for context selection
    notes = get_all_notes()
    if not notes:
        st.markdown("""
        <div style="background-color:var(--warn-bg-color); border:1px solid var(--warn-border-color); border-radius:12px; padding:2rem; text-align:center;">
            <div style="font-size:2.5rem; margin-bottom:0.5rem;">⚠️ Context Required</div>
            <div style="font-weight:600; font-size:1.1rem; color:var(--warn-text-color); margin-bottom:0.5rem;">No Notes Uploaded Yet</div>
            <div style="font-size:0.95rem; color:var(--warn-text-color); margin-bottom:1.5rem;">
                The AI Tutor is locked to the context of your notes. Please upload your study documents in the <b>My Notes</b> tab to start learning.
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Go to My Notes", key="tutor_goto_notes", use_container_width=True):
            st.session_state.current_page = "My Notes"
            st.rerun()
        return

    # Top Control Bar (Context Selector and Clear History)
    col_sel, col_clear = st.columns([3, 1])
    with col_sel:
        note_options = ["All Uploaded Notes"] + [f"{n['subject']} - {n['filename']}" for n in notes]
        selected_option = st.selectbox("Select Study Material Context:", note_options, index=0)
    
    with col_clear:
        st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
        if st.button("🗑️ Clear History", key="clear_chat_tutor", use_container_width=True):
            clear_chat_history()
            st.toast("Chat history cleared.", icon="🗑️")
            st.rerun()

    # Compile context text based on selection
    if selected_option == "All Uploaded Notes":
        context_text = "\n\n".join([f"Subject: {n['subject']}\nFilename: {n['filename']}\nContent:\n{n['content_text']}" for n in notes])
    else:
        # Find specific note
        selected_idx = note_options.index(selected_option) - 1
        selected_note = notes[selected_idx]
        context_text = f"Subject: {selected_note['subject']}\nFilename: {selected_note['filename']}\nContent:\n{selected_note['content_text']}"

    # Pre-chat Quick Action Prompt Chips
    st.markdown("<div style='font-size:0.85rem; font-weight:600; color:#64748B; margin-top:1rem; margin-bottom:0.5rem;'>Quick Prompts:</div>", unsafe_allow_html=True)
    chip_col1, chip_col2, chip_col3, chip_col4 = st.columns(4)
    
    selected_chip_prompt = None
    with chip_col1:
        if st.button("💡 Explain Simply", key="chip_explain_simply", use_container_width=True):
            selected_chip_prompt = "Explain the key concepts of this material in very simple, easy-to-understand terms."
    with chip_col2:
        if st.button("📝 Detailed Breakdown", key="chip_detail", use_container_width=True):
            selected_chip_prompt = "Give a detailed step-by-step breakdown of the main topics covered in these notes."
    with chip_col3:
        if st.button("🌟 Real Life Examples", key="chip_examples", use_container_width=True):
            selected_chip_prompt = "Provide real-life examples illustrating the core ideas mentioned in these notes."
    with chip_col4:
        if st.button("👦 Explain Like I'm 10", key="chip_eli10", use_container_width=True):
            selected_chip_prompt = "Explain the primary theme of this study material as if I am 10 years old."

    # Display Chat Messages from database
    chat_messages = get_chat_history()
    
    st.markdown("<div style='margin-top:1.5rem; margin-bottom:1rem;'>", unsafe_allow_html=True)
    for msg in chat_messages:
        role_class = "chat-user" if msg['role'] == "user" else "chat-assistant"
        st.markdown(f"""
        <div class="chat-bubble {role_class}">
            {msg['content']}
        </div>
        """, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    # Handle incoming messages (either chat input or chip click)
    user_input = st.chat_input("💬 Ask Gemini to explain, summarize, or query your study notes...")
    
    st.markdown("""
    <div style="font-size:0.7rem; color:var(--subtitle-color); text-align:center; margin-top:0.25rem; margin-bottom:0.25rem; opacity:0.8;">
        StudyMate AI can make mistakes. Verify important study details.
    </div>
    """, unsafe_allow_html=True)
    
    # Override input with chip selection if clicked
    prompt_to_send = user_input or selected_chip_prompt
    
    if prompt_to_send:
        # Display user message immediately
        st.markdown(f"""
        <div class="chat-bubble chat-user">
            {prompt_to_send}
        </div>
        """, unsafe_allow_html=True)
        
        # Save user message to database
        add_chat_message("user", prompt_to_send)
        
        # Placeholder for assistant stream response
        with st.chat_message("assistant"):
            # Get response generator
            response_generator = stream_tutor_response(
                prompt=prompt_to_send,
                context=context_text,
                history=chat_messages
            )
            # Use Streamlit's streaming utility
            full_response = st.write_stream(response_generator)
            
        # Save assistant message to database
        add_chat_message("assistant", full_response)
        
        # Rerun to cleanly update the CSS-styled chat bubbles layout
        st.rerun()
