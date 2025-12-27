# delivery_v2

Copies toolset folders from this repository into a target Toloka `toolslib/` folder.

This script is driven by a YAML config: `scripts/delivery_v2/delivery_v2_servers.yaml` (path is relative to repo root).

See `scripts/delivery_v2/delivery_v2.mdc` for a detailed explanation of how the module works.

## Usage

From the repo root:

```bash
cd scripts/delivery_v2
uv run delivery-v2 list
uv run delivery-v2 sync --dry-run
uv run delivery-v2 sync
```

Before running pre-commit, `sync` removes any lines that start with `from mcp_core import` inside the synced destination folders.
You can disable this step with `--no-strip-mcp-core-imports`.

Clean target repo working tree (destructive):

```bash
uv run delivery-v2 clean
```

If your destination lives inside a copied folder without `.git/`, set `target_repo_root` in `scripts/delivery_v2/delivery_v2_servers.yaml` or pass an explicit repo root:

```bash
uv run delivery-v2 clean --target-repo-root /path/to/ms_toloka_servers
```

Filter to a single server:

```bash
uv run delivery-v2 sync --server internal_retail --dry-run
```

Skip `pre-commit`:

```bash
uv run delivery-v2 sync --no-pre-commit
```

If your pre-commit hooks auto-fix files on the first run (exit code 1), let the tool run it twice:

```bash
uv run delivery-v2 sync --pre-commit-max-runs 2
```

If the destination is a copy without `.git/`, also pass an explicit repo root for pre-commit:

```bash
uv run delivery-v2 sync --target-repo-root /path/to/ms_toloka_servers
```


