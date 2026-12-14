# RelAtom Kit

In the RelAtom workspace, also follow the [parent instructions](../AGENTS.md) for
environment setup, build locations, calculation authorization and two-layer Git operations.
Use fish for all user-facing commands and label shell blocks `fish`.

## Scope and ownership

Keep `src/relatom_kit/` focused on stable GRASP data and deterministic processing.
Import from explicit subpackages. The package root exposes metadata.

- `data_IO/` owns loaders and CSF persistence, `CSFs_processor/` owns CSF algorithms,
  and `grasp_data_extractor/` handles ASF, transition and orbital post-processing.
- Reuse models in `utils/data_modules.py`, environment detection in
  `utils/environment_config.py` and plotting in `plot/`.
- Keep ML, training and workflow state in Workflows. Avoid PyTorch and scikit-learn
  dependencies. Accept source-agnostic reference energies and leave NIST parsing to
  `nist_data`.

## Environment and checks

Use only the Python 3.15 environment in `../relatom-workflows/.venv`. Sync there
with the selected CPU/GPU extra and `--group dev`. For source changes,
[install this checkout](../README.md#development-workflow) into that environment.
Do not create an environment or run `uv sync` or `uv run` here.

Run affected tests here. This example covers the energy loader.

```fish
source ../relatom-workflows/.venv/bin/activate.fish
python -m pytest tests/test_energy_file_loader.py
ruff check src/ tests/
basedpyright src/
```

Use Python 3.15-compatible public type hints, `pathlib.Path` and the settings in
`pyproject.toml`. Run `python -m pytest tests/` for shared interfaces. Cover edge
cases with small realistic inputs under `tests/`, independent of private data.

For packaging changes, validate distributions in a fresh directory. Preserve
existing archives.

```fish
mkdir -p ../temp/tests
set -l build_dir (mktemp -d "$PWD/../temp/tests/kit.XXXXXXXX")
env TMPDIR="$build_dir" python build_package.py --outdir "$build_dir/dist"
```

Fix introduced failures and report unresolved checks. Keep generated artifacts,
environments, private datasets, credentials and cluster paths out of commits.
