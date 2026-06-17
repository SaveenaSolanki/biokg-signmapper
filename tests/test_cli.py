"""Tests for biokg_signmapper CLI."""

import csv
import json
import tempfile
from pathlib import Path

from typer.testing import CliRunner

from biokg_signmapper.cli import app

runner = CliRunner()


def write_temp_csv(path: Path, rows: list[dict]) -> Path:
    """Helper to write a temporary CSV file."""
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["source", "target", "relation"])
        writer.writeheader()
        writer.writerows(rows)
    return path


class TestCliHelp:
    """Test CLI help and version commands."""

    def test_bare_invocation_shows_help(self):
        result = runner.invoke(app)
        # Typer with no_args_is_help=True shows help; exit code may be 0 or 2
        # depending on version; we care that help text is displayed
        assert "Usage:" in result.stdout or "Usage:" in result.stderr

    def test_help_flag(self):
        result = runner.invoke(app, ["--help"])
        assert result.exit_code == 0
        assert "map" in result.stdout

    def test_map_help(self):
        result = runner.invoke(app, ["map", "--help"])
        assert result.exit_code == 0
        assert "Map raw relation strings" in result.stdout

    def test_version_command(self):
        result = runner.invoke(app, ["version"])
        assert result.exit_code == 0
        assert "biokg-signmapper" in result.stdout.lower()


class TestCliMap:
    """Test the 'map' subcommand."""

    def test_map_missing_file(self):
        result = runner.invoke(app, ["map", "/nonexistent/file.csv"])
        assert result.exit_code == 1
        assert "Error" in result.stdout

    def test_map_valid_csv(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = Path(tmpdir) / "edges.csv"
            write_temp_csv(
                input_path,
                [
                    {"source": "EGFR", "target": "GRB2", "relation": "binds"},
                    {"source": "BRAF", "target": "MEK", "relation": "phosphorylates"},
                    {"source": "TP53", "target": "MDM2", "relation": "inhibits"},
                ],
            )

            result = runner.invoke(app, ["map", str(input_path)])
            assert result.exit_code == 0
            assert "Read 3 edges" in result.stdout
            assert "Sign Distribution Summary" in result.stdout
            assert "activation" in result.stdout
            assert "inhibition" in result.stdout
            assert "association" in result.stdout

    def test_map_with_output_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = Path(tmpdir) / "edges.csv"
            out_path = Path(tmpdir) / "mapped.csv"
            write_temp_csv(
                input_path,
                [
                    {"source": "A", "target": "B", "relation": "activates"},
                    {"source": "C", "target": "D", "relation": "blocks"},
                ],
            )

            result = runner.invoke(
                app,
                ["map", str(input_path), "--out", str(out_path)],
            )
            assert result.exit_code == 0
            assert out_path.exists()

            # Verify contents
            with open(out_path) as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                assert len(rows) == 2
                assert rows[0]["sign"] == "activation"
                assert rows[1]["sign"] == "inhibition"

    def test_map_with_summary_report(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = Path(tmpdir) / "edges.csv"
            report_path = Path(tmpdir) / "report.json"
            write_temp_csv(
                input_path,
                [
                    {"source": "IL6", "target": "STAT3", "relation": "activates"},
                    {"source": "TNF", "target": "NFKB", "relation": "stimulates"},
                ],
            )

            result = runner.invoke(
                app,
                [
                    "map",
                    str(input_path),
                    "--summary-out",
                    str(report_path),
                ],
            )
            assert result.exit_code == 0
            assert report_path.exists()

            with open(report_path) as f:
                report = json.load(f)
                assert report["total_edges"] == 2
                signs = {d["sign"]: d["count"] for d in report["distribution"]}
                assert signs["activation"] == 2

    def test_map_custom_column_names(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = Path(tmpdir) / "custom_edges.csv"
            with open(input_path, "w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=["head", "tail", "edge_type"])
                writer.writeheader()
                writer.writerow({"head": "A", "tail": "B", "edge_type": "inhibits"})

            result = runner.invoke(
                app,
                [
                    "map",
                    str(input_path),
                    "--source-col", "head",
                    "--target-col", "tail",
                    "--relation-col", "edge_type",
                ],
            )
            assert result.exit_code == 0
            assert "Read 1 edges" in result.stdout

    def test_map_missing_column_errors(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = Path(tmpdir) / "bad.csv"
            with open(input_path, "w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=["a", "b"])
                writer.writeheader()
                writer.writerow({"a": "x", "b": "y"})

            result = runner.invoke(app, ["map", str(input_path)])
            assert result.exit_code == 1
            assert "Error" in result.stdout
