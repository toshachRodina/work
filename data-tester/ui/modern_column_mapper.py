"""
Modern Column Mapping Widget with Drag-and-Drop Functionality.

This module implements a modern, intuitive column mapping interface inspired by
Alteryx Designer and Tableau Prep, featuring drag-and-drop column mapping,
visual feedback, and a clean three-panel layout.

Author: AI Assistant
Version: 1.0
"""

import tkinter as tk
from tkinter import ttk
from typing import Dict, List, Any, Optional, Callable
from ui.modern_styles import ModernERPStyler, ModernERPTheme, DragDropMixin


class ColumnItem(ttk.Frame, DragDropMixin):
    """A draggable column item widget."""
    
    def __init__(self, parent, column_name: str, column_type: str = "text", **kwargs):
        """Initialize the column item."""
        super().__init__(parent, **kwargs)
        DragDropMixin.__init__(self)
        
        self.column_name = column_name
        self.column_type = column_type
        self.styler = ModernERPStyler()
        
        self._create_widgets()
        self._setup_drag_drop()
    
    def _create_widgets(self):
        """Create the column item widgets."""
        # Configure the frame
        self.configure(style='Card.TFrame', padding=8)
        
        # Column type icon
        type_icon = self._get_type_icon(self.column_type)
        self.icon_label = ttk.Label(self, text=type_icon, font=('Segoe UI', 12))
        self.icon_label.pack(side=tk.LEFT, padx=(0, 8))
        
        # Column name
        self.name_label = ttk.Label(self, text=self.column_name, 
                                  style='Body.TLabel', font=('Segoe UI', 10))
        self.name_label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Drag handle
        self.drag_handle = ttk.Label(self, text="⋮⋮", font=('Segoe UI', 10),
                                   foreground=ModernERPTheme.COLORS['text_muted'])
        self.drag_handle.pack(side=tk.RIGHT)
    
    def _get_type_icon(self, column_type: str) -> str:
        """Get icon for column type."""
        icons = {
            'text': '📝',
            'number': '🔢',
            'date': '📅',
            'boolean': '☑️',
            'float': '🔢',
            'integer': '🔢',
            'datetime': '📅',
            'object': '📝'
        }
        return icons.get(column_type.lower(), '📄')
    
    def _setup_drag_drop(self):
        """Set up drag and drop functionality."""
        # Make the entire frame draggable
        self.make_draggable(self, data={
            'column_name': self.column_name,
            'column_type': self.column_type,
            'source_widget': self
        })
        
        # Also make child widgets draggable
        for child in [self.icon_label, self.name_label, self.drag_handle]:
            self.make_draggable(child, data={
                'column_name': self.column_name,
                'column_type': self.column_type,
                'source_widget': self
            })


