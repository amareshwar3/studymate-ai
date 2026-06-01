"""Discover the study material available to the app."""
import glob
import os

from config import MATERIAL_DIR


def get_book_names():
    """Return textbook names (without the .pdf extension) found in the material folder."""
    pdf_files = glob.glob(os.path.join(str(MATERIAL_DIR), "*.pdf"))
    return [os.path.splitext(os.path.basename(path))[0] for path in pdf_files]
