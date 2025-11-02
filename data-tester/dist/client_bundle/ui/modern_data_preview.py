"""
Modern Data Preview Widget with Enhanced Styling.

This module implements a modern data preview interface with improved styling,
better data visualization, and enhanced user experience inspired by modern
data analysis tools.

Author: AI Assistant
Version: 1.0
"""

import tkinter as tk
from tkinter import ttk
import pandas as pd
from typing import Optional, Dict, Any, List
from ui.modern_styles import ModernERPStyler, ModernERPTheme


class ModernTreeview(ttk.Treeview):
    """Enhanced Treeview with modern styling and features."""
    
    def __init__(self, parent, **kwargs):
        """Initialize the modern treeview."""
        super().__init__(parent, **kwargs)
        
        # Configure modern styling with ERP-style appearance
        self.configure(
            style='ERP.Treeview',
            selectmode='extended'
        )
        
        # Bind events for enhanced interaction
        self.bind('<Button-1>', self._on_click)
        self.bind('<Double-1>', self._on_double_click)
        self.bind('<Motion>', self._on_motion)
    
    def _on_click(self, event):
        """Handle single click events."""
        # Add visual feedback or custom behavior
        pass
    
    def _on_double_click(self, event):
        """Handle double click events."""
        # Could open detailed view or edit mode
        pass
    
    def _on_motion(self, event):
        """Handle mouse motion for hover effects."""
        # Could add hover highlighting
        pass


