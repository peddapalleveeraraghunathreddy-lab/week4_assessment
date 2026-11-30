
from langchain_text_splitters import RecursiveCharacterTextSplitter

from task4.pdf_loader import extract_pdf_text, PDF_PATH


def split_documents(pages):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=512,
        chunk_overlap=50
    )

    all_chunks = []

    for page in pages:

        chunks = splitter.split_text(page["text"])

        for chunk in chunks:
            all_chunks.append({
                "text": chunk,
                "page": page["page"]
            })

    return all_chunks


if __name__ == "__main__":

    pages = extract_pdf_text(PDF_PATH)

    chunks = split_documents(pages)

    print("Text splitting successful!")
    print("Total chunks:", len(chunks))

    for index, chunk in enumerate(chunks[:3], start=1):
        print(f"\n--- Chunk {index} ---")
        print("Page:", chunk["page"])
        print(chunk["text"])
