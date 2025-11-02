# Data Tester - Client Bundle

This bundle contains just the files required to run the Data Tester application.

## Prerequisites
- Windows 11
- Python 3.11+ installed and on PATH

## Setup
1. Open PowerShell in this folder.
2. Create and activate a virtual environment:

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. Install dependencies (full):

   ```powershell
   pip install -r requirements.txt
   ```

## Run
```powershell
python main.py
```

The application will create `logs/` and `output/` folders as needed.
