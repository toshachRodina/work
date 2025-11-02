# Data Quality Assessment

This document explains how the tool evaluates data quality, which dimensions are scored, and how to interpret the results.

## Overview

The Data Quality page uses the `DataQualityScorer` to analyze the currently selected dataset (Source or Target) and produce a `DatasetQualityReport` that includes:
- Overall Score and Level (EXCELLENT, GOOD, FAIR, POOR, CRITICAL)
- Dimension Scores (Completeness, Uniqueness, Validity, Consistency, Accuracy)
- Column Quality Profiles (per-column statistics and scores)
- Summary Statistics (null counts, percentages, and column-level health)
- Issue and Recommendation lists

Click "Refresh Analysis" to rerun the assessment when data changes.

## Dimensions

Each column is scored across several dimensions with configurable default rules:
- Completeness: Non-null ratio and absence of empty/whitespace-only strings.
- Uniqueness: Degree of duplicate values; higher uniqueness yields better scores.
- Validity: Numeric outliers, infinities; for strings, basic pattern/case checks.
- Consistency: Case and pattern consistency across values.
- Accuracy: Simple outlier-based accuracy heuristic for numeric data.

Default thresholds follow industry-inspired baselines (e.g., ≥95% non-null for Completeness) and produce a weighted score per dimension, then an overall column score.

## Column Profiles

For each column, the report includes:
- Type-aware stats: counts, null %, unique count, duplicate count
- Numeric extras: mean, median, std, min/max, quartiles, outlier counts
- String extras: average/min/max length, empty string and whitespace-only counts, most-common values
- Dimension Scores: the numeric score and level per dimension
- Issues and Recommendations: human-readable findings and suggested actions

## Dataset Summary

At the dataset level:
- Total Cells, Null Cells, Null %
- Columns with Issues (overall score < 75)
- Critical Columns (overall level == CRITICAL)
- Excellent Columns (overall level == EXCELLENT)

The Overview tab shows overall score/level, a compact summary grid, and a distribution text area.

## Exporting

From the Quality page or programmatically you can export the report:
- Dict: structured Python dict
- JSON: serialized report for sharing
- Summary text: human-readable narrative

## Interpreting Scores

- Overall Score ≥90 (EXCELLENT): dataset is in strong shape; issues are minor.
- 75–89 (GOOD): acceptable quality; review highlighted issues.
- 60–74 (FAIR): notable issues; expect downstream comparison challenges.
- 40–59 (POOR) or <40 (CRITICAL): significant issues; prioritize remediation before comparison.

Use Issues/Recommendations to plan targeted clean-up (e.g., trimming whitespace, normalizing case, addressing high null rates). Pair this with comparison results to understand which quality problems most impact match rates.