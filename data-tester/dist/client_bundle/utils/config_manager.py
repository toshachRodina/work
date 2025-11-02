"""
Configuration Manager for Data Comparison Utility.

This module handles saving and loading of user-defined comparison settings,
allowing users to reuse configurations for repeated testing scenarios.

Author: AI Assistant
Version: 1.0
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, Union
from datetime import datetime


class ConfigurationError(Exception):
    """Custom exception for configuration-related errors."""
    pass


class ConfigManager:
    """
    Manages configuration data for data comparison operations.
    
    This class provides functionality to save and load comparison configurations
    including file paths, column mappings, primary keys, and conformance rules.
    """
    
    def __init__(self):
        """Initialize the ConfigManager."""
        self.logger = logging.getLogger(__name__)
    
    def save_config(self, config_data: Dict[str, Any], file_path: Union[str, Path]) -> bool:
        """
        Save configuration data to a JSON file.
        
        Serializes the configuration dictionary to a JSON file with proper
        error handling and validation.
        
        Args:
            config_data (Dict[str, Any]): Dictionary containing configuration data.
                Expected keys:
                - source_file_path: Path to source file
                - target_file_path: Path to target file
                - column_mappings: List of column mapping dictionaries
                - primary_key_columns: List of primary key column names
                - conformance_rules: Dictionary of conformance rules per column
                - precision_rules: Dictionary of numeric precision rules per column
            file_path (Union[str, Path]): Path where the configuration should be saved.
            
        Returns:
            bool: True if save was successful, False otherwise.
            
        Raises:
            ConfigurationError: If there's an error saving the configuration.
            
        Example:
            >>> config = {
            ...     'source_file_path': 'data/source.csv',
            ...     'target_file_path': 'data/target.csv',
            ...     'column_mappings': [{'source': 'ID', 'target': 'id'}],
            ...     'primary_key_columns': ['ID'],
            ...     'conformance_rules': {'name': ['uppercase', 'trim']},
            ...     'precision_rules': {'amount': 2}
            ... }
            >>> manager = ConfigManager()
            >>> manager.save_config(config, 'my_comparison.json')
            True
        """
        try:
            file_path = Path(file_path)
            
            # Validate configuration data
            self._validate_config_data(config_data)
            
            # Add metadata to configuration
            config_with_metadata = {
                'metadata': {
                    'created_at': datetime.now().isoformat(),
                    'version': '1.0',
                    'application': 'Data Comparison Utility'
                },
                'configuration': config_data
            }
            
            # Ensure parent directory exists
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write configuration to file
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(config_with_metadata, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Configuration saved successfully to: {file_path}")
            return True
            
        except (IOError, OSError) as e:
            error_msg = f"Error writing configuration file {file_path}: {str(e)}"
            self.logger.error(error_msg)
            raise ConfigurationError(error_msg) from e
            
        except json.JSONEncodeError as e:
            error_msg = f"Error serializing configuration data: {str(e)}"
            self.logger.error(error_msg)
            raise ConfigurationError(error_msg) from e
            
        except Exception as e:
            error_msg = f"Unexpected error saving configuration: {str(e)}"
            self.logger.error(error_msg)
            raise ConfigurationError(error_msg) from e
    
    def load_config(self, file_path: Union[str, Path]) -> Dict[str, Any]:
        """
        Load configuration data from a JSON file.
        
        Reads and deserializes a JSON configuration file into a Python dictionary
        with proper error handling and validation.
        
        Args:
            file_path (Union[str, Path]): Path to the configuration file.
            
        Returns:
            Dict[str, Any]: Dictionary containing the configuration data.
            
        Raises:
            FileNotFoundError: If the configuration file doesn't exist.
            ConfigurationError: If there's an error loading or parsing the configuration.
            
        Example:
            >>> manager = ConfigManager()
            >>> config = manager.load_config('my_comparison.json')
            >>> print(config['source_file_path'])
            'data/source.csv'
        """
        try:
            file_path = Path(file_path)
            
            # Check if file exists
            if not file_path.exists():
                error_msg = f"Configuration file not found: {file_path}"
                self.logger.error(error_msg)
                raise FileNotFoundError(error_msg)
            
            # Read and parse configuration file
            with open(file_path, 'r', encoding='utf-8') as f:
                config_with_metadata = json.load(f)
            
            # Extract configuration data (handle both old and new formats)
            if 'configuration' in config_with_metadata:
                config_data = config_with_metadata['configuration']
                metadata = config_with_metadata.get('metadata', {})
                self.logger.info(f"Loaded configuration created at: {metadata.get('created_at', 'Unknown')}")
            else:
                # Legacy format - entire file is configuration
                config_data = config_with_metadata
                self.logger.warning("Loaded legacy configuration format")
            
            # Validate loaded configuration
            self._validate_config_data(config_data)
            
            self.logger.info(f"Configuration loaded successfully from: {file_path}")
            return config_data
            
        except FileNotFoundError:
            raise  # Re-raise FileNotFoundError as-is
            
        except json.JSONDecodeError as e:
            error_msg = f"Error parsing configuration file {file_path}: {str(e)}"
            self.logger.error(error_msg)
            raise ConfigurationError(error_msg) from e
            
        except (IOError, OSError) as e:
            error_msg = f"Error reading configuration file {file_path}: {str(e)}"
            self.logger.error(error_msg)
            raise ConfigurationError(error_msg) from e
            
        except Exception as e:
            error_msg = f"Unexpected error loading configuration: {str(e)}"
            self.logger.error(error_msg)
            raise ConfigurationError(error_msg) from e
    
    def _validate_config_data(self, config_data: Dict[str, Any]) -> None:
        """
        Validate configuration data structure.
        
        Ensures that the configuration data contains all required fields
        and has the correct data types.
        
        Args:
            config_data (Dict[str, Any]): Configuration data to validate.
            
        Raises:
            ConfigurationError: If validation fails.
        """
        required_fields = [
            'source_file_path',
            'target_file_path',
            'column_mappings',
            'primary_key_columns'
        ]
        
        # Check for required fields
        for field in required_fields:
            if field not in config_data:
                raise ConfigurationError(f"Missing required configuration field: {field}")
        
        # Validate data types
        if not isinstance(config_data['column_mappings'], list):
            raise ConfigurationError("column_mappings must be a list")
        
        if not isinstance(config_data['primary_key_columns'], list):
            raise ConfigurationError("primary_key_columns must be a list")
        
        # Validate column mappings structure
        for i, mapping in enumerate(config_data['column_mappings']):
            if not isinstance(mapping, dict):
                raise ConfigurationError(f"Column mapping {i} must be a dictionary")
            
            if 'source' not in mapping or 'target' not in mapping:
                raise ConfigurationError(f"Column mapping {i} must have 'source' and 'target' keys")
        
        self.logger.debug("Configuration data validation passed")
    
    def create_default_config(self) -> Dict[str, Any]:
        """
        Create a default configuration template.
        
        Returns:
            Dict[str, Any]: Default configuration structure.
        """
        return {
            'source_file_path': '',
            'target_file_path': '',
            'column_mappings': [],
            'primary_key_columns': [],
            'conformance_rules': {},
            'precision_rules': {},
            'comparison_settings': {
                'ignore_case': False,
                'trim_whitespace': False,
                'ignore_empty_strings': False
            }
        }
    
    def get_recent_configs(self, config_dir: Union[str, Path], limit: int = 10) -> list:
        """
        Get a list of recent configuration files.
        
        Args:
            config_dir (Union[str, Path]): Directory to search for configuration files.
            limit (int): Maximum number of files to return.
            
        Returns:
            list: List of configuration file paths, sorted by modification time (newest first).
        """
        try:
            config_dir = Path(config_dir)
            
            if not config_dir.exists():
                return []
            
            # Find all JSON files in the directory
            config_files = list(config_dir.glob('*.json'))
            
            # Sort by modification time (newest first)
            config_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            
            # Return limited list
            return [str(f) for f in config_files[:limit]]
            
        except Exception as e:
            self.logger.error(f"Error getting recent configurations: {str(e)}")
            return []