import sys
from pathlib import Path


SRC_DIR = Path(__file__).resolve().parent / "src"
sys.path.insert(0, str(SRC_DIR))

from fotobox_pipeline.cli import main


if __name__ == "__main__":
    main()
