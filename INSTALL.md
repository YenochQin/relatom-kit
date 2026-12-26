# Installation

This development checkout requires Python 3.15 or newer. Version 3.9.0
provides the `relatom_kit` package and its `relatom_kit.plot` subpackage.
To migrate an existing project, use the `relatom-kit` distribution, change
`graspkit` imports to `relatom_kit`, and change `graspkit_plot` imports to
`relatom_kit.plot`.

Before upgrading, regenerate any Suite files tagged `GRMIX001` or `GRWFRAD1`
from their original inputs. See the [3.9.0 compatibility notes](docs/releasing.md#changes-in-390).
Use this source checkout until 3.9.0 is available on the package index.

## Install from PyPI

```fish
python -m pip install 'relatom-kit>=3.8.2'
```

To pin 3.9.0 after it is available on PyPI:

```fish
python -m pip install "relatom-kit==3.9.0"
```

## Declare a project dependency

Once 3.9.0 is available on PyPI, add `"relatom-kit==3.9.0"` to the existing `[project].dependencies` list in
your own `pyproject.toml`. A minimal example:

```toml
[project]
name = "atomic-analysis"
version = "0.1.0"
requires-python = ">=3.15"
dependencies = ["relatom-kit==3.9.0"]
```

For a uv-managed project, run `uv sync` after editing `pyproject.toml`, then
`uv run python analysis.py` to run your own script in its environment. To let uv
add the dependency and update the lockfile/environment in one step, use
`uv add 'relatom-kit>=3.8.2'`. See the [README](README.md#with-uv) for a new-project
example. Alternatively, install a pip-managed project with `python -m pip install .`.
Install `relatom-csf>=4.3.2` separately to read V3 descriptors.

Pip installs the declared runtime dependencies; Rust and the GRASP executables
are not needed to install this Python library. Reading calculation results
requires the corresponding GRASP data files.

## Local wheel or source installation

To install a downloaded wheel, use its exact filename:

```fish
python -m pip install /path/to/relatom_kit-3.9.0-py3-none-any.whl
```

A standalone source checkout also supports `python -m pip install .`.

## Verification

```fish
python -c "from relatom_kit.data_IO import EnergyFileLoader; print(EnergyFileLoader)"
python -c "import relatom_kit.plot; print(relatom_kit.plot.__file__)"
```

For builds and artifact tests, see [the release guide](docs/releasing.md).
PyTorch and scikit-learn are not dependencies of this library.
