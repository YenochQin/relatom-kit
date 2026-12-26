# Preparing a relatom-kit release

The prepared version is **3.9.0**. Its single source is
`src/relatom_kit/version.py`; Hatchling reads it through `dynamic = ["version"]`.
The local build commands below do not upload files or create Git tags.
The separate manual publishing workflow is described near the end of this guide.

## Changes in 3.9.0

- **File compatibility change.** RelAtom Kit now reads Suite mixing streams
  tagged `CSF--MIX` and radial wavefunctions tagged `RAD--WFN`. The loaders
  raise `ValueError` for the retired signatures `GRMIX001` and `GRWFRAD1`.
  Regenerate those files from the original inputs before upgrading.
  Legacy GRASP `G92MIX` and `G92RWF` records remain supported.
- Trim surrounding whitespace from a pasted Actions run ID before checking
  that it is a positive integer for a PyPI retry.

## Changes in 3.8.4

- Reuse a validated release artifact for a PyPI-only retry and check its
  package digests against an existing GitHub Release.
- Keep PyPI attestations enabled by default and make them optional for
  a manual retry during a Sigstore outage.

## Changes in 3.8.3

- Read the ordered `inactive_core` and `peel_subshells` arrays from `[csf_info]`
  and rebuild the five-line CSF text header.
- Resolve `_desc.parquet` and `_descriptors.parquet` to their companion TOML headers.

## Changes in 3.8.2

- Import the library as `relatom_kit` and plotting as `relatom_kit.plot`.
  Update existing `graspkit` and `graspkit_plot` imports when upgrading.

## Changes in 3.8.1

- Read indexed single-subshell LS terms such as `3d(10)_1S1` in Suite level
  tables and LSJ composition reports. Keep the term index separate from total J.

## Changes in 3.8.0

- Read Suite main and LSJ transition reports, including phase variants,
  while keeping legacy GRASP transition reports readable.
- Read vacuum and air wavelengths wherever the report provides them.
- Read Suite `.lsj.labels` composition reports with the existing LSJ loader.

## Changes in 3.7.0

- Read Suite `RAD--WFN` radial wavefunctions and legacy GRASP `G92RWF`
  records with the same loader. Each orbital retains its native grid length.
- Read indexed Suite `CSF--MIX` mixing coefficients and write individual
  Suite mixing blocks. This release also accepted `GRWFRAD1` and `GRMIX001` streams.

## Changes in 3.6.1

- Validate signed V3 parity and strictly increasing CSF indices within each
  block before using GRASP mixing coefficients.
- Skip blocks without selected ASF rows during cumulative coupling selection.
  Keep plot filenames stable across separate batches for blocks of the same symmetry.
- Run the real V3 Parquet test in CI and release builds. GitHub Release
  validation checks the V3 test job and each platform build by name.

## Changes in 3.6.0

- Verify coupling grouping and CI² selection from rCSFs V3 descriptors against
  GRASP mixing blocks. The regression covers explicit block identity, original
  CSF ordinals and physical total `2J` in the derived coupling signatures.
- Document the V3 coupling contract and the fixture-based regression command.

## Changes in 3.5.3

- `select_csfs_by_cumulative_coupling` takes the union of each selected ASF's
  cumulative CI² prefix and the CSFs in its dominant coupling channel.
- `save_mid_coupling_plots` groups CSFs once and writes a plot for each requested
  ASF in SVG, PNG, or PDF format.

## Changes in 3.5.2

- Provide deterministic per-ASF cumulative CI-squared selection and diagnostics.
- Validate and map CSF indices, stream unselected rows, and complete orbital coverage under explicit budgets.
- Share the cumulative selection kernel with mixing-coefficient processing, independently of ML and workflow state.

## Changes in 3.5.1

- Target Python 3.15 and Polars 2.1 in the shared Tools environment.
- Use the supported full-join API while preserving unmatched energy levels.
- Update package checks, type-checker environment discovery and release runners.

## Changes in 3.4.5

- Read native GRASP odd-parity mixing blocks encoded with ISPAR = -1, fixing
  `Invalid mix coefficient block 1 header` during MR selection.
- Keep the Python parity convention (1=even, 2=odd) and accept mixing files
  written with the older Python odd-parity encoding of 2.
- Write split mixing files with GRASP's native signed parity (+1/-1); cover
  populated and zero-ASF blocks with binary read/write regression tests.

## Changes in 3.4.4

- Add exact jj-CSF MR selection with original level-ID mapping, strict amplitude
  or squared-weight cutoffs, per-ASF unions, and source-indexed audit results.
- Validate CSF/mixing structure, finite coefficients and target norms before
  selection; keep configuration-family summaries separate from selected records.
