Excellent. This is the crucial next step. A well-defined modular plan is the blueprint for success, ensuring the agent builds a high-quality, maintainable, and robust application.

Here is the detailed modular plan. This plan is designed to be comprehensive enough for a GenAI agent to execute from end-to-end with minimal further human intervention.

***

## **Development Plan: Python Data Comparison Utility**

**Version:** 1.0
**Objective:** To provide a complete, modular development plan for a GenAI agent to build a Python-driven data comparison application. The final product must be of industry-leading quality, emphasizing modularity, clarity, maintainability, and robust error handling.

### **Part 1: Foundational Questions & Decisions**

Before a single line of code is written, the following design decisions must be confirmed. I have provided a recommended path based on best practices for this type of application.

1.  **Join Strategy for Comparison:**
    *   **Question:** When comparing the source and target datasets on their primary key(s), what type of join should be used?
    *   **Decision:** The comparison must be performed using a **full outer join**. This is the only method that guarantees all records from both the source and target are included, allowing us to accurately identify matched, mismatched, source-only, and target-only records in a single pass.

2.  **Handling Large Files:**
    *   **Question:** The initial specification does not mention file size limits. A naive approach of loading entire files into memory will fail for very large datasets. How should this be addressed?
    *   **Decision:** The initial build (Phase 1) will assume files can fit comfortably into memory using Pandas. However, the code structure, particularly in the `data_loader` and `comparison_engine` modules, should be designed with future extension in mind. Functions should be written in a way that they could later be adapted to process files in chunks. This is a crucial design consideration for a "lightweight yet robust" tool.

3.  **User Error Presentation:**
    *   **Question:** How should application errors (e.g., file not found, invalid data format, failed comparison) be communicated to the user?
    *   **Decision:** Errors will be handled gracefully. User-facing errors (e.g., "Invalid file selected") will be displayed in a modal pop-up dialog box within the GUI. Application/logic errors will be logged to a text file (`app.log`) and a user-friendly message like "An unexpected error occurred. Please check the log file for details" will be shown in the GUI status bar.

4.  **Deployment Target:**
    *   **Question:** How will the end-user run this application?
    *   **Decision:** The primary deliverable will be a well-structured Python project that can be run from the source (`python main.py`). Instructions will be included for using a tool like `PyInstaller` to package the application into a single executable for users who do not have a Python environment.

### **Part 2: Technology Stack**

This stack prioritizes stability and standard libraries to align with corporate environment constraints, while allowing for more advanced libraries if permitted.

| Component | Primary (Best-in-Breed) | Fallback (Standard/Lightweight) |
| :--- | :--- | :--- |
| **Data Handling** | `pandas` | `pandas` (This is non-negotiable for this task) |
| **Excel I/O** | `openpyxl` (Used by pandas) | `openpyxl` |
| **GUI Framework** | `PyQt6` or `PySide6` | `tkinter` (Bundled with Python) |
| **Packaging** | `PyInstaller` | `PyInstaller` |

**Agent Instruction:** Default to using the **Fallback** column to ensure maximum compatibility and lightweight performance. The code structure should not be so tightly coupled to the GUI framework that swapping `tkinter` for `PyQt6` later would require a full rewrite of the business logic.

### **Part 3: Project Structure (File Layout)**

The agent shall create the following directory and file structure. This enforces modularity and separation of concerns from the very beginning.

```
data_comparison_tool/
│
├── main.py                 # Application entry point
│
├── core/
│   ├── __init__.py
│   ├── comparison_engine.py  # All business logic for comparison
│   ├── data_loader.py        # Handles loading data from files
│   └── report_generator.py   # Handles creation of all output files
│
├── ui/
│   ├── __init__.py
│   └── main_window.py        # All GUI components and event handling
│
├── utils/
│   ├── __init__.py
│   └── config_manager.py     # Logic for saving and loading test configurations
│
└── requirements.txt        # Lists all project dependencies
└── README.md               # Project description and usage instructions
```

### **Part 4: Detailed Module Specifications**

The agent is to build the application by implementing the following modules in the specified order.

