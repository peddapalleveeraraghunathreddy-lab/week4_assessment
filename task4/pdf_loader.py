
from pathlib import Path
import pymupdf


# Get the project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# PDF file location
PDF_PATH = BASE_DIR / "manuals" / "HelpDesk_Pro_Product_Manual_v1.1.pdf"


def extract_pdf_text(pdf_path):

    document = pymupdf.open(pdf_path)

    extracted_pages = []

    for page_number, page in enumerate(document, start=1):

        text = page.get_text()

        extracted_pages.append({
            "page": page_number,
            "text": text
        })

    document.close()

    return extracted_pages


if __name__ == "__main__":

    pages = extract_pdf_text(PDF_PATH)

    print("PDF extraction successful!")
    print("Total pages:", len(pages))

    for page in pages:
        print(f"\n--- Page {page['page']} ---")
        print(page["text"][:500])
