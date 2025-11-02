# Overview and Results Guide

This guide explains what the Overview and Results sections display, how metrics are computed, and how to interpret them when validating data migrations or integrations.

## Data Overview

The Overview panel summarizes the currently selected dataset (Source or Target). Switch datasets using the toggles on the right of the "📊 Data Overview" row.

### What You See

- 📄 Rows: Total row count in the dataset.
- 📋 Columns: Total number of columns.
- 💾 Memory: Approximate memory footprint of the dataset.
- 🔍 Nulls: Total count of null/empty cells across all columns.

These metrics are calculated directly from the loaded `pandas.DataFrame` and update whenever you toggle Source/Target or refresh.

### Column Details

Selecting a column updates the details panel with type-aware statistics:
- Non-null, Nulls, Unique
- For numeric: Min, Max, Mean, Std
- For datetimes: Min, Max
- For text: Min/Max/Avg length (on non-null values)
- Sample values (first few non-null values)

Use this to spot anomalies before mapping or running a comparison (e.g., unexpected text lengths, many nulls, or out-of-range values).

## Comparison Results

The Results section summarizes record-level matching between Source and Target after you configure mappings, primary keys, conformance and precision rules, and run the comparison.

### Record Classifications

- Matched Records: Records that successfully align on the primary keys and all mapped fields after conformance and precision rules.
- Mismatched Records: Records that align on primary keys but at least one mapped field differs after rules.
- Source-Only Records: Records present in Source but not found in Target by primary keys ("source orphans").
- Target-Only Records: Records present in Target but not found in Source by primary keys ("target orphans").

These are computed via a full outer join on your selected primary keys and then classified into matched, mismatched, and orphan sets.

### Summary Statistics

- Total Source Records: Matched + Mismatched + Source-Only
- Total Target Records: Matched + Mismatched + Target-Only
- Matched Records: Count of joined rows with equal mapped values after rules
- Mismatched Records: Count of joined rows with any mapped value difference after rules
- Source-Only Records: Count of Source records without a Target match
- Target-Only Records: Count of Target records without a Source match
- Overall Match Rate: `matched / (matched + mismatched) * 100`
- Source Data Coverage: `(matched + mismatched) / total_source * 100`
- Target Data Coverage: `(matched + mismatched) / total_target * 100`

### Column-Level Analysis

For each mapped column:
- Total Comparisons: Number of row pairs compared for that column
- Mismatches: Count of rows where values differ after rules
- Match Rate: `100 * (1 - mismatches / total_comparisons)`

Use this to pinpoint which fields drive mismatches (e.g., inconsistent casing, whitespace differences, precision issues).

### Exports and Output Folder

After a run, the tool creates a timestamped folder under `output/` containing:
- `summary_report.txt` — summary stats and column-level analysis
- `mismatch_report.xlsx` (or `.csv`) — all mismatched pairs and fields
- `source_orphans.csv` (or `.xlsx`) — records only in Source
- `target_orphans.csv` (or `.xlsx`) — records only in Target
- `matched_records.xlsx` (optional) — matched pairs
- `comparison_metadata.json` — run metadata (mappings, rules, timestamps)

Open the output folder from the UI to inspect files or share with stakeholders.

## Interpretation Tips

- A high Match Rate with low orphan counts generally indicates strong alignment.
- If Coverage is low, check primary keys and mapping completeness; you may be missing keys or columns.
- If mismatches cluster in specific columns, review conformance rules (uppercase, trim, precision) for those fields.
- Use the Overview’s Column Details to spot quality issues that could cause mismatches (e.g., trailing spaces, inconsistent casing).