---

#### **Module 1: `utils/config_manager.py`**

*   **Purpose:** To handle the saving and loading of user-defined comparison settings (FR-008). This isolates configuration management from the core logic and UI.
*   **Class:** `ConfigManager`
*   **Methods:**
    *   `save_config(config_data: dict, file_path: str)`:
        *   Accepts a dictionary containing the configuration and a file path.
        *   The `config_data` dictionary should store: source file path, target file path, column mappings, primary key columns, and all conformance/precision rules.
        *   Serializes the dictionary to a JSON file at the given `file_path`.
        *   Implement robust `try...except` blocks for file I/O errors.
    *   `load_config(file_path: str) -> dict`:
        *   Accepts a file path to a JSON configuration file.
        *   Reads and deserializes the JSON file into a Python dictionary.
        *   Returns the dictionary.
        *   Implement robust `try...except` blocks for file I/O errors and JSON parsing errors.
*   **Coding Standards:**
    *   Include detailed docstrings (Google Style) for the class and all methods.
    *   Use type hinting for all method arguments and return values.

---

#### **Module 2: `core/data_loader.py`**

*   **Purpose:** To abstract the file loading process. This module's only job is to take a file path and return a clean Pandas DataFrame.
*   **Functions:**
    *   `load_file(file_path: str) -> pd.DataFrame`:
        *   Accepts a file path string.
        *   Inspect the file extension (`.csv`, `.xlsx`).
        *   If `.csv`, use `pd.read_csv()`.
        *   If `.xlsx`, use `pd.read_excel()`.
        *   Raise a custom exception (e.g., `UnsupportedFileTypeError`) if the extension is not supported.
        *   Raise a `FileNotFoundError` if the path is invalid.
        *   Return a Pandas DataFrame.
        *   Wrap the pandas calls in `try...except` blocks to catch potential parsing errors.
*   **Coding Standards:**
    *   Docstrings and type hinting for the function.
    *   No business logic here; this module *only* reads data.

---

#### **Module 3: `core/comparison_engine.py`**

*   **Purpose:** This is the heart of the application. It contains all the business logic for data transformation and comparison, completely independent of the UI.
*   **Class:** `ComparisonEngine`
*   **Methods:**
    *   `__init__(self, source_df: pd.DataFrame, target_df: pd.DataFrame, config: dict)`:
        *   Stores the source/target DataFrames and the configuration dictionary (which contains mappings, keys, and rules).
    *   `_apply_conformance_rules(self) -> tuple[pd.DataFrame, pd.DataFrame]`:
        *   A private helper method.
        *   Creates copies of the source and target DataFrames to avoid modifying the originals.
        *   Iterates through the column mappings in the `config` dictionary.
        *   For each mapped pair, apply the specified rules (uppercase, lowercase, trim whitespace, numeric precision/rounding).
        *   Returns the conformed source and target DataFrames.
    *   `run_comparison(self) -> dict`:
        *   This is the main public method for this class.
        *   **Step 1:** Call `_apply_conformance_rules()` to get the cleaned data.
        *   **Step 2:** Perform a full outer merge on the conformed DataFrames using the primary key(s) specified in the `config`. Use `indicator=True` in the merge.
        *   **Step 3:** Analyse the merge result's `_merge` column to classify rows:
            *   `both`: Potentially matched or mismatched.
            *   `left_only`: Source only.
            *   `right_only`: Target only.
        *   **Step 4:** For the `both` population, iterate through the mapped column pairs to find mismatches. A row is a mismatch if any of the compared column pairs have different values.
        *   **Step 5:** Create the final result DataFrames: `matched_df`, `mismatched_df`, `source_only_df`, `target_only_df`.
        *   **Step 6:** Generate a summary dictionary containing counts for each category.
        *   **Step 7:** Return a results dictionary containing the summary stats and the result DataFrames. Example: `{'summary': {...}, 'mismatches': mismatched_df, ...}`.
*   **Coding Standards:**
    *   Extensive comments explaining the logic, especially the merge and classification steps.
    *   Docstrings and type hinting for all methods.
    *   Purely procedural code. No UI or file I/O calls.

