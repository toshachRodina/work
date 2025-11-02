"""
Modern ERP-Style Theme System for Data Comparison Tool.

This module provides a comprehensive styling system that matches modern ERP interfaces
with proper color schemes, typography, and component styling.

Author: AI Assistant
Version: 2.0
"""

import tkinter as tk
from tkinter import ttk
from typing import Dict, Any


class ModernERPTheme:
    """Modern ERP theme configuration matching professional business applications."""
    
    # Color palette based on modern ERP interfaces
    COLORS = {
        # Sidebar colors - Dark professional theme
        'sidebar_bg': '#1e293b',           # Dark slate background
        'sidebar_text': '#f8fafc',         # Light text on sidebar
        'sidebar_text_secondary': '#94a3b8', # Muted text on sidebar
        'sidebar_hover': '#334155',        # Hover state for sidebar items
        'sidebar_active': '#3b82f6',       # Active item highlight (blue)
        'sidebar_border': '#334155',       # Sidebar borders
        
        # Main content area colors
        'content_bg': '#ffffff',           # Pure white content background
        'content_secondary': '#f8fafc',    # Light gray for secondary areas
        'content_tertiary': '#f1f5f9',     # Slightly darker for cards/panels
        
        # Text colors with proper contrast
        'text_primary': '#0f172a',         # Dark text for headers
        'text_secondary': '#475569',       # Medium gray for body text
        'text_muted': '#94a3b8',          # Light gray for captions
        'text_white': '#ffffff',           # White text for dark backgrounds
        'text_link': '#3b82f6',           # Blue for links
        
        # Button colors - Modern flat design
        'button_primary': '#3b82f6',       # Primary blue button
        'button_primary_hover': '#2563eb', # Darker blue on hover
        'button_primary_text': '#ffffff',  # White text on primary buttons
        'button_secondary': '#f1f5f9',     # Light gray secondary button
        'button_secondary_hover': '#e2e8f0', # Darker gray on hover
        'button_secondary_text': '#475569', # Dark text on secondary buttons
        'button_danger': '#ef4444',        # Red for dangerous actions
        'button_danger_hover': '#dc2626',  # Darker red on hover
        'button_success': '#10b981',       # Green for success actions
        'button_success_hover': '#059669', # Darker green on hover
        
        # Table colors - Clean and professional
        'table_header': '#f8fafc',         # Light header background
        'table_header_text': '#374151',    # Dark text in headers
        'table_row_even': '#ffffff',       # White for even rows
        'table_row_odd': '#f9fafb',        # Very light gray for odd rows
        'table_row_hover': '#f3f4f6',      # Light hover state
        'table_border': '#e5e7eb',         # Light borders
        'table_selected': '#dbeafe',       # Light blue for selected rows
        
        # Form elements
        'input_bg': '#ffffff',             # White input background
        'input_border': '#d1d5db',         # Light gray border
        'input_border_focus': '#3b82f6',   # Blue border when focused
        'input_text': '#111827',           # Dark input text
        'input_placeholder': '#9ca3af',    # Gray placeholder text
        
        # Status colors
        'success': '#10b981',              # Green for success
        'warning': '#f59e0b',              # Orange for warnings
        'error': '#ef4444',                # Red for errors
        'info': '#3b82f6',                 # Blue for information
        
        # Borders and dividers
        'border_light': '#e5e7eb',         # Light borders
        'border_medium': '#d1d5db',        # Medium borders
        'border_dark': '#9ca3af',          # Dark borders
        
        # Accent colors
        'accent': '#3b82f6',               # Primary accent color (blue)
        'accent_primary': '#3b82f6',       # Primary accent color (blue)
        
        # Shadows and overlays
        'shadow_light': 'rgba(0, 0, 0, 0.05)',  # Light shadow
        'shadow_medium': 'rgba(0, 0, 0, 0.1)',  # Medium shadow
        'shadow_dark': 'rgba(0, 0, 0, 0.25)',   # Dark shadow
        'overlay': 'rgba(0, 0, 0, 0.5)',        # Modal overlay
    }
    
    # Typography system
    FONTS = {
        'heading_large': ('Segoe UI', 24, 'bold'),      # Main headings
        'heading_medium': ('Segoe UI', 18, 'bold'),     # Section headings
        'heading_small': ('Segoe UI', 14, 'bold'),      # Subsection headings
        'body_large': ('Segoe UI', 12, 'normal'),       # Large body text
        'body_medium': ('Segoe UI', 11, 'normal'),      # Regular body text
        'body_small': ('Segoe UI', 10, 'normal'),       # Small body text
        'caption': ('Segoe UI', 9, 'normal'),           # Captions and labels
        'button': ('Segoe UI', 11, 'normal'),           # Button text
        'monospace': ('Consolas', 10, 'normal'),        # Code/data display
    }
    
    # Spacing system (in pixels)
    SPACING = {
        'xs': 4,    # Extra small spacing
        'sm': 8,    # Small spacing
        'md': 12,   # Medium spacing
        'lg': 16,   # Large spacing
        'xl': 24,   # Extra large spacing
        'xxl': 32,  # Double extra large spacing
    }
    
    # Border radius for modern look
    RADIUS = {
        'small': 4,   # Small radius for buttons, inputs
        'medium': 6,  # Medium radius for cards
        'large': 8,   # Large radius for modals
    }


