"""
Report Generator for Data Comparison Utility.

This module handles the generation of all output assets including summary reports,
mismatch reports, and orphan reports in various formats.

Author: AI Assistant
Version: 1.0
"""

import pandas as pd
import logging
from pathlib import Path
from typing import Dict, Any, Optional, Union
from datetime import datetime
import json
import re


class ReportGenerationError(Exception):
    """Custom exception for report generation errors."""
    pass


class ReportGenerator:
    """
    Generates comprehensive reports from data comparison results.
    
    This class creates timestamped output directories and generates various
    report formats including summary statistics, mismatch details, and orphan records.
    """
    
    def __init__(self, output_base_dir: Union[str, Path] = "output"):
        """
        Initialize the ReportGenerator.
        
        Args:
            output_base_dir (Union[str, Path]): Base directory for output files
        """
        self.logger = logging.getLogger(__name__)
        self.output_base_dir = Path(output_base_dir)
        self.current_output_dir = None
    
    def generate_reports(self, 
                        comparison_results: Dict[str, Any],
                        output_formats: Optional[Dict[str, str]] = None,
                        test_name: Optional[str] = None) -> Dict[str, str]:
        """
        Generate all comparison reports in a timestamped directory.
        
        Creates a comprehensive set of reports including:
        - Summary report with high-level statistics
        - Mismatch report with detailed differences
        - Source orphan report (records only in source)
        - Target orphan report (records only in target)
        - Combined results report (optional)
        
        Args:
            comparison_results (Dict[str, Any]): Results from ComparisonEngine
            output_formats (Optional[Dict[str, str]]): Format preferences for each report type
                Default formats: {'summary': 'txt', 'details': 'xlsx', 'orphans': 'csv'}
                
        Returns:
            Dict[str, str]: Dictionary mapping report types to their file paths
            
        Raises:
            ReportGenerationError: If report generation fails
        """
        try:
            self.logger.info("Starting report generation process")
            
            # Set default output formats if not provided
            if output_formats is None:
                output_formats = {
                    'summary': 'txt',
                    'details': 'xlsx',
                    'orphans': 'csv'
                }
            
            # Create timestamped output directory
            self.last_run_test_name = test_name
            self._create_output_directory(test_name)
            
            # Generate individual reports
            report_paths = {}
            
            # Generate summary report
            summary_path = self._generate_summary_report(
                comparison_results['summary_statistics'],
                output_formats.get('summary', 'txt')
            )
            report_paths['summary_report'] = summary_path
            
            # Generate mismatch report
            if not comparison_results['mismatched_records'].empty:
                mismatch_path = self._generate_mismatch_report(
                    comparison_results['mismatched_records'],
                    output_formats.get('details', 'xlsx')
                )
                report_paths['mismatch_report'] = mismatch_path
            
            # Generate orphan reports
            if not comparison_results['source_orphans'].empty:
                source_orphan_path = self._generate_orphan_report(
                    comparison_results['source_orphans'],
                    'source_orphans',
                    output_formats.get('orphans', 'csv')
                )
                report_paths['source_orphan_report'] = source_orphan_path
            
            if not comparison_results['target_orphans'].empty:
                target_orphan_path = self._generate_orphan_report(
                    comparison_results['target_orphans'],
                    'target_orphans',
                    output_formats.get('orphans', 'csv')
                )
                report_paths['target_orphan_report'] = target_orphan_path
            
            # Generate matched records report (optional)
            if not comparison_results['matched_records'].empty:
                matched_path = self._generate_matched_report(
                    comparison_results['matched_records'],
                    output_formats.get('details', 'csv')
                )
                report_paths['matched_report'] = matched_path
            
            # Generate metadata file
            metadata_path = self._generate_metadata_file(comparison_results, report_paths)
            report_paths['metadata'] = metadata_path
            
            self.logger.info(f"Report generation completed. Output directory: {self.current_output_dir}")
            return report_paths
            
        except Exception as e:
            error_msg = f"Error generating reports: {str(e)}"
            self.logger.error(error_msg)
            raise ReportGenerationError(error_msg) from e
    
    def _create_output_directory(self, test_name: Optional[str] = None) -> None:
        """
        Create a timestamped output directory for the current comparison run.
        
        If a `test_name` is provided, the directory will be named as
        `<test_name>_<YYYYMMDD_HHMMSS>`. Otherwise it will use the default
        `comparison_<YYYYMMDD_HHMMSS>` format.

        The provided `test_name` is expected to be a Windows-friendly name with
        no spaces and only letters, numbers, `_`, `-`, or `.` characters.
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        if test_name:
            safe_name = self._sanitize_name(test_name)
            dir_name = f"{safe_name}_{timestamp}"
        else:
            dir_name = f"comparison_{timestamp}"
        self.current_output_dir = self.output_base_dir / dir_name
        self.current_output_dir.mkdir(parents=True, exist_ok=True)
        
        self.logger.info(f"Created output directory: {self.current_output_dir}")

    def _sanitize_name(self, name: str) -> str:
        """
        Sanitize a user-provided name to be Windows-friendly for directory creation.
        
        - Allows only letters, digits, underscore, hyphen, and dot.
        - Removes leading/trailing spaces or dots.
        - Collapses invalid characters to underscores.

        Args:
            name (str): Raw test name from UI.

        Returns:
            str: Sanitized name safe for use in file system paths.
        """
        cleaned = name.strip(" .")
        cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", cleaned)
        if not cleaned:
            cleaned = "comparison"
        return cleaned
    
    def _generate_summary_report(self, 
                               summary_stats: Dict[str, Any], 
                               output_format: str = 'txt') -> str:
        """
        Generate a summary report with high-level comparison statistics.
        
        Args:
            summary_stats (Dict[str, Any]): Summary statistics from comparison
            output_format (str): Output format ('txt', 'csv', 'json')
            
        Returns:
            str: Path to the generated summary report
        """
        if output_format.lower() == 'txt':
            return self._generate_summary_txt(summary_stats)
        elif output_format.lower() == 'csv':
            return self._generate_summary_csv(summary_stats)
        elif output_format.lower() == 'json':
            return self._generate_summary_json(summary_stats)
        else:
            self.logger.warning(f"Unsupported summary format '{output_format}', defaulting to TXT")
            return self._generate_summary_txt(summary_stats)
    
    def _generate_summary_txt(self, summary_stats: Dict[str, Any]) -> str:
        """Generate summary report in text format."""
        file_path = self.current_output_dir / "summary_report.txt"
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write("DATA COMPARISON SUMMARY REPORT\n")
            f.write("=" * 50 + "\n\n")
            
            f.write(f"Comparison Timestamp: {summary_stats['comparison_timestamp']}\n\n")
            
            f.write("RECORD COUNTS:\n")
            f.write("-" * 20 + "\n")
            f.write(f"Total Source Records:     {summary_stats['total_source_records']:,}\n")
            f.write(f"Total Target Records:     {summary_stats['total_target_records']:,}\n")
            f.write(f"Matched Records:          {summary_stats['matched_records']:,}\n")
            f.write(f"Mismatched Records:       {summary_stats['mismatched_records']:,}\n")
            f.write(f"Source-Only Records:      {summary_stats['source_only_records']:,}\n")
            f.write(f"Target-Only Records:      {summary_stats['target_only_records']:,}\n\n")
            
            f.write("COMPARISON METRICS:\n")
            f.write("-" * 20 + "\n")
            f.write(f"Overall Match Rate:       {summary_stats['match_rate_percentage']:.2f}%\n")
            f.write(f"Source Data Coverage:     {summary_stats['data_completeness']['source_coverage']:.2f}%\n")
            f.write(f"Target Data Coverage:     {summary_stats['data_completeness']['target_coverage']:.2f}%\n\n")
            
            if summary_stats.get('column_analysis'):
                f.write("COLUMN-LEVEL ANALYSIS:\n")
                f.write("-" * 25 + "\n")
                for column, analysis in summary_stats['column_analysis'].items():
                    f.write(f"{column}:\n")
                    f.write(f"  Total Comparisons: {analysis['total_comparisons']:,}\n")
                    f.write(f"  Mismatches:        {analysis['mismatches']:,}\n")
                    f.write(f"  Match Rate:        {analysis['match_rate']:.2f}%\n\n")
        
        self.logger.info(f"Generated summary report: {file_path}")
        return str(file_path)
    
    def _generate_summary_csv(self, summary_stats: Dict[str, Any]) -> str:
        """Generate summary report in CSV format."""
        file_path = self.current_output_dir / "summary_report.csv"
        
        # Create summary data for CSV
        summary_data = []
        summary_data.append(['Metric', 'Value'])
        summary_data.append(['Comparison Timestamp', summary_stats['comparison_timestamp']])
        summary_data.append(['Total Source Records', summary_stats['total_source_records']])
        summary_data.append(['Total Target Records', summary_stats['total_target_records']])
        summary_data.append(['Matched Records', summary_stats['matched_records']])
        summary_data.append(['Mismatched Records', summary_stats['mismatched_records']])
        summary_data.append(['Source-Only Records', summary_stats['source_only_records']])
        summary_data.append(['Target-Only Records', summary_stats['target_only_records']])
        summary_data.append(['Match Rate (%)', f"{summary_stats['match_rate_percentage']:.2f}"])
        summary_data.append(['Source Coverage (%)', f"{summary_stats['data_completeness']['source_coverage']:.2f}"])
        summary_data.append(['Target Coverage (%)', f"{summary_stats['data_completeness']['target_coverage']:.2f}"])
        
        # Add column analysis
        if summary_stats.get('column_analysis'):
            summary_data.append(['', ''])  # Empty row
            summary_data.append(['Column Analysis', ''])
            for column, analysis in summary_stats['column_analysis'].items():
                summary_data.append([f'{column} - Total Comparisons', analysis['total_comparisons']])
                summary_data.append([f'{column} - Mismatches', analysis['mismatches']])
                summary_data.append([f'{column} - Match Rate (%)', f"{analysis['match_rate']:.2f}"])
        
        # Write to CSV
        df = pd.DataFrame(summary_data)
        df.to_csv(file_path, index=False, header=False)
        
        self.logger.info(f"Generated summary CSV: {file_path}")
        return str(file_path)
    
    def _generate_summary_json(self, summary_stats: Dict[str, Any]) -> str:
        """Generate summary report in JSON format."""
        file_path = self.current_output_dir / "summary_report.json"
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(summary_stats, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"Generated summary JSON: {file_path}")
        return str(file_path)
    
    def _generate_mismatch_report(self, 
                                mismatched_df: pd.DataFrame, 
                                output_format: str = 'xlsx') -> str:
        """
        Generate detailed mismatch report.
        
        Args:
            mismatched_df (pd.DataFrame): DataFrame containing mismatched records
            output_format (str): Output format ('xlsx', 'csv')
            
        Returns:
            str: Path to the generated mismatch report
        """
        if output_format.lower() == 'xlsx':
            file_path = self.current_output_dir / "mismatch_report.xlsx"
            mismatched_df.to_excel(file_path, index=False, engine='openpyxl')
        else:
            file_path = self.current_output_dir / "mismatch_report.csv"
            mismatched_df.to_csv(file_path, index=False)
        
        self.logger.info(f"Generated mismatch report: {file_path}")
        return str(file_path)
    
    def _generate_orphan_report(self, 
                              orphan_df: pd.DataFrame, 
                              report_type: str,
                              output_format: str = 'csv') -> str:
        """
        Generate orphan records report.
        
        Args:
            orphan_df (pd.DataFrame): DataFrame containing orphan records
            report_type (str): Type of orphan report ('source_orphans' or 'target_orphans')
            output_format (str): Output format ('csv', 'xlsx')
            
        Returns:
            str: Path to the generated orphan report
        """
        if output_format.lower() == 'xlsx':
            file_path = self.current_output_dir / f"{report_type}.xlsx"
            orphan_df.to_excel(file_path, index=False, engine='openpyxl')
        else:
            file_path = self.current_output_dir / f"{report_type}.csv"
            orphan_df.to_csv(file_path, index=False)
        
        self.logger.info(f"Generated {report_type} report: {file_path}")
        return str(file_path)
    
    def _generate_matched_report(self, 
                               matched_df: pd.DataFrame, 
                               output_format: str = 'csv') -> str:
        """
        Generate matched records report (optional).
        
        Args:
            matched_df (pd.DataFrame): DataFrame containing matched records
            output_format (str): Output format ('csv', 'xlsx')
            
        Returns:
            str: Path to the generated matched report
        """
        if output_format.lower() == 'xlsx':
            file_path = self.current_output_dir / "matched_records.xlsx"
            matched_df.to_excel(file_path, index=False, engine='openpyxl')
        else:
            file_path = self.current_output_dir / "matched_records.csv"
            matched_df.to_csv(file_path, index=False)
        
        self.logger.info(f"Generated matched records report: {file_path}")
        return str(file_path)
    
    def _generate_metadata_file(self, 
                              comparison_results: Dict[str, Any], 
                              report_paths: Dict[str, str]) -> str:
        """
        Generate metadata file with comparison details and report information.
        
        Args:
            comparison_results (Dict[str, Any]): Complete comparison results
            report_paths (Dict[str, str]): Paths to generated reports
            
        Returns:
            str: Path to the generated metadata file
        """
        file_path = self.current_output_dir / "comparison_metadata.json"
        
        metadata = {
            'comparison_info': {
                'timestamp': comparison_results['summary_statistics']['comparison_timestamp'],
                'total_source_records': comparison_results['summary_statistics']['total_source_records'],
                'total_target_records': comparison_results['summary_statistics']['total_target_records'],
                'comparison_engine_version': '1.0',
                'test_name': getattr(self, 'last_run_test_name', None)
            },
            'generated_reports': report_paths,
            'output_directory': str(self.current_output_dir),
            'summary_statistics': comparison_results['summary_statistics']
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"Generated metadata file: {file_path}")
        return str(file_path)
    
    def get_output_directory(self) -> Optional[Path]:
        """
        Get the current output directory path.
        
        Returns:
            Optional[Path]: Current output directory or None if not set
        """
        return self.current_output_dir
    
    def cleanup_old_reports(self, days_to_keep: int = 30) -> int:
        """
        Clean up old report directories to manage disk space.
        
        Args:
            days_to_keep (int): Number of days to keep reports (default: 30)
            
        Returns:
            int: Number of directories cleaned up
        """
        try:
            if not self.output_base_dir.exists():
                return 0
            
            cutoff_time = datetime.now().timestamp() - (days_to_keep * 24 * 60 * 60)
            cleaned_count = 0
            
            for item in self.output_base_dir.iterdir():
                if item.is_dir() and item.name.startswith('comparison_'):
                    if item.stat().st_mtime < cutoff_time:
                        # Remove old directory
                        import shutil
                        shutil.rmtree(item)
                        cleaned_count += 1
                        self.logger.info(f"Cleaned up old report directory: {item}")
            
            return cleaned_count
            
        except Exception as e:
            self.logger.error(f"Error during cleanup: {str(e)}")
            return 0