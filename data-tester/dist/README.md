# Data Comparison Utility

A professional Python desktop application for comparing data between source and target systems. Designed specifically for data testers and analysts working on data migrations, platform implementations, and data validation projects.

## Features

- **File Format Support**: CSV and Excel (.xlsx) files
- **Flexible Column Mapping**: Map columns with different names between source and target
- **Data Conformance Rules**: Apply transformations (uppercase, lowercase, trim whitespace)
- **Numeric Precision Control**: Handle floating-point differences with configurable precision
- **Comprehensive Reporting**: Generate detailed mismatch, summary, and orphan reports
- **Configuration Management**: Save and load comparison configurations for reuse
- **Modern GUI**: Clean, intuitive interface built with tkinter
- **Professional Output**: Timestamped reports in organized folders

## Installation

### Prerequisites
- Python 3.8 or higher
- Windows 11 (tested), but should work on macOS and Linux

### Setup
1. Clone or download this repository
2. Navigate to the project directory
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Running the Application
```bash
python main.py
```

### Basic Workflow
1. **Select Files**: Choose your source and target data files
2. **Map Columns**: Define which columns to compare and set primary keys
3. **Configure Rules**: Apply data transformations and set numeric precision
4. **Run Comparison**: Execute the comparison and review results
5. **Export Reports**: Access detailed reports in timestamped output folders

### Output Files
- `summary_report.txt`: High-level comparison statistics and column-level analysis
- `mismatch_report.xlsx` (or `.csv`): Detailed record of all mismatched fields
- `source_orphans.csv` (or `.xlsx`): Records only present in the source dataset
- `target_orphans.csv` (or `.xlsx`): Records only present in the target dataset
- `matched_records.xlsx` (optional): Records that matched under current rules
- `comparison_metadata.json`: Run metadata, selected mappings, and configuration snapshot

## Architecture

The application follows a modular architecture with clear separation of concerns:

- `main.py`: Application entry point
- `core/`: Business logic modules
  - `data_loader.py`: File loading functionality
  - `comparison_engine.py`: Data comparison algorithms
  - `report_generator.py`: Output generation
- `ui/`: User interface components
  - `main_window.py`: Main GUI application
- `utils/`: Utility functions
  - `config_manager.py`: Configuration management

## Documentation

- Overview & Results: `docs/OverviewAndResults.md`
- User Guide: `docs/UserGuide.md`
- Data Quality Assessment: `docs/QualityAssessment.md`

## Client Bundle

Generate a minimal source bundle for client distribution (includes sample data).

- Build: `python scripts/make_client_bundle.py`
- Output: `dist/client_bundle/` and `dist/client_bundle_v<version>.zip` (e.g., `client_bundle_v1.0.0.zip`)
- Install: in `client_bundle`, create a venv and run `pip install -r requirements.txt`
- Run: `python main.py`

Notes:
- `sample_data/` is included for testing.
- The bundle uses the full `requirements.txt` for dependencies.

## Creating an Executable

To package the application as a standalone executable:

```bash
pyinstaller --onefile --windowed --name "DataComparisonTool" main.py
```

The executable will be created in the `dist/` folder and can be run on any Windows machine without Python installed.

## License

This project is provided as-is for educational and professional use.

## Support

For issues or questions, please check the application log file (`app.log`) for detailed error information.