class ModernERPStyler:
    """Modern ERP styler class for applying professional styles to tkinter widgets."""
    
    def __init__(self, root=None):
        """Initialize the modern ERP styler.
        
        Args:
            root: Optional tkinter root window for theme application
        """
        self.root = root
        self.theme = ModernERPTheme()
        self.style = ttk.Style()
        self._setup_base_theme()
        self._configure_modern_styles()
        
        # Apply theme to root if provided
        if self.root:
            self.apply_theme_to_root()
    
    def _setup_base_theme(self):
        """Set up the base theme for modern appearance."""
        try:
            # Use the most modern available theme
            available_themes = self.style.theme_names()
            if 'vista' in available_themes:
                self.style.theme_use('vista')
            elif 'winnative' in available_themes:
                self.style.theme_use('winnative')
            else:
                self.style.theme_use('clam')
        except Exception:
            self.style.theme_use('default')
    
    def _configure_modern_styles(self):
        """Configure modern ERP-style themes for all widget types."""
        colors = self.theme.COLORS
        fonts = self.theme.FONTS
        spacing = self.theme.SPACING
        
        # Configure modern notebook (tabs) styling
        self.style.configure('Modern.TNotebook',
                           background=colors['content_bg'],
                           borderwidth=0,
                           tabmargins=[0, 0, 0, 0])
        
        self.style.configure('Modern.TNotebook.Tab',
                           background=colors['content_secondary'],
                           foreground=colors['text_secondary'],
                           padding=[spacing['lg'], spacing['md']],
                           font=fonts['body_medium'],
                           borderwidth=0,
                           focuscolor='none')
        
        self.style.map('Modern.TNotebook.Tab',
                      background=[('selected', colors['content_bg']),
                                ('active', colors['content_tertiary'])],
                      foreground=[('selected', colors['text_primary']),
                                ('active', colors['text_primary'])])
        
        # Configure modern button styles: primary is now light background with dark text
        self.style.configure('Modern.Primary.TButton',
                           background=colors['content_bg'],  # Light background
                           foreground=colors['text_primary'],  # Dark text
                           font=fonts['button'],
                           padding=[spacing['lg'], spacing['md']],
                           borderwidth=1,
                           bordercolor=colors['border_medium'],
                           focuscolor='none',
                           relief='flat')
        
        self.style.map('Modern.Primary.TButton',
                      background=[('active', colors['button_secondary_hover']),
                                ('pressed', colors['button_secondary_hover']),
                                ('disabled', colors['content_secondary'])],
                      foreground=[('active', colors['text_primary']),
                                ('pressed', colors['text_primary']),
                                ('disabled', colors['text_muted'])],
                      bordercolor=[('active', colors['border_dark']),
                                 ('pressed', colors['border_dark']),
                                 ('!active', colors['border_medium'])])
        
        self.style.configure('Modern.Secondary.TButton',
                           background=colors['button_secondary'],
                           foreground=colors['button_secondary_text'],
                           font=fonts['button'],
                           padding=[spacing['lg'], spacing['md']],
                           borderwidth=1,
                           bordercolor=colors['border_light'],
                           focuscolor='none',
                           relief='flat')
        
        self.style.map('Modern.Secondary.TButton',
                      background=[('active', colors['button_secondary_hover']),
                                ('pressed', colors['button_secondary_hover']),
                                ('disabled', colors['button_secondary'])],
                      foreground=[('active', colors['button_secondary_text']),
                                ('pressed', colors['button_secondary_text']),
                                ('disabled', colors['text_muted'])],
                      bordercolor=[('active', colors['border_medium']),
                                 ('pressed', colors['border_medium']),
                                 ('!active', colors['border_light'])])
        
        # Configure danger button - now light background with dark text; red border accent
        self.style.configure('Modern.Danger.TButton',
                           background=colors['content_bg'],
                           foreground=colors['text_primary'],
                           font=fonts['button'],
                           padding=[spacing['lg'], spacing['md']],
                           borderwidth=1,
                           bordercolor=colors['button_danger'],
                           focuscolor='none',
                           relief='flat')
        
        self.style.map('Modern.Danger.TButton',
                      background=[('active', colors['button_secondary_hover']),
                                ('pressed', colors['button_secondary_hover']),
                                ('disabled', colors['content_secondary'])],
                      foreground=[('active', colors['text_primary']),
                                ('pressed', colors['text_primary']),
                                ('disabled', colors['text_muted'])],
                      bordercolor=[('active', colors['button_danger_hover']),
                                 ('pressed', colors['button_danger_hover']),
                                 ('!active', colors['button_danger'])])
        
        # Configure success button - now light background with dark text; green border accent
        self.style.configure('Modern.Success.TButton',
                           background=colors['content_bg'],
                           foreground=colors['text_primary'],
                           font=fonts['button'],
                           padding=[spacing['lg'], spacing['md']],
                           borderwidth=1,
                           bordercolor=colors['button_success'],
                           focuscolor='none',
                           relief='flat')
        
        self.style.map('Modern.Success.TButton',
                      background=[('active', colors['button_secondary_hover']),
                                ('pressed', colors['button_secondary_hover']),
                                ('disabled', colors['content_secondary'])],
                      foreground=[('active', colors['text_primary']),
                                ('pressed', colors['text_primary']),
                                ('disabled', colors['text_muted'])],
                      bordercolor=[('active', colors['button_success_hover']),
                                 ('pressed', colors['button_success_hover']),
                                 ('!active', colors['button_success'])])
        
        # Configure sidebar navigation buttons - light background with dark text
        self.style.configure('SidebarNav.TButton',
                           background=colors['content_bg'],
                           foreground=colors['text_primary'],
                           font=(fonts['body_medium'][0], 10),
                           borderwidth=1,
                           bordercolor=colors['border_light'],
                           focuscolor='none',
                           padding=(20, 12),
                           relief='flat',
                           anchor='w')
        
        self.style.map('SidebarNav.TButton',
                      background=[('active', colors['button_secondary_hover']),
                                ('pressed', colors['button_secondary_hover'])],
                      foreground=[('active', colors['text_primary']),
                                ('pressed', colors['text_primary'])])
        
        # Configure active sidebar navigation button - light gray background, dark text
        self.style.configure('SidebarNavActive.TButton',
                           background=colors['button_secondary'],
                           foreground=colors['text_primary'],
                           font=(fonts['body_medium'][0], 10, 'bold'),
                           borderwidth=1,
                           focuscolor='none',
                           padding=(20, 12),
                           relief='flat',
                           anchor='w')
        
        self.style.map('SidebarNavActive.TButton',
                      background=[('active', colors['sidebar_active']),
                                ('pressed', colors['sidebar_active'])],
                      foreground=[('active', colors['button_primary_text']),
                                ('pressed', colors['button_primary_text'])])
        
        # Configure horizontal tab navigation buttons - match page background (light gray)
        self.style.configure('TabNav.TButton',
                           background=colors['content_secondary'],
                           foreground=colors['text_primary'],  # Dark text
                           font=(fonts['body_medium'][0], 10),
                           borderwidth=1,
                           bordercolor=colors['border_light'],
                           focuscolor='none',
                           padding=(16, 8),
                           relief='flat')
        
        self.style.map('TabNav.TButton',
                      background=[('active', colors['button_secondary_hover']),
                                ('pressed', colors['button_secondary_hover'])],
                      foreground=[('active', colors['text_primary']),
                                ('pressed', colors['text_primary'])])
        
        # Configure active horizontal tab navigation button - match page background (light gray)
        self.style.configure('TabNavActive.TButton',
                           background=colors['content_secondary'],
                           foreground=colors['text_primary'],  # Dark text
                           font=(fonts['body_medium'][0], 10, 'bold'),
                           borderwidth=1,
                           bordercolor=colors['border_medium'],
                           focuscolor='none',
                           padding=(16, 8),
                           relief='flat')
        
        self.style.map('TabNavActive.TButton',
                      background=[('active', colors['content_secondary']),
                                ('pressed', colors['content_secondary'])],
                      foreground=[('active', colors['text_primary']),
                                ('pressed', colors['text_primary'])])
        
        # Configure base TButton style for all buttons to ensure proper text visibility
        self.style.configure('TButton',
                           background=colors['button_secondary'],
                           foreground=colors['text_primary'],  # Dark text for visibility
                           font=fonts['button'],
                           borderwidth=1,
                           bordercolor=colors['border_light'],
                           focuscolor='none',
                           padding=[spacing['md'], spacing['sm']],
                           relief='flat')
        
        self.style.map('TButton',
                      background=[('active', colors['button_secondary_hover']),
                                ('pressed', colors['button_secondary_hover']),
                                ('disabled', colors['button_secondary'])],
                      foreground=[('active', colors['text_primary']),
                                ('pressed', colors['text_primary']),
                                ('disabled', colors['text_muted'])],
                      bordercolor=[('active', colors['border_medium']),
                                 ('pressed', colors['border_medium']),
                                 ('!active', colors['border_light'])])

        # Configure Primary and Secondary button aliases for compatibility
        self.style.configure('Primary.TButton',
                           background=colors['content_bg'],
                           foreground=colors['text_primary'],
                           font=(fonts['body_medium'][0], 10, 'bold'),
                           borderwidth=1,
                           bordercolor=colors['border_medium'],
                           focuscolor='none',
                           padding=(16, 8),
                           relief='flat',
                           selectbackground=colors['content_bg'],
                           selectforeground=colors['text_primary'])
        
        self.style.map('Primary.TButton',
                      background=[('active', colors['button_secondary_hover']),
                                ('pressed', colors['button_secondary_hover']),
                                ('disabled', colors['content_secondary']),
                                ('!disabled', colors['content_bg'])],
                      foreground=[('active', colors['text_primary']),
                                ('pressed', colors['text_primary']),
                                ('disabled', colors['text_muted']),
                                ('!disabled', colors['text_primary'])],
                      bordercolor=[('active', colors['border_dark']),
                                 ('pressed', colors['border_dark']),
                                 ('!active', colors['border_medium'])])
        
        self.style.configure('Secondary.TButton',
                           background=colors['button_secondary'],
                           foreground=colors['text_primary'],
                           font=(fonts['body_medium'][0], 10),
                           borderwidth=1,
                           focuscolor='none',
                           padding=(16, 8),
                           relief='flat')
        
        self.style.map('Secondary.TButton',
                      background=[('active', colors['button_secondary_hover']),
                                ('pressed', colors['button_secondary_hover']),
                                ('disabled', colors['button_secondary'])],
                      foreground=[('active', colors['text_primary']),
                                ('pressed', colors['text_primary']),
                                ('disabled', colors['text_muted'])],
                      bordercolor=[('active', colors['border_medium']),
                                 ('pressed', colors['border_medium']),
                                 ('!active', colors['border_light'])])
        
        # Configure Light button style - light background with dark text for maximum visibility
        self.style.configure('Light.TButton',
                           background=colors['button_secondary'],  # Light gray background
                           foreground=colors['text_primary'],      # Dark text for contrast
                           font=(fonts['body_medium'][0], 11, 'bold'),
                           borderwidth=1,
                           bordercolor=colors['border_medium'],    # Slightly darker border
                           focuscolor='none',
                           padding=(16, 10),
                           relief='flat')
        
        self.style.map('Light.TButton',
                      background=[('active', colors['button_secondary_hover']),
                                ('pressed', colors['button_secondary_hover']),
                                ('disabled', colors['content_secondary'])],
                      foreground=[('active', colors['text_primary']),
                                ('pressed', colors['text_primary']),
                                ('disabled', colors['text_muted'])],
                      bordercolor=[('active', colors['border_dark']),
                                 ('pressed', colors['border_dark']),
                                 ('!active', colors['border_medium'])])
        
        # Configure modern entry styles
        self.style.configure('Modern.TEntry',
                           fieldbackground=colors['input_bg'],
                           foreground=colors['input_text'],
                           bordercolor=colors['input_border'],
                           lightcolor=colors['input_border'],
                           darkcolor=colors['input_border'],
                           borderwidth=1,
                           insertcolor=colors['text_primary'],
                           font=fonts['body_medium'])
        
        self.style.map('Modern.TEntry',
                      bordercolor=[('focus', colors['input_border_focus'])],
                      lightcolor=[('focus', colors['input_border_focus'])],
                      darkcolor=[('focus', colors['input_border_focus'])])
        
        # Configure modern treeview (table) styles
        self.style.configure('Modern.Treeview',
                           background=colors['table_row_even'],
                           foreground=colors['text_primary'],
                           fieldbackground=colors['table_row_even'],
                           bordercolor=colors['table_border'],
                           lightcolor=colors['table_border'],
                           darkcolor=colors['table_border'],
                           borderwidth=1,
                           font=fonts['body_medium'],
                           rowheight=32)  # Increased row height for better readability
        
        self.style.configure('Modern.Treeview.Heading',
                           background=colors['table_header'],
                           foreground=colors['table_header_text'],
                           font=fonts['heading_small'],
                           bordercolor=colors['table_border'],
                           lightcolor=colors['table_border'],
                           darkcolor=colors['table_border'],
                           borderwidth=1,
                           relief='flat')
        
        self.style.map('Modern.Treeview',
                      background=[('selected', colors['table_selected']),
                                ('alternate', colors['table_row_odd'])],
                      foreground=[('selected', colors['text_primary'])])
        
        self.style.map('Modern.Treeview.Heading',
                      background=[('active', colors['content_tertiary']),
                                ('pressed', colors['content_tertiary'])])
        
        # Configure ERP Treeview style (used throughout the application)
        self.style.configure('ERP.Treeview',
                           background=colors['table_row_even'],
                           foreground=colors['text_primary'],
                           fieldbackground=colors['table_row_even'],
                           bordercolor=colors['table_border'],
                           lightcolor=colors['table_border'],
                           darkcolor=colors['table_border'],
                           borderwidth=1,
                           font=fonts['body_medium'],
                           rowheight=32,
                           relief='flat')
        
        self.style.configure('ERP.Treeview.Heading',
                           background=colors['table_header'],
                           foreground=colors['table_header_text'],
                           font=(fonts['body_medium'][0], 10, 'bold'),
                           bordercolor=colors['table_border'],
                           lightcolor=colors['table_border'],
                           darkcolor=colors['table_border'],
                           borderwidth=1,
                           relief='flat',
                           anchor='w')
        
        self.style.map('ERP.Treeview',
                      background=[('selected', colors['table_selected']),
                                ('alternate', colors['table_row_odd'])],
                      foreground=[('selected', colors['text_primary'])])
        
        self.style.map('ERP.Treeview.Heading',
                      background=[('active', colors['content_tertiary']),
                                ('pressed', colors['content_tertiary'])])
        
        # Configure treeview item styles for better visual hierarchy
        self.style.configure('ERP.Treeview.Item',
                           padding=(8, 4))
        
        # Configure modern scrollbar styles for treeviews
        self.style.configure('Modern.Vertical.TScrollbar',
                           background=colors['content_secondary'],
                           troughcolor=colors['content_bg'],
                           bordercolor=colors['border_light'],
                           arrowcolor=colors['text_muted'],
                           darkcolor=colors['content_secondary'],
                           lightcolor=colors['content_secondary'])
        
        self.style.map('Modern.Vertical.TScrollbar',
                      background=[('active', colors['content_tertiary']),
                                ('pressed', colors['content_tertiary'])])
        
        self.style.configure('Modern.Horizontal.TScrollbar',
                           background=colors['content_secondary'],
                           troughcolor=colors['content_bg'],
                           bordercolor=colors['border_light'],
                           arrowcolor=colors['text_muted'],
                           darkcolor=colors['content_secondary'],
                           lightcolor=colors['content_secondary'])
        
        self.style.map('Modern.Horizontal.TScrollbar',
                      background=[('active', colors['content_tertiary']),
                                ('pressed', colors['content_tertiary'])])
        
        # Configure modern frame styles
        self.style.configure('Modern.TFrame',
                           background=colors['content_bg'],
                           borderwidth=0)
        
        # Page-level frames and labels use light gray to match page background
        self.style.configure('Content.TFrame',
                           background=colors['content_secondary'],
                           borderwidth=0)
        
        self.style.configure('ContentPage.TFrame',
                           background=colors['content_secondary'],
                           borderwidth=0)
        
        self.style.configure('PageHeader.TFrame',
                           background=colors['content_secondary'],
                           borderwidth=0)
        
        self.style.configure('PageContent.TFrame',
                           background=colors['content_secondary'],
                           borderwidth=0)
        
        self.style.configure('White.TFrame',
                           background=colors['content_bg'],
                           borderwidth=0)
        
        self.style.configure('TabBar.TFrame',
                           background=colors['content_secondary'],
                           borderwidth=0)
        
        self.style.configure('TabHeader.TFrame',
                           background=colors['content_secondary'],
                           borderwidth=0)
        
        self.style.configure('TabNav.TFrame',
                           background=colors['content_secondary'],
                           borderwidth=0)
        
        self.style.configure('TabVersion.TFrame',
                           background=colors['content_secondary'],
                           borderwidth=0)
        
        # Header/title/subtitle labels
        self.style.configure('TabLogo.TLabel',
                           background=colors['content_secondary'],
                           foreground=colors['text_primary'],
                           font=('Segoe UI', 16))
        
        self.style.configure('TabTitle.TLabel',
                           background=colors['content_secondary'],
                           foreground=colors['text_primary'],
                           font=fonts['heading_small'])
        
        self.style.configure('TabVersionLabel.TLabel',
                           background=colors['content_secondary'],
                           foreground=colors['text_secondary'],
                           font=('Segoe UI', 9))
        
        self.style.configure('PageTitle.TLabel',
                           background=colors['content_secondary'],
                           foreground=colors['text_primary'],
                           font=fonts['heading_medium'])
        
        self.style.configure('PageSubtitle.TLabel',
                           background=colors['content_secondary'],
                           foreground=colors['text_secondary'],
                           font=fonts['body_medium'])
        
        self.style.configure('Modern.Card.TFrame',
                           background=colors['content_bg'],
                           borderwidth=1,
                           bordercolor=colors['border_light'],
                           relief='solid')
        
        # Configure FileCard frame style with white background
        self.style.configure('FileCard.TFrame',
                           background='#ffffff',  # White background for file cards
                           borderwidth=0)
        
        # Ensure LabelFrame for FileCard is pure white interior with solid border
        self.style.configure('FileCard.TLabelframe',
                           background='#ffffff',
                           borderwidth=2,
                           bordercolor=colors['border_medium'],
                           relief='solid')
        
        # Source/Target variants for border thickness as requested
        self.style.configure('FileCard.Source.TLabelframe',
                           background='#ffffff',
                           borderwidth=2,
                           bordercolor=colors['border_medium'],
                           relief='solid')
        
        self.style.configure('FileCard.Target.TLabelframe',
                           background='#ffffff',
                           borderwidth=3,
                           bordercolor=colors['border_medium'],
                           relief='solid')
        
        # Label area of FileCard labelframe should match page gray, with dark text
        self.style.configure('FileCard.TLabelframe.Label',
                           background=colors['content_secondary'],
                           foreground=colors['text_primary'],
                           font=fonts['heading_small'])
        
        # File info label inside cards (e.g., status lines)
        self.style.configure('FileInfo.TLabel',
                           background='#ffffff',
                           foreground=colors['text_secondary'],
                           font=('Segoe UI', 9))
        
        # Configure Column Configuration panel styles with light gray background to match screen
        self.style.configure('ColumnConfig.TFrame',
                           background=colors['content_secondary'],  # Light gray background
                           borderwidth=0)
        
        self.style.configure('ColumnConfig.TLabelframe',
                           background=colors['content_secondary'],  # Light gray background
                           borderwidth=1,
                           bordercolor=colors['border_light'],
                           relief='solid')
        
        self.style.configure('ColumnConfig.TLabelframe.Label',
                           background=colors['content_secondary'],  # Light gray background
                           foreground=colors['text_primary'],
                           font=fonts['heading_small'])
        
        self.style.configure('Modern.TLabelframe',
                           background=colors['content_bg'],
                           borderwidth=1,
                           bordercolor=colors['border_light'],
                           relief='solid')
        
        self.style.configure('Modern.TLabelframe.Label',
                           background=colors['content_bg'],
                           foreground=colors['text_primary'],
                           font=fonts['heading_small'])
        
        # Configure modern label styles
        self.style.configure('Modern.Heading.TLabel',
                           background=colors['content_bg'],
                           foreground=colors['text_primary'],
                           font=fonts['heading_medium'])
        
        self.style.configure('Modern.Body.TLabel',
                           background=colors['content_bg'],
                           foreground=colors['text_secondary'],
                           font=fonts['body_medium'])
        
        self.style.configure('Modern.Caption.TLabel',
                           background=colors['content_bg'],
                           foreground=colors['text_muted'],
                           font=fonts['caption'])
        
        # Column Mapping headers: smaller, aligned with inputs
        self.style.configure('ColumnMapHeader.TLabel',
                           background=colors['content_bg'],
                           foreground=colors['text_secondary'],
                           font=('Segoe UI', 10, 'bold'),
                           anchor='w')
        
        # PK column header: smaller and centered
        self.style.configure('ColumnMapPKHeader.TLabel',
                           background=colors['content_bg'],
                           foreground=colors['text_secondary'],
                           font=('Segoe UI', 10, 'bold'),
                           anchor='center')
        
        # White-background checkbox for PK elements inside white panels
        self.style.configure('White.TCheckbutton',
                           background=colors['content_bg'],
                           foreground=colors['text_secondary'],
                           font=fonts['body_small'],
                           padding=4)
        self.style.map('White.TCheckbutton',
                      background=[('active', colors['content_bg']),
                                ('selected', colors['content_bg'])])
        
        # Stats metric labels with panel-matching background
        self.style.configure('Stats.Value.TLabel',
                           background=colors['content_secondary'],
                           foreground=colors['text_primary'],
                           font=fonts['heading_small'])
        
        self.style.configure('Stats.Caption.TLabel',
                           background=colors['content_secondary'],
                           foreground=colors['text_secondary'],
                           font=fonts['caption'])
        
        # Modern Radiobutton with non-white background for dataset toggles
        self.style.configure('Modern.TRadiobutton',
                           background=colors['content_secondary'],
                           foreground=colors['text_secondary'],
                           font=fonts['body_medium'],
                           padding=6)
        self.style.map('Modern.TRadiobutton',
                       background=[('active', colors['content_secondary']),
                                   ('selected', colors['content_secondary']),
                                   ('pressed', colors['content_secondary'])],
                       foreground=[('active', colors['text_primary']),
                                   ('selected', colors['text_primary'])])
        
        # File status styles
        self.style.configure('FileStatus.TLabel',
                           foreground=colors['text_secondary'],
                           background=colors['content_bg'],
                           font=('Segoe UI', 9, 'bold'))
        
        # Caption styles for instructions
        self.style.configure('Caption.TLabel',
                           foreground=colors['text_secondary'],
                           background=colors['content_bg'],
                           font=('Segoe UI', 9))
        
        # Footer caption style (panel-matching background)
        self.style.configure('FooterCaption.TLabel',
                           foreground=colors['text_secondary'],
                           background=colors['content_secondary'],
                           font=('Segoe UI', 9))
        
        # Execution status ready label: green text, blends with card background
        self.style.configure('ExecReady.TLabel',
                           foreground=colors['success'],
                           background=colors['content_bg'],
                           font=('Segoe UI', 9))
        
        # Configure modern progressbar styles
        self.style.configure('Modern.Horizontal.TProgressbar',
                           background=colors['button_primary'],
                           troughcolor=colors['content_secondary'],
                           borderwidth=0,
                           lightcolor=colors['button_primary'],
                           darkcolor=colors['button_primary'])
    
    def create_sidebar_frame(self, parent, **kwargs):
        """Create a modern sidebar frame with dark styling."""
        frame = tk.Frame(parent, 
                        bg=self.theme.COLORS['sidebar_bg'],
                        **kwargs)
        return frame
    
    def create_sidebar_button(self, parent, text, command=None, **kwargs):
        """Create a modern sidebar button."""
        button = tk.Button(parent,
                          text=text,
                          command=command,
                          bg=self.theme.COLORS['sidebar_bg'],
                          fg=self.theme.COLORS['sidebar_text'],
                          font=self.theme.FONTS['body_medium'],
                          bd=0,
                          padx=self.theme.SPACING['lg'],
                          pady=self.theme.SPACING['md'],
                          anchor='w',
                          relief='flat',
                          **kwargs)
        
        # Add hover effects
        def on_enter(e):
            button.config(bg=self.theme.COLORS['sidebar_hover'])
        
        def on_leave(e):
            button.config(bg=self.theme.COLORS['sidebar_bg'])
        
        button.bind('<Enter>', on_enter)
        button.bind('<Leave>', on_leave)
        
        return button
    
    def create_content_frame(self, parent, **kwargs):
        """Create a modern content frame with light styling."""
        frame = ttk.Frame(parent, style='Modern.TFrame', **kwargs)
        return frame
    
    def create_card_frame(self, parent, **kwargs):
        """Create a modern card frame with border."""
        frame = ttk.Frame(parent, style='Modern.Card.TFrame', **kwargs)
        return frame
    
    def create_primary_button(self, parent, text, command=None, **kwargs):
        """Create a modern primary button."""
        button = ttk.Button(parent, 
                           text=text, 
                           command=command,
                           style='Modern.Primary.TButton',
                           **kwargs)
        return button
    
    def create_secondary_button(self, parent, text, command=None, **kwargs):
        """Create a modern secondary button."""
        button = ttk.Button(parent, 
                           text=text, 
                           command=command,
                           style='Modern.Secondary.TButton',
                           **kwargs)
        return button
    
    def create_danger_button(self, parent, text, command=None, **kwargs):
        """Create a modern danger button for destructive actions."""
        button = ttk.Button(parent, 
                           text=text, 
                           command=command,
                           style='Modern.Danger.TButton',
                           **kwargs)
        return button
    
    def create_success_button(self, parent, text, command=None, **kwargs):
        """Create a modern success button for positive actions."""
        button = ttk.Button(parent, 
                           text=text, 
                           command=command,
                           style='Modern.Success.TButton',
                           **kwargs)
        return button
    
    def create_modern_entry(self, parent, **kwargs):
        """Create a modern entry widget."""
        entry = ttk.Entry(parent, style='Modern.TEntry', **kwargs)
        return entry
    
    def create_modern_treeview(self, parent, **kwargs):
        """Create a modern treeview widget."""
        treeview = ttk.Treeview(parent, style='Modern.Treeview', **kwargs)
        return treeview
    
    def create_heading_label(self, parent, text, **kwargs):
        """Create a modern heading label."""
        label = ttk.Label(parent, 
                         text=text,
                         style='Modern.Heading.TLabel',
                         **kwargs)
        return label
    
    def create_body_label(self, parent, text, **kwargs):
        """Create a modern body label."""
        label = ttk.Label(parent, 
                         text=text,
                         style='Modern.Body.TLabel',
                         **kwargs)
        return label
    
    def create_caption_label(self, parent, text, **kwargs):
        """Create a modern caption label."""
        label = ttk.Label(parent, 
                         text=text,
                         style='Modern.Caption.TLabel',
                         **kwargs)
        return label
    
    def create_modern_label(self, parent, text, style=None, **kwargs):
        """Create a modern label with the specified style.
        
        Args:
            parent: Parent widget
            text: Label text
            style: Style type ('Heading', 'Body', 'Caption', or None for body)
            **kwargs: Additional keyword arguments
        """
        if style == 'Heading':
            return self.create_heading_label(parent, text, **kwargs)
        elif style == 'Caption':
            return self.create_caption_label(parent, text, **kwargs)
        else:
            return self.create_body_label(parent, text, **kwargs)
    
    def create_modern_button(self, parent, text, command=None, style=None, **kwargs):
        """Create a modern button with the specified style.
        
        Args:
            parent: Parent widget
            text: Button text
            command: Button command callback
            style: Button style ('primary', 'secondary', 'danger', 'success', or None for primary)
            **kwargs: Additional keyword arguments
        """
        if style == 'secondary':
            return self.create_secondary_button(parent, text, command, **kwargs)
        elif style == 'danger':
            return self.create_danger_button(parent, text, command, **kwargs)
        elif style == 'success':
            return self.create_success_button(parent, text, command, **kwargs)
        else:
            return self.create_primary_button(parent, text, command, **kwargs)
    
    def apply_modern_theme(self):
        """Apply the modern ERP theme to the application."""
        # The modern styles are already configured in _configure_modern_styles
        pass
    
    def apply_theme_to_root(self):
        """Apply modern ERP theme styling to the root window."""
        if self.root:
            colors = self.theme.COLORS
            self.root.configure(bg=colors['content_bg'])


