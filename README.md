# RelAtom Kit

English | [简体中文](README_zh.md)

RelAtom Kit is a Python library for reading and analyzing RelAtom and GRASP
calculation results. It loads energy levels, mixing coefficients, and transition
data, provides deterministic selection of configuration state functions (CSFs),
and includes plotting tools for atomic structure and spectroscopy.

## Package structure

- `relatom_kit.data_IO`: typed GRASP text/binary loaders and stable CSF writers.
- `relatom_kit.grasp_data_extractor`: ASF, level, composition, transition, and
  mixing-coefficient post-processing.
- `relatom_kit.CSFs_processor`: CSF parsing, descriptors, and deterministic
  selection helpers.
- `relatom_kit.utils`: shared GRASP data models, environment detection, and
  quantum-number helpers.
- `relatom_kit.plot`: plotting and publication-style helpers.

Version 3.9.0 drops support for the early Suite file signatures `GRMIX001`
and `GRWFRAD1`. Current Suite files (`CSF--MIX`, `RAD--WFN`) and legacy GRASP
records (`G92MIX`, `G92RWF`) remain readable. See the
[release notes](docs/releasing.md#changes-in-390)
and the [CSF processing primitives](docs/csf-selection-primitives.md).

## Installation

Use this source checkout for 3.9.0 until it is available on PyPI.

Install [relatom-kit from PyPI](https://pypi.org/project/relatom-kit/)
with Python 3.15 or newer. The distribution name is `relatom-kit`;
its Python import packages are `relatom_kit` and `relatom_kit.plot`.

### With uv

Use [uv](https://docs.astral.sh/uv/getting-started/installation/) to manage the
environment and dependencies of your own analysis project. For a new project:

```fish
uv init --python 3.15 atomic-analysis
cd atomic-analysis
uv add 'relatom-kit>=3.8.2'
uv run python -c "import relatom_kit; print(relatom_kit.__version__)"
```

For an existing uv project using Python 3.15 or newer, run `uv add 'relatom-kit>=3.8.2'`
in its directory. This records the dependency in `pyproject.toml`, updates
`uv.lock`, and installs it in the project's `.venv`. Use `uv run python analysis.py`
to run your own analysis script; manual environment activation is not required.
After 3.9.0 is available on the package index, pin it with `uv add "relatom-kit==3.9.0"`.

You can also add the dependency to an existing `pyproject.toml` manually:

```toml
[project]
name = "atomic-analysis"
version = "0.1.0"
requires-python = ">=3.15"
dependencies = [
    "relatom-kit==3.9.0",
]
```

Then run `uv sync` in that project's directory to resolve dependencies and
synchronize its environment. Commit `pyproject.toml` and `uv.lock` alongside
your analysis code to record the dependency choices.

### With pip

To install into an existing Python environment:

```fish
python -m pip install 'relatom-kit>=3.8.2'
```

Both methods provide the same Python API, including plotting. If your project
also uses RelAtom CSF, add it separately with `uv add 'relatom-csf>=4.3.2'`.
See [INSTALL.md](INSTALL.md) for local-wheel installation details.

## Imports

```python
from relatom_kit.data_IO import EnergyFileLoader, MixCoefLoader
from relatom_kit.grasp_data_extractor import format_energy_configurations
from relatom_kit.CSFs_processor import select_csf_indices_by_ci_squared_cutoff
from relatom_kit.plot import configure_matplotlib_for_publication
```

## Windows terminal encoding

On Windows terminals that use a legacy code page, Rich output from loaders
such as `MixCoefLoader` may raise `UnicodeEncodeError` when printing scientific
labels such as `cm⁻¹`. Run Python in UTF-8 mode:

```powershell
python -X utf8 your_script.py
```

For a one-line loader check:

```powershell
python -X utf8 -c "from relatom_kit.data_IO import MixCoefLoader; MixCoefLoader(r'path\to\file.m').load()"
```

This option changes terminal text encoding only; it does not change how GRASP
files are parsed.

## Release preparation

See [the release guide](docs/releasing.md) for local wheel/source builds and
artifact validation and the manual publishing workflow.

## License

GNU GPL version 3 (`GPL-3.0-only`). See [LICENSE](LICENSE).