class DataStatsPanel(ttk.Frame):
    """Panel showing data statistics and quality metrics."""
    
    def __init__(self, parent, compact: bool = False, **kwargs):
        """Initialize the data stats panel.
        
        Args:
            parent: The parent widget.
            compact: When True, reduces padding and font sizes to save space.
        """
        super().__init__(parent, **kwargs)
        
        self.styler = ModernERPStyler()
        self.compact = compact
        # Use page content style to avoid white card background
        self.configure(style='PageContent.TFrame', padding=8 if self.compact else 16)
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create the statistics header row with horizontally aligned metrics."""
        # Header container with two columns: title (left) and metrics (right)
        self.header_row = ttk.Frame(self, style='PageContent.TFrame')
        self.header_row.pack(fill=tk.X, pady=(0, 8 if self.compact else 12))
        
        self.header_row.grid_columnconfigure(0, weight=1)
        self.header_row.grid_columnconfigure(1, weight=3)
        self.header_row.grid_columnconfigure(2, weight=0)
        
        # Title aligned left, matching panel background
        title = ttk.Label(self.header_row, text="📊 Data Overview", style='PageTitle.TLabel')
        title.configure(font=('Segoe UI', 12 if self.compact else 13, 'bold'))
        title.grid(row=0, column=0, sticky=tk.W)
        
        # Stats container aligned right within header row
        self.stats_frame = ttk.Frame(self.header_row, style='PageContent.TFrame')
        self.stats_frame.grid(row=0, column=1, sticky=tk.EW)
        
        # Controls container aligned far right; stays persistent across stat updates
        self.controls_frame = ttk.Frame(self.header_row, style='PageContent.TFrame')
        self.controls_frame.grid(row=0, column=2, sticky=tk.E, padx=(8, 0))
        
        # Configure grid for stats (4 equally spaced)
        for i in range(4):
            self.stats_frame.grid_columnconfigure(i, weight=1)
    
    def update_stats(self, df: pd.DataFrame):
        """Update statistics display."""
        # Clear existing stats
        for widget in self.stats_frame.winfo_children():
            widget.destroy()
        
        if df is None or df.empty:
            no_data_label = self.styler.create_modern_label(
                self.stats_frame, "No data available", style='Caption'
            )
            no_data_label.grid(row=0, column=0, columnspan=4)
            return
        
        # Calculate statistics
        stats = [
            ("📄 Rows", f"{len(df):,}"),
            ("📋 Columns", f"{len(df.columns):,}"),
            ("💾 Memory", f"{df.memory_usage(deep=True).sum() / 1024 / 1024:.1f} MB"),
            ("🔍 Nulls", f"{df.isnull().sum().sum():,}")
        ]
        
        # Create stat cards (no white background)
        for i, (label, value) in enumerate(stats):
            self._create_stat_card(i, label, value)
    
    def _create_stat_card(self, index: int, label: str, value: str):
        """Create a statistics card aligned in the header row."""
        card_frame = ttk.Frame(self.stats_frame, style='PageContent.TFrame')
        card_frame.grid(row=0, column=index, padx=4, sticky=tk.EW)
        
        # Value (large, panel background)
        value_label = ttk.Label(card_frame, text=value, style='Stats.Value.TLabel')
        value_label.configure(font=('Segoe UI', 12 if self.compact else 14, 'bold'))
        value_label.pack()
        
        # Label (small, panel background)
        label_widget = ttk.Label(card_frame, text=label, style='Stats.Caption.TLabel')
        label_widget.pack()

    def add_right_controls(self, widget: ttk.Frame):
        """Attach a controls frame to the right of the stats row.
        
        Args:
            widget: A prebuilt frame containing controls to align with metrics.
        """
        widget.grid_forget()
        widget.grid(row=0, column=0, sticky=tk.E)


class ColumnInfoPanel(ttk.Frame):
    """Panel showing detailed column information."""
    
    def __init__(self, parent, **kwargs):
        """Initialize the column info panel."""
        super().__init__(parent, **kwargs)
        
        self.styler = ModernERPStyler()
        # Use panel-matching background (no white card)
        self.configure(style='PageContent.TFrame', padding=16)
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create the column info widgets."""
        # Header title on panel background
        title = ttk.Label(self, text="📋 Column Details", style='PageTitle.TLabel')
        title.pack(anchor=tk.W, pady=(0, 8))
        
        # Column info container with panel background
        self.info_frame = ttk.Frame(self, style='PageContent.TFrame')
        self.info_frame.pack(fill=tk.BOTH, expand=True)
        
        # Initial message on panel background
        self.empty_message = ttk.Label(
            self.info_frame,
            text="Select a column to view details",
            style='PageSubtitle.TLabel'
        )
        self.empty_message.pack(expand=True)
    
    def show_column_info(self, df: pd.DataFrame, column_name: str):
        """Show information for a specific column."""
        # Clear existing content
        for widget in self.info_frame.winfo_children():
            widget.destroy()
        
        if df is None or column_name not in df.columns:
            self.empty_message = ttk.Label(
                self.info_frame, text="Column not found", style='PageSubtitle.TLabel'
            )
            self.empty_message.pack(expand=True)
            return
        
        column_data = df[column_name]
        
        # Column name and type (header on panel background)
        header_frame = ttk.Frame(self.info_frame, style='PageContent.TFrame')
        header_frame.pack(fill=tk.X, pady=(0, 8))
        
        name_label = ttk.Label(header_frame, text=column_name, style='PageTitle.TLabel')
        name_label.configure(font=('Segoe UI', 12, 'bold'))
        name_label.pack(side=tk.LEFT)
        
        type_label = ttk.Label(header_frame, text=f"({str(column_data.dtype)})", style='PageSubtitle.TLabel')
        type_label.pack(side=tk.RIGHT)
        
        # Statistics block (panel background)
        stats_frame = ttk.Frame(self.info_frame, style='PageContent.TFrame')
        stats_frame.pack(fill=tk.X, pady=(0, 8))
        
        # Calculate column statistics
        stats = self._calculate_column_stats(column_data)
        
        # Display statistics in a grid
        row = 0
        for stat_name, stat_value in stats.items():
            stat_label = ttk.Label(stats_frame, text=f"{stat_name}:", style='Stats.Caption.TLabel')
            stat_label.grid(row=row, column=0, sticky=tk.W, padx=(0, 8))
            
            value_label = ttk.Label(stats_frame, text=str(stat_value), style='Stats.Value.TLabel')
            value_label.grid(row=row, column=1, sticky=tk.W)
            
            row += 1
        
        # Sample values
        if not column_data.empty:
            sample_frame = ttk.LabelFrame(self.info_frame, text="Sample Values",
                                        style='Modern.TLabelframe', padding=8)
            sample_frame.pack(fill=tk.X, pady=(12, 0))
            
            # Show first few non-null values
            sample_values = column_data.dropna().head(5).tolist()
            for i, value in enumerate(sample_values):
                value_str = str(value)
                if len(value_str) > 50:
                    value_str = value_str[:47] + "..."
                
                sample_label = self.styler.create_modern_label(
                    sample_frame, f"• {value_str}", style='Body'
                )
                sample_label.pack(anchor=tk.W)

    def _calculate_column_stats(self, column_data: pd.Series) -> Dict[str, Any]:
        """Calculate basic statistics for a pandas Series.

        Computes counts, uniqueness, missing values, and type-specific metrics.
        """
        stats: Dict[str, Any] = {}
        try:
            stats['Non-null'] = int(column_data.count())
            stats['Nulls'] = int(column_data.isnull().sum())
            stats['Unique'] = int(column_data.nunique(dropna=True))
            if pd.api.types.is_numeric_dtype(column_data):
                stats['Min'] = column_data.min(skipna=True)
                stats['Max'] = column_data.max(skipna=True)
                stats['Mean'] = round(float(column_data.mean(skipna=True)), 4) if column_data.count() else None
                stats['Std'] = round(float(column_data.std(skipna=True)), 4) if column_data.count() else None
            elif pd.api.types.is_datetime64_any_dtype(column_data):
                stats['Min'] = column_data.min(skipna=True)
                stats['Max'] = column_data.max(skipna=True)
            else:
                lengths = column_data.dropna().astype(str).map(len)
                if not lengths.empty:
                    stats['Min length'] = int(lengths.min())
                    stats['Max length'] = int(lengths.max())
                    stats['Avg length'] = round(float(lengths.mean()), 2)
        except Exception as e:
            stats['Error'] = str(e)
        return stats


