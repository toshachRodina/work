"""
Comparison Engine for Data Comparison Utility.

This module contains the core business logic for comparing datasets,
applying conformance rules, and generating comparison results.

Author: AI Assistant
Version: 1.0
"""

import pandas as pd
import numpy as np
import logging
from typing import Dict, List, Any, Tuple, Optional, Union
from datetime import datetime
import re


class ComparisonError(Exception):
    """Custom exception for comparison-related errors."""
    pass


class ComparisonEngine:
    """
    Core engine for performing data comparisons between source and target datasets.
    
    This class handles the complete comparison workflow including data conformance,
    joining datasets, identifying mismatches, and generating detailed results.
    """
    
    def __init__(self):
        """Initialize the ComparisonEngine."""
        self.logger = logging.getLogger(__name__)
        self.source_df = None
        self.target_df = None
        self.comparison_results = {}
        self.summary_stats = {}
    
    def run_comparison(self, 
                      source_df: pd.DataFrame, 
                      target_df: pd.DataFrame,
                      column_mappings: List[Dict[str, str]],
                      primary_key_columns: List[str],
                      conformance_rules: Optional[Dict[str, List[str]]] = None,
                      precision_rules: Optional[Dict[str, int]] = None) -> Dict[str, Any]:
        """
        Execute the complete data comparison process.
        
        This method orchestrates the entire comparison workflow:
        1. Apply conformance rules to both datasets
        2. Perform column mapping and alignment
        3. Execute full outer join on primary keys
        4. Classify records and identify mismatches
        5. Generate summary statistics
        
        Args:
            source_df (pd.DataFrame): Source dataset
            target_df (pd.DataFrame): Target dataset
            column_mappings (List[Dict[str, str]]): Column mapping configuration
            primary_key_columns (List[str]): Primary key column names
            conformance_rules (Optional[Dict[str, List[str]]]): Data conformance rules
            precision_rules (Optional[Dict[str, int]]): Numeric precision rules
            
        Returns:
            Dict[str, Any]: Comprehensive comparison results containing:
                - matched_records: DataFrame of matching records
                - mismatched_records: DataFrame of records with differences
                - source_orphans: DataFrame of source-only records
                - target_orphans: DataFrame of target-only records
                - summary_statistics: Dictionary of comparison metrics
                - column_analysis: Per-column mismatch analysis
                
        Raises:
            ComparisonError: If comparison process fails
        """
        try:
            self.logger.info("Starting data comparison process")
            
            # Store original dataframes
            self.source_df = source_df.copy()
            self.target_df = target_df.copy()
            
            # Validate inputs
            self._validate_inputs(source_df, target_df, column_mappings, primary_key_columns)
            
            # Apply conformance rules
            if conformance_rules:
                self.logger.info("Applying conformance rules")
                self.source_df = self._apply_conformance_rules(self.source_df, conformance_rules)
                self.target_df = self._apply_conformance_rules(self.target_df, conformance_rules)
            
            # Apply precision rules for numeric columns
            if precision_rules:
                self.logger.info("Applying precision rules")
                self.source_df = self._apply_precision_rules(self.source_df, precision_rules)
                self.target_df = self._apply_precision_rules(self.target_df, precision_rules)
            
            # Prepare datasets for comparison
            source_prepared, target_prepared = self._prepare_datasets_for_comparison(
                self.source_df, self.target_df, column_mappings, primary_key_columns
            )
            
            # Perform the comparison
            comparison_results = self._perform_comparison(
                source_prepared, target_prepared, primary_key_columns
            )
            
            # Generate summary statistics
            self.summary_stats = self._generate_summary_statistics(comparison_results)
            
            # Store results
            self.comparison_results = comparison_results
            self.comparison_results['summary_statistics'] = self.summary_stats
            
            self.logger.info("Data comparison completed successfully")
            return self.comparison_results
            
        except Exception as e:
            error_msg = f"Error during comparison process: {str(e)}"
            self.logger.error(error_msg)
            raise ComparisonError(error_msg) from e
    
    def _validate_inputs(self, 
                        source_df: pd.DataFrame, 
                        target_df: pd.DataFrame,
                        column_mappings: List[Dict[str, str]],
                        primary_key_columns: List[str]) -> None:
        """
        Validate input parameters for the comparison process.
        
        Args:
            source_df (pd.DataFrame): Source dataset
            target_df (pd.DataFrame): Target dataset
            column_mappings (List[Dict[str, str]]): Column mapping configuration
            primary_key_columns (List[str]): Primary key column names
            
        Raises:
            ComparisonError: If validation fails
        """
        # Check if dataframes are not empty
        if source_df.empty:
            raise ComparisonError("Source dataset is empty")
        if target_df.empty:
            raise ComparisonError("Target dataset is empty")
        
        # Validate primary key columns exist in source
        missing_pk_cols = [col for col in primary_key_columns if col not in source_df.columns]
        if missing_pk_cols:
            raise ComparisonError(f"Primary key columns not found in source: {missing_pk_cols}")
        
        # Validate column mappings
        for mapping in column_mappings:
            if mapping['source'] not in source_df.columns:
                raise ComparisonError(f"Source column '{mapping['source']}' not found")
            if mapping['target'] not in target_df.columns:
                raise ComparisonError(f"Target column '{mapping['target']}' not found")
        
        self.logger.debug("Input validation passed")
    
    def _apply_conformance_rules(self, df: pd.DataFrame, rules: Dict[str, List[str]]) -> pd.DataFrame:
        """
        Apply conformance rules to standardize data format.
        
        Supported rules:
        - 'uppercase': Convert text to uppercase
        - 'lowercase': Convert text to lowercase
        - 'trim': Remove leading/trailing whitespace
        - 'remove_spaces': Remove all spaces
        - 'normalize_phone': Normalize phone number format
        - 'normalize_date': Standardize date format
        
        Args:
            df (pd.DataFrame): DataFrame to apply rules to
            rules (Dict[str, List[str]]): Dictionary mapping column names to rule lists
            
        Returns:
            pd.DataFrame: DataFrame with conformance rules applied
        """
        df_copy = df.copy()
        
        for column, rule_list in rules.items():
            if column not in df_copy.columns:
                self.logger.warning(f"Column '{column}' not found for conformance rules")
                continue
            
            for rule in rule_list:
                try:
                    if rule == 'uppercase':
                        df_copy[column] = df_copy[column].astype(str).str.upper()
                    elif rule == 'lowercase':
                        df_copy[column] = df_copy[column].astype(str).str.lower()
                    elif rule == 'trim':
                        df_copy[column] = df_copy[column].astype(str).str.strip()
                    elif rule == 'remove_spaces':
                        df_copy[column] = df_copy[column].astype(str).str.replace(' ', '', regex=False)
                    elif rule == 'normalize_phone':
                        df_copy[column] = df_copy[column].astype(str).apply(self._normalize_phone_number)
                    elif rule == 'normalize_date':
                        df_copy[column] = pd.to_datetime(df_copy[column], errors='coerce')
                    else:
                        self.logger.warning(f"Unknown conformance rule: {rule}")
                        
                except Exception as e:
                    self.logger.error(f"Error applying rule '{rule}' to column '{column}': {str(e)}")
        
        return df_copy
    
    def _apply_precision_rules(self, df: pd.DataFrame, precision_rules: Dict[str, int]) -> pd.DataFrame:
        """
        Apply numeric precision rules to standardize decimal places.
        
        Args:
            df (pd.DataFrame): DataFrame to apply precision rules to
            precision_rules (Dict[str, int]): Dictionary mapping column names to decimal places
            
        Returns:
            pd.DataFrame: DataFrame with precision rules applied
        """
        df_copy = df.copy()
        
        for column, precision in precision_rules.items():
            if column not in df_copy.columns:
                self.logger.warning(f"Column '{column}' not found for precision rules")
                continue
            
            try:
                # Convert to numeric and round to specified precision
                df_copy[column] = pd.to_numeric(df_copy[column], errors='coerce').round(precision)
            except Exception as e:
                self.logger.error(f"Error applying precision rule to column '{column}': {str(e)}")
        
        return df_copy
    
    def _normalize_phone_number(self, phone: str) -> str:
        """
        Normalize phone number format by removing non-numeric characters.
        
        Args:
            phone (str): Phone number string
            
        Returns:
            str: Normalized phone number
        """
        if pd.isna(phone) or phone == '':
            return ''
        
        # Remove all non-numeric characters
        normalized = re.sub(r'[^\d]', '', str(phone))
        return normalized
    
    def _prepare_datasets_for_comparison(self, 
                                       source_df: pd.DataFrame, 
                                       target_df: pd.DataFrame,
                                       column_mappings: List[Dict[str, str]],
                                       primary_key_columns: List[str]) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Prepare datasets for comparison by applying column mappings and standardization.
        
        Args:
            source_df (pd.DataFrame): Source dataset
            target_df (pd.DataFrame): Target dataset
            column_mappings (List[Dict[str, str]]): Column mapping configuration
            primary_key_columns (List[str]): Primary key column names
            
        Returns:
            Tuple[pd.DataFrame, pd.DataFrame]: Prepared source and target datasets
        """
        # Create mapping dictionaries
        source_to_standard = {mapping['source']: mapping['source'] for mapping in column_mappings}
        target_to_standard = {mapping['target']: mapping['source'] for mapping in column_mappings}
        
        # Select and rename columns in target to match source
        target_columns_to_select = [mapping['target'] for mapping in column_mappings]
        target_prepared = target_df[target_columns_to_select].copy()
        target_prepared = target_prepared.rename(columns=target_to_standard)
        
        # Select corresponding columns from source
        source_columns_to_select = [mapping['source'] for mapping in column_mappings]
        source_prepared = source_df[source_columns_to_select].copy()
        
        # Add suffixes to distinguish source and target columns (except primary keys)
        source_renamed = {}
        target_renamed = {}
        
        for col in source_prepared.columns:
            if col in primary_key_columns:
                source_renamed[col] = col  # Keep primary key names unchanged
                target_renamed[col] = col
            else:
                source_renamed[col] = f"{col}_source"
                target_renamed[col] = f"{col}_target"
        
        source_prepared = source_prepared.rename(columns=source_renamed)
        target_prepared = target_prepared.rename(columns=target_renamed)
        
        return source_prepared, target_prepared
    
    def _perform_comparison(self, 
                          source_df: pd.DataFrame, 
                          target_df: pd.DataFrame,
                          primary_key_columns: List[str]) -> Dict[str, Any]:
        """
        Perform the actual data comparison using full outer join.
        
        Args:
            source_df (pd.DataFrame): Prepared source dataset
            target_df (pd.DataFrame): Prepared target dataset
            primary_key_columns (List[str]): Primary key column names
            
        Returns:
            Dict[str, Any]: Comparison results
        """
        # Perform full outer join on primary keys
        merged_df = pd.merge(
            source_df, 
            target_df, 
            on=primary_key_columns, 
            how='outer', 
            indicator=True,
            suffixes=('', '_dup')
        )
        
        # Classify records based on merge indicator
        matched_records = merged_df[merged_df['_merge'] == 'both'].copy()
        source_orphans = merged_df[merged_df['_merge'] == 'left_only'].copy()
        target_orphans = merged_df[merged_df['_merge'] == 'right_only'].copy()
        
        # Remove merge indicator column
        for df in [matched_records, source_orphans, target_orphans]:
            if '_merge' in df.columns:
                df.drop('_merge', axis=1, inplace=True)
        
        # Identify mismatches in matched records
        mismatched_records, column_analysis = self._identify_mismatches(matched_records, primary_key_columns)
        
        # Remove mismatched records from matched records
        if not mismatched_records.empty:
            matched_records = matched_records[
                ~matched_records[primary_key_columns].apply(tuple, axis=1).isin(
                    mismatched_records[primary_key_columns].apply(tuple, axis=1)
                )
            ]
        
        return {
            'matched_records': matched_records,
            'mismatched_records': mismatched_records,
            'source_orphans': source_orphans,
            'target_orphans': target_orphans,
            'column_analysis': column_analysis
        }
    
    def _identify_mismatches(self, 
                           matched_df: pd.DataFrame, 
                           primary_key_columns: List[str]) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Identify mismatches in records that exist in both datasets.
        
        Args:
            matched_df (pd.DataFrame): DataFrame containing matched records
            primary_key_columns (List[str]): Primary key column names
            
        Returns:
            Tuple[pd.DataFrame, Dict[str, Any]]: Mismatched records and column analysis
        """
        if matched_df.empty:
            return pd.DataFrame(), {}
        
        mismatched_rows = []
        column_analysis = {}
        
        # Get pairs of source/target columns (excluding primary keys)
        source_columns = [col for col in matched_df.columns 
                         if col.endswith('_source') and col not in primary_key_columns]
        
        for source_col in source_columns:
            base_col = source_col.replace('_source', '')
            target_col = f"{base_col}_target"
            
            if target_col not in matched_df.columns:
                continue
            
            # Compare source and target columns
            comparison_mask = matched_df[source_col] != matched_df[target_col]
            
            # Handle NaN values (consider NaN == NaN as True)
            nan_mask = matched_df[source_col].isna() & matched_df[target_col].isna()
            comparison_mask = comparison_mask & ~nan_mask
            
            mismatched_indices = matched_df[comparison_mask].index.tolist()
            
            # Store column analysis
            column_analysis[base_col] = {
                'total_comparisons': len(matched_df),
                'mismatches': len(mismatched_indices),
                'match_rate': (len(matched_df) - len(mismatched_indices)) / len(matched_df) * 100
            }
            
            # Add mismatched row indices
            mismatched_rows.extend(mismatched_indices)
        
        # Get unique mismatched rows
        unique_mismatched_indices = list(set(mismatched_rows))
        mismatched_records = matched_df.loc[unique_mismatched_indices].copy()
        
        # Add mismatch details to each record
        if not mismatched_records.empty:
            mismatched_records = self._add_mismatch_details(mismatched_records, primary_key_columns)
        
        return mismatched_records, column_analysis
    
    def _add_mismatch_details(self, 
                            mismatched_df: pd.DataFrame, 
                            primary_key_columns: List[str]) -> pd.DataFrame:
        """
        Add detailed mismatch information to mismatched records.
        
        Args:
            mismatched_df (pd.DataFrame): DataFrame containing mismatched records
            primary_key_columns (List[str]): Primary key column names
            
        Returns:
            pd.DataFrame: DataFrame with mismatch details added
        """
        result_df = mismatched_df.copy()
        mismatch_details = []
        
        for idx, row in result_df.iterrows():
            details = []
            
            # Check each column pair for mismatches
            source_columns = [col for col in result_df.columns 
                             if col.endswith('_source') and col not in primary_key_columns]
            
            for source_col in source_columns:
                base_col = source_col.replace('_source', '')
                target_col = f"{base_col}_target"
                
                if target_col in result_df.columns:
                    source_val = row[source_col]
                    target_val = row[target_col]
                    
                    # Check if values are different (handling NaN)
                    if pd.isna(source_val) and pd.isna(target_val):
                        continue  # Both NaN, consider as match
                    elif source_val != target_val:
                        details.append(f"{base_col}: '{source_val}' vs '{target_val}'")
            
            mismatch_details.append('; '.join(details))
        
        result_df['mismatch_details'] = mismatch_details
        return result_df
    
    def _generate_summary_statistics(self, comparison_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate comprehensive summary statistics for the comparison.
        
        Args:
            comparison_results (Dict[str, Any]): Comparison results
            
        Returns:
            Dict[str, Any]: Summary statistics
        """
        matched = len(comparison_results['matched_records'])
        mismatched = len(comparison_results['mismatched_records'])
        source_orphans = len(comparison_results['source_orphans'])
        target_orphans = len(comparison_results['target_orphans'])
        
        total_source = matched + mismatched + source_orphans
        total_target = matched + mismatched + target_orphans
        total_compared = matched + mismatched
        
        summary = {
            'comparison_timestamp': datetime.now().isoformat(),
            'total_source_records': total_source,
            'total_target_records': total_target,
            'matched_records': matched,
            'mismatched_records': mismatched,
            'source_only_records': source_orphans,
            'target_only_records': target_orphans,
            'match_rate_percentage': (matched / total_compared * 100) if total_compared > 0 else 0,
            'data_completeness': {
                'source_coverage': (total_compared / total_source * 100) if total_source > 0 else 0,
                'target_coverage': (total_compared / total_target * 100) if total_target > 0 else 0
            },
            'column_analysis': comparison_results.get('column_analysis', {})
        }
        
        return summary