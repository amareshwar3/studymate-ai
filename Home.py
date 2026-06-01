"""StudyMate AI — chat with your textbooks using a local LLM (via LM Studio).

This is the app's home page. Heavy dependencies (LangChain, the embedding model
and the OpenAI client) are imported only when a question is asked, so the UI
loads quickly.
"""
import streamlit as st

from config import HISTORY_DIR, LOCAL_LLM_BASE_URL
from src.chat_history import display_chat_history, save_chat_history
from src.library import get_book_names
from src.pdf_processor import required_txt
from src.vector_store import create_vectordb

st.set_page_config(page_title="StudyMate AI", page_icon="🤖", layout="centered")

SYSTEM_PROMPT = {
    "role": "system",
    "content": (
        "You are an intelligent assistant. You always provide well-reasoned "
        "answers that are both correct and helpful."
    ),
}

# Initialise the per-session chat memory.
if "chat_history_local" not in st.session_state:
    st.session_state.chat_history_local = []
    st.session_state.llm_history_local = [SYSTEM_PROMPT]

st.write("# :white[StudyMate AI 🤖📚]")
st.divider()

book_names = get_book_names()

with st.sidebar:
    selected_pdf = st.selectbox("Book name: ", book_names)

    if st.button(":orange[Create Requirements]"):
        st.write(":green[Creating required pdf]")
        required_txt(f"{selected_pdf}.pdf")
        st.write(":green[Creating vector store]")
        create_vectordb(f"required_{selected_pdf}.pdf")
        st.write(":green[Requirements loaded]")

    st.divider()

    if st.button(":orange[New Chat]"):
        st.session_state.chat_history_local = []
        st.session_state.llm_history_local = [SYSTEM_PROMPT]
        display_chat_history(st.session_state.chat_history_local)

user_message = st.chat_input("You:", key="user_message")

if user_message:
    import openai
    from langchain_community.embeddings import HuggingFaceEmbeddings
    from langchain_community.vectorstores import FAISS

    from config import EMBEDDING_DEVICE, EMBEDDING_MODEL, VECTOR_STORE_DIR

    openai.api_base = LOCAL_LLM_BASE_URL
    openai.api_key = "not-needed"

    # Retrieval: pull the most relevant passages from the textbook.
    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": EMBEDDING_DEVICE},
    )
    db = FAISS.load_local(
        str(VECTOR_STORE_DIR / f"required_{selected_pdf}_vectordb"),
        embeddings,
        allow_dangerous_deserialization=True,
    )
    retriever = db.as_retriever()
    docs = retriever.invoke(user_message)
    context = "".join(docs[i].page_content for i in range(min(2, len(docs))))

    st.session_state.chat_history_local.append({"You": user_message})
    st.session_state.llm_history_local.append(
        {"role": "user", "content": context + "\n" + user_message}
    )

    # Generation: stream the answer from the local model.
    completion = openai.ChatCompletion.create(
        model="local-model",  # this field is unused by LM Studio
        messages=st.session_state.llm_history_local,
        temperature=0.6,
        stream=True,
    )

    new_message = {"role": "assistant", "content": ""}
    for chunk in completion:
        if chunk.choices[0].get("delta", {}).get("content"):
            new_message["content"] += chunk.choices[0].delta.content

    st.session_state.chat_history_local.append({"Bot": new_message["content"]})
    st.session_state.llm_history_local.append(new_message)

    first_question = st.session_state.chat_history_local[0]["You"].strip().strip("?")
    save_chat_history(st.session_state.chat_history_local, HISTORY_DIR / f"{first_question}.json")

# Display the running conversation.
display_chat_history(st.session_state.chat_history_local)