class ModernDataPreview(ttk.Frame):
    """Modern data preview widget with enhanced styling and features."""
    
    def __init__(self, parent, show_header: bool = True, compact_stats: bool = True, **kwargs):
        """Initialize the modern data preview.
        
        Args:
            parent: The parent widget.
            show_header: When False, suppresses the internal title and controls.
            compact_stats: When True, renders the overview in a compact layout.
        """
        super().__init__(parent, **kwargs)
        
        self.styler = ModernERPStyler()
        self.current_df = None
        self.selected_column = None
        self.show_header = show_header
        self.compact_stats = compact_stats
        
        # Callbacks
        self.on_column_selected = None
        
        self._create_widgets()
        self._setup_layout()
    
    def _create_widgets(self):
        """Create the main widget structure.
        
        Creates the container for stats, table and column details. When
        `show_header` is True, includes a small internal header, otherwise
        just prepares content layout.
        """
        # Main frame styling
        self.configure(style='Modern.TFrame', padding=16)
        
        # Optional internal header (not used when show_header=False)
        if self.show_header:
            header_frame = ttk.Frame(self, style='Modern.TFrame')
            header_frame.pack(fill=tk.X, pady=(0, 12))
            title_label = self.styler.create_modern_label(header_frame, "📊 Data Preview", style='Modern.TLabel')
            title_label.configure(font=('Segoe UI', 13, 'bold'))
            title_label.pack(side=tk.LEFT)
        
        # Main content container
        self.content_frame = ttk.Frame(self, style='Modern.TFrame')
        self.content_frame.pack(fill=tk.BOTH, expand=True)
    
    def _setup_layout(self):
        """Set up the layout with data stats, preview, and column info.
        
        Ensures the right-side Column Details panel is significantly wider
        by using a 60/40 split (left/right) and a minimum width for the
        details panel so it remains visible at smaller window sizes.
        """
        # Configure grid
        self.content_frame.grid_rowconfigure(1, weight=1)  # Data preview row
        # Adjust right panel width ~15% smaller than previous (from ~40% to ~34%)
        self.content_frame.grid_columnconfigure(0, weight=6)  # Data preview column
        self.content_frame.grid_columnconfigure(1, weight=3, minsize=320)  # Column info column
        
        # Data statistics panel (top, full width)
        self.stats_panel = DataStatsPanel(self.content_frame, compact=self.compact_stats)
        self.stats_panel.grid(row=0, column=0, columnspan=2, sticky=tk.EW, pady=(0, 8))
        
        # Data preview panel (left)
        self._create_data_preview_panel()
        
        # Column info panel (right)
        self.column_info_panel = ColumnInfoPanel(self.content_frame)
        self.column_info_panel.grid(row=1, column=1, sticky=tk.NSEW, padx=(16, 0))
    
    def _create_data_preview_panel(self):
        """Create the main data preview panel."""
        preview_frame = self.styler.create_card_frame(self.content_frame, padding=16)
        preview_frame.grid(row=1, column=0, sticky=tk.NSEW)
        
        # Preview header
        preview_header = ttk.Frame(preview_frame, style='Modern.TFrame')
        preview_header.pack(fill=tk.X, pady=(0, 12))
        
        preview_title = self.styler.create_modern_label(
            preview_header, "📄 Data Table", style='Heading'
        )
        preview_title.pack(side=tk.LEFT)
        
        # Row count info
        self.row_info_label = self.styler.create_modern_label(
            preview_header, "No data", style='Caption'
        )
        self.row_info_label.pack(side=tk.RIGHT)
        
        # Treeview with scrollbars
        tree_frame = ttk.Frame(preview_frame, style='Modern.TFrame')
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create treeview
        self.tree = ModernTreeview(tree_frame, show='tree headings')
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Pack scrollbars and treeview
        self.tree.grid(row=0, column=0, sticky=tk.NSEW)
        v_scrollbar.grid(row=0, column=1, sticky=tk.NS)
        h_scrollbar.grid(row=1, column=0, sticky=tk.EW)
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Bind column selection
        self.tree.bind('<<TreeviewSelect>>', self._on_tree_select)
        self.tree.bind('<Button-1>', self._on_tree_click)
    
    def update_data(self, df: pd.DataFrame, title: str = "Data Preview"):
        """Update the data preview with new data.
        
        Preserves the currently selected column when available; otherwise selects the first column.
        If `df` is None or empty, keeps the existing Column Details visible instead of clearing it
        so the panel does not disappear on refresh/toggle.
        """
        self.current_df = df
        
        # Update statistics
        self.stats_panel.update_stats(df)
        
        # Clear existing data in the grid
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        if df is None or df.empty:
            # No data to render in table; keep Column Details as-is
            self.row_info_label.configure(text="No data")
            return
        
        # Configure columns
        columns = ['Index'] + list(df.columns)
        self.tree['columns'] = columns
        self.tree['show'] = 'headings'
        
        # Configure column headings and widths
        for col in columns:
            self.tree.heading(col, text=col, command=lambda c=col: self._sort_by_column(c))
            
            # Set column width based on content
            if col == 'Index':
                width = 80
            else:
                # Calculate width based on column name and sample data
                max_width = max(len(str(col)), 10) * 8
                if col in df.columns and not df[col].empty:
                    sample_width = max(len(str(val)) for val in df[col].head(10).astype(str)) * 8
                    width = min(max(max_width, sample_width), 200)
                else:
                    width = max_width
            
            self.tree.column(col, width=width, minwidth=50)
        
        # Insert data (limit to first 1000 rows for performance)
        display_df = df.head(1000)
        for idx, row in display_df.iterrows():
            values = [str(idx)] + [str(val) if pd.notna(val) else '' for val in row]
            self.tree.insert('', 'end', values=values)
        
        # Update row info
        total_rows = len(df)
        displayed_rows = len(display_df)
        if total_rows > displayed_rows:
            self.row_info_label.configure(
                text=f"Showing {displayed_rows:,} of {total_rows:,} rows"
            )
        else:
            self.row_info_label.configure(text=f"{total_rows:,} rows")
        
        # Preserve selection if possible; otherwise select first column
        if len(df.columns) > 0:
            if self.selected_column and self.selected_column in df.columns:
                col_to_show = self.selected_column
            else:
                col_to_show = df.columns[0]
            self.selected_column = col_to_show
            self.column_info_panel.show_column_info(df, col_to_show)
    
    def _on_tree_select(self, event):
        """Handle tree selection events."""
        # This could be used for row selection
        pass
    
    def _on_tree_click(self, event):
        """Handle tree click events to detect column selection."""
        region = self.tree.identify_region(event.x, event.y)
        if region == "heading":
            column = self.tree.identify_column(event.x)
            if column:
                # Convert column ID to column name
                col_index = int(column.replace('#', '')) - 1
                if col_index > 0 and self.current_df is not None:  # Skip index column
                    column_name = list(self.current_df.columns)[col_index - 1]
                    self.selected_column = column_name
                    self.column_info_panel.show_column_info(self.current_df, column_name)
                    
                    if self.on_column_selected:
                        self.on_column_selected(column_name)
    
    def _sort_by_column(self, column):
        """Sort data by selected column."""
        if self.current_df is None or column == 'Index':
            return
        
        # This could implement sorting functionality
        # For now, just show column info
        if column in self.current_df.columns:
            self.selected_column = column
            self.column_info_panel.show_column_info(self.current_df, column)
    
    def _refresh_data(self):
        """Refresh the data display."""
        if self.current_df is not None:
            self.update_data(self.current_df)
    
    def refresh_preview(self):
        """Public method to refresh preview from the page header."""
        self._refresh_data()
    
    def _export_data(self):
        """Export the current data."""
        # This could implement export functionality
        print("Export functionality would be implemented here")
    
    def export_preview(self):
        """Public method to trigger export from the page header."""
        self._export_data()
    
    def get_selected_column(self) -> Optional[str]:
        """Get the currently selected column."""
        return self.selected_column
    
    def set_callbacks(self, on_file_loaded=None, on_column_selected=None, **kwargs):
        """Set callback functions for various events."""
        if on_file_loaded:
            self.on_file_loaded = on_file_loaded
        if on_column_selected:
            self.on_column_selected = on_column_selected
    
    def load_file(self, file_path: str):
        """Load a file for preview."""
        try:
            from core.data_loader import load_file
            
            # Load the file data
            df = load_file(file_path)
            
            # Update the preview with the loaded data
            file_name = file_path.split('\\')[-1] if '\\' in file_path else file_path.split('/')[-1]
            self.update_data(df, f"Preview: {file_name}")
            
            # Trigger callback if set
            if hasattr(self, 'on_file_loaded') and self.on_file_loaded:
                self.on_file_loaded({
                    'file_path': file_path,
                    'data': df,
                    'columns': df.columns.tolist(),
                    'rows': len(df)
                })
                
        except Exception as e:
            # Handle loading errors gracefully
            print(f"Error loading file {file_path}: {e}")
    
    def clear_data(self):
        """Clear all data from the preview."""
        self.current_df = None
        self.selected_column = None
        
        # Clear tree
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Reset displays
        self.stats_panel.update_stats(None)
        self.row_info_label.configure(text="No data")
        
        # Clear column info but preserve the panel structure
        for widget in self.column_info_panel.info_frame.winfo_children():
            widget.destroy()
        
        # Show the empty message
        self.column_info_panel.empty_message = self.column_info_panel.styler.create_modern_label(
            self.column_info_panel.info_frame,
            "Load a dataset to view column details",
            style='Caption'
        )
        self.column_info_panel.empty_message.pack(expand=True)