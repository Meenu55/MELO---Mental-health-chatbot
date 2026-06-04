from vector_store import ingest_pdf_to_chroma

if __name__ == "__main__":
    ingest_pdf_to_chroma("dataset.pdf")
    print("✅ PDF successfully ingested into ChromaDB.")
