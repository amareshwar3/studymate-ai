"""Extract clean text from a textbook PDF and re-render it as a compact PDF.

The heavy PDF libraries are imported lazily inside the functions so the app's
UI can start without them installed.
"""
import os

from config import MATERIAL_DIR, TEMP_DIR


def text_extraction(element):
    """Return the text of a layout element together with its font formats."""
    from pdfminer.layout import LTChar, LTTextContainer

    line_text = element.get_text()

    line_formats = []
    for text_line in element:
        if isinstance(text_line, LTTextContainer):
            for character in text_line:
                if isinstance(character, LTChar):
                    line_formats.append(character.fontname)
                    line_formats.append(character.size)
    format_per_line = list(set(line_formats))

    return (line_text, format_per_line)


def required_txt(pdf_path):
    """Read a textbook PDF from the material folder and write a cleaned PDF to temp."""
    import PyPDF2
    from fpdf import FPDF
    from pdfminer.high_level import extract_pages
    from pdfminer.layout import LTTextContainer

    file_path = str(MATERIAL_DIR / pdf_path)
    book_name = os.path.splitext(pdf_path)[0]
    out_file_path = str(TEMP_DIR / f"required_{book_name}.txt")

    pdf_file_obj = open(file_path, "rb")
    pdf_reader = PyPDF2.PdfReader(pdf_file_obj)

    # Extract text page by page, preserving on-page order.
    for pagenum, page in enumerate(extract_pages(file_path)):
        if pagenum % 50 == 0:
            print(pagenum)
        _ = pdf_reader.pages[pagenum]

        page_elements = [(element.y1, element) for element in page._objs]
        page_elements.sort(key=lambda item: item[0], reverse=True)

        page_content = []
        for _, element in page_elements:
            if isinstance(element, LTTextContainer):
                line_text, _formats = text_extraction(element)
                page_content.append(line_text)

        result = "".join(page_content)
        with open(out_file_path, "a", encoding="utf-8") as file:
            file.write(result.replace("/n", ""))

    print(f"Result saved to {out_file_path}")

    # Re-render the cleaned text as a lightweight PDF for the vector store builder.
    pdf = FPDF()
    with open(out_file_path, "r", encoding="utf-8") as f:
        pdf.add_page()
        pdf.set_font("Arial", size=8)
        chunk_size = 1024 * 1024
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            pdf.write(5, chunk.encode("latin-1", "replace").decode("latin-1"))

    pdf_output_path = str(TEMP_DIR / f"required_{book_name}.pdf")
    pdf.output(pdf_output_path)
    print(f"Result saved to {pdf_output_path}")

    os.remove(out_file_path)
    print("Removed", out_file_path)

    pdf_file_obj.close()
