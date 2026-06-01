"""Persist, list, load and render chat transcripts."""
import glob
import json
import os

import streamlit as st

from config import HISTORY_DIR


def save_chat_history(chat_history, file_path):
    """Write a chat transcript to disk as JSON."""
    with open(file_path, "w") as file:
        json.dump(chat_history, file)


def get_history_names():
    """Return the names of every saved transcript (without the .json extension)."""
    json_files = glob.glob(os.path.join(str(HISTORY_DIR), "*.json"))
    return [os.path.splitext(os.path.basename(path))[0] for path in json_files]


def load_chat_history(name):
    """Load a saved transcript by name."""
    with open(HISTORY_DIR / f"{name}.json", "r") as file:
        return json.load(file)


def display_chat_history(session):
    """Render a transcript in the Streamlit chat UI."""
    for message in session:
        if message.get("You"):
            with st.chat_message("user", avatar="😀"):
                st.write(message.get("You"))
        else:
            with st.chat_message("assistant", avatar="🦖"):
                st.write(message.get("Bot"))
