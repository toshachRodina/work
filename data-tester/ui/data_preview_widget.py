"""
Data Preview Widget for Data Comparison Utility.

This module provides a professional-grade data preview widget with real-time
capabilities, interactive filtering, and comprehensive data profiling display.
Follows UI/UX patterns from enterprise tools like Tableau, Power BI, and Databricks.

Features:
- Real-time data preview with sampling controls
- Interactive filtering and search
- Column profiling with quality indicators
- Professional styling with modern UI elements
- Responsive layout with scrollable content
- Export capabilities for preview data

Author: AI Assistant
Version: 1.0
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
from typing import Dict, List, Any, Optional, Callable
from pathlib import Path
import threading
import logging
from datetime import datetime

from core.data_preview import DataPreviewEngine, ColumnProfile, DataType, DataPreviewError


class DataPreviewWidget(ttk.Frame):
    """
    Professional data preview widget with enterprise-grade functionality.
    
    Provides real-time data preview, profiling, and quality assessment
    with an intuitive and modern user interface.
    """
    
    def __init__(self, parent, **kwargs):
        """
        Initialize the data preview widget.
        
        Args:
            parent: Parent tkinter widget
            **kwargs: Additional arguments passed to ttk.Frame
        """
        super().__init__(parent, **kwargs)
        
        self.logger = logging.getLogger(__name__)
        self.preview_engine = DataPreviewEngine()
        
        # State variables
        self.current_file_path: Optional[str] = None
        self.current_preview_data: Optional[Dict[str, Any]] = None
        self.is_loading = False
        
        # Callbacks
        self.on_file_loaded: Optional[Callable] = None
        self.on_column_selected: Optional[Callable] = None
        
        # Create UI components
        self._create_widgets()
        self._setup_styles()
        self._bind_events()
    
    def _create_widgets(self):
        """Create and layout all UI components."""
        # Main container with padding
        self.configure(padding="10")
        
        # Header section
        self._create_header_section()
        
        # Control panel
        self._create_control_panel()
        
        # Main content area with notebook
        self._create_content_area()
        
        # Status bar
        self._create_status_bar()
    
    def _create_header_section(self):
        """Create the header section with title and file info."""
        header_frame = ttk.Frame(self)
        header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        
        # Title
        title_label = ttk.Label(header_frame, text="Data Preview", 
                               style="Title.TLabel")
        title_label.grid(row=0, column=0, sticky="w")
        
        # File info frame
        self.file_info_frame = ttk.Frame(header_frame)
        self.file_info_frame.grid(row=0, column=1, sticky="e")
        
        # File name label
        self.file_name_label = ttk.Label(self.file_info_frame, text="No file loaded", 
                                        style="FileInfo.TLabel")
        self.file_name_label.grid(row=0, column=0, padx=(10, 0))
        
        # Configure column weights
        header_frame.columnconfigure(1, weight=1)
    
    def _create_control_panel(self):
        """Create the control panel with filtering and options."""
        control_frame = ttk.LabelFrame(self, text="Preview Controls", padding="10")
        control_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        
        # Filter section
        filter_frame = ttk.Frame(control_frame)
        filter_frame.grid(row=0, column=0, sticky="ew", pady=(0, 5))
        
        ttk.Label(filter_frame, text="Filter:").grid(row=0, column=0, sticky="w")
        
        self.filter_var = tk.StringVar()
        self.filter_entry = ttk.Entry(filter_frame, textvariable=self.filter_var, 
                                     width=30)
        self.filter_entry.grid(row=0, column=1, sticky="ew", padx=(5, 5))
        
        self.filter_button = ttk.Button(filter_frame, text="Apply Filter", 
                                       command=self._apply_filter)
        self.filter_button.grid(row=0, column=2, padx=(0, 5))
        
        self.clear_filter_button = ttk.Button(filter_frame, text="Clear", 
                                             command=self._clear_filter)
        self.clear_filter_button.grid(row=0, column=3)
        
        # Sample size section
        sample_frame = ttk.Frame(control_frame)
        sample_frame.grid(row=1, column=0, sticky="ew", pady=(5, 0))
        
        ttk.Label(sample_frame, text="Sample Size:").grid(row=0, column=0, sticky="w")
        
        self.sample_size_var = tk.IntVar(value=1000)
        sample_spinbox = ttk.Spinbox(sample_frame, from_=100, to=10000, 
                                    textvariable=self.sample_size_var, 
                                    width=10, increment=100)
        sample_spinbox.grid(row=0, column=1, sticky="w", padx=(5, 10))
        
        # Refresh button
        self.refresh_button = ttk.Button(sample_frame, text="🔄 Refresh Preview", 
                                        command=self._refresh_preview)
        self.refresh_button.grid(row=0, column=2, padx=(10, 0))
        
        # Export button
        self.export_button = ttk.Button(sample_frame, text="📊 Export Preview", 
                                       command=self._export_preview)
        self.export_button.grid(row=0, column=3, padx=(5, 0))
        
        # Configure column weights
        filter_frame.columnconfigure(1, weight=1)
        control_frame.columnconfigure(0, weight=1)
    
    def _create_content_area(self):
        """Create the main content area with tabbed interface."""
        # Create notebook for tabbed content
        self.notebook = ttk.Notebook(self)
        self.notebook.grid(row=2, column=0, sticky="nsew", pady=(0, 10))
        
        # Data preview tab
        self._create_data_tab()
        
        # Column profiles tab
        self._create_profiles_tab()
        
        # Summary statistics tab
        self._create_summary_tab()
        
        # Configure grid weights
        self.rowconfigure(2, weight=1)
        self.columnconfigure(0, weight=1)
    
    def _create_data_tab(self):
        """Create the data preview tab with treeview."""
        data_frame = ttk.Frame(self.notebook)
        self.notebook.add(data_frame, text="📋 Data Preview")
        
        # Create treeview with scrollbars and enhanced ERP-style spacing
        tree_frame = ttk.Frame(data_frame)
        tree_frame.pack(fill="both", expand=True, padx=16, pady=12)
        
        # Treeview with ERP professional styling
        self.data_tree = ttk.Treeview(tree_frame, show="tree headings", style="ERP.Treeview")
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", 
                                   command=self.data_tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_frame, orient="horizontal", 
                                   command=self.data_tree.xview)
        
        self.data_tree.configure(yscrollcommand=v_scrollbar.set, 
                                xscrollcommand=h_scrollbar.set)
        
        # Grid layout
        self.data_tree.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")
        
        # Configure weights
        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)
        
        # Row count label
        self.row_count_label = ttk.Label(data_frame, text="No data loaded")
        self.row_count_label.pack(side="bottom", anchor="w", padx=5, pady=2)
    
    def _create_profiles_tab(self):
        """Create the column profiles tab with detailed statistics."""
        profiles_frame = ttk.Frame(self.notebook)
        self.notebook.add(profiles_frame, text="📊 Column Profiles")
        
        # Create treeview for profiles with enhanced ERP-style spacing
        profiles_tree_frame = ttk.Frame(profiles_frame)
        profiles_tree_frame.pack(fill="both", expand=True, padx=16, pady=12)
        
        # Define columns for profiles treeview
        profile_columns = ("Column", "Type", "Quality", "Completeness", 
                          "Uniqueness", "Sample Values", "Issues")
        
        self.profiles_tree = ttk.Treeview(profiles_tree_frame, 
                                         columns=profile_columns, 
                                         show="headings",
                                         style="ERP.Treeview")
        
        # Configure column headings and widths
        column_widths = {"Column": 120, "Type": 80, "Quality": 80, 
                        "Completeness": 100, "Uniqueness": 100, 
                        "Sample Values": 200, "Issues": 150}
        
        for col in profile_columns:
            self.profiles_tree.heading(col, text=col)
            self.profiles_tree.column(col, width=column_widths.get(col, 100))
        
        # Scrollbars for profiles
        profiles_v_scroll = ttk.Scrollbar(profiles_tree_frame, orient="vertical", 
                                         command=self.profiles_tree.yview)
        profiles_h_scroll = ttk.Scrollbar(profiles_tree_frame, orient="horizontal", 
                                         command=self.profiles_tree.xview)
        
        self.profiles_tree.configure(yscrollcommand=profiles_v_scroll.set, 
                                    xscrollcommand=profiles_h_scroll.set)
        
        # Grid layout for profiles
        self.profiles_tree.grid(row=0, column=0, sticky="nsew")
        profiles_v_scroll.grid(row=0, column=1, sticky="ns")
        profiles_h_scroll.grid(row=1, column=0, sticky="ew")
        
        # Configure weights
        profiles_tree_frame.rowconfigure(0, weight=1)
        profiles_tree_frame.columnconfigure(0, weight=1)
    
    def _create_summary_tab(self):
        """Create the summary statistics tab."""
        summary_frame = ttk.Frame(self.notebook)
        self.notebook.add(summary_frame, text="📈 Summary")
        
        # Create scrollable text widget for summary
        summary_text_frame = ttk.Frame(summary_frame)
        summary_text_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.summary_text = tk.Text(summary_text_frame, wrap="word", 
                                   state="disabled", font=("Consolas", 10))
        
        summary_scroll = ttk.Scrollbar(summary_text_frame, orient="vertical", 
                                      command=self.summary_text.yview)
        self.summary_text.configure(yscrollcommand=summary_scroll.set)
        
        # Grid layout for summary
        self.summary_text.grid(row=0, column=0, sticky="nsew")
        summary_scroll.grid(row=0, column=1, sticky="ns")
        
        # Configure weights
        summary_text_frame.rowconfigure(0, weight=1)
        summary_text_frame.columnconfigure(0, weight=1)
    
    def _create_status_bar(self):
        """Create the status bar at the bottom."""
        status_frame = ttk.Frame(self)
        status_frame.grid(row=3, column=0, sticky="ew")
        
        self.status_label = ttk.Label(status_frame, text="Ready", 
                                     style="Status.TLabel")
        self.status_label.pack(side="left", padx=5)
        
        # Progress bar with professional styling (initially hidden)
        self.progress_bar = ttk.Progressbar(status_frame, mode="indeterminate", 
                                          style="Professional.Horizontal.TProgressbar")
        self.progress_bar.pack(side="right", padx=5)
        self.progress_bar.pack_forget()  # Hide initially
    
    def _setup_styles(self):
        """Configure custom styles for the widget."""
        style = ttk.Style()
        
        # Title style
        style.configure("Title.TLabel", font=("Segoe UI", 14, "bold"))
        
        # File info style
        style.configure("FileInfo.TLabel", font=("Segoe UI", 9), 
                       foreground="gray")
        
        # Status style
        style.configure("Status.TLabel", font=("Segoe UI", 8))
        
        # Configure treeview styles for better readability - using ERP professional styling
        style.configure("ERP.Treeview", font=("Segoe UI", 9))
        style.configure("ERP.Treeview.Heading", font=("Segoe UI", 9, "bold"))
    
    def _bind_events(self):
        """Bind event handlers."""
        # Filter entry - apply filter on Enter key
        self.filter_entry.bind("<Return>", lambda e: self._apply_filter())
        
        # Sample size change
        self.sample_size_var.trace("w", self._on_sample_size_changed)
        
        # Treeview selection events
        self.data_tree.bind("<<TreeviewSelect>>", self._on_data_selection)
        self.profiles_tree.bind("<<TreeviewSelect>>", self._on_profile_selection)
    
    def load_file(self, file_path: str):
        """
        Load a file for preview.
        
        Args:
            file_path: Path to the file to preview
        """
        if self.is_loading:
            return
        
        self.current_file_path = file_path
        self._update_file_info(file_path)
        self._load_preview_async()
    
    def _update_file_info(self, file_path: str):
        """Update the file information display."""
        file_name = Path(file_path).name
        self.file_name_label.config(text=f"File: {file_name}")
    
    def _load_preview_async(self):
        """Load preview data asynchronously to avoid blocking the UI."""
        if not self.current_file_path:
            return
        
        self.is_loading = True
        self._show_loading(True)
        
        def load_worker():
            try:
                # Update sample size in engine
                self.preview_engine.sample_size = self.sample_size_var.get()
                
                # Generate preview
                filter_text = self.filter_var.get()
                preview_data = self.preview_engine.generate_preview(
                    self.current_file_path, filter_text
                )
                
                # Update UI in main thread
                self.after(0, lambda: self._update_preview_display(preview_data))
                
            except Exception as e:
                self.logger.error(f"Preview loading failed: {str(e)}")
                self.after(0, lambda: self._show_error(f"Failed to load preview: {str(e)}"))
            finally:
                self.after(0, lambda: self._show_loading(False))
        
        # Start worker thread
        thread = threading.Thread(target=load_worker, daemon=True)
        thread.start()
    
    def _update_preview_display(self, preview_data: Dict[str, Any]):
        """Update all preview displays with new data."""
        self.current_preview_data = preview_data
        
        # Update data tab
        self._update_data_tree(preview_data['sample_data'])
        
        # Update profiles tab
        self._update_profiles_tree(preview_data['column_profiles'])
        
        # Update summary tab
        self._update_summary_display(preview_data)
        
        # Update status
        row_count = preview_data['total_rows']
        col_count = preview_data['total_columns']
        quality_score = preview_data['overall_quality_score']
        
        status_text = (f"Loaded {row_count} rows, {col_count} columns | "
                      f"Quality Score: {quality_score:.1f}%")
        self.status_label.config(text=status_text)
        
        # Trigger callback if set
        if self.on_file_loaded:
            self.on_file_loaded(preview_data)
    
    def _update_data_tree(self, df: pd.DataFrame):
        """Update the data treeview with sample data."""
        # Clear existing data
        for item in self.data_tree.get_children():
            self.data_tree.delete(item)
        
        if df.empty:
            self.row_count_label.config(text="No data to display")
            return
        
        # Configure columns
        columns = list(df.columns)
        self.data_tree["columns"] = columns
        self.data_tree["show"] = "headings"
        
        # Set column headings and widths
        for col in columns:
            self.data_tree.heading(col, text=col)
            self.data_tree.column(col, width=120, minwidth=80)
        
        # Insert data rows
        for idx, row in df.iterrows():
            values = [str(val) if pd.notna(val) else "" for val in row]
            self.data_tree.insert("", "end", values=values)
        
        # Update row count
        self.row_count_label.config(text=f"Showing {len(df)} rows")
    
    def _update_profiles_tree(self, profiles: List[ColumnProfile]):
        """Update the profiles treeview with column statistics."""
        # Clear existing data
        for item in self.profiles_tree.get_children():
            self.profiles_tree.delete(item)
        
        # Insert profile data
        for profile in profiles:
            # Format values for display
            quality_text = f"{profile.data_quality_score:.1f}%"
            completeness_text = f"{100 - profile.null_percentage:.1f}%"
            uniqueness_text = f"{profile.unique_percentage:.1f}%"
            sample_values_text = ", ".join(profile.sample_values[:3])
            if len(profile.sample_values) > 3:
                sample_values_text += "..."
            issues_text = "; ".join(profile.issues[:2])
            if len(profile.issues) > 2:
                issues_text += "..."
            
            # Color coding based on quality score
            tags = []
            if profile.data_quality_score >= 80:
                tags = ["high_quality"]
            elif profile.data_quality_score >= 60:
                tags = ["medium_quality"]
            else:
                tags = ["low_quality"]
            
            self.profiles_tree.insert("", "end", values=(
                profile.name,
                profile.data_type.value.title(),
                quality_text,
                completeness_text,
                uniqueness_text,
                sample_values_text,
                issues_text
            ), tags=tags)
        
        # Configure tag colors using modern color system
        from .modern_styles import ModernERPTheme
        colors = ModernERPTheme.COLORS
        
        self.profiles_tree.tag_configure("high_quality", background=colors['success'] + '20')  # Light green with transparency
        self.profiles_tree.tag_configure("medium_quality", background=colors['warning'] + '20')  # Light orange with transparency
        self.profiles_tree.tag_configure("low_quality", background=colors['error'] + '20')  # Light red with transparency
    
    def _update_summary_display(self, preview_data: Dict[str, Any]):
        """Update the summary text display."""
        summary_stats = preview_data['summary_stats']
        file_info = preview_data['file_info']
        
        # Build summary text
        summary_lines = [
            "=== DATA PREVIEW SUMMARY ===",
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "FILE INFORMATION:",
            f"  Name: {file_info['name']}",
            f"  Size: {file_info['size_mb']:.2f} MB",
            f"  Type: {file_info['extension'].upper()}",
            "",
            "DATASET OVERVIEW:",
            f"  Total Rows: {summary_stats['total_rows']:,}",
            f"  Total Columns: {summary_stats['total_columns']}",
            f"  Memory Usage: {summary_stats['memory_usage_mb']:.2f} MB",
            f"  Overall Quality Score: {preview_data['overall_quality_score']:.1f}%",
            "",
            "COLUMN TYPE DISTRIBUTION:",
        ]
        
        # Add column type breakdown
        col_types = summary_stats['column_types']
        for type_name, count in col_types.items():
            if count > 0:
                summary_lines.append(f"  {type_name.title()}: {count}")
        
        summary_lines.extend([
            "",
            "DATA QUALITY SUMMARY:",
            f"  High Quality Columns (≥80%): {summary_stats['quality_summary']['high_quality_columns']}",
            f"  Medium Quality Columns (60-79%): {summary_stats['quality_summary']['medium_quality_columns']}",
            f"  Low Quality Columns (<60%): {summary_stats['quality_summary']['low_quality_columns']}",
            f"  Columns with Issues: {summary_stats['quality_summary']['columns_with_issues']}",
            "",
            "COMPLETENESS ANALYSIS:",
            f"  Fully Complete Columns: {summary_stats['completeness']['fully_complete_columns']}",
            f"  Mostly Complete Columns (>95%): {summary_stats['completeness']['mostly_complete_columns']}",
            f"  Incomplete Columns (≤95%): {summary_stats['completeness']['incomplete_columns']}",
        ])
        
        # Update text widget
        self.summary_text.config(state="normal")
        self.summary_text.delete(1.0, "end")
        self.summary_text.insert(1.0, "\n".join(summary_lines))
        self.summary_text.config(state="disabled")
    
    def _apply_filter(self):
        """Apply the current filter to the preview."""
        if self.current_file_path:
            self._load_preview_async()
    
    def _clear_filter(self):
        """Clear the current filter."""
        self.filter_var.set("")
        self._apply_filter()
    
    def _refresh_preview(self):
        """Refresh the current preview."""
        if self.current_file_path:
            self._load_preview_async()
    
    def _export_preview(self):
        """Export the current preview data."""
        if not self.current_preview_data:
            messagebox.showwarning("No Data", "No preview data to export.")
            return
        
        # Ask user for export format and location
        file_path = filedialog.asksaveasfilename(
            title="Export Preview Data",
            defaultextension=".csv",
            filetypes=[
                ("CSV files", "*.csv"),
                ("Excel files", "*.xlsx"),
                ("JSON files", "*.json")
            ]
        )
        
        if file_path:
            try:
                df = self.current_preview_data['sample_data']
                
                if file_path.endswith('.csv'):
                    df.to_csv(file_path, index=False)
                elif file_path.endswith('.xlsx'):
                    df.to_excel(file_path, index=False)
                elif file_path.endswith('.json'):
                    df.to_json(file_path, orient='records', indent=2)
                
                messagebox.showinfo("Export Complete", 
                                   f"Preview data exported to:\n{file_path}")
                
            except Exception as e:
                messagebox.showerror("Export Failed", 
                                   f"Failed to export data:\n{str(e)}")
    
    def _on_sample_size_changed(self, *args):
        """Handle sample size change."""
        # Refresh preview with new sample size (with debouncing)
        if hasattr(self, '_sample_size_timer'):
            self.after_cancel(self._sample_size_timer)
        
        self._sample_size_timer = self.after(1000, self._refresh_preview)
    
    def _on_data_selection(self, event):
        """Handle data treeview selection."""
        selection = self.data_tree.selection()
        if selection and self.on_column_selected:
            # Get selected column info
            item = selection[0]
            # Implementation depends on specific requirements
    
    def _on_profile_selection(self, event):
        """Handle profile treeview selection."""
        selection = self.profiles_tree.selection()
        if selection:
            # Get selected profile info
            item = selection[0]
            values = self.profiles_tree.item(item, 'values')
            if values and self.on_column_selected:
                column_name = values[0]
                self.on_column_selected(column_name)
    
    def _show_loading(self, show: bool):
        """Show or hide loading indicator."""
        self.is_loading = show
        
        if show:
            self.progress_bar.pack(side="right", padx=5)
            self.progress_bar.start()
            self.status_label.config(text="Loading preview...")
            
            # Disable controls
            self.filter_button.config(state="disabled")
            self.refresh_button.config(state="disabled")
            self.export_button.config(state="disabled")
        else:
            self.progress_bar.stop()
            self.progress_bar.pack_forget()
            
            # Enable controls
            self.filter_button.config(state="normal")
            self.refresh_button.config(state="normal")
            self.export_button.config(state="normal")
    
    def _show_error(self, message: str):
        """Show error message to user."""
        self.status_label.config(text="Error occurred")
        messagebox.showerror("Preview Error", message)
        self.is_loading = False
    
    def get_current_preview_data(self) -> Optional[Dict[str, Any]]:
        """Get the current preview data."""
        return self.current_preview_data
    
    def set_callbacks(self, on_file_loaded: Callable = None, 
                     on_column_selected: Callable = None):
        """Set callback functions for events."""
        self.on_file_loaded = on_file_loaded
        self.on_column_selected = on_column_selected