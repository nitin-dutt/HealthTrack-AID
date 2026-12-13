"""Set up and start HealthTrack with one command: `python run.py`.

Creates .venv, installs the requirements, downloads the text-matching model and starts the app.
Uses only the standard library, so it runs before anything is installed.
"""

import argparse
import os
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
PYTHON = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def step(message: str, *arguments: str) -> None:
    print(f"\n==> {message}", flush=True)
    if subprocess.run([str(PYTHON), *arguments], cwd=ROOT).returncode:
        sys.exit(f"\nStopped: '{message}' failed. See the output above.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Set up and start the HealthTrack symptom checker.")
    parser.add_argument("--no-hf", action="store_true", help="skip the Hugging Face model (much smaller install)")
    parser.add_argument("--test", action="store_true", help="run the tests instead of starting the app")
    parser.add_argument("--setup-only", action="store_true", help="install everything, then stop")
    parser.add_argument("--port", type=int, default=8000)
    options = parser.parse_args()

    if sys.version_info < (3, 11):
        sys.exit("Python 3.11 or newer is needed.")
    if not PYTHON.exists():
        print("==> Creating a virtual environment in .venv", flush=True)
        venv.create(VENV, with_pip=True)

    requirements = "requirements-dev.txt" if options.test else "requirements.txt"
    step("Installing requirements", "-m", "pip", "install", "-q", "--disable-pip-version-check", "-r", requirements)

    if options.no_hf:
        os.environ["HEALTHTRACK_HF"] = "0"
    elif not options.test:  # tests run without the model
        step("Installing text matching (includes PyTorch)", "-m", "pip", "install", "-q",
             "--disable-pip-version-check", "-r", "requirements-hf.txt")
        step("Downloading the language model (first run only)", "-m", "ml.fetch_embedder")

    if options.test:
        step("Running tests", "-m", "pytest", "-q")
    elif not options.setup_only:
        print(f"\nOpen http://127.0.0.1:{options.port}   (press Ctrl+C to stop)", flush=True)
        try:
            step("Starting the app", "-m", "uvicorn", "app.main:app", "--port", str(options.port))
        except KeyboardInterrupt:
            print("\nStopped.")


if __name__ == "__main__":
    main()
