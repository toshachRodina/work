"""
Data Loader Module for Data Comparison Utility.

This module provides functionality to load data from various file formats
into pandas DataFrames for comparison processing.

Author: AI Assistant
Version: 1.0
"""

import pandas as pd
from pathlib import Path
from typing import Union
import logging


class UnsupportedFileTypeError(Exception):
    """Custom exception for unsupported file types."""
    pass


class DataLoadError(Exception):
    """Custom exception for data loading errors."""
    pass


def load_file(file_path: Union[str, Path]) -> pd.DataFrame:
    """
    Load data from a file into a pandas DataFrame.
    
    Supports CSV and Excel (.xlsx) file formats. The function automatically
    detects the file type based on the file extension and uses the appropriate
    pandas loading method.
    
    Args:
        file_path (Union[str, Path]): Path to the file to be loaded.
        
    Returns:
        pd.DataFrame: The loaded data as a pandas DataFrame.
        
    Raises:
        FileNotFoundError: If the specified file does not exist.
        UnsupportedFileTypeError: If the file extension is not supported.
        DataLoadError: If there's an error parsing the file content.
        
    Example:
        >>> df = load_file("data/source_data.csv")
        >>> print(df.shape)
        (1000, 5)
        
        >>> df = load_file("data/target_data.xlsx")
        >>> print(df.columns.tolist())
        ['ID', 'Name', 'Value', 'Date']
    """
    logger = logging.getLogger(__name__)
    
    # Convert to Path object for easier handling
    file_path = Path(file_path)
    
    # Check if file exists
    if not file_path.exists():
        error_msg = f"File not found: {file_path}"
        logger.error(error_msg)
        raise FileNotFoundError(error_msg)
    
    # Get file extension (lowercase for comparison)
    file_extension = file_path.suffix.lower()
    
    logger.info(f"Loading file: {file_path} (type: {file_extension})")
    
    try:
        if file_extension == '.csv':
            # Load CSV file with pandas
            df = pd.read_csv(
                file_path,
                encoding='utf-8-sig', #encoding='utf-8',
                # Handle various CSV formats
                sep=None,  # Auto-detect separator
                engine='python',  # More flexible parsing
                # Keep original data types where possible
                dtype=str,  # Load everything as string initially to preserve data
                na_filter=False  # Don't convert empty strings to NaN
            )
            logger.info(f"Successfully loaded CSV file with shape: {df.shape}")
            
        elif file_extension == '.xlsx':
            # Load Excel file with pandas
            df = pd.read_excel(
                file_path,
                engine='openpyxl',
                # Load the first sheet by default
                sheet_name=0,
                # Keep original data types where possible
                dtype=str,  # Load everything as string initially to preserve data
                na_filter=False  # Don't convert empty strings to NaN
            )
            logger.info(f"Successfully loaded Excel file with shape: {df.shape}")
            
        else:
            # Unsupported file type
            supported_types = ['.csv', '.xlsx']
            error_msg = f"Unsupported file type: {file_extension}. Supported types: {supported_types}"
            logger.error(error_msg)
            raise UnsupportedFileTypeError(error_msg)
        
        # Basic validation of loaded data
        if df.empty:
            logger.warning(f"Loaded file is empty: {file_path}")
        
        # Log column information
        logger.info(f"Columns found: {list(df.columns)}")
        
        return df
        
    except (pd.errors.EmptyDataError, pd.errors.ParserError) as e:
        error_msg = f"Error parsing file {file_path}: {str(e)}"
        logger.error(error_msg)
        raise DataLoadError(error_msg) from e
        
    except Exception as e:
        error_msg = f"Unexpected error loading file {file_path}: {str(e)}"
        logger.error(error_msg)
        raise DataLoadError(error_msg) from e


def validate_dataframe(df: pd.DataFrame, file_name: str = "Unknown") -> bool:
    """
    Validate a DataFrame for basic requirements.
    
    Performs basic validation checks on a loaded DataFrame to ensure
    it meets the minimum requirements for comparison processing.
    
    Args:
        df (pd.DataFrame): The DataFrame to validate.
        file_name (str): Name of the file for logging purposes.
        
    Returns:
        bool: True if validation passes, False otherwise.
        
    Raises:
        ValueError: If critical validation errors are found.
    """
    logger = logging.getLogger(__name__)
    
    # Check if DataFrame is empty
    if df.empty:
        logger.warning(f"DataFrame from {file_name} is empty")
        return False
    
    # Check for duplicate column names
    if df.columns.duplicated().any():
        duplicate_cols = df.columns[df.columns.duplicated()].tolist()
        error_msg = f"Duplicate column names found in {file_name}: {duplicate_cols}"
        logger.error(error_msg)
        raise ValueError(error_msg)
    
    # Check for completely empty columns
    empty_cols = df.columns[df.isnull().all()].tolist()
    if empty_cols:
        logger.warning(f"Empty columns found in {file_name}: {empty_cols}")
    
    logger.info(f"DataFrame validation passed for {file_name}")
    return True


def get_file_info(file_path: Union[str, Path]) -> dict:
    """
    Get basic information about a file without loading it completely.
    
    Provides metadata about a file including size, modification time,
    and basic structure information.
    
    Args:
        file_path (Union[str, Path]): Path to the file.
        
    Returns:
        dict: Dictionary containing file information.
        
    Example:
        >>> info = get_file_info("data.csv")
        >>> print(info['size_mb'])
        2.5
    """
    file_path = Path(file_path)
    
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    # Get file stats
    stat = file_path.stat()
    
    info = {
        'name': file_path.name,
        'path': str(file_path),
        'size_bytes': stat.st_size,
        'size_mb': round(stat.st_size / (1024 * 1024), 2),
        'modified': stat.st_mtime,
        'extension': file_path.suffix.lower()
    }
    
    return info