def apply_modern_erp_theme(root):
    """Apply modern ERP theme to the entire application."""
    try:
        # Create and apply the modern styler
        styler = ModernERPStyler()
        styler.apply_modern_theme()
        
        # Configure root window with modern styling
        colors = ModernERPTheme.COLORS
        root.configure(bg=colors['content_bg'])
        
        return styler
    except Exception as e:
        print(f"Error applying modern ERP theme: {e}")
        return None


# Legacy compatibility
class ProfessionalTheme:
    """Legacy class for backward compatibility."""
    COLORS = ModernERPTheme.COLORS
    FONTS = ModernERPTheme.FONTS
    SPACING = ModernERPTheme.SPACING


class ProfessionalStyler(ModernERPStyler):
    """Legacy class for backward compatibility."""
    pass


def apply_professional_theme(root):
    """Legacy function for backward compatibility."""
    return apply_modern_erp_theme(root)


class DragDropMixin:
    """
    Mixin class providing drag-and-drop functionality for widgets.
    
    This class provides the core drag-and-drop behavior that can be mixed
    into any tkinter widget to enable dragging and dropping functionality.
    """
    
    def __init__(self):
        """Initialize drag-drop functionality."""
        self._drag_data = {}
        self._drop_targets = []
        self._drag_start_x = 0
        self._drag_start_y = 0
        self._is_dragging = False
    
    def make_draggable(self, widget, data=None):
        """
        Make a widget draggable.
        
        Args:
            widget: The tkinter widget to make draggable
            data: Optional data to associate with the drag operation
        """
        widget.bind('<Button-1>', lambda e: self._start_drag(e, widget, data))
        widget.bind('<B1-Motion>', lambda e: self._on_drag(e, widget))
        widget.bind('<ButtonRelease-1>', lambda e: self._end_drag(e, widget))
    
    def make_drop_target(self, widget, callback=None):
        """
        Make a widget a drop target.
        
        Args:
            widget: The tkinter widget to make a drop target
            callback: Function to call when something is dropped on this widget
        """
        self._drop_targets.append({'widget': widget, 'callback': callback})
        widget.bind('<Enter>', lambda e: self._on_drop_enter(e, widget))
        widget.bind('<Leave>', lambda e: self._on_drop_leave(e, widget))
    
    def _start_drag(self, event, widget, data):
        """Start a drag operation."""
        self._drag_start_x = event.x_root
        self._drag_start_y = event.y_root
        self._drag_data = data or {}
        self._is_dragging = False
    
    def _on_drag(self, event, widget):
        """Handle drag motion."""
        if not self._is_dragging:
            # Start dragging if moved enough
            dx = abs(event.x_root - self._drag_start_x)
            dy = abs(event.y_root - self._drag_start_y)
            if dx > 3 or dy > 3:  # Threshold to start dragging
                self._is_dragging = True
                self._create_drag_visual(widget)
        
        if self._is_dragging:
            self._update_drag_visual(event.x_root, event.y_root)
    
    def _end_drag(self, event, widget):
        """End a drag operation."""
        if self._is_dragging:
            self._handle_drop(event)
            self._cleanup_drag_visual()
        self._is_dragging = False
        self._drag_data = {}
    
    def _create_drag_visual(self, widget):
        """Create visual feedback during drag."""
        # This could be enhanced with a ghost image or highlight
        pass
    
    def _update_drag_visual(self, x, y):
        """Update drag visual position."""
        # Update position of drag visual
        pass
    
    def _cleanup_drag_visual(self):
        """Clean up drag visual elements."""
        pass
    
    def _handle_drop(self, event):
        """Handle the drop operation."""
        # Find which drop target we're over
        for target_info in self._drop_targets:
            target_widget = target_info['widget']
            callback = target_info['callback']
            
            # Check if the drop position is over this target
            try:
                x1 = target_widget.winfo_rootx()
                y1 = target_widget.winfo_rooty()
                x2 = x1 + target_widget.winfo_width()
                y2 = y1 + target_widget.winfo_height()
                
                if x1 <= event.x_root <= x2 and y1 <= event.y_root <= y2:
                    if callback:
                        callback(self._drag_data, target_widget)
                    break
            except:
                # Widget might not be mapped yet
                pass
    
    def _on_drop_enter(self, event, widget):
        """Handle mouse entering a drop target."""
        if self._is_dragging:
            # Provide visual feedback that this is a valid drop target
            widget.configure(relief='solid', highlightthickness=2)
    
    def _on_drop_leave(self, event, widget):
        """Handle mouse leaving a drop target."""
        if self._is_dragging:
            # Remove visual feedback
            widget.configure(relief='flat', highlightthickness=0)


