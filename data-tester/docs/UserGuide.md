# User Guide

A step-by-step guide to using the Data Comparison Utility on Windows 11 with Node.js-independent Python runtime.

## Prerequisites

- Python 3.8+ installed
- CSV or Excel (`.xlsx`) files for Source and Target datasets

## Launch

```bash
python main.py
```

The main window opens with tabs for Data Preview, Column Mapping, Execute & Results, and Data Quality.

## 1) Load Files

- Click "Select Source File" and choose your source CSV/XLSX.
- Click "Select Target File" and choose your target CSV/XLSX.
- The app validates basic structure (duplicate columns, empties) and logs info.

Supported formats: `.csv` and `.xlsx`. CSV parsing auto-detects separators and loads values as strings to preserve original formatting.

## 2) Preview Data

- Navigate to "Data Preview".
- Use the dataset toggle on the "📊 Data Overview" row to switch between Source and Target.
- Review Overview metrics (Rows, Columns, Memory, Nulls) and select columns to inspect detailed stats.

Use this page to spot early issues (e.g., many nulls, unexpected text lengths) before mapping.

## 3) Map Columns

- Open "Column Mapping & Configuration".
- For each Source column, pick its corresponding Target column from the dropdown.
- Mark Primary Keys (🔑) that uniquely identify records across Source and Target.
- Conformance: choose rules to normalize data (e.g., `uppercase`, `lowercase`, `trim`, `remove_spaces`, `normalize_phone`). Multiple rules can be combined.
- Precision: set decimal places for numeric comparisons (e.g., `2` for currency-like fields). Leave blank for exact match.

Tips:
- The tool suggests Target columns by name similarity.
- Conformance rules apply to both Source and Target before comparison.

## 4) Run Comparison

- Go to "Execute & Results".
- Click "Run Comparison".
- The process runs in a background thread; status updates appear in the footer.

Under the hood:
- Conformance and precision are applied.
- A full outer join is performed using your Primary Keys.
- Records are classified as Matched, Mismatched, Source-Only, and Target-Only.

## 5) Review Results

- The text area populates with Summary Statistics and Column-Level Analysis.
- Interpretation:
  - Match Rate close to 100% indicates strong alignment.
  - High orphan counts suggest missing keys or incomplete mappings.
  - Column analysis pinpoints fields driving mismatches.

Use "Clear Results" to reset the display without changing your configuration.

## 6) Export Reports

- Click "Export" (CSV or Excel) from the Execute & Results tab.
- The app creates a timestamped folder under `output/` with:
  - `summary_report.txt` — overall stats and per-column analysis
  - `mismatch_report.xlsx` (or `.csv`) — mismatched pairs and fields
  - `source_orphans.csv` (or `.xlsx`) — Source-only records
  - `target_orphans.csv` (or `.xlsx`) — Target-only records
  - `matched_records.xlsx` (optional) — matched pairs
  - `comparison_metadata.json` — mapping, rules, and timestamps

Use "Open Output Folder" to quickly inspect generated files.

## 7) Assess Data Quality (Optional)

- Navigate to "Data Quality".
- Click "Refresh Analysis" to score the currently selected dataset.
- Review the Overview (overall score, nulls %, critical/excellent columns), Dimension scores (Completeness, Uniqueness, Validity, Consistency, Accuracy), Column profiles, and Issues/Recommendations.

Quality scores help explain why comparisons may be problematic (e.g., many nulls or inconsistent casing).

## Troubleshooting

- If results look off, verify Primary Keys and that all necessary columns are mapped.
- Adjust Conformance and Precision for fields that commonly differ in formatting.
- Check `logs/data_comparison.log` for detailed diagnostics.

## Next Steps

- Save and load configurations to reuse mapping setups for repeated runs.
- Share output reports and `summary_report.txt` with stakeholders.