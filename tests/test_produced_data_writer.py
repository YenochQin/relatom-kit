import sys
from pathlib import Path

import polars as pl
import pytest
import rtoml

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"

if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from relatom_kit.data_IO import (  # noqa: E402
    csfs_header_path_for_parquet,
    load_csfs_header_lines,
    write_csfs_blocks_to_cfile,
)


def test_write_csfs_blocks_to_cfile_writes_all_blocks_with_separator(
    tmp_path: Path,
) -> None:
    output_file = tmp_path / "blocks.c"
    header = ["h1", "h2", "h3", "h4", "h5"]
    block_a = pl.DataFrame({"line1": ["a1"], "line2": ["a2"], "line3": ["a3"]})
    block_b = pl.DataFrame({"line1": ["b1"], "line2": ["b2"], "line3": ["b3"]})

    write_csfs_blocks_to_cfile(header, [block_a, block_b], output_file)

    assert output_file.read_text(encoding="utf-8") == (
        "h1\nh2\nh3\nh4\nh5\na1\na2\na3\n *\nb1\nb2\nb3\n"
    )


def test_write_csfs_blocks_to_cfile_rejects_wrong_header_length(
    tmp_path: Path,
) -> None:
    with pytest.raises(ValueError, match="header info error"):
        write_csfs_blocks_to_cfile(
            ["h1", "h2"],
            [pl.DataFrame({"line1": ["a"], "line2": ["b"], "line3": ["c"]})],
            tmp_path / "out.c",
        )


def test_write_csfs_blocks_to_cfile_rejects_empty_blocks(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="没有可写入"):
        write_csfs_blocks_to_cfile(
            ["h1", "h2", "h3", "h4", "h5"],
            [],
            tmp_path / "out.c",
        )


def test_write_csfs_blocks_to_cfile_does_not_clobber_existing_target_on_failure(
    tmp_path: Path,
) -> None:
    output_file = tmp_path / "existing.c"
    output_file.write_text("original contents\n", encoding="utf-8")
    good_block = pl.DataFrame({"line1": ["a"], "line2": ["b"], "line3": ["c"]})
    bad_block = pl.DataFrame({"line1": ["a"], "oops": ["b"]})

    with pytest.raises(Exception):
        write_csfs_blocks_to_cfile(
            ["h1", "h2", "h3", "h4", "h5"],
            [good_block, bad_block],
            output_file,
        )

    assert output_file.read_text(encoding="utf-8") == "original contents\n"
    leftover_temp_files = list(tmp_path.glob(".*existing.c*"))
    assert leftover_temp_files == []


def test_raw_legacy_writer_names_are_not_public() -> None:
    import relatom_kit.data_IO as data_io

    assert not hasattr(data_io, "write_sorted_CSFs_to_cfile")
    assert not hasattr(data_io, "write_CSFs_pl_to_cfile")


@pytest.mark.parametrize(
    "filename", ["raw.parquet", "raw_desc.parquet", "raw_descriptors.parquet"]
)
def test_csfs_header_path_for_parquet_derives_sidecar_name(
    tmp_path: Path, filename: str
) -> None:
    assert (
        csfs_header_path_for_parquet(tmp_path / filename)
        == tmp_path / "raw_header.toml"
    )


@pytest.mark.parametrize(
    ("core", "peel", "core_line", "peel_line"),
    [
        (["1s", "2s"], ["3s", "3p-", "3p"], "  1s   2s", "  3s   3p-  3p"),
        ([], ["2p-", "2p"], "", "  2p-  2p"),
        (["1s"], [], "  1s", ""),
    ],
)
def test_load_csfs_header_lines_reconstructs_text_header(
    tmp_path: Path, core: list[str], peel: list[str], core_line: str, peel_line: str
) -> None:
    header_path = tmp_path / "raw_header.toml"
    rtoml.dump(
        {
            "csf_info": {
                "inactive_core": core,
                "peel_subshells": peel,
                "electron_count": 4,
            }
        },
        header_path,
    )

    assert load_csfs_header_lines(header_path) == [
        "Core subshells:",
        core_line,
        "Peel subshells:",
        peel_line,
        "CSF(s):",
    ]


def test_load_csfs_header_lines_rejects_missing_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_csfs_header_lines(tmp_path / "missing_header.toml")


def test_load_csfs_header_lines_rejects_old_sidecar(tmp_path: Path) -> None:
    header_path = tmp_path / "bad_header.toml"
    rtoml.dump(
        {"header_info": {"header_lines": ["h1", "h2", "h3", "h4", "h5"]}}, header_path
    )
    with pytest.raises(ValueError, match="csf_info"):
        load_csfs_header_lines(header_path)


@pytest.mark.parametrize(
    "csf_info",
    [
        {"inactive_core": []},
        {"inactive_core": [], "peel_subshells": "2s"},
        {"inactive_core": [], "peel_subshells": [2]},
        {"inactive_core": [], "peel_subshells": ["2s 3s"]},
    ],
)
def test_load_csfs_header_lines_rejects_invalid_orbitals(
    tmp_path: Path, csf_info: dict[str, object]
) -> None:
    header_path = tmp_path / "bad_header.toml"
    rtoml.dump({"csf_info": csf_info}, header_path)
    with pytest.raises(ValueError, match=r"csf_info\.peel_subshells"):
        load_csfs_header_lines(header_path)
