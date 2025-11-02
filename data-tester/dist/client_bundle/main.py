#!/usr/bin/env python3
"""
Data Comparison Utility - Main Entry Point

This is the main entry point for the Data Comparison Utility application.
It initializes logging, creates the GUI, and handles application lifecycle.

Author: AI Assistant
Version: 1.0
"""

import sys
import logging
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

# Add the project root to Python path for imports
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def setup_logging():
    """
    Configure logging for the application.
    
    Sets up both file and console logging with appropriate levels
    and formatting for debugging and user feedback.
    """
    # Create logs directory if it doesn't exist
    logs_dir = project_root / "logs"
    logs_dir.mkdir(exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(logs_dir / "data_comparison.log"),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # Set specific log levels for different modules
    logging.getLogger('pandas').setLevel(logging.WARNING)
    logging.getLogger('openpyxl').setLevel(logging.WARNING)


def check_dependencies():
    """
    Check if all required dependencies are available.
    
    Returns:
        bool: True if all dependencies are available, False otherwise
    """
    required_modules = [
        'pandas',
        'openpyxl',
        'tkinter'
    ]
    
    missing_modules = []
    
    for module in required_modules:
        try:
            __import__(module)
        except ImportError:
            missing_modules.append(module)
    
    if missing_modules:
        error_msg = f"Missing required modules: {', '.join(missing_modules)}\n\n"
        error_msg += "Please install them using:\n"
        error_msg += f"pip install {' '.join(missing_modules)}"
        print(error_msg)
        
        # Try to show GUI error if tkinter is available
        try:
            root = tk.Tk()
            root.withdraw()  # Hide the main window
            messagebox.showerror("Missing Dependencies", error_msg)
            root.destroy()
        except:
            pass  # If tkinter is not available, we already printed the error
        
        return False
    
    return True


def main():
    """
    Main application entry point.
    
    Initializes the application, sets up logging, creates the GUI,
    and starts the main event loop.
    """
    try:
        # Check dependencies first
        if not check_dependencies():
            sys.exit(1)
        
        # Setup logging
        setup_logging()
        logger = logging.getLogger(__name__)
        logger.info("Starting Data Comparison Utility v1.0")
        
        # Import and create the main application
        from ui.main_window import create_application
        app, root = create_application()
        
        # Start the GUI event loop
        logger.info("Starting GUI event loop")
        root.mainloop()
        
        logger.info("Application closed normally")
        
    except ImportError as e:
        error_msg = f"Failed to import required modules: {str(e)}\n\nPlease ensure all dependencies are installed:\npip install -r requirements.txt"
        print(error_msg)
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Import Error", error_msg)
            root.destroy()
        except:
            pass
        sys.exit(1)
        
    except Exception as e:
        error_msg = f"Fatal error starting application: {str(e)}"
        print(error_msg)
        logger = logging.getLogger(__name__)
        logger.error(error_msg, exc_info=True)
        
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Fatal Error", error_msg)
            root.destroy()
        except:
            pass
        sys.exit(1)


if __name__ == "__main__":
    main()