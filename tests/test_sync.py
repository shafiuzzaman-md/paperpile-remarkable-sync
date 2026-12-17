import stat
from pathlib import Path

from pp2rm.cli import main

FAKE = """#!/bin/bash
# fake rmapi: state lives in $FAKE_RM
case "$1" in
  mkdir) mkdir -p "$FAKE_RM$2";;
  ls) for f in "$FAKE_RM$2"/*; do [ -e "$f" ] && echo "[f]	$(basename "$f" .pdf)"; done; exit 0;;
  put) cp "$2" "$FAKE_RM$3/";;
  geta) cp "$FAKE_RM$2.pdf" "$(basename "$2").pdf";;
esac
"""


def setup(tmp_path, monkeypatch):
    rm = tmp_path / "rm"; rm.mkdir()
    monkeypatch.setenv("FAKE_RM", str(rm))
    fake = tmp_path / "rmapi"; fake.write_text(FAKE); fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
    pp = tmp_path / "pp"; pp.mkdir(); (pp / "a.pdf").write_bytes(b"%PDF-a")
    cfg = tmp_path / "c.toml"
    cfg.write_text(f'''paperpile_dir="{pp}"\nannotated_dir="{tmp_path/'ann'}"\nrmapi="{fake}"\nstate_file="{tmp_path/'s.json'}"\n''')
    return cfg, rm, tmp_path / "ann"


def test_push_then_pull(tmp_path, monkeypatch, capsys):
    cfg, rm, ann = setup(tmp_path, monkeypatch)
    assert main(["-c", str(cfg), "push"]) == 0
    assert (rm / "Paperpile" / "a.pdf").exists()
    capsys.readouterr()
    main(["-c", str(cfg), "push"])           # idempotent
    assert "0 file" in capsys.readouterr().out
    (rm / "Paperpile" / "a.pdf").write_bytes(b"%PDF-annotated")
    main(["-c", str(cfg), "pull"])
    assert (ann / "a.pdf").read_bytes() == b"%PDF-annotated"
    capsys.readouterr()
    main(["-c", str(cfg), "pull"])           # unchanged -> no rewrite
    assert "0 file" in capsys.readouterr().out