---

#### **Module 4: `core/report_generator.py`**

*   **Purpose:** To generate all output assets based on the results from the `ComparisonEngine`. This separates reporting from analysis.
*   **Class:** `ReportGenerator`
*   **Methods:**
    *   `__init__(self, results: dict)`:
        *   Stores the results dictionary received from the `ComparisonEngine`.
    *   `generate_reports(self, output_dir: str)`:
        *   Creates a unique, timestamped sub-directory within the `output_dir`.
        *   **Summary Report (OUT-003):** Writes the summary statistics from `results['summary']` to `summary.txt`.
        *   **Mismatch Report (OUT-002):** Transforms the `results['mismatches']` DataFrame into the specified format (PrimaryKey, ColumnName, SourceValue, TargetValue) and saves it as `mismatches.csv`.
        *   **Orphan Reports (OUT-004):** Saves the `results['source_only']` and `results['target_only']` DataFrames to `source_only.csv` and `target_only.csv` respectively.
        *   All file writing operations must be wrapped in `try...except` blocks.
*   **Coding Standards:**
    *   Docstrings and type hinting.
    *   Clean and readable file generation logic.

---

#### **Module 5: `ui/main_window.py`**

*   **Purpose:** To create the entire GUI and handle user interactions. This module acts as the "Controller" that orchestrates the backend modules.
*   **Technology:** Implement using `tkinter`.
*   **Class:** `ApplicationUI`
*   **Methods:**
    *   `__init__(self, root)`:
        *   Sets up the main application window (`root`).
        *   Calls helper methods to create each UI panel (file selection, column mapping, etc.).
    *   `_create_file_selection_panel(self)`:
        *   Creates labels, entry widgets, and "Browse" buttons for source and target files.
        *   The "Browse" button callbacks will open a file dialog and populate the entry widgets.
    *   `_create_column_mapping_panel(self)`:
        *   This is the most complex UI component. Use `Listbox` widgets for source and target columns.
        *   Provide buttons to map selected columns, set as primary key, and unmap.
        *   When a column pair is mapped, display it in a central `Treeview` or `Listbox` widget, which also provides entry points for setting conformance/precision rules.
    *   `_create_execution_panel(self)`:
        *   Creates the "Run Compare" button and a status bar/log text widget.
    *   `_run_comparison_callback(self)`:
        *   This is the event handler for the "Run Compare" button.
        *   **Orchestration Logic:**
            1.  Disable the "Run Compare" button to prevent multiple clicks.
            2.  Clear the status bar.
            3.  Gather all settings from the UI into a `config` dictionary.
            4.  **Crucially, run the comparison in a separate thread (`threading` module) to prevent the GUI from freezing.**
            5.  The worker thread will:
                a. Call `data_loader.load_file()` for both files.
                b. Instantiate `ComparisonEngine` with the data and config.
                c. Call `engine.run_comparison()`.
                d. Instantiate `ReportGenerator` with the results.
                e. Call `generator.generate_reports()`.
                f. Update the GUI with the results (e.g., post a "done" event).
            6.  The main GUI thread will listen for the completion event and update the status bar with the summary and re-enable the button.
            7.  Display any errors from the worker thread in a pop-up dialog.
*   **Coding Standards:**
    *   Separate methods for creating logical UI blocks.
    *   Keep UI code separate from business logic. This method should only call the other modules, not replicate their logic.

---

#### **Module 6: `main.py`**

*   **Purpose:** The main entry point of the application.
*   **Logic:**
    *   Import the GUI class from `ui.main_window` and `tkinter`.
    *   Create the root `tkinter` window.
    *   Instantiate the `ApplicationUI` class.
    *   Start the `tkinter` main loop.
    *   Keep this file as simple as possible.

***

This detailed, modular plan provides the GenAI agent with a clear, step-by-step blueprint. It emphasizes a clean architecture, robust error handling, and high-quality coding standards, ensuring the final product is not only functional but also maintainable and professional.