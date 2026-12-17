# pp2rm: Paperpile ⇄ reMarkable sync

Unofficial helper that copies PDFs from your Paperpile Google Drive folder to a reMarkable
(including Paper Pro) and pulls annotated copies back. Not affiliated with Paperpile or reMarkable.

## How it works
- `push`: uploads new/changed PDFs from the Paperpile folder to a folder on the tablet via [`rmapi`](https://github.com/ddvk/rmapi) (use the maintained ddvk fork).
- `pull`: downloads each document rendered with its annotations (`rmapi geta`) into a separate `annotated_dir`. Originals are never overwritten.
- Paperpile's own annotations are not merged with reMarkable ink; the two stay separate.

## Setup
1. Install Google Drive for Desktop so the Paperpile folder exists locally.
2. Install `rmapi` and run it once to pair with your reMarkable account.
3. `pip install -e .`, then `cp config.example.toml config.toml` and edit the paths.
4. `pp2rm --dry-run sync`, then `pp2rm sync`. Run it from cron/Task Scheduler to automate.

## Caveats
- Relies on unofficial tooling; firmware or cloud changes can break it. Verify that your `rmapi` version renders Paper Pro annotations.
- Documents are matched by file name.
- Keep `config.toml`, `state.json` and PDFs out of git (already gitignored).

## Tests
`pip install -e '.[dev]' && pytest` (uses a fake `rmapi`).
