from __future__ import annotations
import argparse

from . import config as cfgmod
from .rmapi import Rmapi, RmapiError
from .sync import pull, push


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="pp2rm", description=__doc__)
    ap.add_argument("-c", "--config", default="config.toml")
    ap.add_argument("--dry-run", action="store_true", help="show what would happen")
    ap.add_argument("command", choices=["push", "pull", "sync"])
    args = ap.parse_args(argv)

    cfg = cfgmod.load(args.config)
    rm = Rmapi(cfg.rmapi)
    try:
        if args.command in ("push", "sync"):
            names = push(cfg, rm, args.dry_run)
            print(f"push: {len(names)} file(s)")
            for n in names:
                print(f"  -> {n}")
        if args.command in ("pull", "sync"):
            names = pull(cfg, rm, args.dry_run)
            print(f"pull: {len(names)} file(s)")
            for n in names:
                print(f"  <- {n}")
    except RmapiError as e:
        print(f"error: {e}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
