<div align="center">

# 🕸️ biokg-signmapper

**Standardize biological knowledge-graph relation signs.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-38bdf8)](https://www.python.org/)
[![Tests](https://github.com/SaveenaSolanki/biokg-signmapper/actions/workflows/tests.yml/badge.svg)](https://github.com/SaveenaSolanki/biokg-signmapper/actions/workflows/tests.yml)
[![Last Commit](https://img.shields.io/github/last-commit/SaveenaSolanki/biokg-signmapper)](https://github.com/SaveenaSolanki/biokg-signmapper)
[![Repo Size](https://img.shields.io/github/repo-size/SaveenaSolanki/biokg-signmapper)](https://github.com/SaveenaSolanki/biokg-signmapper)
[![Part of CompBio Toolkit Suite](https://img.shields.io/badge/CompBio%20Toolkit%20Suite-Core%20Tool-ac946f)](https://github.com/SaveenaSolanki/compbio-toolkit-suite)

</div>

---

## Overview

Map raw relation strings (e.g., `"activates"`, `"phosphorylates"`, `"downregulates"`)
to a small set of **controlled signs** for consistent knowledge-graph modeling:

| Sign          | Description                        |
|---------------|------------------------------------|
| `activation`  | Positive regulation / stimulation  |
| `inhibition`  | Negative regulation / blocking     |
| `increase`    | Quantity or expression goes up     |
| `decrease`    | Quantity or expression goes down   |
| `association` | Binding, interaction, or catalysis |
| `unknown`     | No mapping found                   |

## Installation

Requires **Python ≥ 3.10**.

```bash
# From source (recommended for now)
git clone https://github.com/SaveenaSolanki/biokg-signmapper.git
cd biokg-signmapper
pip install -e ".[dev]"
```

> PyPI release is planned. For now, install from source.

## Quick Start

```bash
# View help
biokg-sign --help

# Map a CSV edge table
biokg-sign map examples/demo_input.csv --out mapped.csv --summary-out report.json
```

### Input CSV format

Three columns by default (customizable via `--source-col`, `--target-col`, `--relation-col`):

```csv
source,target,relation
EGFR,GRB2,binds
BRAF,MEK,phosphorylates
TP53,MDM2,inhibits
```

### Output

- `--out mapped.csv` — input rows plus a `sign` column with the controlled sign.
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

## Development

```bash
# Run tests
pytest

# Lint
ruff check src/ tests/
```

## Data & Privacy

This tool operates on user-supplied knowledge-graph edge tables. It does **not** connect
to external networks, collect or transmit user data, or require API keys. All processing
is local and deterministic. The default relation dictionary is a curated list of common
verbs and contains no personal or sensitive information.

## License

[MIT](LICENSE) — part of the [CompBio Toolkit Suite](https://github.com/SaveenaSolanki/compbio-toolkit-suite).
