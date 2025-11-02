"""
Data Quality Scoring Engine

This module provides comprehensive data quality assessment capabilities inspired by
industry-leading tools like Great Expectations, Talend, and Informatica.

Features:
- Multi-dimensional quality scoring (accuracy, completeness, consistency, etc.)
- Statistical analysis and profiling
- Automated anomaly detection
- Visual quality indicators
- Configurable quality rules and thresholds
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple, Union
from dataclasses import dataclass, field
from enum import Enum
import re
from datetime import datetime, timedelta
import logging
from collections import Counter
import warnings

# Suppress pandas warnings for cleaner output
warnings.filterwarnings('ignore', category=pd.errors.PerformanceWarning)

logger = logging.getLogger(__name__)


class QualityDimension(Enum):
    """Data quality dimensions based on industry standards."""
    COMPLETENESS = "completeness"
    ACCURACY = "accuracy"
    CONSISTENCY = "consistency"
    VALIDITY = "validity"
    UNIQUENESS = "uniqueness"
    TIMELINESS = "timeliness"
    INTEGRITY = "integrity"


class QualityLevel(Enum):
    """Quality level classifications."""
    EXCELLENT = "excellent"  # 90-100%
    GOOD = "good"           # 75-89%
    FAIR = "fair"           # 60-74%
    POOR = "poor"           # 40-59%
    CRITICAL = "critical"   # 0-39%


@dataclass
class QualityRule:
    """Represents a data quality rule."""
    name: str
    dimension: QualityDimension
    description: str
    threshold: float
    weight: float = 1.0
    enabled: bool = True


@dataclass
class QualityScore:
    """Represents a quality score for a specific dimension."""
    dimension: QualityDimension
    score: float
    level: QualityLevel
    details: Dict[str, Any] = field(default_factory=dict)
    issues: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)


@dataclass
class ColumnQualityProfile:
    """Quality profile for a single column."""
    column_name: str
    data_type: str
    total_records: int
    null_count: int
    unique_count: int
    duplicate_count: int
    scores: Dict[QualityDimension, QualityScore] = field(default_factory=dict)
    overall_score: float = 0.0
    overall_level: QualityLevel = QualityLevel.FAIR
    statistics: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DatasetQualityReport:
    """Comprehensive quality report for a dataset."""
    dataset_name: str
    total_records: int
    total_columns: int
    column_profiles: Dict[str, ColumnQualityProfile] = field(default_factory=dict)
    overall_score: float = 0.0
    overall_level: QualityLevel = QualityLevel.FAIR
    dimension_scores: Dict[QualityDimension, float] = field(default_factory=dict)
    summary_statistics: Dict[str, Any] = field(default_factory=dict)
    generated_at: datetime = field(default_factory=datetime.now)


class DataQualityScorer:
    """
    Professional-grade data quality scoring engine.
    
    Provides comprehensive quality assessment across multiple dimensions
    with configurable rules and thresholds.
    """
    
    def __init__(self):
        """Initialize the data quality scorer with default rules."""
        self.rules = self._initialize_default_rules()
        self.custom_rules: List[QualityRule] = []
        
    def _initialize_default_rules(self) -> Dict[QualityDimension, List[QualityRule]]:
        """Initialize default quality rules based on industry best practices."""
        return {
            QualityDimension.COMPLETENESS: [
                QualityRule("null_threshold", QualityDimension.COMPLETENESS,
                           "Percentage of non-null values", 0.95, weight=1.0),
                QualityRule("empty_string_threshold", QualityDimension.COMPLETENESS,
                           "Percentage of non-empty string values", 0.90, weight=0.8)
            ],
            QualityDimension.UNIQUENESS: [
                QualityRule("duplicate_threshold", QualityDimension.UNIQUENESS,
                           "Percentage of unique values", 0.85, weight=1.0)
            ],
            QualityDimension.VALIDITY: [
                QualityRule("format_compliance", QualityDimension.VALIDITY,
                           "Percentage of values matching expected format", 0.95, weight=1.0),
                QualityRule("range_compliance", QualityDimension.VALIDITY,
                           "Percentage of values within expected range", 0.90, weight=0.9)
            ],
            QualityDimension.CONSISTENCY: [
                QualityRule("pattern_consistency", QualityDimension.CONSISTENCY,
                           "Consistency of data patterns", 0.85, weight=1.0),
                QualityRule("case_consistency", QualityDimension.CONSISTENCY,
                           "Consistency of text case", 0.80, weight=0.7)
            ],
            QualityDimension.ACCURACY: [
                QualityRule("outlier_threshold", QualityDimension.ACCURACY,
                           "Percentage of non-outlier values", 0.95, weight=1.0)
            ]
        }
    
    def add_custom_rule(self, rule: QualityRule):
        """Add a custom quality rule."""
        self.custom_rules.append(rule)
        logger.info(f"Added custom rule: {rule.name}")
    
    def score_dataset(self, df: pd.DataFrame, dataset_name: str = "Dataset") -> DatasetQualityReport:
        """
        Generate comprehensive quality report for a dataset.
        
        Args:
            df: DataFrame to analyse
            dataset_name: Name of the dataset
            
        Returns:
            DatasetQualityReport with detailed quality assessment
        """
        logger.info(f"Starting quality assessment for dataset: {dataset_name}")
        
        report = DatasetQualityReport(
            dataset_name=dataset_name,
            total_records=len(df),
            total_columns=len(df.columns)
        )
        
        # Analyse each column
        for column in df.columns:
            column_profile = self._analyse_column(df, column)
            report.column_profiles[column] = column_profile
        
        # Calculate overall scores
        report.overall_score = self._calculate_overall_score(report.column_profiles)
        report.overall_level = self._get_quality_level(report.overall_score)
        report.dimension_scores = self._calculate_dimension_scores(report.column_profiles)
        report.summary_statistics = self._generate_summary_statistics(df, report)
        
        logger.info(f"Quality assessment completed. Overall score: {report.overall_score:.2f}")
        return report
    
    def _analyse_column(self, df: pd.DataFrame, column: str) -> ColumnQualityProfile:
        """Analyse quality metrics for a single column."""
        series = df[column]
        
        profile = ColumnQualityProfile(
            column_name=column,
            data_type=str(series.dtype),
            total_records=len(series),
            null_count=series.isnull().sum(),
            unique_count=series.nunique(),
            duplicate_count=len(series) - series.nunique()
        )
        
        # Generate basic statistics
        profile.statistics = self._generate_column_statistics(series)
        
        # Score each quality dimension
        profile.scores[QualityDimension.COMPLETENESS] = self._score_completeness(series)
        profile.scores[QualityDimension.UNIQUENESS] = self._score_uniqueness(series)
        profile.scores[QualityDimension.VALIDITY] = self._score_validity(series)
        profile.scores[QualityDimension.CONSISTENCY] = self._score_consistency(series)
        profile.scores[QualityDimension.ACCURACY] = self._score_accuracy(series)
        
        # Calculate overall column score
        profile.overall_score = self._calculate_column_overall_score(profile.scores)
        profile.overall_level = self._get_quality_level(profile.overall_score)
        
        return profile
    
    def _generate_column_statistics(self, series: pd.Series) -> Dict[str, Any]:
        """Generate comprehensive statistics for a column."""
        stats = {
            'count': len(series),
            'null_count': series.isnull().sum(),
            'null_percentage': (series.isnull().sum() / len(series)) * 100,
            'unique_count': series.nunique(),
            'duplicate_count': len(series) - series.nunique(),
            'uniqueness_ratio': series.nunique() / len(series) if len(series) > 0 else 0
        }
        
        if series.dtype in ['int64', 'float64', 'int32', 'float32']:
            # Numeric statistics
            stats.update({
                'mean': series.mean(),
                'median': series.median(),
                'std': series.std(),
                'min': series.min(),
                'max': series.max(),
                'q25': series.quantile(0.25),
                'q75': series.quantile(0.75),
                'outlier_count': self._count_outliers(series),
                'zero_count': (series == 0).sum(),
                'negative_count': (series < 0).sum()
            })
        elif series.dtype == 'object':
            # String statistics
            non_null_series = series.dropna()
            if len(non_null_series) > 0:
                stats.update({
                    'avg_length': non_null_series.astype(str).str.len().mean(),
                    'min_length': non_null_series.astype(str).str.len().min(),
                    'max_length': non_null_series.astype(str).str.len().max(),
                    'empty_string_count': (non_null_series.astype(str) == '').sum(),
                    'whitespace_only_count': non_null_series.astype(str).str.strip().eq('').sum(),
                    'most_common': non_null_series.value_counts().head(5).to_dict()
                })
        
        return stats
    
    def _score_completeness(self, series: pd.Series) -> QualityScore:
        """Score data completeness."""
        total_count = len(series)
        null_count = series.isnull().sum()
        
        if total_count == 0:
            return QualityScore(QualityDimension.COMPLETENESS, 0.0, QualityLevel.CRITICAL)
        
        # Basic completeness score
        completeness_ratio = (total_count - null_count) / total_count
        score = completeness_ratio * 100
        
        # Additional checks for string data
        issues = []
        recommendations = []
        
        if series.dtype == 'object':
            non_null_series = series.dropna()
            if len(non_null_series) > 0:
                empty_strings = (non_null_series.astype(str) == '').sum()
                whitespace_only = non_null_series.astype(str).str.strip().eq('').sum()
                
                if empty_strings > 0:
                    empty_ratio = empty_strings / len(non_null_series)
                    score *= (1 - empty_ratio * 0.5)  # Penalize empty strings
                    issues.append(f"{empty_strings} empty string values found")
                    recommendations.append("Consider treating empty strings as null values")
                
                if whitespace_only > 0:
                    whitespace_ratio = whitespace_only / len(non_null_series)
                    score *= (1 - whitespace_ratio * 0.3)  # Penalize whitespace-only values
                    issues.append(f"{whitespace_only} whitespace-only values found")
                    recommendations.append("Trim whitespace and validate data entry")
        
        if null_count > 0:
            issues.append(f"{null_count} null values ({null_count/total_count*100:.1f}%)")
            if null_count / total_count > 0.1:
                recommendations.append("Investigate source of missing data")
            if null_count / total_count > 0.05:
                recommendations.append("Consider data imputation strategies")
        
        return QualityScore(
            dimension=QualityDimension.COMPLETENESS,
            score=max(0, min(100, score)),
            level=self._get_quality_level(score),
            details={'null_count': null_count, 'completeness_ratio': completeness_ratio},
            issues=issues,
            recommendations=recommendations
        )
    
    def _score_uniqueness(self, series: pd.Series) -> QualityScore:
        """Score data uniqueness."""
        total_count = len(series)
        unique_count = series.nunique()
        
        if total_count == 0:
            return QualityScore(QualityDimension.UNIQUENESS, 0.0, QualityLevel.CRITICAL)
        
        uniqueness_ratio = unique_count / total_count
        score = uniqueness_ratio * 100
        
        issues = []
        recommendations = []
        
        duplicate_count = total_count - unique_count
        if duplicate_count > 0:
            issues.append(f"{duplicate_count} duplicate values found")
            if duplicate_count / total_count > 0.1:
                recommendations.append("Investigate source of duplicate data")
                recommendations.append("Consider data deduplication strategies")
        
        # Check for highly repetitive values
        if unique_count > 0:
            value_counts = series.value_counts()
            most_common_count = value_counts.iloc[0]
            if most_common_count / total_count > 0.5:
                issues.append(f"Most common value appears {most_common_count} times ({most_common_count/total_count*100:.1f}%)")
                recommendations.append("Verify if high repetition is expected for this field")
        
        return QualityScore(
            dimension=QualityDimension.UNIQUENESS,
            score=score,
            level=self._get_quality_level(score),
            details={'unique_count': unique_count, 'uniqueness_ratio': uniqueness_ratio},
            issues=issues,
            recommendations=recommendations
        )
    
    def _score_validity(self, series: pd.Series) -> QualityScore:
        """Score data validity based on format and range checks."""
        total_count = len(series.dropna())
        
        if total_count == 0:
            return QualityScore(QualityDimension.VALIDITY, 100.0, QualityLevel.EXCELLENT)
        
        score = 100.0
        issues = []
        recommendations = []
        
        if series.dtype in ['int64', 'float64', 'int32', 'float32']:
            # Numeric validity checks
            outlier_count = self._count_outliers(series)
            if outlier_count > 0:
                outlier_ratio = outlier_count / total_count
                score *= (1 - outlier_ratio * 0.3)  # Penalize outliers
                issues.append(f"{outlier_count} potential outliers detected")
                recommendations.append("Review outlier values for data entry errors")
            
            # Check for infinite values
            inf_count = np.isinf(series.dropna()).sum()
            if inf_count > 0:
                score *= 0.7  # Heavy penalty for infinite values
                issues.append(f"{inf_count} infinite values found")
                recommendations.append("Replace infinite values with appropriate limits")
        
        elif series.dtype == 'object':
            # String validity checks
            non_null_series = series.dropna().astype(str)
            
            # Check for mixed case inconsistency
            if len(non_null_series) > 0:
                case_variations = self._check_case_variations(non_null_series)
                if case_variations > 0:
                    case_ratio = case_variations / len(non_null_series)
                    score *= (1 - case_ratio * 0.2)
                    issues.append(f"Inconsistent case formatting detected")
                    recommendations.append("Standardize text case formatting")
                
                # Check for special characters or encoding issues
                special_char_count = non_null_series.str.contains(r'[^\w\s\-\.]', regex=True).sum()
                if special_char_count > 0:
                    special_ratio = special_char_count / len(non_null_series)
                    if special_ratio > 0.1:  # More than 10% have special characters
                        score *= (1 - special_ratio * 0.1)
                        issues.append(f"Unusual special characters detected in {special_char_count} values")
                        recommendations.append("Validate character encoding and data entry rules")
        
        return QualityScore(
            dimension=QualityDimension.VALIDITY,
            score=max(0, min(100, score)),
            level=self._get_quality_level(score),
            details={'total_valid_count': total_count},
            issues=issues,
            recommendations=recommendations
        )
    
    def _score_consistency(self, series: pd.Series) -> QualityScore:
        """Score data consistency."""
        total_count = len(series.dropna())
        
        if total_count == 0:
            return QualityScore(QualityDimension.CONSISTENCY, 100.0, QualityLevel.EXCELLENT)
        
        score = 100.0
        issues = []
        recommendations = []
        
        if series.dtype == 'object':
            non_null_series = series.dropna().astype(str)
            
            # Check for format consistency
            format_patterns = self._analyse_format_patterns(non_null_series)
            if len(format_patterns) > 1:
                # Multiple patterns detected
                dominant_pattern_ratio = max(format_patterns.values()) / total_count
                if dominant_pattern_ratio < 0.8:  # Less than 80% follow the same pattern
                    score *= dominant_pattern_ratio
                    issues.append(f"Multiple format patterns detected: {len(format_patterns)} different patterns")
                    recommendations.append("Standardize data format patterns")
            
            # Check for leading/trailing whitespace inconsistency
            whitespace_issues = (non_null_series != non_null_series.str.strip()).sum()
            if whitespace_issues > 0:
                whitespace_ratio = whitespace_issues / total_count
                score *= (1 - whitespace_ratio * 0.2)
                issues.append(f"{whitespace_issues} values with leading/trailing whitespace")
                recommendations.append("Trim whitespace from string values")
        
        elif series.dtype in ['int64', 'float64', 'int32', 'float32']:
            # Check for scale consistency (e.g., mixing units)
            non_null_series = series.dropna()
            if len(non_null_series) > 10:  # Need sufficient data
                # Look for potential scale issues (orders of magnitude differences)
                q75 = non_null_series.quantile(0.75)
                q25 = non_null_series.quantile(0.25)
                if q75 > 0 and q25 > 0:
                    scale_ratio = q75 / q25
                    if scale_ratio > 1000:  # Very large scale differences
                        score *= 0.8
                        issues.append("Large scale variations detected - possible unit inconsistencies")
                        recommendations.append("Verify data units and scale consistency")
        
        return QualityScore(
            dimension=QualityDimension.CONSISTENCY,
            score=max(0, min(100, score)),
            level=self._get_quality_level(score),
            details={'total_consistent_count': total_count},
            issues=issues,
            recommendations=recommendations
        )
    
    def _score_accuracy(self, series: pd.Series) -> QualityScore:
        """Score data accuracy based on statistical analysis."""
        total_count = len(series.dropna())
        
        if total_count == 0:
            return QualityScore(QualityDimension.ACCURACY, 100.0, QualityLevel.EXCELLENT)
        
        score = 100.0
        issues = []
        recommendations = []
        
        if series.dtype in ['int64', 'float64', 'int32', 'float32']:
            non_null_series = series.dropna()
            
            # Statistical accuracy checks
            outlier_count = self._count_outliers(non_null_series)
            if outlier_count > 0:
                outlier_ratio = outlier_count / total_count
                score *= (1 - outlier_ratio * 0.4)  # Penalize outliers more heavily for accuracy
                issues.append(f"{outlier_count} statistical outliers detected")
                recommendations.append("Investigate outlier values for potential data entry errors")
            
            # Check for impossible values (e.g., negative ages, percentages > 100)
            if series.name and any(keyword in series.name.lower() for keyword in ['age', 'percent', 'rate']):
                if 'age' in series.name.lower():
                    invalid_ages = ((non_null_series < 0) | (non_null_series > 150)).sum()
                    if invalid_ages > 0:
                        score *= 0.6
                        issues.append(f"{invalid_ages} impossible age values detected")
                        recommendations.append("Validate age values are within realistic range")
                
                elif any(keyword in series.name.lower() for keyword in ['percent', 'rate']):
                    invalid_percentages = ((non_null_series < 0) | (non_null_series > 100)).sum()
                    if invalid_percentages > 0:
                        score *= 0.7
                        issues.append(f"{invalid_percentages} percentage values outside 0-100 range")
                        recommendations.append("Validate percentage values are within expected range")
        
        return QualityScore(
            dimension=QualityDimension.ACCURACY,
            score=max(0, min(100, score)),
            level=self._get_quality_level(score),
            details={'total_accurate_count': total_count},
            issues=issues,
            recommendations=recommendations
        )
    
    def _count_outliers(self, series: pd.Series) -> int:
        """Count outliers using IQR method."""
        if len(series) < 4:
            return 0
        
        try:
            Q1 = series.quantile(0.25)
            Q3 = series.quantile(0.75)
            IQR = Q3 - Q1
            
            if IQR == 0:
                return 0
            
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outliers = ((series < lower_bound) | (series > upper_bound)).sum()
            return outliers
        except:
            return 0
    
    def _check_case_variations(self, series: pd.Series) -> int:
        """Check for case variations in string data."""
        if len(series) == 0:
            return 0
        
        # Group by lowercase version and count variations
        case_groups = series.groupby(series.str.lower()).apply(lambda x: x.nunique())
        variations = (case_groups > 1).sum()
        return variations
    
    def _analyse_format_patterns(self, series: pd.Series) -> Dict[str, int]:
        """Analyse format patterns in string data."""
        patterns = {}
        
        for value in series:
            # Create a pattern by replacing digits with 'N' and letters with 'A'
            pattern = re.sub(r'\d', 'N', str(value))
            pattern = re.sub(r'[a-zA-Z]', 'A', pattern)
            
            patterns[pattern] = patterns.get(pattern, 0) + 1
        
        return patterns
    
    def _calculate_column_overall_score(self, scores: Dict[QualityDimension, QualityScore]) -> float:
        """Calculate overall score for a column based on dimension scores."""
        if not scores:
            return 0.0
        
        # Weighted average of dimension scores
        weights = {
            QualityDimension.COMPLETENESS: 0.25,
            QualityDimension.VALIDITY: 0.20,
            QualityDimension.ACCURACY: 0.20,
            QualityDimension.CONSISTENCY: 0.15,
            QualityDimension.UNIQUENESS: 0.20
        }
        
        weighted_sum = 0.0
        total_weight = 0.0
        
        for dimension, score in scores.items():
            weight = weights.get(dimension, 0.1)
            weighted_sum += score.score * weight
            total_weight += weight
        
        return weighted_sum / total_weight if total_weight > 0 else 0.0
    
    def _calculate_overall_score(self, column_profiles: Dict[str, ColumnQualityProfile]) -> float:
        """Calculate overall dataset score."""
        if not column_profiles:
            return 0.0
        
        total_score = sum(profile.overall_score for profile in column_profiles.values())
        return total_score / len(column_profiles)
    
    def _calculate_dimension_scores(self, column_profiles: Dict[str, ColumnQualityProfile]) -> Dict[QualityDimension, float]:
        """Calculate average scores for each quality dimension."""
        dimension_scores = {}
        
        for dimension in QualityDimension:
            scores = []
            for profile in column_profiles.values():
                if dimension in profile.scores:
                    scores.append(profile.scores[dimension].score)
            
            if scores:
                dimension_scores[dimension] = sum(scores) / len(scores)
            else:
                dimension_scores[dimension] = 0.0
        
        return dimension_scores
    
    def _generate_summary_statistics(self, df: pd.DataFrame, report: DatasetQualityReport) -> Dict[str, Any]:
        """Generate summary statistics for the dataset."""
        return {
            'total_cells': len(df) * len(df.columns),
            'null_cells': df.isnull().sum().sum(),
            'null_percentage': (df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100,
            'columns_with_issues': sum(1 for profile in report.column_profiles.values() 
                                     if profile.overall_score < 75),
            'critical_columns': sum(1 for profile in report.column_profiles.values() 
                                  if profile.overall_level == QualityLevel.CRITICAL),
            'excellent_columns': sum(1 for profile in report.column_profiles.values() 
                                   if profile.overall_level == QualityLevel.EXCELLENT)
        }
    
    def _get_quality_level(self, score: float) -> QualityLevel:
        """Convert numeric score to quality level."""
        if score >= 90:
            return QualityLevel.EXCELLENT
        elif score >= 75:
            return QualityLevel.GOOD
        elif score >= 60:
            return QualityLevel.FAIR
        elif score >= 40:
            return QualityLevel.POOR
        else:
            return QualityLevel.CRITICAL
    
    def export_report(self, report: DatasetQualityReport, format: str = 'dict') -> Union[Dict, str]:
        """
        Export quality report in various formats.
        
        Args:
            report: DatasetQualityReport to export
            format: Export format ('dict', 'json', 'summary')
            
        Returns:
            Exported report in requested format
        """
        if format == 'dict':
            return self._report_to_dict(report)
        elif format == 'json':
            import json
            return json.dumps(self._report_to_dict(report), indent=2, default=str)
        elif format == 'summary':
            return self._generate_summary_text(report)
        else:
            raise ValueError(f"Unsupported export format: {format}")
    
    def _report_to_dict(self, report: DatasetQualityReport) -> Dict[str, Any]:
        """Convert report to dictionary format."""
        return {
            'dataset_name': report.dataset_name,
            'overall_score': report.overall_score,
            'overall_level': report.overall_level.value,
            'total_records': report.total_records,
            'total_columns': report.total_columns,
            'dimension_scores': {dim.value: score for dim, score in report.dimension_scores.items()},
            'summary_statistics': report.summary_statistics,
            'column_profiles': {
                col: {
                    'overall_score': profile.overall_score,
                    'overall_level': profile.overall_level.value,
                    'data_type': profile.data_type,
                    'statistics': profile.statistics,
                    'dimension_scores': {dim.value: score.score for dim, score in profile.scores.items()},
                    'issues': [issue for score in profile.scores.values() for issue in score.issues],
                    'recommendations': [rec for score in profile.scores.values() for rec in score.recommendations]
                }
                for col, profile in report.column_profiles.items()
            },
            'generated_at': report.generated_at.isoformat()
        }
    
    def _generate_summary_text(self, report: DatasetQualityReport) -> str:
        """Generate human-readable summary text."""
        summary = f"""
Data Quality Report: {report.dataset_name}
Generated: {report.generated_at.strftime('%Y-%m-%d %H:%M:%S')}

OVERALL ASSESSMENT
==================
Overall Score: {report.overall_score:.1f}/100 ({report.overall_level.value.upper()})
Records: {report.total_records:,}
Columns: {report.total_columns}

DIMENSION SCORES
================
"""
        for dimension, score in report.dimension_scores.items():
            level = self._get_quality_level(score)
            summary += f"{dimension.value.title()}: {score:.1f}/100 ({level.value.upper()})\n"
        
        summary += f"""
SUMMARY STATISTICS
==================
Total Cells: {report.summary_statistics.get('total_cells', 0):,}
Null Cells: {report.summary_statistics.get('null_cells', 0):,} ({report.summary_statistics.get('null_percentage', 0):.1f}%)
Columns with Issues: {report.summary_statistics.get('columns_with_issues', 0)}
Critical Columns: {report.summary_statistics.get('critical_columns', 0)}
Excellent Columns: {report.summary_statistics.get('excellent_columns', 0)}
"""
        
        return summary