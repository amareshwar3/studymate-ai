"""Build a FAISS vector store from a processed textbook PDF.

LangChain and the embedding model are imported lazily so the app's UI can start
without the heavy machine-learning dependencies installed.
"""
import os

from config import EMBEDDING_DEVICE, EMBEDDING_MODEL, TEMP_DIR, VECTOR_STORE_DIR


def create_vectordb(file_name):
    """Chunk a cleaned PDF, embed it, and save the FAISS index to the vector store."""
    import langchain.schema.document as document
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
    from langchain_community.embeddings import HuggingFaceEmbeddings
    from langchain_community.vectorstores import FAISS

    loader = DirectoryLoader(str(TEMP_DIR), glob=file_name, loader_cls=PyPDFLoader)
    documents = loader.load()

    # Strip newlines so chunks read as continuous text.
    for i in range(len(documents)):
        cleaned = documents[i].page_content.replace(" \n", "").replace("\n", "")
        documents[i] = document.Document(page_content=cleaned, metadata=documents[i].metadata)

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1800, chunk_overlap=300)
    texts = text_splitter.split_documents(documents)

    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": EMBEDDING_DEVICE},
    )
    print("Creating vector store...")
    db = FAISS.from_documents(texts, embeddings)
    print("Saving vector store...")
    db.save_local(str(VECTOR_STORE_DIR / f"{file_name[:-4]}_vectordb"))

    os.remove(TEMP_DIR / file_name)
    print("Removed temporary file:", file_name)
