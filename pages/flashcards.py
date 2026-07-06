import streamlit as st
import random
import os
from database import (
    get_all_notes, 
    save_flashcards, 
    get_flashcards, 
    toggle_flashcard_difficulty
)
from utils.gemini import generate_flashcards
from utils.pdf_exporter import generate_flashcards_pdf

def render_flashcards():
    st.markdown("""
    <div style="margin-bottom: 2rem;">
        <h1 style="font-size: 2.2rem; font-weight: 700; color: var(--text-color); margin-bottom: 0.25rem;">
            🃏 Flashcards
        </h1>
        <p style="font-size: 1rem; color: var(--subtitle-color); margin-top: 0px;">
            Review key concepts, definitions, and questions with interactive active recall flashcards.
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

    # Deck selector
    note_map = {f"{n['subject']} - {n['filename']}": n for n in notes}
    selected_note_label = st.selectbox("Select Study Deck:", list(note_map.keys()))
    selected_note = note_map[selected_note_label]

    # Initialize deck variables in session state
    if "flashcard_deck" not in st.session_state or st.session_state.get("last_note_id") != selected_note['id']:
        st.session_state.flashcard_deck = get_flashcards(selected_note['id'])
        st.session_state.card_index = 0
        st.session_state.card_flipped = False
        st.session_state.last_note_id = selected_note['id']

    deck = st.session_state.flashcard_deck

    # STATE 1: Empty Deck (Requires Generation)
    if not deck:
        st.markdown(f"""
        <div style="background-color:#FFFFFF; border:1px solid #E2E8F0; border-radius:12px; padding:2rem; text-align:center; margin-top:1rem;">
            <div style="font-size:2.5rem; margin-bottom:0.5rem;">🃏 Empty Deck</div>
            <div style="font-weight:600; font-size:1.05rem; color:#1E293B; margin-bottom:0.5rem;">No flashcards generated for this file</div>
            <p style="font-size:0.875rem; color:#64748B; margin-bottom:1.5rem;">Generate active recall cards based on the text of your notes.</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("✨ Generate Flashcard Deck", key="gen_fc_deck_btn", use_container_width=True):
            with st.spinner("AI is extracting terms and generating flashcards..."):
                cards_data = generate_flashcards(selected_note['content_text'])
                
            if cards_data and cards_data.get('flashcards'):
                save_flashcards(selected_note['id'], cards_data['flashcards'])
                st.session_state.flashcard_deck = get_flashcards(selected_note['id'])
                st.session_state.card_index = 0
                st.session_state.card_flipped = False
                st.success("Generated cards successfully!")
                st.rerun()
            else:
                st.error("Failed to generate flashcards. Please try again.")
        return

    # STATE 2: Active Flashcard Viewer
    active_card = deck[st.session_state.card_index]
    total_cards = len(deck)

    # Top indicator
    col_ind, col_diff_badge = st.columns([2, 1])
    with col_ind:
        st.markdown(f"<div style='font-size:0.9rem; font-weight:600; color:var(--subtitle-color);'>Card {st.session_state.card_index + 1} of {total_cards}</div>", unsafe_allow_html=True)
    with col_diff_badge:
        if active_card['is_difficult'] == 1:
            st.markdown("<div style='text-align:right;'><span style='font-size:0.75rem; background-color:var(--danger-bg-color); color:var(--danger-text-color); font-weight:600; padding:0.25rem 0.6rem; border-radius:6px;'>🔥 Difficult Topic</span></div>", unsafe_allow_html=True)
        else:
            st.markdown("<div style='text-align:right;'><span style='font-size:0.75rem; background-color:var(--badge-completed-bg); color:var(--badge-completed-text); font-weight:600; padding:0.25rem 0.6rem; border-radius:6px;'>⭐ Reviewed</span></div>", unsafe_allow_html=True)

    # Render Flashcard
    card_text = active_card['question'] if not st.session_state.card_flipped else active_card['answer']
    card_side = "FRONT (QUESTION)" if not st.session_state.card_flipped else "BACK (ANSWER)"
    card_color = "#7C3AED" if not st.session_state.card_flipped else "#22C55E" # Purple if front, Success green if back

    st.markdown(f"""
    <div style="text-align:center; margin-top:0.5rem; margin-bottom:1.5rem;">
        <div style="background-color:var(--card-bg-color); border:2px solid {card_color}; border-radius:16px; padding:3.5rem 2rem; box-shadow:0 10px 25px -5px rgba(0,0,0,0.05); min-height:220px; display:flex; flex-direction:column; justify-content:center; align-items:center;">
            <span style="font-size:0.75rem; text-transform:uppercase; font-weight:700; color:{card_color}; letter-spacing:0.05em; margin-bottom:1.5rem;">{card_side}</span>
            <div style="font-size:1.3rem; font-weight:500; color:var(--text-color); line-height:1.6; max-width:550px;">{card_text}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Flip Action Button
    if st.button("🔄 Flip Card", key="flip_card_btn", use_container_width=True):
        st.session_state.card_flipped = not st.session_state.card_flipped
        st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # Navigation bar
    nav_col1, nav_col2, nav_col3, nav_col4 = st.columns(4)
    
    with nav_col1:
        if st.button("⬅️ Previous", key="prev_card_btn", use_container_width=True, disabled=st.session_state.card_index == 0):
            st.session_state.card_index -= 1
            st.session_state.card_flipped = False
            st.rerun()
            
    with nav_col2:
        if st.button("Next ➡️", key="next_card_btn", use_container_width=True, disabled=st.session_state.card_index == total_cards - 1):
            st.session_state.card_index += 1
            st.session_state.card_flipped = False
            st.rerun()
            
    with nav_col3:
        if st.button("🔀 Shuffle", key="shuffle_cards_btn", use_container_width=True):
            random.shuffle(st.session_state.flashcard_deck)
            st.session_state.card_index = 0
            st.session_state.card_flipped = False
            st.toast("Deck shuffled!", icon="🔀")
            st.rerun()
            
    with nav_col4:
        diff_label = "⭐ Mark Reviewed" if active_card['is_difficult'] == 1 else "🔥 Mark Difficult"
        if st.button(diff_label, key="toggle_diff_card_btn", use_container_width=True):
            toggle_flashcard_difficulty(active_card['id'])
            # Refresh local deck state
            st.session_state.flashcard_deck = get_flashcards(selected_note['id'])
            st.rerun()

    # Print / Download Deck PDF
    st.markdown("<hr style='border:1px solid #E2E8F0; margin:2rem 0;'>", unsafe_allow_html=True)
    st.markdown('<div class="card-title">🖨️ Export Deck for Print</div>', unsafe_allow_html=True)
    
    try:
        pdf_path = generate_flashcards_pdf(selected_note['filename'].split('.')[0], deck)
        if os.path.exists(pdf_path):
            with open(pdf_path, "rb") as f:
                st.download_button(
                    label="📥 Download Flashcards PDF (Foldable Grid)",
                    data=f,
                    file_name=f"{selected_note['filename'].split('.')[0]}_Flashcards.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
    except Exception as e:
        st.error(f"Error compiling flashcards PDF: {e}")
