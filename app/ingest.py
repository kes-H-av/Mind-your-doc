from app.config import DOCUMENTS_DIR
from app.services.document_service import DocumentService


def main():
    pdf_files = sorted(DOCUMENTS_DIR.glob("*.pdf"))
    if not pdf_files:
        print(f"No PDF files found in: {DOCUMENTS_DIR}")
        return

    service = DocumentService()
    for pdf_path in pdf_files:
        try:
            result = service.ingest_pdf(pdf_path)
            print(
                f"Indexed {result['document']}: "
                f"{result['chunks_indexed']} chunks across "
                f"{result['pages_with_text']} pages."
            )
        except Exception as error:
            print(f"Failed to index {pdf_path.name}: {error}")

    print(f"Total chunks in index: {service.store.size}")


if __name__ == "__main__":
    main()
