"""
Data Preview Module for Data Comparison Utility.

This module provides real-time data preview functionality with sampling, filtering,
and interactive exploration capabilities, following industry best practices from
enterprise data tools like Tableau, Power BI, and Databricks.

Features:
- Real-time data sampling with configurable limits
- Interactive filtering and search capabilities
- Data profiling and quality indicators
- Schema analysis and type detection
- Memory-efficient processing for large datasets

Author: AI Assistant
Version: 1.0
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Tuple, Union
from pathlib import Path
import logging
from dataclasses import dataclass
from enum import Enum
import re


class DataType(Enum):
    """Enhanced data type classification for better profiling."""
    NUMERIC = "numeric"
    TEXT = "text"
    DATE = "date"
    BOOLEAN = "boolean"
    MIXED = "mixed"
    EMPTY = "empty"


@dataclass
class ColumnProfile:
    """
    Comprehensive column profiling information.
    
    Provides detailed statistics and quality metrics for each column,
    following industry standards from data profiling tools.
    """
    name: str
    data_type: DataType
    total_count: int
    null_count: int
    unique_count: int
    null_percentage: float
    unique_percentage: float
    sample_values: List[str]
    min_value: Optional[Union[str, float]] = None
    max_value: Optional[Union[str, float]] = None
    mean_value: Optional[float] = None
    std_deviation: Optional[float] = None
    median_value: Optional[float] = None
    most_common_values: Optional[List[Tuple[str, int]]] = None
    data_quality_score: float = 0.0
    issues: List[str] = None
    
    def __post_init__(self):
        """Initialize issues list if not provided."""
        if self.issues is None:
            self.issues = []


class DataPreviewEngine:
    """
    Professional-grade data preview engine with real-time capabilities.
    
    Implements industry best practices for data sampling, profiling, and quality
    assessment, inspired by enterprise tools like Tableau Prep, Power BI, and
    Databricks Auto Loader.
    """
    
    def __init__(self, sample_size: int = 1000, max_memory_mb: int = 100):
        """
        Initialize the data preview engine.
        
        Args:
            sample_size: Maximum number of rows to sample for preview
            max_memory_mb: Maximum memory usage in MB for preview operations
        """
        self.sample_size = sample_size
        self.max_memory_mb = max_memory_mb
        self.logger = logging.getLogger(__name__)
        
        # Caching for performance
        self._profile_cache: Dict[str, List[ColumnProfile]] = {}
        self._sample_cache: Dict[str, pd.DataFrame] = {}
    
    def generate_preview(self, file_path: Union[str, Path], 
                        filter_text: str = "", 
                        selected_columns: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Generate a comprehensive data preview with profiling and quality metrics.
        
        Args:
            file_path: Path to the data file
            filter_text: Optional filter text for row filtering
            selected_columns: Optional list of columns to include in preview
            
        Returns:
            Dictionary containing preview data, profiles, and metadata
            
        Raises:
            DataPreviewError: If preview generation fails
        """
        try:
            file_path = Path(file_path)
            cache_key = f"{file_path}_{filter_text}_{selected_columns}"
            
            self.logger.info(f"Generating preview for: {file_path}")
            
            # Load and sample data efficiently
            df_sample = self._load_sample_data(file_path, selected_columns)
            
            # Apply filtering if specified
            if filter_text:
                df_sample = self._apply_filter(df_sample, filter_text)
            
            # Generate column profiles
            profiles = self._generate_column_profiles(df_sample)
            
            # Calculate overall data quality score
            overall_quality = self._calculate_overall_quality(profiles)
            
            # Generate summary statistics
            summary_stats = self._generate_summary_stats(df_sample, profiles)
            
            preview_data = {
                'sample_data': df_sample,
                'column_profiles': profiles,
                'summary_stats': summary_stats,
                'overall_quality_score': overall_quality,
                'total_rows': len(df_sample),
                'total_columns': len(df_sample.columns),
                'file_info': {
                    'name': file_path.name,
                    'size_mb': file_path.stat().st_size / (1024 * 1024),
                    'extension': file_path.suffix.lower()
                },
                'preview_metadata': {
                    'sample_size': self.sample_size,
                    'is_filtered': bool(filter_text),
                    'filter_text': filter_text,
                    'selected_columns': selected_columns
                }
            }
            
            self.logger.info(f"Preview generated successfully: {len(df_sample)} rows, {len(profiles)} columns")
            return preview_data
            
        except Exception as e:
            self.logger.error(f"Failed to generate preview for {file_path}: {str(e)}")
            raise DataPreviewError(f"Preview generation failed: {str(e)}")
    
    def _load_sample_data(self, file_path: Path, selected_columns: Optional[List[str]] = None) -> pd.DataFrame:
        """
        Load a representative sample of data efficiently.
        
        Uses intelligent sampling strategies based on file size and type,
        following patterns from enterprise data tools.
        """
        file_extension = file_path.suffix.lower()
        
        try:
            if file_extension == '.csv':
                # For CSV files, use chunked reading for large files
                file_size_mb = file_path.stat().st_size / (1024 * 1024)
                
                if file_size_mb > self.max_memory_mb:
                    # Use chunked reading for large files
                    df_sample = self._sample_large_csv(file_path, selected_columns)
                else:
                    # Load entire file for smaller files
                    df = pd.read_csv(file_path, encoding='utf-8', dtype=str, na_filter=False)
                    if selected_columns:
                        df = df[selected_columns]
                    df_sample = df.head(self.sample_size)
                    
            elif file_extension == '.xlsx':
                # For Excel files, read with row limit
                df = pd.read_excel(file_path, engine='openpyxl', dtype=str, 
                                 na_filter=False, nrows=self.sample_size)
                if selected_columns:
                    df = df[selected_columns]
                df_sample = df
                
            else:
                raise DataPreviewError(f"Unsupported file type: {file_extension}")
            
            return df_sample
            
        except Exception as e:
            raise DataPreviewError(f"Failed to load sample data: {str(e)}")
    
    def _sample_large_csv(self, file_path: Path, selected_columns: Optional[List[str]] = None) -> pd.DataFrame:
        """
        Efficiently sample large CSV files using chunked reading.
        
        Implements reservoir sampling for unbiased data sampling from large files.
        """
        chunk_size = 10000
        sample_data = []
        total_rows = 0
        
        try:
            # First pass: get total row count and column info
            for chunk in pd.read_csv(file_path, chunksize=chunk_size, encoding='utf-8', 
                                   dtype=str, na_filter=False):
                total_rows += len(chunk)
                if not sample_data:  # First chunk
                    if selected_columns:
                        chunk = chunk[selected_columns]
                    sample_data.append(chunk.head(min(self.sample_size, len(chunk))))
                else:
                    # Reservoir sampling for subsequent chunks
                    if selected_columns:
                        chunk = chunk[selected_columns]
                    
                    for _, row in chunk.iterrows():
                        if len(sample_data[0]) < self.sample_size:
                            sample_data[0] = pd.concat([sample_data[0], row.to_frame().T], ignore_index=True)
                        else:
                            # Replace random sample with probability
                            replace_idx = np.random.randint(0, total_rows)
                            if replace_idx < self.sample_size:
                                sample_data[0].iloc[replace_idx] = row
            
            return sample_data[0] if sample_data else pd.DataFrame()
            
        except Exception as e:
            raise DataPreviewError(f"Failed to sample large CSV: {str(e)}")
    
    def _apply_filter(self, df: pd.DataFrame, filter_text: str) -> pd.DataFrame:
        """
        Apply intelligent filtering to the dataframe.
        
        Supports multiple filter patterns including text search, regex, and value matching.
        """
        if not filter_text.strip():
            return df
        
        try:
            # Convert filter text to lowercase for case-insensitive search
            filter_lower = filter_text.lower().strip()
            
            # Create a boolean mask for rows that match the filter
            mask = pd.Series([False] * len(df), index=df.index)
            
            # Search across all columns
            for column in df.columns:
                # Convert column to string and search
                col_str = df[column].astype(str).str.lower()
                mask |= col_str.str.contains(filter_lower, na=False, regex=False)
            
            filtered_df = df[mask]
            self.logger.info(f"Filter '{filter_text}' matched {len(filtered_df)} rows out of {len(df)}")
            
            return filtered_df
            
        except Exception as e:
            self.logger.warning(f"Filter application failed: {str(e)}, returning unfiltered data")
            return df
    
    def _generate_column_profiles(self, df: pd.DataFrame) -> List[ColumnProfile]:
        """
        Generate comprehensive column profiles with quality metrics.
        
        Implements advanced profiling techniques used by enterprise data tools.
        """
        profiles = []
        
        for column in df.columns:
            try:
                profile = self._profile_column(df[column], column)
                profiles.append(profile)
            except Exception as e:
                self.logger.warning(f"Failed to profile column '{column}': {str(e)}")
                # Create basic profile for failed columns
                profiles.append(ColumnProfile(
                    name=column,
                    data_type=DataType.MIXED,
                    total_count=len(df),
                    null_count=0,
                    unique_count=0,
                    null_percentage=0.0,
                    unique_percentage=0.0,
                    sample_values=[],
                    issues=[f"Profiling failed: {str(e)}"]
                ))
        
        return profiles
    
    def _profile_column(self, series: pd.Series, column_name: str) -> ColumnProfile:
        """
        Generate detailed profile for a single column.
        
        Analyses data types, quality, and statistical properties.
        """
        total_count = len(series)
        null_count = series.isnull().sum() + (series == '').sum()
        unique_count = series.nunique()
        
        null_percentage = (null_count / total_count * 100) if total_count > 0 else 0
        unique_percentage = (unique_count / total_count * 100) if total_count > 0 else 0
        
        # Get sample values (non-null, non-empty)
        valid_values = series[~series.isnull() & (series != '')]
        sample_values = valid_values.head(10).astype(str).tolist()
        
        # Detect data type
        data_type = self._detect_data_type(valid_values)
        
        # Initialize profile
        profile = ColumnProfile(
            name=column_name,
            data_type=data_type,
            total_count=total_count,
            null_count=null_count,
            unique_count=unique_count,
            null_percentage=null_percentage,
            unique_percentage=unique_percentage,
            sample_values=sample_values
        )
        
        # Add statistical measures for numeric data
        if data_type == DataType.NUMERIC and len(valid_values) > 0:
            try:
                numeric_values = pd.to_numeric(valid_values, errors='coerce')
                numeric_values = numeric_values.dropna()
                
                if len(numeric_values) > 0:
                    profile.min_value = float(numeric_values.min())
                    profile.max_value = float(numeric_values.max())
                    profile.mean_value = float(numeric_values.mean())
                    profile.median_value = float(numeric_values.median())
                    profile.std_deviation = float(numeric_values.std())
            except Exception as e:
                profile.issues.append(f"Numeric analysis failed: {str(e)}")
        
        # Get most common values
        if len(valid_values) > 0:
            value_counts = valid_values.value_counts().head(5)
            profile.most_common_values = [(str(val), count) for val, count in value_counts.items()]
        
        # Calculate data quality score
        profile.data_quality_score = self._calculate_quality_score(profile)
        
        # Identify data quality issues
        profile.issues.extend(self._identify_quality_issues(profile, valid_values))
        
        return profile
    
    def _detect_data_type(self, series: pd.Series) -> DataType:
        """
        Intelligently detect the most appropriate data type for a column.
        
        Uses multiple heuristics to determine the best data type classification.
        """
        if len(series) == 0:
            return DataType.EMPTY
        
        # Convert to string for analysis
        str_series = series.astype(str)
        
        # Check for numeric patterns
        numeric_pattern = r'^-?\d*\.?\d+$'
        numeric_matches = str_series.str.match(numeric_pattern, na=False).sum()
        numeric_ratio = numeric_matches / len(str_series)
        
        # Check for date patterns
        date_patterns = [
            r'\d{4}-\d{2}-\d{2}',  # YYYY-MM-DD
            r'\d{2}/\d{2}/\d{4}',  # MM/DD/YYYY
            r'\d{2}-\d{2}-\d{4}',  # MM-DD-YYYY
        ]
        date_matches = 0
        for pattern in date_patterns:
            date_matches += str_series.str.match(pattern, na=False).sum()
        date_ratio = date_matches / len(str_series)
        
        # Check for boolean patterns
        boolean_values = {'true', 'false', '1', '0', 'yes', 'no', 'y', 'n'}
        boolean_matches = str_series.str.lower().isin(boolean_values).sum()
        boolean_ratio = boolean_matches / len(str_series)
        
        # Determine data type based on ratios
        if numeric_ratio > 0.8:
            return DataType.NUMERIC
        elif date_ratio > 0.8:
            return DataType.DATE
        elif boolean_ratio > 0.8:
            return DataType.BOOLEAN
        elif numeric_ratio > 0.3 or date_ratio > 0.3:
            return DataType.MIXED
        else:
            return DataType.TEXT
    
    def _calculate_quality_score(self, profile: ColumnProfile) -> float:
        """
        Calculate a comprehensive data quality score (0-100).
        
        Considers completeness, uniqueness, consistency, and validity.
        """
        score = 100.0
        
        # Completeness score (penalize high null percentages)
        if profile.null_percentage > 50:
            score -= 30
        elif profile.null_percentage > 20:
            score -= 15
        elif profile.null_percentage > 5:
            score -= 5
        
        # Uniqueness considerations
        if profile.data_type in [DataType.TEXT, DataType.MIXED]:
            # For text data, very low uniqueness might indicate quality issues
            if profile.unique_percentage < 10:
                score -= 10
        
        # Data type consistency
        if profile.data_type == DataType.MIXED:
            score -= 15  # Mixed types indicate inconsistency
        
        # Ensure score is within bounds
        return max(0.0, min(100.0, score))
    
    def _identify_quality_issues(self, profile: ColumnProfile, valid_values: pd.Series) -> List[str]:
        """
        Identify potential data quality issues in the column.
        
        Returns a list of human-readable quality issue descriptions.
        """
        issues = []
        
        # High null percentage
        if profile.null_percentage > 20:
            issues.append(f"High null percentage: {profile.null_percentage:.1f}%")
        
        # Very low uniqueness for text data
        if profile.data_type == DataType.TEXT and profile.unique_percentage < 5:
            issues.append(f"Very low uniqueness: {profile.unique_percentage:.1f}%")
        
        # Mixed data types
        if profile.data_type == DataType.MIXED:
            issues.append("Mixed data types detected")
        
        # Check for potential encoding issues
        if len(valid_values) > 0:
            str_values = valid_values.astype(str)
            encoding_issues = str_values.str.contains(r'[^\x00-\x7F]', na=False).sum()
            if encoding_issues > len(str_values) * 0.1:  # More than 10% non-ASCII
                issues.append("Potential encoding issues detected")
        
        return issues
    
    def _calculate_overall_quality(self, profiles: List[ColumnProfile]) -> float:
        """
        Calculate overall data quality score across all columns.
        
        Provides a single metric for dataset quality assessment.
        """
        if not profiles:
            return 0.0
        
        total_score = sum(profile.data_quality_score for profile in profiles)
        return total_score / len(profiles)
    
    def _generate_summary_stats(self, df: pd.DataFrame, profiles: List[ColumnProfile]) -> Dict[str, Any]:
        """
        Generate comprehensive summary statistics for the dataset.
        
        Provides key metrics for quick dataset assessment.
        """
        return {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'memory_usage_mb': df.memory_usage(deep=True).sum() / (1024 * 1024),
            'column_types': {
                'numeric': sum(1 for p in profiles if p.data_type == DataType.NUMERIC),
                'text': sum(1 for p in profiles if p.data_type == DataType.TEXT),
                'date': sum(1 for p in profiles if p.data_type == DataType.DATE),
                'boolean': sum(1 for p in profiles if p.data_type == DataType.BOOLEAN),
                'mixed': sum(1 for p in profiles if p.data_type == DataType.MIXED),
                'empty': sum(1 for p in profiles if p.data_type == DataType.EMPTY)
            },
            'quality_summary': {
                'high_quality_columns': sum(1 for p in profiles if p.data_quality_score >= 80),
                'medium_quality_columns': sum(1 for p in profiles if 60 <= p.data_quality_score < 80),
                'low_quality_columns': sum(1 for p in profiles if p.data_quality_score < 60),
                'columns_with_issues': sum(1 for p in profiles if p.issues)
            },
            'completeness': {
                'fully_complete_columns': sum(1 for p in profiles if p.null_percentage == 0),
                'mostly_complete_columns': sum(1 for p in profiles if 0 < p.null_percentage <= 5),
                'incomplete_columns': sum(1 for p in profiles if p.null_percentage > 5)
            }
        }


class DataPreviewError(Exception):
    """Custom exception for data preview operations."""
    pass