"""Thin wrapper around the `rmapi` CLI (https://github.com/ddvk/rmapi)."""
from __future__ import annotations
import subprocess
import tempfile
from pathlib import Path


class RmapiError(RuntimeError):
    pass


class Rmapi:
    def __init__(self, binary: str = "rmapi"):
        self.binary = binary

    def _run(self, *args: str, cwd: str | None = None) -> str:
        try:
            p = subprocess.run([self.binary, *args], capture_output=True, text=True, cwd=cwd)
        except FileNotFoundError:
            raise RmapiError(f"rmapi binary not found: {self.binary!r}")
        if p.returncode != 0:
            raise RmapiError(f"rmapi {' '.join(args)} failed: {(p.stderr or p.stdout).strip()}")
        return p.stdout

    def mkdir(self, path: str) -> None:
        # rmapi errors if the folder exists; that is fine.
        try:
            self._run("mkdir", path)
        except RmapiError:
            pass

    def ls(self, path: str) -> list[tuple[str, str]]:
        """Return [(kind, name)] where kind is 'f' (document) or 'd' (folder)."""
        out = []
        for line in self._run("ls", path).splitlines():
            if line.startswith("[") and "]" in line:
                kind = line[1:line.index("]")]
                name = line[line.index("]") + 1:].strip()
                out.append((kind, name))
        return out

    def put(self, local: Path, remote_dir: str) -> None:
        self._run("put", str(local), remote_dir)

    def get_annotated(self, remote_path: str) -> Path:
        """Download a document rendered with its annotations; returns a temp PDF path."""
        tmp = Path(tempfile.mkdtemp(prefix="pp2rm-"))
        self._run("geta", remote_path, cwd=str(tmp))
        pdfs = sorted(tmp.glob("*.pdf"))
        if not pdfs:
            raise RmapiError(f"geta produced no PDF for {remote_path}")
        return pdfs[0]
