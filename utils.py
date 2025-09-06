import shutil
from pathlib import Path


def ensure_tool_in_path(cmd_name: str):
    """Check if a command-line tool is available in PATH."""
    if shutil.which(cmd_name) is None:
        raise RuntimeError(
            f"Required tool '{cmd_name}' not found in PATH. "
            f"Please install it / add to PATH and try again."
        )


def read_text_file(path: Path) -> str:
    """Read text file content."""
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()


def write_text_file(path: Path, text: str):
    """Write text to file."""
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)