- Reject mixing files with inconsistent header totals, nonpositive level IDs,
  or unexpected trailing data.

## Local build in the paired workspace

Set up or refresh the shared environment from `relatom-workflows/` with
`uv sync --extra cpu` (`--extra gpu` on a CUDA host). Then, from `relatom-kit/`:

```fish
source ../relatom-workflows/.venv/bin/activate.fish
python build_package.py --clean
```

The helper uses the current interpreter, builds a source archive and a wheel
from that archive, runs `twine check --strict`, checks the file manifest and
metadata, and runs a wheel smoke test. Build isolation supplies Hatchling.
It never installs tools into the runtime or copies files to the Tools repo.
The obsolete `--dev` option is removed; edit the version source deliberately.
`--clean` removes only matching relatom-kit archives from the selected output
folder. Unknown files cause an error instead of being deleted.

Output files are `dist/relatom_kit-3.9.0.tar.gz` and
`dist/relatom_kit-3.9.0-py3-none-any.whl`. An optional `--outdir PATH` selects an
empty output folder. The shell/batch wrappers select the shared Tools Python.

Equivalent individual checks:

```fish
python -m build
python -m twine check --strict dist/*
python scripts/check_release.py dist --smoke
python -m pytest tests/
```

Do not reuse a directory containing artifacts from other versions. The checker
prints SHA-256 hashes and rejects mixed versions, missing metadata/licenses,
unexpected archive contents and absent typing markers. The smoke test starts
a separate interpreter from a temporary directory, loads the extracted wheel,
checks its import origin and version, selects CSFs and renders a plot. Run the
smoke test and regression suite locally with the shared Tools environment.

## Files and license

The wheel contains one top-level package, `relatom_kit`, including `relatom_kit.plot`. The source archive includes
those sources, metadata, GPLv3 text, selected installation/build docs and the
public CSF processing guide.
Research notes, agent instructions, tests, local data and historical reports
are excluded. Full regression tests remain in the development repository.
The existing GPLv3 license is recorded as `GPL-3.0-only`.

## Build-only workflow run

Run **Publish packages** from `main` with both destination inputs off to build
the wheel and source archive on Linux, Windows, and macOS with Python 3.15.
The workflow validates archive metadata and collects the release files in the
**pypi-distributions** artifact. Run the functional tests locally before
dispatching the workflow.

## Before a later publication

1. Review the exact source commit and release changes; rerun the workflow on it.
2. Confirm PyPI ownership or availability of `relatom-kit` and check the
   upload history for the 3.9.0 filenames. PyPI reserves filenames even after
   the files are deleted.
3. Inspect the actual archives and hashes. Publishing makes their contents
   public even if the Git repository remains private. Repository URLs in the
   metadata require access to that repository; provide accessible public docs
   or change visibility deliberately if external users need them.
4. Test installation from TestPyPI only when an upload is explicitly authorized.
5. Configure the Trusted Publisher described below and run the manual
   publishing workflow only when the upload is authorized.
6. Tag the approved commit and record the version/release notes. A later commit
   request also covers the parent gitlink update; this preparation creates no tag.

