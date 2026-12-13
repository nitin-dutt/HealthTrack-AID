"""Download the pinned embedding model once, so the app can run it offline."""

from app.services.semantic import MODEL_NAME, MODEL_REVISION, load_encoder

if __name__ == "__main__":
    load_encoder(local_only=False)
    print(f"ready: {MODEL_NAME} @ {MODEL_REVISION[:8]}")
