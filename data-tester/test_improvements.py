#!/usr/bin/env python3
"""
Quick test script to validate the improvements made to the Data Tester application.
This script tests the key components without launching the full GUI.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all imports work correctly."""
    try:
        from ui.main_window import ApplicationUI, create_application
        from ui.modern_styles import ModernERPStyler
        print("✓ All imports successful")
        return True
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False

def test_style_creation():
    """Test that the modern styles can be created."""
    try:
        from ui.modern_styles import ModernERPStyler
        import tkinter as tk
        
        # Create a temporary root window
        root = tk.Tk()
        root.withdraw()  # Hide the window
        
        # Test style creation (styles are applied in __init__)
        styler = ModernERPStyler(root)
        
        # Clean up
        root.destroy()
        print("✓ Style creation successful")
        return True
    except Exception as e:
        print(f"✗ Style creation error: {e}")
        return False

def test_application_creation():
    """Test that the application can be created without errors."""
    try:
        from ui.main_window import create_application
        import tkinter as tk
        
        # Create application
        app, root = create_application()
        
        # Test that key attributes exist
        assert hasattr(app, 'source_path_var'), "Missing source_path_var"
        assert hasattr(app, 'target_path_var'), "Missing target_path_var"
        assert hasattr(app, 'source_status_label'), "Missing source_status_label"
        assert hasattr(app, 'target_status_label'), "Missing target_status_label"
        
        # Clean up
        root.destroy()
        print("✓ Application creation successful")
        return True
    except Exception as e:
        print(f"✗ Application creation error: {e}")
        return False

def main():
    """Run all tests."""
    print("Testing Data Tester improvements...")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_style_creation,
        test_application_creation
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"Tests passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed! The improvements are working correctly.")
        return True
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)