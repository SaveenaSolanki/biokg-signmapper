"""I/O utilities for reading and writing edge tables and reports."""

import json
from pathlib import Path

import pandas as pd


def read_csv(
    path: str,
    source_col: str = "source",
    target_col: str = "target",
    relation_col: str = "relation",
) -> pd.DataFrame:
    """Read an edge-table CSV and validate required columns.

    Args:
        path: Path to CSV file.
        source_col: Expected column name for source nodes.
        target_col: Expected column name for target nodes.
        relation_col: Expected column name for raw relation text.

    Returns:
        DataFrame with the validated columns.

    Raises:
        FileNotFoundError: If path does not exist.
        ValueError: If required columns are missing.
    """
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")

    df = pd.read_csv(file_path)

    missing = []
    for col in [source_col, target_col, relation_col]:
        if col not in df.columns:
            missing.append(col)

    if missing:
        raise ValueError(
            f"Missing required columns: {', '.join(missing)}. "
            f"Found columns: {list(df.columns)}"
        )

    return df


def write_csv(df: pd.DataFrame, path: str) -> str:
    """Write DataFrame to CSV file.

    Args:
        df: DataFrame to write.
        path: Output file path.

    Returns:
        The output path string (for confirmation).
    """
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output, index=False)
    return str(output)


def write_report(
    summary_df: pd.DataFrame,
    path: str,
    total_edges: int | None = None,
) -> str:
    """Write a JSON report file with sign-distribution summary.

    Args:
        summary_df: Sign summary DataFrame from summarize_signs().
        path: Output JSON file path.
        total_edges: Optionally supply total edge count; inferred if None.

    Returns:
        The output path string.
    """
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)

    if total_edges is None:
        total_edges = int(summary_df["count"].sum())

    report = {
        "total_edges": total_edges,
        "distribution": [],
    }

    for _, row in summary_df.iterrows():
        report["distribution"].append(
            {
                "sign": row["sign"],
                "count": int(row["count"]),
                "percentage": float(row["pct"]),
            }
        )

    with open(output, "w") as f:
        json.dump(report, f, indent=2)

    return str(output)
