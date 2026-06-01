"""Central configuration for StudyMate AI.

All filesystem paths are resolved relative to this file so the app behaves the
same no matter which directory it is launched from.
"""
from pathlib import Path

# Project root = the directory that contains this file.
ROOT_DIR = Path(__file__).resolve().parent

# Data directories.
DATA_DIR = ROOT_DIR / "data"
MATERIAL_DIR = DATA_DIR / "material"            # source textbook PDFs
HISTORY_DIR = DATA_DIR / "history"              # saved chat transcripts (.json)
VECTOR_STORE_DIR = DATA_DIR / "vector_store"    # FAISS indexes
TEMP_DIR = DATA_DIR / "temp"                    # scratch space for PDF processing

# Embedding model used to build and query the vector store.
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DEVICE = "cpu"                         # set to "cuda" if a GPU is configured

# Local LLM endpoint (OpenAI-compatible server, e.g. LM Studio).
LOCAL_LLM_BASE_URL = "http://localhost:1234/v1"

# Make sure the runtime directories always exist.
for _directory in (MATERIAL_DIR, HISTORY_DIR, VECTOR_STORE_DIR, TEMP_DIR):
    _directory.mkdir(parents=True, exist_ok=True)
