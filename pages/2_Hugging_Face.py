"""Hugging Face page — chat with your textbooks through a hosted LLM endpoint.

Set the ``HUGGINGFACEHUB_API_TOKEN`` environment variable (a read-access token)
before using this page. Heavy dependencies load only when a question is asked.
"""
import os

import streamlit as st

from config import HISTORY_DIR
from src.chat_history import display_chat_history, save_chat_history
from src.library import get_book_names
from src.pdf_processor import required_txt
from src.vector_store import create_vectordb

st.title("Hugging Face :smile:")
st.divider()

if "chat_history" not in st.session_state:
    st.session_state.llm_history = 0
    st.session_state.chat_history = []

book_names = get_book_names()

with st.sidebar:
    selected_pdf = st.selectbox("Book name: ", book_names)

    if st.button(":orange[Create Requirements]"):
        st.write(":green[Creating required pdf]")
        required_txt(f"{selected_pdf}.pdf")
        st.write(":green[Creating vector store]")
        create_vectordb(f"required_{selected_pdf}.pdf")
        st.write(":green[Requirements loaded]")

    selected_model = st.text_input("HF repo", value="mistralai/Mistral-7B-Instruct-v0.2", key="model")
    st.divider()

    if st.button(":orange[New Chat]"):
        st.session_state.llm_history = 0
        st.session_state.chat_history = []
        display_chat_history(st.session_state.chat_history)

user_message = st.chat_input("You:")

if user_message:
    from langchain.chains import LLMChain
    from langchain.memory import ConversationBufferMemory
    from langchain.prompts import PromptTemplate
    from langchain_community.embeddings import HuggingFaceEmbeddings
    from langchain_community.llms import HuggingFaceEndpoint
    from langchain_community.vectorstores import FAISS

    from config import EMBEDDING_DEVICE, EMBEDDING_MODEL, VECTOR_STORE_DIR

    if not os.environ.get("HUGGINGFACEHUB_API_TOKEN"):
        st.error("Set the HUGGINGFACEHUB_API_TOKEN environment variable to use this page.")
        st.stop()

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

    # Generation: query the hosted Hugging Face model with conversation memory.
    llm = HuggingFaceEndpoint(
        repo_id=selected_model,
        model_kwargs={"max_length": 512},
        temperature=0.5,
        max_new_tokens=216,
    )
    memory = st.session_state.llm_history if st.session_state.llm_history else ConversationBufferMemory()
    prompt = PromptTemplate(
        input_variables=["teacher"],
        template="You're the {teacher} and you didn't have to be sarcastic",
    )
    conversation = LLMChain(llm=llm, prompt=prompt, memory=memory)

    st.session_state.chat_history.append({"You": user_message})
    pred = conversation.invoke(input=user_message)
    st.session_state.llm_history = memory
    st.session_state.chat_history.append({"Bot": pred["text"]})

    first_question = st.session_state.chat_history[0]["You"].strip("?")
    save_chat_history(st.session_state.chat_history, HISTORY_DIR / f"{first_question}.json")

display_chat_history(st.session_state.chat_history)
