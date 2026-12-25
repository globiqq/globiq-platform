"""Build (and optionally execute) notebooks from tools/nb*_cells.py definitions. Usage: python tools/build_notebooks.py NN [--run]"""
import importlib.util, sys
from pathlib import Path
import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

ROOT = Path(__file__).resolve().parents[1]

def build(num: str, run: bool):
    spec = importlib.util.spec_from_file_location(f"nb{num}", ROOT / "tools" / f"nb{num}_cells.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    nb = new_notebook(metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                                "language_info": {"name": "python"}})
    for kind, text in mod.CELLS:
        nb.cells.append(new_markdown_cell(text.strip("\n")) if kind == "md" else new_code_cell(text.strip("\n")))
    path = ROOT / "notebooks" / mod.FILENAME
    if run:
        from nbclient import NotebookClient
        NotebookClient(nb, timeout=1800, kernel_name="python3", resources={"metadata": {"path": str(ROOT / "notebooks")}}).execute()
    nbformat.write(nb, path)
    print("wrote", path, "executed" if run else "unexecuted")

if __name__ == "__main__":
    build(sys.argv[1], "--run" in sys.argv)