class ProfessionalDragDropMixin(DragDropMixin):
    """
    Professional-grade drag-drop mixin with enhanced visual feedback.
    
    Extends the base DragDropMixin with more sophisticated visual effects
    and professional styling for enterprise applications.
    """
    
    def __init__(self):
        """Initialize professional drag-drop functionality."""
        super().__init__()
        self._drag_ghost = None
        self._drop_indicators = {}
    
    def _create_drag_visual(self, widget):
        """Create professional drag visual with ghost image."""
        try:
            # Create a toplevel window as drag ghost
            self._drag_ghost = tk.Toplevel()
            self._drag_ghost.wm_overrideredirect(True)
            self._drag_ghost.wm_attributes('-alpha', 0.7)
            self._drag_ghost.configure(bg=ModernERPTheme.COLORS['accent'])
            
            # Create a label with the dragged content
            ghost_label = tk.Label(
                self._drag_ghost,
                text=self._drag_data.get('column_name', 'Dragging...'),
                bg=ModernERPTheme.COLORS['accent'],
                fg=ModernERPTheme.COLORS['text_primary'],
                font=ModernERPTheme.FONTS['body_medium'],
                padx=10,
                pady=5
            )
            ghost_label.pack()
        except:
            # Fallback if ghost creation fails
            pass
    
    def _update_drag_visual(self, x, y):
        """Update professional drag visual position."""
        if self._drag_ghost:
            try:
                self._drag_ghost.geometry(f"+{x+10}+{y+10}")
            except:
                pass
    
    def _cleanup_drag_visual(self):
        """Clean up professional drag visual elements."""
        if self._drag_ghost:
            try:
                self._drag_ghost.destroy()
            except:
                pass
            self._drag_ghost = None
    
    def _on_drop_enter(self, event, widget):
        """Enhanced drop enter with professional styling."""
        if self._is_dragging:
            try:
                widget.configure(
                    relief='solid',
                    highlightthickness=2,
                    highlightcolor=ModernERPTheme.COLORS['accent'],
                    highlightbackground=ModernERPTheme.COLORS['accent']
                )
            except:
                # Fallback to basic styling
                super()._on_drop_enter(event, widget)
    
    def _on_drop_leave(self, event, widget):
        """Enhanced drop leave with professional styling."""
        if self._is_dragging:
            try:
                widget.configure(
                    relief='flat',
                    highlightthickness=0
                )
            except:
                # Fallback to basic styling
                super()._on_drop_leave(event, widget)