Of course. As a seasoned data tester with over two decades of experience, I understand the critical need for a reliable, straightforward, and robust tool for data comparison, especially in the context of platform migrations. The following specification document outlines the requirements for a Python-driven data testing application designed for this purpose. This document is intended to be used by a development agent to build the application.

***

## **Specification Document: Python Data Comparison Utility**

**Version:** 1.0

**Date:** October 30, 2025

**Author:** Gemini, Seasoned Data Tester

### **1. Introduction**

#### **1.1 Purpose**
This document specifies the requirements for a Python-driven data comparison utility. The primary goal of this application is to provide a simple yet powerful tool for data testers and analysts to compare two data extracts (source and target) and identify discrepancies. The tool will streamline the data validation process during projects like data migrations or the implementation of new data platforms.

#### **1.2 Intended Audience**
This document is intended for the AI or human development agent tasked with building the application. It will also serve as a reference for project managers and data testers involved in the project.

#### **1.3 Product Scope**
The application will be a standalone desktop utility with a graphical user interface (GUI). It will allow users to load two files, configure comparison parameters, execute the comparison, and review the results through generated reports. The initial focus is on comparing structured data from flat files like CSV and Excel.

---

### **2. Overall Description**

#### **2.1 User Needs**
Data testers need an efficient way to validate data between a source system and a new data platform. This involves:
*   Comparing large datasets that are difficult to manage in tools like Microsoft Excel.
*   Flexibility to handle columns that may have different names but contain the same data.
*   The ability to apply simple data transformations (conforming) to create a like-for-like comparison.
*   Control over the precision of numerical data to avoid false negatives due to floating-point differences.
*   Clear and concise output that pinpoints data mismatches and provides a high-level summary of the comparison.

#### **2.2 Assumptions and Dependencies**
*   The application will be developed using Python.
*   Users will have Python and the necessary libraries installed on their local machines.
*   The input files will be in a structured format (e.g., CSV, Excel).
*   The initial version will be a desktop application and will not require external database connections.

---

### **3. Functional Requirements**

#### **3.1 File Input**
*   **FR-001:** The application shall provide an interface for the user to select two files for comparison. These will be designated as "Source File" and "Target File".
*   **FR-002:** The application must support at least the following file formats:
    *   Comma-Separated Values (.csv)
    *   Microsoft Excel (.xlsx)
*   **FR-003:** Upon file selection, the application shall read the header row of each file to identify the column names.

#### **3.2 Column Analysis and Mapping**
*   **FR-004:** The application shall display the column names from the source and target files in the GUI.
*   **FR-005:** The user must be able to select which columns to include in the comparison. By default, all columns with matching names should be selected.
*   **FR-006:** The user must be able to map a column from the source file to a corresponding column in the target file, even if the names are different. A two-panel (source/target) interface is recommended for this.
*   **FR-007:** The user must be able to designate one or more mapped column pairs as the primary key for joining the two datasets. This key will be used to match rows between the source and target files.
*   **FR-008:** The user shall be able to save and load comparison configurations (file paths, column mappings, and rules) to reuse for repeated tests.

#### **3.3 Data Conformance Rules**
*   **FR-009:** For each mapped column pair, the user shall be able to apply one or more "conformance" rules that will be executed in memory before the comparison.
*   **FR-010:** The application must provide at least the following conformance rules for string/text data:
    *   Convert to uppercase.
    *   Convert to lowercase.
    *   Trim leading and trailing whitespace.
*   **FR-011:** The application should allow for basic data type casting, such as converting a text column to a numeric type, where possible.

#### **3.4 Precision for Numeric Fields**
*   **FR-012:** For each mapped column pair identified as numeric, the user shall be able to specify a numeric precision (number of decimal places) for the comparison.
*   **FR-013:** The application will round the numeric values in both source and target columns to the specified decimal place in memory before comparison. This will help avoid mismatches due to floating-point arithmetic differences between systems.

