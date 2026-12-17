from __future__ import annotations
import tomllib
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Config:
    paperpile_dir: Path
    annotated_dir: Path
    remarkable_dir: str = "/Paperpile"
    rmapi: str = "rmapi"
    state_file: Path = Path("~/.local/state/pp2rm/state.json").expanduser()


def load(path: str | Path) -> Config:
    data = tomllib.loads(Path(path).expanduser().read_text())
    try:
        return Config(
            paperpile_dir=Path(data["paperpile_dir"]).expanduser(),
            annotated_dir=Path(data["annotated_dir"]).expanduser(),
            remarkable_dir="/" + data.get("remarkable_dir", "/Paperpile").strip("/"),
            rmapi=data.get("rmapi", "rmapi"),
            state_file=Path(data.get("state_file", "~/.local/state/pp2rm/state.json")).expanduser(),
        )
    except KeyError as e:
        raise SystemExit(f"config is missing required key: {e.args[0]}")
