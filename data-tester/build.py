"""
Build Script for Data Comparison Utility

This script automates the process of building a standalone executable
using PyInstaller with proper configuration and cleanup.

Usage:
    python build.py [--clean] [--debug]
    
Options:
    --clean: Clean build directories before building
    --debug: Build with debug console enabled
"""

import sys
import subprocess
import shutil
import argparse
from pathlib import Path

def clean_build_directories():
    """
    Clean up build and distribution directories.
    
    Removes build/, dist/, and __pycache__ directories to ensure
    a clean build environment.
    """
    project_root = Path(__file__).parent
    
    directories_to_clean = [
        project_root / "build",
        project_root / "dist",
        project_root / "__pycache__"
    ]
    
    for directory in directories_to_clean:
        if directory.exists():
            print(f"Cleaning {directory}...")
            shutil.rmtree(directory)
    
    # Clean __pycache__ directories recursively
    for pycache_dir in project_root.rglob("__pycache__"):
        if pycache_dir.exists():
            print(f"Cleaning {pycache_dir}...")
            shutil.rmtree(pycache_dir)


def check_dependencies():
    """
    Check if required build dependencies are installed.
    
    Returns:
        bool: True if all dependencies are available, False otherwise
    """
    required_packages = [
        'pandas',
        'openpyxl'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    # Check PyInstaller separately using subprocess
    try:
        result = subprocess.run(["pyinstaller", "--version"], 
                              capture_output=True, text=True, check=True)
        print(f"PyInstaller version: {result.stdout.strip()}")
    except (subprocess.CalledProcessError, FileNotFoundError):
        missing_packages.append('pyinstaller')
    
    if missing_packages:
        print(f"Error: Missing required packages: {', '.join(missing_packages)}")
        print("Please install them using:")
        print(f"pip install {' '.join(missing_packages)}")
        return False
    
    return True


def build_application(debug=False):
    """
    Build the application using PyInstaller.
    
    Args:
        debug (bool): Whether to build with debug console enabled
        
    Returns:
        bool: True if build was successful, False otherwise
    """
    project_root = Path(__file__).parent
    spec_file = project_root / "build_config.spec"
    
    if not spec_file.exists():
        print(f"Error: Spec file not found: {spec_file}")
        return False
    
    # Prepare PyInstaller command
    cmd = [
        "pyinstaller",
        "--clean",
        "--noconfirm",
        str(spec_file)
    ]
    
    if debug:
        # Modify the spec file temporarily for debug build
        print("Building with debug console enabled...")
        # For debug builds, you might want to modify the spec file
        # or add additional flags here
    
    print("Starting PyInstaller build...")
    print(f"Command: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, cwd=project_root, check=True, 
                              capture_output=True, text=True)
        print("Build completed successfully!")
        print(result.stdout)
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"Build failed with error code {e.returncode}")
        print("STDOUT:", e.stdout)
        print("STDERR:", e.stderr)
        return False
    except Exception as e:
        print(f"Unexpected error during build: {e}")
        return False


def post_build_tasks():
    """
    Perform post-build tasks like copying additional files.
    """
    project_root = Path(__file__).parent
    dist_dir = project_root / "dist"
    
    if not dist_dir.exists():
        print("Warning: Distribution directory not found")
        return
    
    # Copy README and other important files to dist directory
    files_to_copy = [
        "README.md",
        "requirements.txt"
    ]
    
    for file_name in files_to_copy:
        source_file = project_root / file_name
        if source_file.exists():
            dest_file = dist_dir / file_name
            shutil.copy2(source_file, dest_file)
            print(f"Copied {file_name} to distribution directory")


def main():
    """
    Main build function with command line argument parsing.
    """
    parser = argparse.ArgumentParser(
        description="Build Data Comparison Utility executable"
    )
    parser.add_argument(
        "--clean", 
        action="store_true", 
        help="Clean build directories before building"
    )
    parser.add_argument(
        "--debug", 
        action="store_true", 
        help="Build with debug console enabled"
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Data Comparison Utility - Build Script")
    print("=" * 60)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Clean if requested
    if args.clean:
        clean_build_directories()
    
    # Build the application
    if build_application(debug=args.debug):
        post_build_tasks()
        print("\n" + "=" * 60)
        print("Build completed successfully!")
        print("Executable can be found in the 'dist' directory")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("Build failed!")
        print("=" * 60)
        sys.exit(1)


if __name__ == "__main__":
    main()