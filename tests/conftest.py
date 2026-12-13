import os

# Tests run without the embedding model, the same everywhere. Its logic is tested with a stand-in.
os.environ["HEALTHTRACK_HF"] = "0"
