# StudyMate AI 🤖📚

> **Chat with your textbooks.** StudyMate AI is a Retrieval-Augmented Generation (RAG) study assistant: ask questions in plain English and get answers grounded in the actual contents of your textbook — running fully on your own machine or through a hosted model.

---

## ✨ Overview

StudyMate AI turns any PDF textbook into a conversational study partner. It reads the book, builds a searchable knowledge base from it, and answers your questions using only the most relevant passages as context — so responses stay grounded in *your* material instead of being made up.

It can run in two modes:

- **Local mode** — talk to a local LLM served by **LM Studio** (private, offline, free).
- **Hosted mode** — use a **Hugging Face** inference endpoint with a model of your choice.

---

## 🌟 Features

- 📖 **Talk to any textbook** — drop a PDF in and start asking questions.
- 🧠 **Conversation memory** — each answer is aware of the earlier turns in the chat.
- 🗂️ **Saved chat history** — every conversation is stored and can be reopened later.
- 🔀 **Bring your own model** — switch between a local LLM (LM Studio) and a Hugging Face endpoint.
- 💻 **Runs locally** — in local mode, nothing leaves your machine.
- 🎛️ **Clean, friendly UI** — built with Streamlit.

---

## 🖼️ Screenshots
<!-- 
**Home — chat with a local model**

![Home screen](assets/screenshots/home.png) -->

**Hugging Face — chat through a hosted endpoint**

![Hugging Face page](assets/screenshots/huggingface.png)

**Chat history — revisit past conversations**

![Chat history](assets/screenshots/chat_history.png)

---

## 🔄 How it works (workflow)

![Workflow](assets/screenshots/workflow.jpg)

StudyMate AI follows a standard **Retrieval-Augmented Generation** pipeline:

1. **Ingest** — a textbook PDF is loaded from `data/material/`.
2. **Pre-process** — text is extracted page by page (images and tables are skipped) and re-rendered as a clean, lightweight PDF.
3. **Chunk & embed** — the cleaned text is split into overlapping chunks and converted into vector embeddings using a sentence-transformers model.
4. **Index** — the embeddings are stored in a **FAISS** vector index under `data/vector_store/`. This is the searchable knowledge base, and it is built only **once per book**.
5. **Retrieve** — when you ask a question, it is embedded and used to find the most similar passages in the index.
6. **Augment** — the retrieved passages are combined with your question to form the final prompt.
7. **Generate** — the prompt is sent to the chosen LLM (a local LM Studio model or a Hugging Face endpoint), which produces the answer. Conversation memory is preserved across turns.
8. **Persist** — the answer is shown in the chat and the full transcript is saved to `data/history/`.

---

## 🛠️ Tech stack

| Layer | Technology |
| --- | --- |
| UI | Streamlit |
| RAG / orchestration | LangChain |
| Embeddings | sentence-transformers (`all-MiniLM-L6-v2`) |
| Vector store | FAISS |
| Local inference | LM Studio (OpenAI-compatible API) |
| Hosted inference | Hugging Face Inference Endpoints |
| PDF processing | PyPDF2, pdfminer.six, fpdf |

---

## 📁 Project structure

```text
studymate-ai/
├── Home.py                     # Streamlit entry point — chat with a local LLM
├── config.py                   # Central paths & settings
├── requirements.txt
├── README.md
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── library.py              # Lists the textbooks available to the app
│   ├── chat_history.py         # Save / list / load / render transcripts
│   ├── pdf_processor.py        # PDF → clean text → compact PDF
│   └── vector_store.py         # Build a FAISS index from a processed PDF
├── pages/
│   ├── 1_Chat_History.py       # Browse and replay saved conversations
│   └── 2_Hugging_Face.py       # Chat via a Hugging Face endpoint
├── data/
│   ├── material/               # Your textbook PDFs (a sample is included)
│   ├── vector_store/           # Generated FAISS indexes
│   ├── history/                # Saved chat transcripts (.json)
│   └── temp/                   # Scratch space (auto-managed)
└── assets/
    └── screenshots/            # Images used in this README
```

---

## 🚀 Getting started

### 1. Prerequisites

- Python 3.9 or newer
- **Local mode:** LM Studio with a downloaded chat model
- **Hosted mode:** a Hugging Face account and a read-access token

### 2. Install

```bash
# clone your repository, then:
cd studymate-ai
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Add a textbook

Place any PDF inside `data/material/`. A sample textbook (**NCERT Class 10 History**) and its prebuilt index are included, so you can try the app immediately without any extra setup.

### 4. Run

```bash
streamlit run Home.py
```

Open the URL Streamlit prints (default: `http://localhost:8501`).

### 5. Build the knowledge base for a new book

In the sidebar, select the book and click **Create Requirements**. This extracts the text and builds the book's FAISS index — needed only **once per book**. The included sample already has its index, so you can skip this step to test quickly.

---

## 🎛️ Configuration

All settings live in [`config.py`](config.py):

| Setting | Purpose |
| --- | --- |
| `EMBEDDING_MODEL` | Which sentence-transformers model to use for embeddings |
| `EMBEDDING_DEVICE` | `"cpu"` or `"cuda"` — set to `"cuda"` to use a configured GPU |
| `LOCAL_LLM_BASE_URL` | Local LLM endpoint (LM Studio default: `http://localhost:1234/v1`) |
| Data paths | Where material, indexes, history and temp files are stored |

### Local mode (LM Studio)

1. Open LM Studio, download a chat model, and start its local server.
2. Make sure the server URL matches `LOCAL_LLM_BASE_URL` in `config.py`.
3. Use the **Home** page to chat.

### Hosted mode (Hugging Face)

1. Create a Hugging Face read-access token.
2. Export it **before** launching the app:
   ```bash
   export HUGGINGFACEHUB_API_TOKEN="your_token_here"   # Windows: set HUGGINGFACEHUB_API_TOKEN=...
   ```
3. Open the **Hugging Face** page, choose a model repo, and chat.

> 🔒 The token is read from the environment at runtime — it is never written into the code.

---

## 💡 Key concepts

- **Retrieval-Augmented Generation (RAG)** — instead of relying only on what the model already knows, relevant passages are retrieved from your textbook and supplied as context, keeping answers grounded and reducing hallucination.
- **Vector embeddings** — text is converted into numeric vectors so that passages with similar meaning sit close together in vector space.
- **FAISS** — a fast similarity-search library used as the vector index that powers retrieval.
- **Chat memory** — earlier turns of a conversation are carried forward so follow-up questions make sense in context.
- **Quantization** — running a smaller, compressed version of a model so it fits comfortably on local hardware (handled by LM Studio in local mode).

---

## 📝 Notes

This is a personal project built to explore Retrieval-Augmented Generation, vector search, and local LLM inference end to end. Feel free to fork it and adapt it to your own study material.