class MappingConnection(ttk.Frame):
    """Visual representation of a column mapping connection."""
    
    def __init__(self, parent, source_column: str, target_column: str, 
                 mapping_id: str, **kwargs):
        """Initialize the mapping connection."""
        super().__init__(parent, **kwargs)
        
        self.source_column = source_column
        self.target_column = target_column
        self.mapping_id = mapping_id
        self.styler = ModernERPStyler()
        
        # Mapping configuration
        self.is_primary_key = tk.BooleanVar()
        self.conformance_rule = tk.StringVar(value="none")
        self.precision_value = tk.StringVar()
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create the mapping connection widgets."""
        # Configure the frame with modern styling
        self.configure(style='Card.TFrame', padding=12)
        
        # Main container
        main_frame = ttk.Frame(self, style='Modern.TFrame')
        main_frame.pack(fill=tk.X, expand=True)
        
        # Left side - Source column
        source_frame = ttk.Frame(main_frame, style='Modern.TFrame')
        source_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        source_label = ttk.Label(source_frame, text="📄", font=('Segoe UI', 12))
        source_label.pack(side=tk.LEFT, padx=(0, 8))
        
        source_name = ttk.Label(source_frame, text=self.source_column,
                              style='Body.TLabel', font=('Segoe UI', 10, 'bold'))
        source_name.pack(side=tk.LEFT)
        
        # Center - Connection arrow and controls
        center_frame = ttk.Frame(main_frame, style='Modern.TFrame')
        center_frame.pack(side=tk.LEFT, padx=16)
        
        # Connection arrow
        arrow_label = ttk.Label(center_frame, text="→", 
                              font=('Segoe UI', 16, 'bold'),
                              foreground=ModernERPTheme.COLORS['primary'])
        arrow_label.pack()
        
        # Primary key checkbox
        pk_frame = ttk.Frame(center_frame, style='Modern.TFrame')
        pk_frame.pack(pady=(4, 0))
        
        pk_check = ttk.Checkbutton(pk_frame, text="🔑", variable=self.is_primary_key,
                                 style='Modern.TCheckbutton')
        pk_check.pack()
        
        # Right side - Target column
        target_frame = ttk.Frame(main_frame, style='Modern.TFrame')
        target_frame.pack(side=tk.RIGHT, fill=tk.X, expand=True)
        
        target_name = ttk.Label(target_frame, text=self.target_column,
                              style='Body.TLabel', font=('Segoe UI', 10, 'bold'))
        target_name.pack(side=tk.RIGHT)
        
        target_label = ttk.Label(target_frame, text="📄", font=('Segoe UI', 12))
        target_label.pack(side=tk.RIGHT, padx=(8, 0))
        
        # Configuration panel (initially hidden)
        self.config_frame = ttk.Frame(self, style='Modern.TFrame')
        
        # Conformance rules
        conf_label = ttk.Label(self.config_frame, text="Conformance Rules:",
                             style='Caption.TLabel')
        conf_label.grid(row=0, column=0, sticky=tk.W, padx=(0, 8))
        
        conf_combo = ttk.Combobox(self.config_frame, textvariable=self.conformance_rule,
                                values=["none", "uppercase", "lowercase", "trim", "trim_uppercase"],
                                style='Modern.TCombobox', width=15)
        conf_combo.grid(row=0, column=1, padx=(0, 16))
        
        # Precision rules (for numeric columns)
        prec_label = ttk.Label(self.config_frame, text="Precision:",
                             style='Caption.TLabel')
        prec_label.grid(row=0, column=2, sticky=tk.W, padx=(0, 8))
        
        prec_entry = ttk.Entry(self.config_frame, textvariable=self.precision_value,
                             style='Modern.TEntry', width=10)
        prec_entry.grid(row=0, column=3)
        
        # Delete button
        delete_btn = ttk.Button(self.config_frame, text="🗑️ Remove",
                              command=self._delete_mapping,
                              style='Secondary.TButton')
        delete_btn.grid(row=0, column=4, padx=(16, 0))
        
        # Bind click to show/hide configuration
        self.bind('<Button-1>', self._toggle_config)
        for child in [main_frame, source_frame, target_frame, center_frame]:
            child.bind('<Button-1>', self._toggle_config)
    
    def _toggle_config(self, event=None):
        """Toggle the configuration panel visibility."""
        if self.config_frame.winfo_viewable():
            self.config_frame.pack_forget()
        else:
            self.config_frame.pack(fill=tk.X, pady=(8, 0))
    
    def _delete_mapping(self):
        """Delete this mapping."""
        if hasattr(self.master, 'remove_mapping'):
            self.master.remove_mapping(self.mapping_id)
    
    def get_config(self) -> Dict[str, Any]:
        """Get the mapping configuration."""
        return {
            'source_column': self.source_column,
            'target_column': self.target_column,
            'is_primary_key': self.is_primary_key.get(),
            'conformance_rule': self.conformance_rule.get(),
            'precision': self.precision_value.get()
        }


class ModernColumnMapper(ttk.Frame, DragDropMixin):
    """Modern column mapping widget with drag-and-drop functionality."""
    
    def __init__(self, parent, **kwargs):
        """Initialize the modern column mapper."""
        super().__init__(parent, **kwargs)
        DragDropMixin.__init__(self)
        
        self.styler = ModernERPStyler()
        self.source_columns = []
        self.target_columns = []
        self.mappings = {}
        self.mapping_counter = 0
        
        # Callbacks
        self.on_mapping_changed = None
        
        self._create_widgets()
        self._setup_layout()
    
    def _create_widgets(self):
        """Create the main widget structure."""
        # Configure main frame
        self.configure(style='Modern.TFrame', padding=16)
        
        # Title
        title_label = self.styler.create_modern_label(
            self, "Column Mapping & Configuration", style='Heading'
        )
        title_label.pack(anchor=tk.W, pady=(0, 16))
        
        # Instructions
        instructions = self.styler.create_modern_label(
            self, 
            "Drag columns from source to target to create mappings. Click on mappings to configure rules.",
            style='Caption'
        )
        instructions.pack(anchor=tk.W, pady=(0, 24))
        
        # Main content area
        self.content_frame = ttk.Frame(self, style='Modern.TFrame')
        self.content_frame.pack(fill=tk.BOTH, expand=True)
    
    def _setup_layout(self):
        """Set up the three-panel layout."""
        # Configure grid
        self.content_frame.grid_columnconfigure(0, weight=1, minsize=250)  # Source
        self.content_frame.grid_columnconfigure(1, weight=2, minsize=400)  # Mappings
        self.content_frame.grid_columnconfigure(2, weight=1, minsize=250)  # Target
        self.content_frame.grid_rowconfigure(0, weight=1)
        
        # Source panel
        self._create_source_panel()
        
        # Mappings panel
        self._create_mappings_panel()
        
        # Target panel
        self._create_target_panel()
    
    def _create_source_panel(self):
        """Create the source columns panel."""
        source_frame = self.styler.create_card_frame(self.content_frame, padding=16)
        source_frame.grid(row=0, column=0, sticky=tk.NSEW, padx=(0, 8))
        
        # Header
        header_frame = ttk.Frame(source_frame, style='Modern.TFrame')
        header_frame.pack(fill=tk.X, pady=(0, 12))
        
        title = self.styler.create_modern_label(header_frame, "📄 Source Columns", 
                                              style='Heading')
        title.pack(side=tk.LEFT)
        
        count_label = self.styler.create_modern_label(header_frame, "0", 
                                                    style='Caption')
        count_label.pack(side=tk.RIGHT)
        self.source_count_label = count_label
        
        # Scrollable list
        self.source_canvas = tk.Canvas(source_frame, 
                                     bg=ModernERPTheme.COLORS['content_bg'],
                                     highlightthickness=0, height=400)
        source_scrollbar = ttk.Scrollbar(source_frame, orient="vertical", 
                                       command=self.source_canvas.yview)
        self.source_scrollable = ttk.Frame(self.source_canvas, style='Modern.TFrame')
        
        self.source_scrollable.bind(
            "<Configure>",
            lambda e: self.source_canvas.configure(scrollregion=self.source_canvas.bbox("all"))
        )
        
        self.source_canvas.create_window((0, 0), window=self.source_scrollable, anchor="nw")
        self.source_canvas.configure(yscrollcommand=source_scrollbar.set)
        
        self.source_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        source_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind mousewheel
        self.source_canvas.bind("<MouseWheel>", 
                              lambda e: self.source_canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
    
    def _create_mappings_panel(self):
        """Create the mappings panel."""
        mappings_frame = self.styler.create_card_frame(self.content_frame, padding=16)
        mappings_frame.grid(row=0, column=1, sticky=tk.NSEW, padx=8)
        
        # Header
        header_frame = ttk.Frame(mappings_frame, style='Modern.TFrame')
        header_frame.pack(fill=tk.X, pady=(0, 12))
        
        title = self.styler.create_modern_label(header_frame, "🔗 Column Mappings", 
                                              style='Heading')
        title.pack(side=tk.LEFT)
        
        count_label = self.styler.create_modern_label(header_frame, "0", 
                                                    style='Caption')
        count_label.pack(side=tk.RIGHT)
        self.mappings_count_label = count_label
        
        # Drop zone
        self.drop_zone = ttk.Frame(mappings_frame, style='Modern.TFrame')
        self.drop_zone.pack(fill=tk.BOTH, expand=True)
        
        # Initial message
        self.empty_message = self.styler.create_modern_label(
            self.drop_zone,
            "Drag source columns here to create mappings\n\n" +
            "💡 Tip: You can also drag target columns to source columns",
            style='Caption'
        )
        self.empty_message.pack(expand=True)
        
        # Scrollable mappings area
        self.mappings_canvas = tk.Canvas(self.drop_zone,
                                       bg=ModernERPTheme.COLORS['content_bg'],
                                       highlightthickness=0)
        mappings_scrollbar = ttk.Scrollbar(self.drop_zone, orient="vertical",
                                         command=self.mappings_canvas.yview)
        self.mappings_scrollable = ttk.Frame(self.mappings_canvas, style='Modern.TFrame')
        
        self.mappings_scrollable.bind(
            "<Configure>",
            lambda e: self.mappings_canvas.configure(scrollregion=self.mappings_canvas.bbox("all"))
        )
        
        self.mappings_canvas.create_window((0, 0), window=self.mappings_scrollable, anchor="nw")
        self.mappings_canvas.configure(yscrollcommand=mappings_scrollbar.set)
        
        # Set up drop zone
        self.make_drop_target(self.drop_zone, self._handle_drop)
        self.make_drop_target(self.mappings_scrollable, self._handle_drop)
    
    def _create_target_panel(self):
        """Create the target columns panel."""
        target_frame = self.styler.create_card_frame(self.content_frame, padding=16)
        target_frame.grid(row=0, column=2, sticky=tk.NSEW, padx=(8, 0))
        
        # Header
        header_frame = ttk.Frame(target_frame, style='Modern.TFrame')
        header_frame.pack(fill=tk.X, pady=(0, 12))
        
        title = self.styler.create_modern_label(header_frame, "📄 Target Columns", 
                                              style='Heading')
        title.pack(side=tk.LEFT)
        
        count_label = self.styler.create_modern_label(header_frame, "0", 
                                                    style='Caption')
        count_label.pack(side=tk.RIGHT)
        self.target_count_label = count_label
        
        # Scrollable list
        self.target_canvas = tk.Canvas(target_frame,
                                     bg=ModernERPTheme.COLORS['content_bg'],
                                     highlightthickness=0, height=400)
        target_scrollbar = ttk.Scrollbar(target_frame, orient="vertical",
                                       command=self.target_canvas.yview)
        self.target_scrollable = ttk.Frame(self.target_canvas, style='Modern.TFrame')
        
        self.target_scrollable.bind(
            "<Configure>",
            lambda e: self.target_canvas.configure(scrollregion=self.target_canvas.bbox("all"))
        )
        
        self.target_canvas.create_window((0, 0), window=self.target_scrollable, anchor="nw")
        self.target_canvas.configure(yscrollcommand=target_scrollbar.set)
        
        self.target_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        target_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind mousewheel
        self.target_canvas.bind("<MouseWheel>",
                              lambda e: self.target_canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        
        # Set up drop zone for target columns
        self.make_drop_target(self.target_scrollable, self._handle_target_drop)
    
    def update_columns(self, source_columns: List[str], target_columns: List[str],
                      source_types: Optional[List[str]] = None,
                      target_types: Optional[List[str]] = None):
        """Update the available columns."""
        self.source_columns = source_columns
        self.target_columns = target_columns
        
        # Clear existing widgets
        for widget in self.source_scrollable.winfo_children():
            widget.destroy()
        for widget in self.target_scrollable.winfo_children():
            widget.destroy()
        
        # Create source column items
        for i, column in enumerate(source_columns):
            column_type = source_types[i] if source_types and i < len(source_types) else "text"
            item = ColumnItem(self.source_scrollable, column, column_type)
            item.pack(fill=tk.X, pady=2)
        
        # Create target column items
        for i, column in enumerate(target_columns):
            column_type = target_types[i] if target_types and i < len(target_types) else "text"
            item = ColumnItem(self.target_scrollable, column, column_type)
            item.pack(fill=tk.X, pady=2)
        
        # Update counts
        self.source_count_label.configure(text=str(len(source_columns)))
        self.target_count_label.configure(text=str(len(target_columns)))
        
        # Show/hide empty message
        if self.mappings:
            self.empty_message.pack_forget()
            self.mappings_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            mappings_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        else:
            self.empty_message.pack(expand=True)
    
    def _handle_drop(self, data, source_widget):
        """Handle drop operation in the mappings area."""
        if not data or 'column_name' not in data:
            return
        
        source_column = data['column_name']
        
        # For now, auto-match with same name or show selection dialog
        target_column = self._find_best_match(source_column)
        
        if target_column:
            self._create_mapping(source_column, target_column)
    
    def _handle_target_drop(self, data, source_widget):
        """Handle drop operation on target columns."""
        # This could be used for reverse mapping or column reordering
        pass
    
    def _find_best_match(self, source_column: str) -> Optional[str]:
        """Find the best matching target column."""
        # Simple name matching
        if source_column in self.target_columns:
            return source_column
        
        # Case-insensitive matching
        for target in self.target_columns:
            if source_column.lower() == target.lower():
                return target
        
        # For demo, return first available target column
        # In real implementation, show a selection dialog
        used_targets = {mapping['target_column'] for mapping in self.mappings.values()}
        available_targets = [col for col in self.target_columns if col not in used_targets]
        
        return available_targets[0] if available_targets else None
    
    def _create_mapping(self, source_column: str, target_column: str):
        """Create a new column mapping."""
        mapping_id = f"mapping_{self.mapping_counter}"
        self.mapping_counter += 1
        
        # Hide empty message and show mappings area
        self.empty_message.pack_forget()
        self.mappings_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Create mapping widget
        mapping = MappingConnection(self.mappings_scrollable, source_column, 
                                  target_column, mapping_id)
        mapping.pack(fill=tk.X, pady=4)
        
        # Store mapping
        self.mappings[mapping_id] = mapping
        
        # Update count
        self.mappings_count_label.configure(text=str(len(self.mappings)))
        
        # Trigger callback
        if self.on_mapping_changed:
            self.on_mapping_changed()
    
    def remove_mapping(self, mapping_id: str):
        """Remove a mapping."""
        if mapping_id in self.mappings:
            self.mappings[mapping_id].destroy()
            del self.mappings[mapping_id]
            
            # Update count
            self.mappings_count_label.configure(text=str(len(self.mappings)))
            
            # Show empty message if no mappings
            if not self.mappings:
                self.mappings_canvas.pack_forget()
                self.empty_message.pack(expand=True)
            
            # Trigger callback
            if self.on_mapping_changed:
                self.on_mapping_changed()
    
    def get_mappings(self) -> List[Dict[str, Any]]:
        """Get all current mappings with their configurations."""
        return [mapping.get_config() for mapping in self.mappings.values()]
    
    def get_column_mappings(self) -> List[Dict[str, str]]:
        """Get column mappings in the format expected by the comparison engine."""
        mappings = []
        for mapping in self.mappings.values():
            config = mapping.get_config()
            mappings.append({
                'source_column': config['source_column'],
                'target_column': config['target_column']
            })
        return mappings
    
    def get_primary_keys(self) -> List[str]:
        """Get list of columns marked as primary keys."""
        primary_keys = []
        for mapping in self.mappings.values():
            config = mapping.get_config()
            if config['is_primary_key']:
                primary_keys.append(config['source_column'])
        return primary_keys
    
    def get_conformance_rules(self) -> Dict[str, List[str]]:
        """Get conformance rules for columns."""
        rules = {}
        for mapping in self.mappings.values():
            config = mapping.get_config()
            if config['conformance_rule'] and config['conformance_rule'] != 'none':
                rules[config['source_column']] = [config['conformance_rule']]
        return rules
    
    def get_precision_rules(self) -> Dict[str, int]:
        """Get precision rules for columns."""
        rules = {}
        for mapping in self.mappings.values():
            config = mapping.get_config()
            if config['precision'] > 0:
                rules[config['source_column']] = config['precision']
        return rules
    
    def clear_mappings(self):
        """Clear all mappings."""
        mapping_ids = list(self.mappings.keys())
        for mapping_id in mapping_ids:
            self.remove_mapping(mapping_id)