"""Core KG relation sign-mapping logic."""

import re

import pandas as pd

# Controlled signs
SIGNS = {"activation", "inhibition", "increase", "decrease", "association", "unknown"}

# Default dictionary mapping common relation words to controlled signs
DEFAULT_MAPPING: dict[str, str] = {
    # Activation
    "activates": "activation",
    "activation": "activation",
    "activate": "activation",
    "stimulates": "activation",
    "stimulation": "activation",
    "stimulate": "activation",
    "agonizes": "activation",
    "agonist": "activation",
    "upregulates": "activation",
    "upregulation": "activation",
    "upregulate": "activation",
    "up-regulates": "activation",
    "potentiates": "activation",
    "potentiation": "activation",
    "potentiate": "activation",
    "induces": "activation",
    "induction": "activation",
    "induce": "activation",
    "promotes": "activation",
    "promotion": "activation",
    "promote": "activation",
    "enhances": "activation",
    "enhancement": "activation",
    "enhance": "activation",
    "positive": "activation",
    # Inhibition
    "inhibits": "inhibition",
    "inhibition": "inhibition",
    "inhibit": "inhibition",
    "blocks": "inhibition",
    "blocker": "inhibition",
    "antagonizes": "inhibition",
    "antagonist": "inhibition",
    "suppresses": "inhibition",
    "suppression": "inhibition",
    "suppress": "inhibition",
    "downregulates": "inhibition",
    "downregulation": "inhibition",
    "downregulate": "inhibition",
    "down-regulates": "inhibition",
    "represses": "inhibition",
    "repression": "inhibition",
    "repress": "inhibition",
    "negative": "inhibition",
    "reduces": "inhibition",
    "reduction": "inhibition",
    # Increase
    "increases": "increase",
    "increase": "increase",
    "raises": "increase",
    "raise": "increase",
    "elevates": "increase",
    "elevation": "increase",
    "elevate": "increase",
    # Decrease
    "decreases": "decrease",
    "decrease": "decrease",
    "lowers": "decrease",
    "lower": "decrease",
    "reduces_expression": "decrease",
    "knockdown": "decrease",
    "knockout": "decrease",
    # Association
    "binds": "association",
    "binding": "association",
    "bound": "association",
    "interacts": "association",
    "interaction": "association",
    "interact": "association",
    "associates": "association",
    "association": "association",
    "associate": "association",
    "complexes": "association",
    "complex": "association",
    "dimerizes": "association",
    "dimerization": "association",
    "phosphorylates": "association",
    "phosphorylation": "association",
    "dephosphorylates": "association",
    "ubiquitinates": "association",
    "cleaves": "association",
    "catalyzes": "association",
    "targets": "association",
    "target": "association",
    "regulates": "association",
    "regulation": "association",
    "modulates": "association",
    "modulation": "association",
    "modulate": "association",
    "related": "association",
    "connected": "association",
}


def normalize_relation(raw: str) -> str:
    """Normalize a relation string: lowercase, strip whitespace and punctuation."""
    if pd.isna(raw):
        return ""
    s = str(raw).strip().lower()
    # Remove trailing punctuation
    s = re.sub(r"[;.,!?]+$", "", s)
    return s


def map_sign(relation: str, custom_mapping: dict[str, str] | None = None) -> str:
    """Map a raw relation string to a controlled sign.

    Uses the default mapping first, then custom mapping as override.
    Returns 'unknown' if no mapping found.
    """
    normalized = normalize_relation(relation)
    if not normalized:
        return "unknown"

    # Check custom mapping first (takes precedence)
    if custom_mapping and normalized in custom_mapping:
        return custom_mapping[normalized]

    # Check default mapping
    if normalized in DEFAULT_MAPPING:
        return DEFAULT_MAPPING[normalized]

    return "unknown"


def map_edges(
    df: pd.DataFrame,
    source_col: str = "source",
    target_col: str = "target",
    relation_col: str = "relation",
    custom_mapping: dict[str, str] | None = None,
) -> pd.DataFrame:
    """Process an edge table and add standardized sign column.

    Args:
        df: Input DataFrame with source, target, relation columns.
        source_col: Column name for source nodes.
        target_col: Column name for target nodes.
        relation_col: Column name for raw relation text.
        custom_mapping: Optional dict to supplement default mapping.

    Returns:
        DataFrame with added 'sign' column.
    """
    result_df = df.copy()
    result_df["sign"] = result_df[relation_col].apply(
        lambda r: map_sign(r, custom_mapping)
    )
    return result_df


def summarize_signs(df: pd.DataFrame, sign_col: str = "sign") -> pd.DataFrame:
    """Generate summary counts of controlled signs.

    Returns DataFrame with columns: sign, count, pct.
    """
    counts = df[sign_col].value_counts()
    total = len(df)
    summary = pd.DataFrame(
        {
            "sign": counts.index,
            "count": counts.values,
            "pct": (100 * counts.values / total).round(1),
        }
    ).reset_index(drop=True)

    # Ensure all standard signs appear (with 0 count if missing)
    for sign in sorted(SIGNS):
        if sign not in summary["sign"].values:
            summary = pd.concat(
                [
                    summary,
                    pd.DataFrame([{"sign": sign, "count": 0, "pct": 0.0}]),
                ],
                ignore_index=True,
            )

    return summary.sort_values("sign").reset_index(drop=True)