References: [PyPA packaging](https://packaging.python.org/en/latest/tutorials/packaging-projects/),
[Trusted Publishing](https://docs.pypi.org/trusted-publishers/).

## Manual publishing to PyPI and GitHub

`.github/workflows/publish.yml` is named **Publish packages** in GitHub Actions.
It runs only through **Run workflow**, from `main`. Pushing commits, tags, or
completing a build does not start a publication. Its inputs are:

| Input | Default | Purpose |
| --- | --- | --- |
| `version` | Required | Package version. For a new build, use the current source version `3.9.0`. |
| `publish_pypi` | Off | Upload the validated packages to PyPI. |
| `pypi_attestations` | On | Generate PyPI publishing provenance. This option applies to the PyPI job. |
| `reuse_pypi_run_id` | Empty | Reuse the validated packages from the specified Actions run for a PyPI-only retry. |
| `github_release` | Off | Create a GitHub Release using the same packages. |
| `draft` | On | Keep the GitHub Release as a draft; turn off only for formal publication. |

Open **Actions → Publish packages → Run workflow**, select `main`, enter the
source version for a new build, and select the destinations you intend to use:

| PyPI | GitHub Release | Result |
| --- | --- | --- |
| Off | Off | Build and validate only; no publication. |
| On | Off | Build, validate and upload to PyPI. |
| Off | On | Build, validate and create a GitHub Release (draft by default). |
| On | On | Build and validate once, then upload the same files to both destinations. |

A prior dry run is optional. Leave `reuse_pypi_run_id` empty for a new build. The GitHub tag is derived as `v{version}`, for example `v3.9.0`.
The `draft` option has no effect when `github_release` is off.

### One build, two independent destinations

Preflight checks the requested version against the source before the existing
Linux/Windows/macOS build matrix runs. The assembler checks package names,
filename/metadata versions and Python/platform tags across the full matrix.
It retains the Linux source archive and universal wheel. The canonical files
are stored in the
**pypi-distributions** Actions artifact with SHA-256 hashes in the job summary.

Both upload jobs depend directly on the successful `prepare` job. They each
consume that same artifact and do not rebuild. Neither upload job depends on
the other: a PyPI failure does not block GitHub Release creation, and vice versa.
If an upload fails before creating a Release or accepting files, retrying that
failed job reuses the run's existing validated artifact. Resolve any existing
file/Release conflict before retrying; successful uploads are not overwritten.
The workflow has no rollback across services; inspect each job's result.
The concurrency group serializes runs of this publishing workflow.

A dry run (both destination options off) does not exercise PyPI authorization.
PyPI uploads only work for filenames that have not already been used. For a
new release of modified package contents, update the source version and enter
that version in the workflow; do not try to overwrite an existing release.

### Retry PyPI with the original packages

When Sigstore Rekor returns an HTTP 5xx during attestation, **Re-run failed
jobs** uses the original packages and the original attestation setting. If
Rekor keeps failing, start a new **Publish packages** run from `main` with
these inputs.

| Input | Value |
| --- | --- |
| `version` | The package version from the original run. |
| `publish_pypi` | On |
| `github_release` | Off |
| `pypi_attestations` | Off for this retry during the Sigstore outage. |
| `reuse_pypi_run_id` | The numeric ID after `/actions/runs/` in the URL of the original run whose `prepare` job succeeded. |

The retry downloads the original run's unexpired **pypi-distributions**
artifact. It verifies the archive digest, source version, and package
metadata. If a GitHub Release exists for that version, its distribution
filenames and SHA-256 digests must match. The build matrix is skipped, so
the original package bytes are reused. The PyPI job still uses Trusted
Publishing and validates metadata. Uploads made with attestations off carry
no PyPI publishing attestation.

### GitHub Release behavior

The Release job automatically reads this run's ID, attempt and source commit
from GitHub. It verifies the successful completion of preflight, all three
platform builds and preparation. The PyPI job runs independently.
It checks the downloaded artifact's GitHub SHA-256 digest, package metadata and
wheel platforms before creating a Release. These checks run with Python's
standard library and the GitHub CLI supplied by the hosted runner.

The Release contains the wheel(s), source archive and `SHA256SUMS`. Its notes
record the exact source commit, build-run URL, artifact ID and per-file hashes.
An existing tag must resolve to that commit; an existing Release for the same
tag, including a draft, causes a failure instead of being overwritten. Partial
drafts are retained for inspection. Review drafts in the repository's
**Releases** page. When a tag does not exist yet, GitHub may defer creating it
until the draft is published; the draft retains the exact target commit.

The default is a **draft**. Formal GitHub publication happens only when
`github_release` is on and `draft` is explicitly off. The Release job uses the
built-in `GITHUB_TOKEN` with `actions: read` and `contents: write`; it needs no
personal access token, PyPI credential or OIDC permission.

### PyPI authorization

Only the `publish_pypi` job uses the `pypi` environment and `id-token: write`.
It downloads the prepared artifact and invokes `pypa/gh-action-pypi-publish`.
The workflow filename is still `publish.yml`; changing its display name to
**Publish packages** does not change the Trusted Publisher identity.

1. In this GitHub repository, open **Settings → Environments** and ensure an
   environment named exactly `pypi` exists. No PyPI API token is needed.
2. For an existing PyPI project you own, open its **Publishing** settings and
   add or verify the GitHub Trusted Publisher. For a new project, use
   [account Publishing](https://pypi.org/manage/account/publishing/) to add a
   pending publisher instead:

   | PyPI field | Value |
   | --- | --- |
   | PyPI Project Name (pending publisher only) | `relatom-kit` |
   | Owner | `YenochQin` |
   | Repository name | `relatom-kit` |
   | Workflow name | `publish.yml` |
   | Environment name | `pypi` |

   Enter only the workflow filename, without `.github/workflows/`. A pending
   publisher does not reserve the project name; the first successful use
   creates the project. Authorization for another PyPI project does not
   automatically authorize this one.
3. To rehearse, leave **publish_pypi** and **github_release** unchecked. To upload
   to PyPI when authorized, enable **publish_pypi**. Enable **github_release**
   too if you also want the same files on GitHub, leaving **draft** checked
   unless a formal Release is intended. This workflow has no TestPyPI target.

See the [PyPI Trusted Publishing guide](https://docs.pypi.org/trusted-publishers/).
