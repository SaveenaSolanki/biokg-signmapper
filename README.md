# BioKG SignMapper

> Standardize biological knowledge-graph relation signs.

Map raw relation strings (e.g., `"activates"`, `"phosphorylates"`, `"downregulates"`)
to a small set of **controlled signs**:

| Sign          | Description                        |
|---------------|------------------------------------|
| `activation`  | Positive regulation / stimulation  |
| `inhibition`  | Negative regulation / blocking     |
| `increase`    | Quantity or expression goes up     |
| `decrease`    | Quantity or expression goes down   |
| `association` | Binding, interaction, or catalysis |
| `unknown`     | No mapping found                   |

## Installation

```bash
pip install -e .
# or with dev dependencies:
pip install -e ".[dev]"
```

Requires **Python ≥ 3.10**.

## Quick Start

```bash
# View help
biokg-sign --help

# Map a CSV edge table
biokg-sign map examples/demo_input.csv --out mapped.csv --summary-out report.json
```

### Input CSV format

Must contain three columns (customizable via `--source-col`, `--target-col`, `--relation-col`):

```csv
source,target,relation
EGFR,GRB2,binds
BRAF,MEK,phosphorylates
TP53,MDM2,inhibits
```

### Output

- `--out mapped.csv` — Input rows plus a `sign` column with the controlled sign.
- `--summary-out report.json` — JSON distribution of mapped signs.

## Python API

```python
import pandas as pd
from biokg_signmapper.core import map_edges, summarize_signs

df = pd.read_csv("edges.csv")
mapped = map_edges(df)
summary = summarize_signs(mapped)
print(summary)
```

## Custom Mappings

Supply a dictionary of `{raw_word: controlled_sign}` to override or supplement the
built-in mapping:

```python
from biokg_signmapper.core import map_sign

custom = {"my_custom_rel": "activation", "binds": "inhibition"}
sign = map_sign("binds", custom_mapping=custom)  # → "inhibition"
```

## Non-Sensitive Data Statement

This tool operates on user-supplied knowledge-graph edge tables. It does **not**:
- Connect to external networks or services.
- Collect, transmit, or store any user data.
- Require API keys, credentials, or network access.
- Contain any embedded training data, PHI, PII, or sensitive biological data.

All processing is local and deterministic. The default relation dictionary is a
curated list of common verbs and does not contain personal or sensitive information.

## Development

```bash
# Run tests
pytest

# Lint
ruff check src/ tests/
```

## Non-Sensitive Data Statement

This repository contains generic utility code and toy/public-data examples only. It does not include unpublished datasets, internal lab data, trained models, manuscript-specific results, or confidential project assets.

## License

MIT
