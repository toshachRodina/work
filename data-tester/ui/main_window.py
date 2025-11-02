"""
Main Window GUI for Data Comparison Utility.

This module implements the primary user interface using tkinter with modern styling
and comprehensive functionality for data comparison operations.

Author: AI Assistant
Version: 1.0
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
import json
import re

# Import custom modules
from core.data_loader import load_file, get_file_info, DataLoadError
from core.comparison_engine import ComparisonEngine, ComparisonError
from core.report_generator import ReportGenerator, ReportGenerationError
from utils.config_manager import ConfigManager, ConfigurationError
from ui.data_preview_widget import DataPreviewWidget
from ui.quality_score_widget import QualityScoreWidget
from ui.modern_styles import ModernERPStyler, ModernERPTheme
from ui.modern_data_preview import ModernDataPreview


class ToolTip:
    """
    Create a tooltip for a given widget.
    """
    def __init__(self, widget, text='widget info'):
        self.widget = widget
        self.text = text
        self.widget.bind("<Enter>", self.enter)
        self.widget.bind("<Leave>", self.leave)
        self.tipwindow = None

    def enter(self, event=None):
        self.showtip()

    def leave(self, event=None):
        self.hidetip()

    def showtip(self):
        if self.tipwindow or not self.text:
            return
        x, y, cx, cy = self.widget.bbox("insert")
        x = x + self.widget.winfo_rootx() + 25
        y = y + cy + self.widget.winfo_rooty() + 25
        self.tipwindow = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry("+%d+%d" % (x, y))
        label = tk.Label(tw, text=self.text, justify=tk.LEFT,
                        background=ModernERPTheme.COLORS['content_tertiary'], relief=tk.SOLID, borderwidth=1,
                        font=("tahoma", "8", "normal"))
        label.pack(ipadx=1)

    def hidetip(self):
        tw = self.tipwindow
        self.tipwindow = None
        if tw:
            tw.destroy()


class ProgressDialog:
    """
    Modern progress dialog with indeterminate progress bar and status updates.
    """
    
    def __init__(self, parent, title="Processing..."):
        """Initialize the progress dialog."""
        self.parent = parent
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("400x150")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (150 // 2)
        self.dialog.geometry(f"400x150+{x}+{y}")
        
        # Create widgets
        self._create_widgets()
        
    def _create_widgets(self):
        """Create the progress dialog widgets."""
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Status label
        self.status_label = ttk.Label(main_frame, text="Initializing...", font=('Segoe UI', 10))
        self.status_label.pack(pady=(0, 10))
        
        # Progress bar with professional styling
        self.progress_bar = ttk.Progressbar(main_frame, mode='indeterminate', length=350,
                                          style='Professional.Horizontal.TProgressbar')
        self.progress_bar.pack(pady=(0, 10))
        self.progress_bar.start(10)
        
        # Cancel button
        self.cancel_button = ttk.Button(main_frame, text="Cancel", command=self._on_cancel)
        self.cancel_button.pack()
        
        self.cancelled = False
    
    def update_status(self, status_text: str):
        """Update the status text."""
        self.status_label.config(text=status_text)
        self.dialog.update()
    
    def _on_cancel(self):
        """Handle cancel button click."""
        self.cancelled = True
        self.close()
    
    def close(self):
        """Close the progress dialog."""
        self.progress_bar.stop()
        self.dialog.destroy()


class ColumnMappingFrame:
    """
    Modern frame for handling column mapping between source and target datasets.
    """
    
    def __init__(self, parent):
        """Initialize the column mapping frame with modern styling."""
        self.parent = parent
        self.frame = ttk.LabelFrame(parent, text="Column Mapping & Configuration", 
                                  style='FileCard.TLabelframe', padding="24")
        self.source_columns = []
        self.target_columns = []
        self.mapping_widgets = []
        self.primary_key_vars = []
        self.conformance_vars = {}
        self.precision_vars = {}
        self.conformance_selected = {}
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create the column mapping widgets with modern table-like layout."""
        # Instructions with modern styling
        instructions = ttk.Label(
            self.frame, 
            text="Map columns between source and target files, select primary keys, and configure data validation rules:",
            style='Body.TLabel',
            wraplength=800
        )
        instructions.pack(anchor=tk.W, pady=(0, 16))
        
        # Create main container frame for the table
        self.table_container = ttk.Frame(self.frame, style='White.TFrame')
        self.table_container.pack(fill=tk.BOTH, expand=True)
        
        # Configure the main container grid
        self.table_container.grid_columnconfigure(0, weight=1)
        self.table_container.grid_rowconfigure(1, weight=1)
        
        # Create header frame
        self.header_frame = ttk.Frame(self.table_container, style='White.TFrame')
        self.header_frame.grid(row=0, column=0, sticky=tk.EW, pady=(0, 8))
        
        # Configure header grid columns with fixed widths
        self.header_frame.grid_columnconfigure(0, weight=0, minsize=200)  # Source Column
        self.header_frame.grid_columnconfigure(1, weight=0, minsize=200)  # Target Column  
        self.header_frame.grid_columnconfigure(2, weight=0, minsize=100)  # Primary Key
        self.header_frame.grid_columnconfigure(3, weight=0, minsize=150)  # Conformance
        self.header_frame.grid_columnconfigure(4, weight=0, minsize=100)  # Precision
        
        # Create scrollable area for data rows
        self.canvas = tk.Canvas(self.table_container, height=350, bg=ModernERPTheme.COLORS['content_bg'], highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.table_container, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = ttk.Frame(self.canvas, style='White.TFrame')
        
        # Configure scrollable frame grid to match header
        self.scrollable_frame.grid_columnconfigure(0, weight=0, minsize=200)
        self.scrollable_frame.grid_columnconfigure(1, weight=0, minsize=200)
        self.scrollable_frame.grid_columnconfigure(2, weight=0, minsize=100)
        self.scrollable_frame.grid_columnconfigure(3, weight=0, minsize=150)
        self.scrollable_frame.grid_columnconfigure(4, weight=0, minsize=100)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.grid(row=1, column=0, sticky=tk.NSEW)
        self.scrollbar.grid(row=1, column=1, sticky=tk.NS)
        
        # Bind mousewheel to canvas
        self.canvas.bind("<MouseWheel>", self._on_mousewheel)
    
    def _on_mousewheel(self, event):
        """Handle mouse wheel scrolling."""
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def update_columns(self, source_columns: List[str], target_columns: List[str], source_df: Optional[Any] = None):
        """
        Update the available columns for mapping.
        
        Args:
            source_columns (List[str]): List of source column names
            target_columns (List[str]): List of target column names
        """
        self.source_columns = source_columns
        self.target_columns = target_columns
        
        # Clear existing widgets
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        self.mapping_widgets = []
        self.primary_key_vars = []
        self.conformance_vars = {}
        self.precision_vars = {}
        
        if not source_columns or not target_columns:
            no_data_label = ttk.Label(self.scrollable_frame, 
                                    text="Load both files to configure column mappings", 
                                    style='Caption.TLabel')
            no_data_label.grid(row=0, column=0, columnspan=5, pady=32)
            return
        
        # Create modern header in the header frame with tooltips
        source_header = ttk.Label(self.header_frame, text="📄 Source Column", style='ColumnMapHeader.TLabel')
        source_header.grid(row=0, column=0, padx=8, sticky=tk.W)
        ToolTip(source_header, "Source Column: The column from the source file that will be compared")
        
        target_header = ttk.Label(self.header_frame, text="📄 Target Column", style='ColumnMapHeader.TLabel')
        target_header.grid(row=0, column=1, padx=8, sticky=tk.W)
        ToolTip(target_header, "Target Column: The corresponding column in the target file for comparison")
        
        pk_header = ttk.Label(self.header_frame, text="🔑 PK", style='ColumnMapPKHeader.TLabel')
        pk_header.grid(row=0, column=2, padx=8)
        ToolTip(pk_header, "Primary Key (PK): Unique identifier used to match records between source and target files")
        
        conformance_header = ttk.Label(self.header_frame, text="📋 Conformance", style='ColumnMapHeader.TLabel')
        conformance_header.grid(row=0, column=3, padx=8, sticky=tk.W)
        ToolTip(conformance_header, "Conformance: Data transformation rules applied before comparison (e.g., uppercase, trim)")
        
        precision_header = ttk.Label(self.header_frame, text="🎯 Precision", style='ColumnMapHeader.TLabel')
        precision_header.grid(row=0, column=4, padx=8, sticky=tk.W)
        ToolTip(precision_header, "Precision: Number of decimal places for numeric comparisons (leave blank for exact match)")
        
        # Create mapping rows
        for i, source_col in enumerate(source_columns):
            self._create_mapping_row(i, source_col)
        
        # Lightweight profiling to configure precision visibility
        if source_df is not None:
            self._profile_and_configure_rows(source_df)
    
    def _create_mapping_row(self, row_index: int, source_column: str):
        """
        Create a single mapping row with proper table alignment.
        
        Args:
            row_index (int): Row index
            source_column (str): Source column name
        """
        # Source column label with fixed width
        source_label = ttk.Label(self.scrollable_frame, text=source_column, style='Modern.Body.TLabel')
        source_label.grid(row=row_index, column=0, padx=8, pady=4, sticky=tk.W)
        
        # Target column combobox with fixed width
        target_var = tk.StringVar()
        target_combo = ttk.Combobox(self.scrollable_frame, textvariable=target_var, 
                                  values=[""] + self.target_columns, 
                                  style='TCombobox', state='readonly', width=25)
        target_combo.grid(row=row_index, column=1, padx=8, pady=4, sticky=tk.W)
        
        # Auto-select matching column name if exists; else guess by similarity
        if source_column in self.target_columns:
            target_var.set(source_column)
        else:
            guessed = self._guess_target_for_source(source_column)
            if guessed:
                target_var.set(guessed)
        
        # Primary key checkbox centered (white background)
        pk_var = tk.BooleanVar()
        pk_check = ttk.Checkbutton(self.scrollable_frame, variable=pk_var, style='White.TCheckbutton')
        pk_check.grid(row=row_index, column=2, padx=8, pady=4)
        self.primary_key_vars.append((source_column, pk_var))
        
        # Conformance rules combobox with fixed width
        conformance_var = tk.StringVar()
        conformance_combo = ttk.Combobox(
            self.scrollable_frame,
            textvariable=conformance_var,
            values=["", "uppercase", "lowercase", "trim", "remove_spaces", "normalize_phone"],
            style='TCombobox', state='normal', width=18
        )
        conformance_combo.grid(row=row_index, column=3, padx=8, pady=4, sticky=tk.W)
        # Enable multi-select behavior by toggling selections and displaying a comma-separated list
        conformance_combo.bind('<<ComboboxSelected>>', lambda e, sc=source_column, var=conformance_var, combo=conformance_combo: self._on_conformance_choice(sc, var, combo))
        self.conformance_vars[source_column] = conformance_var
        self.conformance_selected[source_column] = []
        
        # Precision spinbox for numeric fields with fixed width - left aligned
        precision_var = tk.StringVar()
        precision_spinbox = ttk.Spinbox(self.scrollable_frame, textvariable=precision_var, 
                                      from_=0, to=20, width=12, style='TSpinbox')
        precision_spinbox.grid(row=row_index, column=4, padx=8, pady=4, sticky=tk.W)
        self.precision_vars[source_column] = precision_var
        
        # Store widget references
        self.mapping_widgets.append({
            'source_column': source_column,
            'target_var': target_var,
            'pk_var': pk_var,
            'conformance_var': conformance_var,
            'precision_var': precision_var,
            'conformance_widget': conformance_combo,
            'precision_widget': precision_spinbox,
            'row_index': row_index
        })
    
    def _guess_target_for_source(self, source_column: str) -> Optional[str]:
        """
        Infer the most likely target column for a given source column.
        Uses simple token normalization and synonym matching to suggest a target.
        Returns the best-matching target column name or None if no confident match.
        """
        # Normalize tokens: lowercase and split on non-alphanumerics
        def tokenize(name: str) -> List[str]:
            cleaned = re.sub(r"[^a-zA-Z0-9]+", " ", name).lower()
            return [t for t in cleaned.split() if t]
        
        # Build synonym lookup to canonical tokens for comparison
        synonyms_map = {
            'employee': ['employee', 'emp', 'staff', 'associate', 'personnel'],
            'id': ['id', 'identifier', 'number', 'no', 'code'],
            'department': ['department', 'dept'],
            'manager': ['manager', 'mgr', 'supervisor', 'lead'],
            'name': ['name', 'first', 'last', 'surname', 'given'],
            'email': ['email', 'mail', 'e-mail'],
            'hire': ['hire', 'joining', 'start'],
            'location': ['location', 'office', 'site'],
        }
        syn_lookup: Dict[str, str] = {}
        for canon, syns in synonyms_map.items():
            for s in syns:
                syn_lookup[s] = canon
        
        def canonicalize(tokens: List[str]) -> List[str]:
            result = []
            for t in tokens:
                result.append(syn_lookup.get(t, t))
            return result
        
        src_tokens = canonicalize(tokenize(source_column))
        if not src_tokens:
            return None
        
        # Score each target by overlap and name similarity
        best_target = None
        best_score = 0
        for target in self.target_columns:
            tgt_tokens = canonicalize(tokenize(target))
            if not tgt_tokens:
                continue
            overlap = len(set(src_tokens) & set(tgt_tokens))
            score = overlap
            # small boosts for substring presence and matching id semantics
            if source_column.lower() in target.lower() or target.lower() in source_column.lower():
                score += 1
            if ('id' in src_tokens) and ('id' in tgt_tokens):
                score += 1
            if ('employee' in src_tokens) and ('employee' in tgt_tokens):
                score += 1
            if score > best_score:
                best_score = score
                best_target = target
        return best_target if best_score > 0 else None
    
    def get_column_mappings(self) -> List[Dict[str, str]]:
        """Get the current column mappings."""
        mappings = []
        for widget in self.mapping_widgets:
            target_col = widget['target_var'].get().strip()
            if target_col:  # Only include mapped columns
                mappings.append({
                    'source': widget['source_column'],
                    'target': target_col
                })
        return mappings
    
    def get_primary_keys(self) -> List[str]:
        """Get the selected primary key columns."""
        return [col for col, var in self.primary_key_vars if var.get()]
    
    def get_conformance_rules(self) -> Dict[str, List[str]]:
        """Get the conformance rules, supporting multi-select and typed values.
        
        Returns a dict of source column to list of rules.
        """
        rules: Dict[str, List[str]] = {}
        for col, var in self.conformance_vars.items():
            text = var.get().strip()
            typed = [t.strip() for t in text.split(',') if t.strip()]
            selected = list(dict.fromkeys(self.conformance_selected.get(col, []) + typed))
            if selected:
                rules[col] = selected
        return rules

    def _on_conformance_choice(self, source_column: str, var: tk.StringVar, combo: ttk.Combobox):
        """Handle selection in the conformance combobox to emulate multi-select behavior.
        
        - Toggles the picked rule in a per-column list.
        - Updates the combobox text to show a comma-separated list.
        - Keeps typing flexible so users can manually add/remove rules.
        
        Args:
            source_column: The source column name for this row.
            var: The `StringVar` bound to the combobox.
            combo: The combobox widget instance.
        """
        choice = var.get().strip()
        if not choice:
            return
        # Toggle presence in the selection list
        current = self.conformance_selected.get(source_column, [])
        if choice in current:
            current = [r for r in current if r != choice]
        else:
            current.append(choice)
        self.conformance_selected[source_column] = current
        # Reflect as comma-separated string in the field
        var.set(", ".join(current))
    
    def get_precision_rules(self) -> Dict[str, int]:
        """Get the precision rules."""
        rules = {}
        for col, var in self.precision_vars.items():
            precision_str = var.get().strip()
            if precision_str.isdigit():
                rules[col] = int(precision_str)
        return rules

    def _profile_and_configure_rows(self, source_df: Any):
        """Perform lite profiling to configure mapping rows.
        
        - Hides the Precision spinbox for non-numeric columns.
        - Leaves numeric columns with visible Precision for optional rounding.
        - Pre-populates common conformance rules based on column name heuristics.
        - Pre-populates default precision for numeric types (ints -> 0, floats/decimals -> 2).
        
        Uses dtype string heuristics; avoids pandas import and stays fast.
        """
        try:
            for widget in self.mapping_widgets:
                col_name = widget['source_column']
                if hasattr(source_df, 'columns') and col_name in list(source_df.columns):
                    dtype_str = str(source_df[col_name].dtype).lower()
                    is_int = 'int' in dtype_str
                    is_float = 'float' in dtype_str or 'double' in dtype_str
                    is_decimal = 'decimal' in dtype_str
                    is_numeric = is_int or is_float or is_decimal

                    # Precision visibility and defaults
                    if is_numeric:
                        # Show precision
                        try:
                            widget['precision_widget'].grid()
                        except Exception:
                            pass
                        # Pre-populate default precision if empty
                        prec_var = widget['precision_var']
                        if not prec_var.get().strip():
                            if is_int:
                                prec_var.set('0')
                            elif is_float or is_decimal:
                                prec_var.set('2')
                    else:
                        # Hide precision for non-numeric columns
                        try:
                            widget['precision_widget'].grid_remove()
                        except Exception:
                            pass

                    # Conformance suggestions for common text-like fields
                    if not is_numeric:
                        suggestions = []
                        name_lower = col_name.lower()
                        # Baseline suggestion for textual cleanup
                        suggestions.append('trim')
                        if 'email' in name_lower:
                            suggestions.append('lowercase')
                        if 'phone' in name_lower or 'mobile' in name_lower:
                            suggestions.extend(['remove_spaces', 'normalize_phone'])
                        if name_lower.endswith('_id') or name_lower == 'id':
                            suggestions.append('uppercase')

                        # Merge with current selections and any typed-in values
                        existing_text = widget['conformance_var'].get().strip()
                        typed = [t.strip() for t in existing_text.split(',') if t.strip()]
                        current = self.conformance_selected.get(col_name, [])
                        merged = list(dict.fromkeys(current + typed + suggestions))
                        self.conformance_selected[col_name] = merged
                        widget['conformance_var'].set(', '.join(merged))
        except Exception:
            # Best-effort profiling; ignore errors to keep UI responsive
            pass


class ApplicationUI:
    """
    Main application user interface class with modern ERP-style vertical sidebar navigation.
    
    This class creates and manages the primary GUI window with all panels
    and orchestrates the data comparison workflow.
    """
    
    def __init__(self, root):
        """
        Initialize the main application UI.
        
        Args:
            root: Tkinter root window
        """
        self.root = root
        self.logger = logging.getLogger(__name__)
        
        # Initialize modern ERP styling
        self.styler = ModernERPStyler(root)
        
        # Initialize core components
        self.config_manager = ConfigManager()
        self.comparison_engine = ComparisonEngine()
        self.report_generator = ReportGenerator()
        
        # Data storage
        self.source_df = None
        self.target_df = None
        self.comparison_results = None
        
        # Navigation state
        self.current_page = "file_selection"
        self.tab_buttons = {}
        
        # Setup the UI
        self._setup_window()
        self._setup_styles()
        self._create_widgets()
    
    def _setup_window(self):
        """Configure the main window properties with modern ERP styling."""
        self.root.title("Data Comparison Utility - Professional Edition")
        self.root.geometry("1400x900")
        self.root.minsize(1200, 800)
        
        # Modern ERP window styling
        self.root.configure(bg=ModernERPTheme.COLORS['content_bg'])
        
        # Center the window
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (1400 // 2)
        y = (self.root.winfo_screenheight() // 2) - (900 // 2)
        self.root.geometry(f"1400x900+{x}+{y}")
        
        # Configure window icon if available
        try:
            # You can add an icon file here if desired
            pass
        except Exception:
            pass
    
    def _setup_styles(self):
        """Configure modern ERP styling."""
        # Apply modern ERP styles using the ModernERPStyler
        self.styler.apply_modern_theme()
    
    def _create_widgets(self):
        """Create and layout all GUI widgets with horizontal tab navigation."""
        
        # Main container with horizontal tab layout
        main_container = ttk.Frame(self.root, style='Main.TFrame')
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Configure grid layout for tabs + content + status bar
        main_container.grid_columnconfigure(0, weight=1)  # Content area
        main_container.grid_rowconfigure(0, weight=0)  # Tab bar row
        main_container.grid_rowconfigure(1, weight=1)  # Main content row
        main_container.grid_rowconfigure(2, weight=0)  # Status bar row
        
        # Create horizontal tab bar
        self._create_tab_bar(main_container)
        
        # Create main content area
        self._create_content_area(main_container)
        
        # Create status bar
        self._create_status_bar(main_container)
    
    def _create_tab_bar(self, parent):
        """Create the horizontal tab bar navigation."""
        
        # Tab bar container
        tab_frame = ttk.Frame(parent, style='TabBar.TFrame')
        tab_frame.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        
        # Configure tab frame grid
        tab_frame.grid_columnconfigure(0, weight=1)
        
        # Header section with logo and title (left side)
        header_section = ttk.Frame(tab_frame, style='TabHeader.TFrame')
        header_section.grid(row=0, column=0, sticky="w", padx=16, pady=8)
        
        # Logo and title
        logo_label = ttk.Label(header_section, text="📊", font=('Segoe UI', 16), style='TabLogo.TLabel')
        logo_label.pack(side=tk.LEFT, padx=(0, 8))
        
        title_label = ttk.Label(header_section, text="Data Comparison Utility", style='TabTitle.TLabel')
        title_label.pack(side=tk.LEFT)
        
        # Navigation tabs section (center)
        nav_section = ttk.Frame(tab_frame, style='TabNav.TFrame')
        nav_section.grid(row=0, column=1, sticky="", padx=16, pady=8)
        
        # Navigation tab buttons
        nav_items = [
            ("file_selection", "📁", "File Selection", "Select and load source and target files"),
            ("data_preview", "👁️", "Data Preview", "Preview and explore loaded data"),
            ("quality_score", "📊", "Quality Score", "Analyse data quality metrics"),
            ("column_config", "⚙️", "Column Configuration", "Configure column mappings and rules"),
            ("execution", "▶️", "Execute & Results", "Run comparison and view results")
        ]
        
        for i, (page_id, icon, title, description) in enumerate(nav_items):
            # Create tab button with modern styling
            btn = ttk.Button(
                nav_section,
                text=f"{icon}  {title}",
                style='TabNav.TButton',
                command=lambda p=page_id: self._navigate_to_page(p)
            )
            btn.pack(side=tk.LEFT, padx=2)
            
            # Store button reference
            self.tab_buttons[page_id] = btn
            
            # Add tooltip
            ToolTip(btn, description)
        
        # Set initial active button
        self._update_tab_selection("file_selection")
        
        # Version info (right side)
        version_section = ttk.Frame(tab_frame, style='TabVersion.TFrame')
        version_section.grid(row=0, column=2, sticky="e", padx=16, pady=8)
        
        version_label = ttk.Label(version_section, text="v1.0", style='TabVersionLabel.TLabel')
        version_label.pack(anchor=tk.E)
    
    def _create_content_area(self, parent):
        """Create the main content area for displaying pages."""
        
        # Content container
        self.content_frame = ttk.Frame(parent, style='Content.TFrame')
        self.content_frame.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)
        
        # Configure content grid
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)
        
        # Create all page frames (hidden initially)
        self.pages = {}
        self._create_all_pages()
        
        # Show initial page
        self._show_page("file_selection")
    
    def _create_all_pages(self):
        """Create all page frames for the application."""
        # File Selection Page
        self.pages["file_selection"] = self._create_file_selection_page()
        
        # Data Preview Page
        self.pages["data_preview"] = self._create_data_preview_page()
        
        # Quality Score Page
        self.pages["quality_score"] = self._create_quality_score_page()
        
        # Column Configuration Page
        self.pages["column_config"] = self._create_column_config_page()
        
        # Execution & Results Page
        self.pages["execution"] = self._create_execution_page()
        
        # Initially hide all pages
        for page_frame in self.pages.values():
            page_frame.pack_forget()
    
    def _navigate_to_page(self, page_id):
        """Navigate to a specific page."""
        self.current_page = page_id
        self._show_page(page_id)
        self._update_tab_selection(page_id)
    
    def _show_page(self, page_id):
        """Show the specified page and hide others."""
        # Hide all pages
        for page_frame in self.pages.values():
            page_frame.grid_remove()
        
        # Show selected page
        if page_id in self.pages:
            self.pages[page_id].grid(row=0, column=0, sticky="nsew", padx=24, pady=24)
    
    def _update_tab_selection(self, active_page):
        """Update the tab bar to show the active page selection."""
        for page_id, button in self.tab_buttons.items():
            if page_id == active_page:
                button.configure(style='TabNavActive.TButton')
            else:
                button.configure(style='TabNav.TButton')
    
    def _create_file_selection_page(self):
        """Create the file selection page with modern ERP styling."""
        # Main page frame
        page_frame = ttk.Frame(self.content_frame, style='ContentPage.TFrame')
        
        # Test name input above header
        self.test_name_var = tk.StringVar()
        testname_frame = ttk.Frame(page_frame, style='PageHeader.TFrame')
        testname_frame.pack(fill=tk.X, pady=(0, 8))
        
        testname_label = ttk.Label(testname_frame, text="Test Name", style='FieldLabel.TLabel')
        testname_label.pack(anchor=tk.W)
        
        testname_entry = ttk.Entry(testname_frame, textvariable=self.test_name_var, style='Modern.TEntry', font=('Segoe UI', 10))
        testname_entry.pack(fill=tk.X, pady=(4, 0))
        
        testname_help = ttk.Label(testname_frame, text="Allowed: letters, numbers, _ - . (no spaces)", style='Caption.TLabel')
        testname_help.pack(anchor=tk.W, pady=(2, 8))

        # Page header
        header_frame = ttk.Frame(page_frame, style='PageHeader.TFrame')
        header_frame.pack(fill=tk.X, pady=(0, 24))
        
        title_label = ttk.Label(header_frame, text="File Selection", style='PageTitle.TLabel')
        title_label.pack(anchor=tk.W)
        
        subtitle_label = ttk.Label(header_frame, 
                                 text="Select and load your source and target data files for comparison", 
                                 style='PageSubtitle.TLabel')
        subtitle_label.pack(anchor=tk.W, pady=(4, 0))
        
        # Content area with cards
        content_frame = ttk.Frame(page_frame, style='PageContent.TFrame')
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # File selection cards
        cards_frame = ttk.Frame(content_frame, style='PageContent.TFrame')
        cards_frame.pack(fill=tk.X, pady=(0, 24))
        
        # Configure grid for two columns
        cards_frame.grid_columnconfigure(0, weight=1)
        cards_frame.grid_columnconfigure(1, weight=1)
        
        # Source file card
        source_card = self._create_file_card(cards_frame, "Source File", "📄")
        source_card.grid(row=0, column=0, sticky="ew", padx=(0, 12))
        
        # Target file card
        target_card = self._create_file_card(cards_frame, "Target File", "📄")
        target_card.grid(row=0, column=1, sticky="ew", padx=(12, 0))
        
        # Action buttons
        actions_frame = ttk.Frame(content_frame, style='PageContent.TFrame')
        actions_frame.pack(fill=tk.X, pady=16)
        
        self.load_files_btn = ttk.Button(
            actions_frame,
            text="📂 Load Files & Analyse Columns",
            style='Primary.TButton',
            command=self._load_files
        )
        self.load_files_btn.pack(anchor=tk.W)
        
        return page_frame
    
    def _create_file_card(self, parent, title, icon):
        """Create a modern file selection card with improved layout."""
        # Card with white interior and gray header; thicker border variant for Target
        frame_style = 'FileCard.Source.TLabelframe' if title == "Source File" else 'FileCard.Target.TLabelframe'
        card_frame = ttk.LabelFrame(parent, text=f"{icon} {title}", style=frame_style)
        
        # Inner container
        inner_frame = ttk.Frame(card_frame, style='FileCard.TFrame')
        inner_frame.pack(fill=tk.BOTH, expand=True, padx=16, pady=16)
        
        # Instructions label
        instruction_text = "Select your source data file" if title == "Source File" else "Select your target data file"
        instruction_label = ttk.Label(inner_frame, text=instruction_text, style='Caption.TLabel')
        instruction_label.pack(anchor=tk.W, pady=(0, 8))
        
        # File path row
        path_frame = ttk.Frame(inner_frame, style='FileCard.TFrame')
        path_frame.pack(fill=tk.X, pady=(0, 12))
        
        if title == "Source File":
            self.source_path_var = tk.StringVar()
            path_entry = ttk.Entry(path_frame, textvariable=self.source_path_var, 
                                 style='Modern.TEntry', font=('Segoe UI', 10))
            browse_cmd = self._browse_source_file
        else:
            self.target_path_var = tk.StringVar()
            path_entry = ttk.Entry(path_frame, textvariable=self.target_path_var, 
                                 style='Modern.TEntry', font=('Segoe UI', 10))
            browse_cmd = self._browse_target_file
        
        path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 12))
        
        browse_btn = ttk.Button(path_frame, text="📁 Browse", style='Secondary.TButton', 
                              command=browse_cmd)
        browse_btn.pack(side=tk.RIGHT)
        
        # Single status line; hidden until a file is selected
        status_frame = ttk.Frame(inner_frame, style='FileCard.TFrame')
        status_frame.pack(fill=tk.X)
        if title == "Source File":
            self.source_status_label = ttk.Label(status_frame, text="", style='FileInfo.TLabel')
            self.source_status_label.pack(anchor=tk.W, pady=(6, 0))
        else:
            self.target_status_label = ttk.Label(status_frame, text="", style='FileInfo.TLabel')
            self.target_status_label.pack(anchor=tk.W, pady=(6, 0))
        
        return card_frame
        content_frame = ttk.Frame(scrollable_frame, style='TFrame', padding="32")
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # File selection container - horizontal layout for source and target
        files_container = ttk.Frame(content_frame, style='TFrame')
        files_container.pack(fill=tk.X, pady=(0, 20))
        
        # Configure grid weights for equal distribution
        files_container.grid_columnconfigure(0, weight=1)
        files_container.grid_columnconfigure(1, weight=1)
        
        # Source file section with modern card styling
        source_card = ttk.LabelFrame(files_container, text="Source File", style='FileCard.TLabelframe', padding="24")
        source_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        
        # Source file input row
        source_input_frame = ttk.Frame(source_card, style='FileCard.TFrame')
        source_input_frame.pack(fill=tk.X, pady=(0, 12))
        
        self.source_path_var = tk.StringVar()
        source_entry = ttk.Entry(source_input_frame, textvariable=self.source_path_var, 
                               style='Modern.TEntry', font=('Segoe UI', 10), width=50)
        source_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        
        source_browse_btn = ttk.Button(source_input_frame, text="🔍", 
                                     command=self._browse_source_file, style='Secondary.TButton', width=3)
        source_browse_btn.pack(side=tk.RIGHT)
        
        # Source file info with modern styling
        self.source_info_label = ttk.Label(source_card, text="Ready for Load", 
                                         style='FileInfo.TLabel')
        self.source_info_label.pack(anchor=tk.W)
        
        # Target file section with modern card styling - positioned to the right
        target_card = ttk.LabelFrame(files_container, text="Target File", style='FileCard.TLabelframe', padding="24")
        target_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        
        # Target file input row
        target_input_frame = ttk.Frame(target_card, style='FileCard.TFrame')
        target_input_frame.pack(fill=tk.X, pady=(0, 12))
        
        self.target_path_var = tk.StringVar()
        target_entry = ttk.Entry(target_input_frame, textvariable=self.target_path_var, 
                               style='Modern.TEntry', font=('Segoe UI', 10), width=50)
        target_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        
        target_browse_btn = ttk.Button(target_input_frame, text="🔍", 
                                     command=self._browse_target_file, style='Secondary.TButton', width=3)
        target_browse_btn.pack(side=tk.RIGHT)
        
        # Target file info with modern styling
        self.target_info_label = ttk.Label(target_card, text="Ready for Load", 
                                         style='FileInfo.TLabel')
        self.target_info_label.pack(anchor=tk.W)
        
        # Action section with prominent button - moved up
        action_frame = ttk.Frame(content_frame, style='TFrame')
        action_frame.pack(fill=tk.X, pady=(20, 24))
        
        # Load files button with modern styling
        load_files_btn = ttk.Button(action_frame, text="🔍 Load Files & Analyse Columns", 
                                  command=self._load_files, style='Light.TButton')
        load_files_btn.pack(anchor=tk.CENTER)
        
        # Help text
        help_text = ttk.Label(action_frame, 
                             text="Select both source and target files, then click to analyse column structures", 
                             style='Caption.TLabel')
        help_text.pack(anchor=tk.CENTER, pady=(8, 0))
        
        # Configuration section with modern card styling - moved to bottom
        config_card = ttk.LabelFrame(content_frame, text="Configuration Management", 
                                   style='TLabelframe', padding="24")
        config_card.pack(fill=tk.X, pady=(0, 24))
        
        # Configuration description
        config_desc = ttk.Label(config_card, 
                              text="Save and load column mapping configurations for reuse",
                              style='Caption.TLabel')
        config_desc.pack(anchor=tk.W, pady=(0, 12))
        
        # Configuration buttons with modern styling
        config_buttons = ttk.Frame(config_card, style='TFrame')
        config_buttons.pack(fill=tk.X)
        
        save_config_btn = ttk.Button(config_buttons, text="💾 Save Configuration", 
                                   command=self._save_configuration, style='Secondary.TButton')
        save_config_btn.pack(side=tk.LEFT, padx=(0, 12))
        
        load_config_btn = ttk.Button(config_buttons, text="📂 Load Configuration", 
                                   command=self._load_configuration, style='Secondary.TButton')
        load_config_btn.pack(side=tk.LEFT)
    
    def _create_data_preview_page(self):
        """Create the data preview page with modern ERP styling."""
        # Main page frame
        page_frame = ttk.Frame(self.content_frame, style='ContentPage.TFrame')
        
        # Header removed to increase real estate; controls repositioned with stats
        
        # Content area
        content_frame = ttk.Frame(page_frame, style='PageContent.TFrame')
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create the modern data preview widget (suppress internal header)
        self.data_preview_widget = ModernDataPreview(content_frame, show_header=False, compact_stats=True)
        self.data_preview_widget.pack(fill=tk.BOTH, expand=True)
        
        # Dataset toggles aligned with overview metrics on the right
        self.preview_file_var = tk.StringVar(value="source")
        toggle_frame = ttk.Frame(self.data_preview_widget.stats_panel.controls_frame, style='PageContent.TFrame')
        ttk.Label(toggle_frame, text="Dataset:", style='Stats.Caption.TLabel').pack(side=tk.LEFT, padx=(0, 12))
        ttk.Radiobutton(toggle_frame, text="📄 Source Dataset", variable=self.preview_file_var, value="source", command=self._switch_preview_file, style='Modern.TRadiobutton').pack(side=tk.LEFT, padx=(0, 16))
        ttk.Radiobutton(toggle_frame, text="🎯 Target Dataset", variable=self.preview_file_var, value="target", command=self._switch_preview_file, style='Modern.TRadiobutton').pack(side=tk.LEFT)
        try:
            self.data_preview_widget.stats_panel.add_right_controls(toggle_frame)
        except Exception:
            toggle_frame.grid(row=0, column=0, sticky=tk.E)
        
        # Set up callbacks for the data preview widget
        self.data_preview_widget.set_callbacks(
            on_file_loaded=self._on_preview_file_loaded,
            on_column_selected=self._on_preview_column_selected
        )
        
        return page_frame
    
    def _create_quality_score_page(self):
        """Create the data quality scoring page with modern ERP styling."""
        # Main page frame
        page_frame = ttk.Frame(self.content_frame, style='ContentPage.TFrame')
        
        # Page header removed to gain real estate
        
        # Content area
        content_frame = ttk.Frame(page_frame, style='PageContent.TFrame')
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create quality score widget
        self.quality_score_widget = QualityScoreWidget(content_frame)
        self.quality_score_widget.pack(fill=tk.BOTH, expand=True)
        
        # Set up callbacks for quality analysis completion
        self.quality_score_widget.set_callbacks(
            on_analysis_complete=self._on_quality_analysed
        )
        
        return page_frame
    
    def _create_column_config_page(self):
        """Create the column configuration page with modern ERP styling."""
        # Main page frame with light gray background to match screen
        page_frame = ttk.Frame(self.content_frame, style='ColumnConfig.TFrame')
        
        # Page header with light gray background (kept for spacing, no title/subtitle)
        header_frame = ttk.Frame(page_frame, style='ColumnConfig.TFrame')
        header_frame.pack(fill=tk.X, pady=(0, 8))
        
        # Content area with light gray background
        content_frame = ttk.Frame(page_frame, style='ColumnConfig.TFrame')
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create column mapping interface using ColumnMappingFrame (dropdown-based)
        self.column_mapping_frame = ColumnMappingFrame(content_frame)
        self.column_mapping_frame.frame.pack(fill=tk.BOTH, expand=True)
        
        return page_frame
    
    def _create_execution_page(self):
        """Create the execution and results page with modern ERP styling."""
        # Main page frame
        page_frame = ttk.Frame(self.content_frame, style='ContentPage.TFrame')
        
        # Page header removed to maximize vertical real estate
        
        # Content area
        content_frame = ttk.Frame(page_frame, style='PageContent.TFrame')
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Execution section
        execution_card = ttk.LabelFrame(content_frame, text="🚀 Run Comparison", 
                                      style='Card.TLabelframe')
        execution_card.pack(fill=tk.X, pady=(0, 8))
        
        # Execution description
        exec_desc = ttk.Label(execution_card, 
                            text="Execute the data comparison with your configured settings",
                            style='CardBody.TLabel')
        exec_desc.pack(anchor=tk.W, pady=(0, 8))
        
        # Execution buttons
        # Execution buttons with improved spacing and grouping
        exec_buttons = ttk.Frame(execution_card, style='TFrame')
        exec_buttons.pack(fill=tk.X, pady=(8, 0), padx=(10, 0))
        
        # Primary action button (larger, more prominent)
        self.execute_btn = ttk.Button(exec_buttons, text="▶️ Run Comparison", 
                                     command=self._run_comparison, style='Primary.TButton')
        self.execute_btn.pack(side=tk.LEFT, padx=(0, 16))
        
        # Secondary action button
        clear_results_btn = ttk.Button(exec_buttons, text="🗑️ Clear Results", 
                                      command=self._clear_results, style='Secondary.TButton')
        clear_results_btn.pack(side=tk.LEFT)
        
        # Status indicator below primary action in green
        status_frame = ttk.Frame(execution_card, style='TFrame')
        status_frame.pack(fill=tk.X, pady=(6, 0))
        self.status_label = ttk.Label(status_frame, text="Ready to execute", 
                                     style='ExecReady.TLabel')
        self.status_label.pack(anchor=tk.W, padx=(10, 0))
        
        # Results section with improved spacing
        results_card = ttk.LabelFrame(content_frame, text="📊 Comparison Results", 
                                    style='Card.TLabelframe')
        results_card.pack(fill=tk.BOTH, expand=True, pady=(24, 0))
        
        # Results text area with modern styling and better padding
        results_frame = ttk.Frame(results_card, style='TFrame')
        results_frame.pack(fill=tk.BOTH, expand=True, padx=16, pady=16)
        
        # Create results text widget with modern ERP colors
        self.results_text = scrolledtext.ScrolledText(results_frame, 
                                                    height=15, 
                                                    font=('Consolas', 10),
                                                    bg=ModernERPTheme.COLORS['content_bg'],
                                                    fg=ModernERPTheme.COLORS['text_primary'],
                                                    selectbackground=ModernERPTheme.COLORS['accent_primary'],
                                                    selectforeground=ModernERPTheme.COLORS['content_bg'],
                                                    insertbackground=ModernERPTheme.COLORS['text_primary'],
                                                    relief='flat',
                                                    borderwidth=1)
        self.results_text.pack(fill=tk.BOTH, expand=True)
        
        # Results actions with improved layout
        results_actions = ttk.Frame(results_card, style='TFrame')
        results_actions.pack(fill=tk.X, padx=16, pady=(0, 16))
        
        self.open_output_btn = ttk.Button(results_actions, text="📂 Open Output Folder", 
                                        command=self._open_output_folder, style='Secondary.TButton',
                                        state=tk.DISABLED)
        self.open_output_btn.pack(side=tk.LEFT)
        
        # Export options removed; results are saved to the output location
        return page_frame
    
    # Callback methods for data preview and quality analysis
    def _switch_preview_file(self):
        """Switch between source and target file preview."""
        selected_file = self.preview_file_var.get()
        
        if selected_file == "source":
            if hasattr(self, 'loaded_source_path') and self.loaded_source_path:
                self.data_preview_widget.load_file(self.loaded_source_path)
                self._show_no_data_message("Source dataset loaded.")
            else:
                # Keep current preview to preserve Column Details; just inform the user
                self._show_no_data_message("No source file loaded. Preview unchanged.")
        elif selected_file == "target":
            if hasattr(self, 'loaded_target_path') and self.loaded_target_path:
                self.data_preview_widget.load_file(self.loaded_target_path)
                self._show_no_data_message("Target dataset loaded.")
            else:
                # Keep current preview to preserve Column Details; just inform the user
                self._show_no_data_message("No target file loaded. Preview unchanged.")
    
    def _show_no_data_message(self, message: str):
        """Show a message when no data is available for preview."""
        # This could be enhanced to show a proper message in the preview widget
        print(f"Data Preview: {message}")
    
    def _on_preview_file_loaded(self, preview_data: Dict[str, Any]):
        """Handle when a file is loaded in the data preview."""
        # This callback can be used to update other parts of the UI
        # based on the preview data, such as auto-populating column mappings
        pass
    
    def _on_preview_column_selected(self, column_name: str):
        """Handle when a column is selected in the data preview."""
        # This callback can be used to highlight or focus on specific columns
        # in other parts of the application
        pass
    
    def _on_quality_analysed(self, quality_report: Dict[str, Any]):
        """Handle when quality analysis is completed."""
        # Update status with quality insights
        if quality_report and 'overall_score' in quality_report:
            score = quality_report['overall_score']
            level = quality_report.get('quality_level', 'Unknown')
            self.status_var.set(f"Quality Analysis Complete - Overall Score: {score:.1f}% ({level})")
        
        # Navigate to quality score page to show results
        self._navigate_to_page('quality_score')
    
    def _create_status_bar(self, parent):
        """Create a modern status bar with enhanced ERP-style spacing."""
        status_frame = ttk.Frame(parent, style='PageContent.TFrame')
        status_frame.grid(row=2, column=0, sticky=tk.EW, padx=32, pady=(8, 20))
        
        # Add a subtle separator line with better spacing
        separator = ttk.Separator(status_frame, orient='horizontal')
        separator.pack(fill=tk.X, pady=(0, 12))
        
        self.status_var = tk.StringVar(value="Ready")
        status_label = ttk.Label(status_frame, textvariable=self.status_var, style='FooterCaption.TLabel')
        status_label.pack(side=tk.LEFT, padx=(4, 0))
        
        # Version info on the right with better spacing
        version_label = ttk.Label(status_frame, text="v1.0", style='FooterCaption.TLabel')
        version_label.pack(side=tk.RIGHT, padx=(0, 4))
    
    def _browse_source_file(self):
        """Browse for source file and show status bullet only when selected."""
        file_path = filedialog.askopenfilename(
            title="Select Source File",
            filetypes=[
                ("All Supported", "*.csv;*.xlsx;*.xls"),
                ("CSV Files", "*.csv"),
                ("Excel Files", "*.xlsx;*.xls"),
                ("All Files", "*.*")
            ]
        )
        
        if file_path:
            # Update path
            self.source_path_var.set(file_path)
            # Show green bullet indicating the file is selected and ready
            if hasattr(self, 'source_status_label'):
                self.source_status_label.configure(text="• Ready for Load", foreground="#10b981")
            # Store the source file path for later loading and preview
            self.loaded_source_path = file_path
            # Do NOT auto-load here; loading occurs via the "Load Files" action
            # Keep preview logic unchanged if the user explicitly has source selected
            if hasattr(self, 'preview_file_var') and self.preview_file_var.get() == "source":
                self.data_preview_widget.load_file(file_path)
        else:
            # Clear status when no file is selected
            if hasattr(self, 'source_status_label'):
                self.source_status_label.configure(text="")
    
    def _browse_target_file(self):
        """Browse for target file and show status bullet only when selected."""
        file_path = filedialog.askopenfilename(
            title="Select Target File",
            filetypes=[
                ("All Supported", "*.csv;*.xlsx;*.xls"),
                ("CSV Files", "*.csv"),
                ("Excel Files", "*.xlsx;*.xls"),
                ("All Files", "*.*")
            ]
        )
        
        if file_path:
            # Update path
            self.target_path_var.set(file_path)
            # Show green bullet indicating the file is selected and ready
            if hasattr(self, 'target_status_label'):
                self.target_status_label.configure(text="• Ready for Load", foreground="#22c55e")
            # Store the target file path for later loading and preview
            self.loaded_target_path = file_path
            # Do NOT auto-load here; loading occurs via the "Load Files" action
            # Keep preview logic unchanged if the user explicitly has target selected
            if hasattr(self, 'preview_file_var') and self.preview_file_var.get() == "target":
                self.data_preview_widget.load_file(file_path)
        else:
            # Clear status when no file is selected
            if hasattr(self, 'target_status_label'):
                self.target_status_label.configure(text="")
    
    def _update_file_info(self, file_path: str, info_label: ttk.Label, status_label: ttk.Label = None):
        """Update file information display with status indicator."""
        try:
            info = get_file_info(file_path)
            info_text = f"Type: {info['file_type']} | Size: {info['size_mb']:.2f} MB | Rows: {info['row_count']:,} | Columns: {info['column_count']}"
            info_label.config(text=info_text)
            
            if status_label:
                status_label.config(text="✓ File loaded successfully", foreground='green')
        except Exception as e:
            info_label.config(text="Ready for Load")
            if status_label:
                status_label.config(text="● Ready for Load", foreground='#666666')
    
    def _load_files(self):
        """Load both files and analyse columns."""
        source_path = self.source_path_var.get().strip()
        target_path = self.target_path_var.get().strip()
        
        if not source_path or not target_path:
            messagebox.showerror("Error", "Please select both source and target files.")
            return
        
        try:
            self.status_var.set("Loading files...")
            self.root.update()
            
            # Load source file
            self.source_df = load_file(source_path)
            
            # Load target file
            self.target_df = load_file(target_path)
            
            # Update status indicators to show successful load
            if hasattr(self, 'source_status_label'):
                self.source_status_label.config(text="✓ File loaded successfully", foreground="#10b981")
            if hasattr(self, 'target_status_label'):
                self.target_status_label.config(text="✓ File loaded successfully", foreground="#22c55e")
            
            # Load files into data preview widget for real-time analysis
            # Start with source file preview (default selection)
            self.data_preview_widget.load_file(source_path)
            
            # Store file paths for preview switching
            self.loaded_source_path = source_path
            self.loaded_target_path = target_path
            
            # Update column mapping
            self.column_mapping_frame.update_columns(
                list(self.source_df.columns),
                list(self.target_df.columns),
                source_df=self.source_df
            )
            
            # Switch to data preview page first to show the loaded data
            self._navigate_to_page('data_preview')
            
            # Set DataFrames for quality analysis and trigger analysis for source file
            self.quality_score_widget.set_dataframes(source_df=self.source_df, target_df=self.target_df)
            
            self.status_var.set("Files loaded successfully. Review data preview and configure column mappings.")
            messagebox.showinfo("Success", 
                              "Files loaded successfully! Review the data preview and then configure column mappings.")
            
        except DataLoadError as e:
            messagebox.showerror("Data Load Error", str(e))
            self.status_var.set("Error loading files")
        except Exception as e:
            messagebox.showerror("Error", f"Unexpected error loading files: {str(e)}")
            self.status_var.set("Error loading files")
    
    def _run_comparison(self):
        """Run the data comparison in a separate thread.

        Validates the optional Test Name input to ensure Windows-friendly naming.
        If provided, the name must contain only letters, digits, underscore, hyphen,
        or dot, and must not include spaces.
        """
        if self.source_df is None or self.target_df is None:
            messagebox.showerror("Error", "Please load both files first.")
            return
        
        # Validate optional test name
        test_name = ""
        if hasattr(self, 'test_name_var'):
            raw_name = self.test_name_var.get().strip()
            if raw_name:
                if not re.match(r'^[A-Za-z0-9._-]+$', raw_name):
                    messagebox.showwarning("Invalid Test Name", "Use only letters, numbers, _ - . and no spaces.")
                    return
                if raw_name.endswith('.') or raw_name.endswith(' '):
                    messagebox.showwarning("Invalid Test Name", "Name must not end with a space or dot.")
                    return
                test_name = raw_name
        
        # Get configuration
        column_mappings = self.column_mapping_frame.get_column_mappings()
        primary_keys = self.column_mapping_frame.get_primary_keys()
        conformance_rules = self.column_mapping_frame.get_conformance_rules()
        precision_rules = self.column_mapping_frame.get_precision_rules()
        
        if not column_mappings:
            messagebox.showerror("Error", "Please configure at least one column mapping.")
            return
        
        if not primary_keys:
            messagebox.showerror("Error", "Please select at least one primary key column.")
            return
        
        # Run comparison in separate thread
        self.execute_btn.config(state=tk.DISABLED)
        
        def comparison_worker():
            progress_dialog = ProgressDialog(self.root, "Running Comparison")
            
            try:
                # Run comparison
                progress_dialog.update_status("Applying conformance rules...")
                
                self.comparison_results = self.comparison_engine.run_comparison(
                    self.source_df,
                    self.target_df,
                    column_mappings,
                    primary_keys,
                    conformance_rules,
                    precision_rules
                )
                
                if progress_dialog.cancelled:
                    return
                
                progress_dialog.update_status("Generating reports...")
                
                # Generate reports, passing optional test name
                report_paths = self.report_generator.generate_reports(self.comparison_results, test_name=test_name)
                
                progress_dialog.close()
                
                # Update UI on main thread
                self.root.after(0, self._comparison_completed, report_paths)
                
            except Exception as e:
                progress_dialog.close()
                self.root.after(0, self._comparison_failed, str(e))
        
        threading.Thread(target=comparison_worker, daemon=True).start()
    
    def _comparison_completed(self, report_paths: Dict[str, str]):
        """Handle successful comparison completion."""
        self.execute_btn.config(state=tk.NORMAL)
        self.open_output_btn.config(state=tk.NORMAL)
        
        # Display results
        self._display_results()
        
        # Switch to execution/results page
        self._navigate_to_page('execution')
        
        self.status_var.set("Comparison completed successfully")
        messagebox.showinfo("Success", f"Comparison completed! Reports generated in:\n{self.report_generator.get_output_directory()}")
    
    def _comparison_failed(self, error_message: str):
        """Handle comparison failure."""
        self.execute_btn.config(state=tk.NORMAL)
        self.status_var.set("Comparison failed")
        messagebox.showerror("Comparison Error", f"Comparison failed:\n{error_message}")
    
    def _display_results(self):
        """Display comparison results in the text area."""
        if not self.comparison_results:
            return
        
        self.results_text.delete(1.0, tk.END)
        
        stats = self.comparison_results['summary_statistics']
        
        results_text = f"""DATA COMPARISON RESULTS
{'=' * 50}

SUMMARY STATISTICS:
  Total Source Records:     {stats['total_source_records']:,}
  Total Target Records:     {stats['total_target_records']:,}
  Matched Records:          {stats['matched_records']:,}
  Mismatched Records:       {stats['mismatched_records']:,}
  Source-Only Records:      {stats['source_only_records']:,}
  Target-Only Records:      {stats['target_only_records']:,}
  
  Overall Match Rate:       {stats['match_rate_percentage']:.2f}%
  Source Data Coverage:     {stats['data_completeness']['source_coverage']:.2f}%
  Target Data Coverage:     {stats['data_completeness']['target_coverage']:.2f}%

COLUMN-LEVEL ANALYSIS:
"""
        
        for column, analysis in stats.get('column_analysis', {}).items():
            results_text += f"""  {column}:
    Total Comparisons: {analysis['total_comparisons']:,}
    Mismatches:        {analysis['mismatches']:,}
    Match Rate:        {analysis['match_rate']:.2f}%
    
"""
        
        self.results_text.insert(tk.END, results_text)
    
    def _open_output_folder(self):
        """Open the output folder in file explorer."""
        if self.report_generator.get_output_directory():
            import subprocess
            subprocess.Popen(f'explorer "{self.report_generator.get_output_directory()}"')
    
    def _clear_results(self):
        """Clear the results display."""
        self.results_text.delete(1.0, tk.END)
        self.open_output_btn.config(state=tk.DISABLED)
    
    def _save_configuration(self):
        """Save current configuration to file."""
        if not hasattr(self, 'column_mapping_frame'):
            messagebox.showwarning("Warning", "No configuration to save.")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Save Configuration",
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")]
        )
        
        if file_path:
            try:
                config_data = {
                    'source_file_path': self.source_path_var.get(),
                    'target_file_path': self.target_path_var.get(),
                    'column_mappings': self.column_mapping_frame.get_column_mappings(),
                    'primary_key_columns': self.column_mapping_frame.get_primary_keys(),
                    'conformance_rules': self.column_mapping_frame.get_conformance_rules(),
                    'precision_rules': self.column_mapping_frame.get_precision_rules()
                }
                
                self.config_manager.save_config(config_data, file_path)
                messagebox.showinfo("Success", "Configuration saved successfully!")
                
            except ConfigurationError as e:
                messagebox.showerror("Error", f"Failed to save configuration: {str(e)}")
    
    def _load_configuration(self):
        """Load configuration from file."""
        file_path = filedialog.askopenfilename(
            title="Load Configuration",
            filetypes=[("JSON Files", "*.json"), ("All Files", "*.*")]
        )
        
        if file_path:
            try:
                config_data = self.config_manager.load_config(file_path)
                
                # Update file paths
                self.source_path_var.set(config_data.get('source_file_path', ''))
                self.target_path_var.set(config_data.get('target_file_path', ''))
                
                # Update file info if paths exist
                if config_data.get('source_file_path'):
                    self._update_file_info(config_data['source_file_path'], self.source_info_label, self.source_status_label)
                if config_data.get('target_file_path'):
                    self._update_file_info(config_data['target_file_path'], self.target_info_label, self.target_status_label)
                
                messagebox.showinfo("Success", "Configuration loaded successfully!")
                
            except (ConfigurationError, FileNotFoundError) as e:
                messagebox.showerror("Error", f"Failed to load configuration: {str(e)}")
    
    def _export_results(self, format_type):
        """Export comparison results to specified format."""
        if not hasattr(self, 'last_comparison_results') or not self.last_comparison_results:
            messagebox.showwarning("No Results", "No comparison results to export. Please run a comparison first.")
            return
        
        try:
            if format_type == 'csv':
                file_path = filedialog.asksaveasfilename(
                    title="Export Results as CSV",
                    defaultextension=".csv",
                    filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
                )
                if file_path:
                    # Export to CSV format
                    with open(file_path, 'w', newline='', encoding='utf-8') as f:
                        f.write(self.results_text.get(1.0, tk.END))
                    messagebox.showinfo("Success", f"Results exported to {file_path}")
                    
            elif format_type == 'excel':
                file_path = filedialog.asksaveasfilename(
                    title="Export Results as Excel",
                    defaultextension=".xlsx",
                    filetypes=[("Excel Files", "*.xlsx"), ("All Files", "*.*")]
                )
                if file_path:
                    # Export to Excel format (basic text export)
                    import pandas as pd
                    df = pd.DataFrame({'Results': [self.results_text.get(1.0, tk.END)]})
                    df.to_excel(file_path, index=False)
                    messagebox.showinfo("Success", f"Results exported to {file_path}")
                    
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export results: {str(e)}")
    

def create_application():
    """
    Factory function to create and configure the main application.
    
    Returns:
        tuple: (ApplicationUI instance, root window)
    """
    # Create the main tkinter window
    root = tk.Tk()
    
    # Set application icon and title
    root.title("Data Comparison Utility v1.0")
    root.geometry("1200x800")
    root.minsize(800, 600)
    
    # Center the window on screen
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (root.winfo_width() // 2)
    y = (root.winfo_screenheight() // 2) - (root.winfo_height() // 2)
    root.geometry(f"+{x}+{y}")
    
    # Initialize the application UI
    app = ApplicationUI(root)
    
    return app, root


if __name__ == "__main__":
    # For testing the UI independently
    app, root = create_application()
    root.mainloop()