"""Downloads the embedding model into backend/.models/ (about 130 MB, once).

Run from backend/ at build time: python -m scripts.download_model
The API itself never downloads it.
"""

from app.services.embeddings import MODEL_DIR, MODEL_NAME, download_model

if __name__ == "__main__":
    print(f"Downloading {MODEL_NAME} into {MODEL_DIR} ...")
    download_model()
    print("Done.")
