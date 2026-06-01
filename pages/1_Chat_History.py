"""Browse and replay previously saved chat transcripts."""
import streamlit as st

from src.chat_history import display_chat_history, get_history_names, load_chat_history

history_names = get_history_names()
selected_chat = st.selectbox("Chat:", history_names)

if st.button(":orange[See Chat]") and selected_chat:
    display_chat_history(load_chat_history(selected_chat))
