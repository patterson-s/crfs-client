from pathlib import Path

PROJECT_ROOT = Path(".")
OUTPUT_DIR = PROJECT_ROOT / "output"

CHUNKS_PATHS = [
    PROJECT_ROOT / "data" / "chunks.json",
    PROJECT_ROOT / "data" / "chunks1.json", 
    PROJECT_ROOT / "data" / "chunks2.json"
]