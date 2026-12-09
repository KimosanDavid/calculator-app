import sys
from pathlib import Path

# Добавляем папку src в пути поиска Python
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from calculator.gui import run_app  # noqa: E402

if __name__ == "__main__":
    run_app()