#### **3.5 Comparison Execution**
*   **FR-014:** The application shall have a "Run Compare" button to initiate the comparison process.
*   **FR-015:** The comparison logic will perform the following steps:
    1.  Load the source and target files into data structures (e.g., Pandas DataFrames).
    2.  Apply the user-defined conformance and precision rules to the selected columns.
    3.  Join the source and target datasets using the designated primary key(s).
    4.  Identify four distinct populations:
        *   **Matched Records:** Rows with the same primary key and identical values in all compared columns.
        *   **Mismatched Records:** Rows with the same primary key but different values in at least one compared column.
        *   **Source Only (Orphans):** Rows with a primary key that exists in the source file but not the target.
        *   **Target Only (Orphans):** Rows with a primary key that exists in the target file but not the source.
*   **FR-016:** The application shall display a progress indicator during the comparison process.

---

### **4. User Interface (GUI) Requirements**

*   **GUI-001:** The application should have a single main window, possibly with tabs or sequential panels, to guide the user through the process.
*   **GUI-002:** **File Selection Panel:** Two "Browse" buttons to open a native file dialog for selecting the source and target files.
*   **GUI-003:** **Column Configuration Panel:**
    *   A two-list display showing columns from the source and target files.
    *   A mechanism (e.g., drag-and-drop, or selection with an "Map" button) to pair columns.
    *   Checkboxes next to each column or pair to include them in the comparison and to mark them as part of the primary key.
    *   An options area for each mapped pair to apply conformance and precision rules.
*   **GUI-004:** **Execution & Status Area:**
    *   A prominent "Run Compare" button.
    *   A status bar or log window to show the progress of the comparison and display any errors.
*   **GUI-005:** **Results Display:** After the comparison, the summary results should be displayed directly in the GUI, with buttons to open the generated output files.

---

### **5. Output Assets**

*   **OUT-001:** The application must generate all output files into a timestamped folder to avoid overwriting previous results.
*   **OUT-002:** **Mismatch Report:**
    *   **Format:** CSV or Excel.
    *   **Content:** This report will list all mismatched records. Each row in the report will represent a single column mismatch for a given primary key. The columns should be:
        *   `PrimaryKey` (concatenation of key columns)
        *   `ColumnName`
        *   `SourceValue`
        *   `TargetValue`
*   **OUT-003:** **Summary Report:**
    *   **Format:** A simple text file (.txt) or CSV (.csv).
    *   **Content:** This file will provide high-level statistics of the comparison:
        *   Source File Path
        *   Target File Path
        *   Total Rows in Source: [Number]
        *   Total Rows in Target: [Number]
        *   Number of Matched Records: [Number]
        *   Number of Mismatched Records: [Number]
        *   Number of Records in Source Only: [Number]
        *   Number of Records in Target Only: [Number]
*   **OUT-004:** **Orphan Reports:**
    *   Two separate files (CSV or Excel), one for "Source Only" records and one for "Target Only" records. These files will contain the full row data for the respective orphan records.

---

### **6. Technical Stack Recommendations**

To facilitate development, the following Python libraries are recommended:

*   **Core Data Handling and Comparison:**
    *   **Pandas:** For reading CSV/Excel files and performing the core data manipulation and comparison logic. The `pandas.DataFrame.compare()` method could be particularly useful for identifying differences.
    *   **DataCompy:** This library is specifically designed for comparing two Pandas DataFrames and provides detailed reports, which could significantly accelerate development.
*   **Graphical User Interface (GUI):**
    *   **Streamlit:** Excellent for rapidly developing data-centric applications with a simple and intuitive interface.
    *   **Tkinter:** Bundled with Python, making it a lightweight and accessible choice for basic GUI development.
    *   **PyQt / PySide:** For a more feature-rich and professional-looking application.
*   **Excel File Handling:**
    *   **openpyxl** or **XlsxWriter:** Often used in conjunction with Pandas for more advanced Excel operations if needed.