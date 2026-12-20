"""Run every notebook in a fresh kernel. Use --write to refresh previews."""
import argparse
import hashlib
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for line in (ROOT / "SHA256SUMS").read_text().splitlines():
        digest, file = line.split()
        if hashlib.sha256((ROOT / file).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Snapshot mismatch in {file}")
    paths = sorted((ROOT / "notebooks").glob("*.ipynb"))
    if len(paths) != 7:
        raise ValueError("Expected seven notebooks")
    for path in paths:
        print(path.name, flush=True)
        nb = nbformat.read(path, as_version=4)
        for cell in nb.cells:
            if cell.cell_type == "code":
                cell.outputs = []
                cell.execution_count = None
        NotebookClient(nb, timeout=120, kernel_name="python3", record_timing=False,
                       resources={"metadata": {"path": str(path.parent)}}).execute()
        nbformat.validate(nb)
        if not any("image/png" in o.get("data", {}) for c in nb.cells for o in c.get("outputs", [])):
            raise ValueError(f"Missing chart in {path}")
        if args.write:
            nbformat.write(nb, path)


if __name__ == "__main__":
    main()
