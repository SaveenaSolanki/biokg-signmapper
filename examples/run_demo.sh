#!/usr/bin/env bash
set -euo pipefail

# -----------------------------------------------------------
# BioKG SignMapper — Demo script
#
# Runs the sign-mapping CLI on the bundled demo_input.csv and
# produces a mapped CSV plus a JSON summary report.
# -----------------------------------------------------------

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

INPUT="${SCRIPT_DIR}/demo_input.csv"
OUTPUT="${SCRIPT_DIR}/demo_output.csv"
REPORT="${SCRIPT_DIR}/demo_report.json"

echo "================================================"
echo "  BioKG SignMapper — Demo"
echo "================================================"
echo ""
echo "Input:  ${INPUT}"
echo "Output: ${OUTPUT}"
echo "Report: ${REPORT}"
echo ""

# Install the package in dev mode (quietly) if not already installed
pip install -q -e "${PROJECT_DIR}" 2>/dev/null || true

# Run the mapper
biokg-sign map "${INPUT}" --out "${OUTPUT}" --summary-out "${REPORT}"

echo ""
echo "Done. Mapped CSV and JSON report saved."
