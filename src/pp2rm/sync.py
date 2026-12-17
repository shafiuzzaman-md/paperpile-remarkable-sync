from __future__ import annotations
import hashlib
import json
import shutil
from pathlib import Path

from .config import Config
from .rmapi import Rmapi, RmapiError


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class State:
    def __init__(self, path: Path):
        self.path = path
        self.data = {"pushed": {}, "pulled": {}}
        if path.exists():
            self.data.update(json.loads(path.read_text()))

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data, indent=2, sort_keys=True))
        tmp.replace(self.path)


def push(cfg: Config, rm: Rmapi, dry_run: bool = False) -> list[str]:
    """Upload PDFs from the Paperpile folder that are new or changed. Returns names uploaded."""
    state = State(cfg.state_file)
    if not dry_run:
        rm.mkdir(cfg.remarkable_dir)
    # Skip anything already on the tablet under the same name (rmapi put refuses duplicates).
    remote = set() if dry_run else {n for k, n in rm.ls(cfg.remarkable_dir) if k == "f"}
    done = []
    for pdf in sorted(cfg.paperpile_dir.rglob("*.pdf")):
        digest = sha256(pdf)
        if state.data["pushed"].get(pdf.name) == digest:
            continue
        if pdf.stem in remote:
            state.data["pushed"][pdf.name] = digest  # already there; remember it
            continue
        done.append(pdf.name)
        if dry_run:
            continue
        try:
            rm.put(pdf, cfg.remarkable_dir)
        except RmapiError as e:
            print(f"! {pdf.name}: {e}")
            done.pop()
            continue
        state.data["pushed"][pdf.name] = digest
        state.save()
    if not dry_run:
        state.save()
    return done


def pull(cfg: Config, rm: Rmapi, dry_run: bool = False) -> list[str]:
    """Download annotated renderings of documents on the tablet into annotated_dir.
    Only writes when the rendered content changed. Returns names written."""
    state = State(cfg.state_file)
    cfg.annotated_dir.mkdir(parents=True, exist_ok=True)
    done = []
    for kind, name in rm.ls(cfg.remarkable_dir):
        if kind != "f":
            continue
        if dry_run:
            done.append(name)
            continue
        try:
            tmp = rm.get_annotated(f"{cfg.remarkable_dir}/{name}")
        except RmapiError as e:
            print(f"! {name}: {e}")
            continue
        try:
            digest = sha256(tmp)
            if state.data["pulled"].get(name) == digest:
                continue
            shutil.copyfile(tmp, cfg.annotated_dir / f"{name}.pdf")
            state.data["pulled"][name] = digest
            state.save()
            done.append(name)
        finally:
            shutil.rmtree(tmp.parent, ignore_errors=True)
    return done
