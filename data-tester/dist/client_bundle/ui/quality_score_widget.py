"""
Data Quality Score Widget

Professional UI component for displaying comprehensive data quality scores
with visual indicators, charts, and detailed analysis.

Inspired by enterprise tools like Informatica, Talend, and Great Expectations.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from typing import Dict, List, Any, Optional, Callable
import threading
from datetime import datetime

# Import our data quality scorer
from core.data_quality_scorer import (
    DataQualityScorer, DatasetQualityReport, ColumnQualityProfile,
    QualityDimension, QualityLevel
)


class QualityScoreWidget(ttk.Frame):
    """
    Professional data quality score display widget.
    
    Features:
    - Overall quality dashboard
    - Dimension-specific scoring
    - Column-level quality profiles
    - Visual quality indicators
    - Detailed issue reporting
    - Actionable recommendations
    """
    
    def __init__(self, parent, **kwargs):
        """Initialize the quality score widget."""
        super().__init__(parent, **kwargs)
        
        self.scorer = DataQualityScorer()
        self.current_report: Optional[DatasetQualityReport] = None
        self.callbacks = {}
        
        # Store DataFrames for dataset switching
        self.source_df: Optional[pd.DataFrame] = None
        self.target_df: Optional[pd.DataFrame] = None
        
        self._setup_styles()
        self._create_widgets()
        
    def _setup_styles(self):
        """Configure custom styles for quality indicators."""
        style = ttk.Style()
        
        # Quality level colors using modern color system
        from .modern_styles import ModernERPTheme
        self.colors = ModernERPTheme.COLORS
        
        self.quality_colors = {
            QualityLevel.EXCELLENT: self.colors['success'],      # Green
            QualityLevel.GOOD: '#22c55e',                   # Light Green
            QualityLevel.FAIR: self.colors['warning'],           # Orange
            QualityLevel.POOR: '#f97316',                   # Red Orange
            QualityLevel.CRITICAL: self.colors['error']          # Red
        }
        
        # Configure custom styles
        for level, color in self.quality_colors.items():
            style.configure(f'{level.value}.TLabel', 
                          foreground=color, font=('Segoe UI', 9, 'bold'))
            style.configure(f'{level.value}.TFrame', background=color)
        
        # Header styles using modern color system
        style.configure('QualityHeader.TLabel', 
                       font=('Segoe UI', 12, 'bold'), foreground=self.colors['text_primary'], background=self.colors['content_bg'])
        style.configure('QualitySubheader.TLabel', 
                       font=('Segoe UI', 10, 'bold'), foreground=self.colors['text_secondary'])
        style.configure('QualityScore.TLabel', 
                       font=('Segoe UI', 14, 'bold'))
        # Increase notebook tab height and ensure panel-matching background
        style.configure('TNotebook', background=self.colors['content_secondary'])
        style.configure('TNotebook.Tab', padding=(18, 10))
        style.map('TNotebook.Tab',
                  background=[('selected', self.colors['content_secondary']),
                              ('active', self.colors['content_secondary'])])
    
    def _create_widgets(self):
        """Create the main widget layout."""
        # Main container with padding
        main_container = ttk.Frame(self, padding="15")
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Header section
        self._create_header(main_container)
        
        # Create notebook for different views
        self.notebook = ttk.Notebook(main_container)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        # Overview tab
        self._create_overview_tab()
        
        # Dimensions tab
        self._create_dimensions_tab()
        
        # Columns tab
        self._create_columns_tab()
        
        # Issues & Recommendations tab
        self._create_issues_tab()
        
        # Initially show loading state
        self._show_loading_state()
    
    def _create_header(self, parent):
        """Create the header section."""
        header_frame = ttk.Frame(parent, style='Modern.TFrame')
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Title
        title_label = ttk.Label(header_frame, text="📊 Data Quality Assessment", 
                               style='QualityHeader.TLabel')
        title_label.pack(side=tk.LEFT)
        
        # Right side controls frame
        right_controls = ttk.Frame(header_frame, style='PageContent.TFrame')
        right_controls.pack(side=tk.RIGHT)
        
        # Refresh button
        self.refresh_btn = ttk.Button(right_controls, text="🔄 Refresh Analysis", 
                                     command=self._refresh_analysis, state='disabled')
        self.refresh_btn.pack(side=tk.RIGHT, padx=(10, 0))
        
        # Dataset selection frame
        dataset_frame = ttk.Frame(right_controls, style='PageContent.TFrame')
        dataset_frame.pack(side=tk.RIGHT, padx=(0, 10))
        
        # Dataset selection label
        dataset_label = ttk.Label(dataset_frame, text="Dataset:", 
                                 style='Stats.Caption.TLabel')
        dataset_label.pack(side=tk.LEFT, padx=(0, 12))
        
        # Dataset selection radio buttons
        self.dataset_var = tk.StringVar(value="source")
        
        source_radio = ttk.Radiobutton(
            dataset_frame,
            text="📄 Source Dataset",
            variable=self.dataset_var,
            value="source",
            command=self._on_dataset_changed,
            style='Modern.TRadiobutton'
        )
        source_radio.pack(side=tk.LEFT, padx=(0, 16))
        
        target_radio = ttk.Radiobutton(
            dataset_frame,
            text="🎯 Target Dataset",
            variable=self.dataset_var,
            value="target",
            command=self._on_dataset_changed,
            style='Modern.TRadiobutton'
        )
        target_radio.pack(side=tk.LEFT)
        
        # Status label
        self.status_label = ttk.Label(right_controls, text="No data loaded", 
                                     foreground=self.colors['text_muted'])
        self.status_label.pack(side=tk.RIGHT, padx=(0, 10))
    
    def _create_overview_tab(self):
        """Create the overview tab with overall quality metrics."""
        overview_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(overview_frame, text="📈 Overview")
        
        # Configure grid for side-by-side panels
        overview_frame.grid_columnconfigure(0, weight=1)
        overview_frame.grid_columnconfigure(1, weight=1)
        overview_frame.grid_rowconfigure(0, weight=1)
        overview_frame.grid_rowconfigure(1, weight=2)
        
        # Overall score section (left)
        score_frame = ttk.LabelFrame(overview_frame, text="Overall Quality Score", padding="15")
        score_frame.grid(row=0, column=0, sticky='nsew', padx=(0, 8), pady=(0, 15))
        
        # Score display
        score_container = ttk.Frame(score_frame)
        score_container.pack(fill=tk.X)
        
        self.overall_score_label = ttk.Label(score_container, text="--", 
                                           style='QualityScore.TLabel')
        self.overall_score_label.pack(side=tk.LEFT)
        
        self.overall_level_label = ttk.Label(score_container, text="", 
                                           style='excellent.TLabel')
        self.overall_level_label.pack(side=tk.LEFT, padx=(10, 0))
        
        # Progress bar for visual representation with professional styling
        self.overall_progress = ttk.Progressbar(score_frame, length=300, mode='determinate',
                                              style='Professional.Horizontal.TProgressbar')
        self.overall_progress.pack(fill=tk.X, pady=(10, 0))
        
        # Dataset summary (right)
        summary_frame = ttk.LabelFrame(overview_frame, text="Dataset Summary", padding="15")
        summary_frame.grid(row=0, column=1, sticky='nsew', padx=(8, 0), pady=(0, 15))
        
        # Summary grid
        self.summary_grid = ttk.Frame(summary_frame)
        self.summary_grid.pack(fill=tk.X)
        
        # Quality distribution (full width)
        distribution_frame = ttk.LabelFrame(overview_frame, text="Quality Distribution", padding="15")
        distribution_frame.grid(row=1, column=0, columnspan=2, sticky='nsew')
        
        self.distribution_text = tk.Text(distribution_frame, height=12, wrap=tk.WORD, 
                                       font=('Consolas', 9), state='disabled')
        self.distribution_text.pack(fill=tk.BOTH, expand=True)
        
        # Add scrollbar
        dist_scrollbar = ttk.Scrollbar(distribution_frame, orient=tk.VERTICAL, 
                                     command=self.distribution_text.yview)
        dist_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.distribution_text.config(yscrollcommand=dist_scrollbar.set)
    
    def _create_dimensions_tab(self):
        """Create the dimensions tab showing quality by dimension."""
        dimensions_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(dimensions_frame, text="🎯 Dimensions")
        
        # Dimensions grid
        self.dimensions_container = ttk.Frame(dimensions_frame)
        self.dimensions_container.pack(fill=tk.BOTH, expand=True)
        
        # Create dimension cards
        self.dimension_cards = {}
        row = 0
        col = 0
        
        for dimension in QualityDimension:
            card_frame = ttk.LabelFrame(self.dimensions_container, 
                                      text=dimension.value.title(), padding="10")
            card_frame.grid(row=row, column=col, padx=5, pady=5, sticky='nsew')
            
            # Score display
            score_label = ttk.Label(card_frame, text="--", font=('Segoe UI', 12, 'bold'))
            score_label.pack()
            
            # Level indicator
            level_label = ttk.Label(card_frame, text="", style='fair.TLabel')
            level_label.pack()
            
            # Progress bar with professional styling
            progress = ttk.Progressbar(card_frame, length=150, mode='determinate',
                                     style='Professional.Horizontal.TProgressbar')
            progress.pack(pady=(5, 0))
            
            self.dimension_cards[dimension] = {
                'frame': card_frame,
                'score_label': score_label,
                'level_label': level_label,
                'progress': progress
            }
            
            col += 1
            if col >= 3:  # 3 columns per row
                col = 0
                row += 1
        
        # Configure grid weights
        for i in range(3):
            self.dimensions_container.columnconfigure(i, weight=1)
        for i in range(row + 1):
            self.dimensions_container.rowconfigure(i, weight=1)
    
    def _create_columns_tab(self):
        """Create the columns tab showing per-column quality."""
        columns_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(columns_frame, text="📋 Columns")
        
        # Columns treeview
        columns_container = ttk.Frame(columns_frame)
        columns_container.pack(fill=tk.BOTH, expand=True)
        
        # Treeview with scrollbars
        tree_frame = ttk.Frame(columns_container)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        self.columns_tree = ttk.Treeview(tree_frame, columns=(
            'data_type', 'overall_score', 'completeness', 'validity', 
            'accuracy', 'consistency', 'uniqueness', 'issues'
        ), show='tree headings', height=15, style="ERP.Treeview")
        
        # Configure columns
        self.columns_tree.heading('#0', text='Column Name')
        self.columns_tree.heading('data_type', text='Data Type')
        self.columns_tree.heading('overall_score', text='Overall Score')
        self.columns_tree.heading('completeness', text='Completeness')
        self.columns_tree.heading('validity', text='Validity')
        self.columns_tree.heading('accuracy', text='Accuracy')
        self.columns_tree.heading('consistency', text='Consistency')
        self.columns_tree.heading('uniqueness', text='Uniqueness')
        self.columns_tree.heading('issues', text='Issues')
        
        # Column widths
        self.columns_tree.column('#0', width=150)
        self.columns_tree.column('data_type', width=100)
        self.columns_tree.column('overall_score', width=100)
        self.columns_tree.column('completeness', width=100)
        self.columns_tree.column('validity', width=100)
        self.columns_tree.column('accuracy', width=100)
        self.columns_tree.column('consistency', width=100)
        self.columns_tree.column('uniqueness', width=100)
        self.columns_tree.column('issues', width=200)
        
        self.columns_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, 
                                   command=self.columns_tree.yview)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.columns_tree.config(yscrollcommand=v_scrollbar.set)
        
        h_scrollbar = ttk.Scrollbar(columns_container, orient=tk.HORIZONTAL, 
                                   command=self.columns_tree.xview)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        self.columns_tree.config(xscrollcommand=h_scrollbar.set)
        
        # Bind double-click for column details
        self.columns_tree.bind('<Double-1>', self._show_column_details)
    
    def _create_issues_tab(self):
        """Create the issues and recommendations tab."""
        issues_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(issues_frame, text="⚠️ Issues & Recommendations")
        
        # Issues section
        issues_section = ttk.LabelFrame(issues_frame, text="Data Quality Issues", padding="10")
        issues_section.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.issues_text = tk.Text(issues_section, height=10, wrap=tk.WORD, 
                                  font=('Segoe UI', 9), state='disabled')
        self.issues_text.pack(fill=tk.BOTH, expand=True)
        
        issues_scrollbar = ttk.Scrollbar(issues_section, orient=tk.VERTICAL, 
                                       command=self.issues_text.yview)
        issues_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.issues_text.config(yscrollcommand=issues_scrollbar.set)
        
        # Recommendations section
        recommendations_section = ttk.LabelFrame(issues_frame, text="Recommendations", padding="10")
        recommendations_section.pack(fill=tk.BOTH, expand=True)
        
        self.recommendations_text = tk.Text(recommendations_section, height=10, wrap=tk.WORD, 
                                          font=('Segoe UI', 9), state='disabled')
        self.recommendations_text.pack(fill=tk.BOTH, expand=True)
        
        rec_scrollbar = ttk.Scrollbar(recommendations_section, orient=tk.VERTICAL, 
                                    command=self.recommendations_text.yview)
        rec_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.recommendations_text.config(yscrollcommand=rec_scrollbar.set)
    
    def _show_loading_state(self):
        """Show loading state in all tabs."""
        self.status_label.config(text="Ready for analysis")
        self.overall_score_label.config(text="--")
        self.overall_level_label.config(text="No data")
        self.overall_progress.config(value=0)
        
        # Clear dimension cards
        for card in self.dimension_cards.values():
            card['score_label'].config(text="--")
            card['level_label'].config(text="No data")
            card['progress'].config(value=0)
        
        # Clear columns tree
        for item in self.columns_tree.get_children():
            self.columns_tree.delete(item)
        
        # Clear text widgets
        self._clear_text_widget(self.distribution_text)
        self._clear_text_widget(self.issues_text)
        self._clear_text_widget(self.recommendations_text)
    
    def analyse_data(self, df: pd.DataFrame, dataset_name: str = "Dataset"):
        """
        Analyse data quality for the given DataFrame.
        
        Args:
            df: DataFrame to analyse
            dataset_name: Name of the dataset
        """
        if df is None or df.empty:
            self._show_loading_state()
            return
        
        self.status_label.config(text="Analyzing data quality...")
        self.refresh_btn.config(state='disabled')
        
        # Run analysis in background thread
        def analyse():
            try:
                report = self.scorer.score_dataset(df, dataset_name)
                # Update UI in main thread
                self.after(0, lambda: self._update_display(report))
            except Exception as e:
                self.after(0, lambda: self._show_error(f"Analysis failed: {str(e)}"))
        
        thread = threading.Thread(target=analyse, daemon=True)
        thread.start()
    
    def _update_display(self, report: DatasetQualityReport):
        """Update the display with quality report data."""
        self.current_report = report
        
        # Update status
        self.status_label.config(text=f"Analysis completed - {report.generated_at.strftime('%H:%M:%S')}")
        self.refresh_btn.config(state='normal')
        
        # Update overview tab
        self._update_overview(report)
        
        # Update dimensions tab
        self._update_dimensions(report)
        
        # Update columns tab
        self._update_columns(report)
        
        # Update issues tab
        self._update_issues(report)
        
        # Trigger callback if set
        if 'on_analysis_complete' in self.callbacks:
            self.callbacks['on_analysis_complete'](report)
    
    def _update_overview(self, report: DatasetQualityReport):
        """Update the overview tab."""
        # Overall score
        self.overall_score_label.config(text=f"{report.overall_score:.1f}/100")
        self.overall_level_label.config(text=report.overall_level.value.upper(),
                                       style=f'{report.overall_level.value}.TLabel')
        self.overall_progress.config(value=report.overall_score)
        
        # Clear and update summary grid
        for widget in self.summary_grid.winfo_children():
            widget.destroy()
        
        summary_data = [
            ("Records", f"{report.total_records:,}"),
            ("Columns", f"{report.total_columns}"),
            ("Null Cells", f"{report.summary_statistics.get('null_cells', 0):,}"),
            ("Null %", f"{report.summary_statistics.get('null_percentage', 0):.1f}%"),
            ("Critical Columns", f"{report.summary_statistics.get('critical_columns', 0)}"),
            ("Excellent Columns", f"{report.summary_statistics.get('excellent_columns', 0)}")
        ]
        
        for i, (label, value) in enumerate(summary_data):
            row = i // 3
            col = (i % 3) * 2
            
            ttk.Label(self.summary_grid, text=f"{label}:", 
                     font=('Segoe UI', 9, 'bold')).grid(row=row, column=col, sticky='w', padx=(0, 5))
            ttk.Label(self.summary_grid, text=value).grid(row=row, column=col+1, sticky='w', padx=(0, 20))
        
        # Update distribution text
        self._update_text_widget(self.distribution_text, self._generate_distribution_text(report))
    
    def _update_dimensions(self, report: DatasetQualityReport):
        """Update the dimensions tab."""
        for dimension, score in report.dimension_scores.items():
            if dimension in self.dimension_cards:
                card = self.dimension_cards[dimension]
                level = self._get_quality_level(score)
                
                card['score_label'].config(text=f"{score:.1f}")
                card['level_label'].config(text=level.value.upper(),
                                         style=f'{level.value}.TLabel')
                card['progress'].config(value=score)
    
    def _update_columns(self, report: DatasetQualityReport):
        """Update the columns tab."""
        # Clear existing items
        for item in self.columns_tree.get_children():
            self.columns_tree.delete(item)
        
        # Add column data
        for col_name, profile in report.column_profiles.items():
            # Count issues
            total_issues = sum(len(score.issues) for score in profile.scores.values())
            
            # Get dimension scores
            completeness = profile.scores.get(QualityDimension.COMPLETENESS, None)
            validity = profile.scores.get(QualityDimension.VALIDITY, None)
            accuracy = profile.scores.get(QualityDimension.ACCURACY, None)
            consistency = profile.scores.get(QualityDimension.CONSISTENCY, None)
            uniqueness = profile.scores.get(QualityDimension.UNIQUENESS, None)
            
            values = (
                profile.data_type,
                f"{profile.overall_score:.1f}",
                f"{completeness.score:.1f}" if completeness else "--",
                f"{validity.score:.1f}" if validity else "--",
                f"{accuracy.score:.1f}" if accuracy else "--",
                f"{consistency.score:.1f}" if consistency else "--",
                f"{uniqueness.score:.1f}" if uniqueness else "--",
                f"{total_issues} issues" if total_issues > 0 else "No issues"
            )
            
            item = self.columns_tree.insert('', 'end', text=col_name, values=values)
            
            # Color code based on quality level
            if profile.overall_level == QualityLevel.CRITICAL:
                self.columns_tree.set(item, 'overall_score', f"🔴 {profile.overall_score:.1f}")
            elif profile.overall_level == QualityLevel.POOR:
                self.columns_tree.set(item, 'overall_score', f"🟠 {profile.overall_score:.1f}")
            elif profile.overall_level == QualityLevel.FAIR:
                self.columns_tree.set(item, 'overall_score', f"🟡 {profile.overall_score:.1f}")
            elif profile.overall_level == QualityLevel.GOOD:
                self.columns_tree.set(item, 'overall_score', f"🟢 {profile.overall_score:.1f}")
            else:  # EXCELLENT
                self.columns_tree.set(item, 'overall_score', f"✅ {profile.overall_score:.1f}")
    
    def _update_issues(self, report: DatasetQualityReport):
        """Update the issues and recommendations tab."""
        # Collect all issues and recommendations
        all_issues = []
        all_recommendations = []
        
        for col_name, profile in report.column_profiles.items():
            for dimension, score in profile.scores.items():
                if score.issues:
                    all_issues.extend([f"[{col_name}] {issue}" for issue in score.issues])
                if score.recommendations:
                    all_recommendations.extend([f"[{col_name}] {rec}" for rec in score.recommendations])
        
        # Update issues text
        issues_text = "DATA QUALITY ISSUES\n" + "="*50 + "\n\n"
        if all_issues:
            for i, issue in enumerate(all_issues, 1):
                issues_text += f"{i}. {issue}\n"
        else:
            issues_text += "No data quality issues detected! 🎉\n"
        
        self._update_text_widget(self.issues_text, issues_text)
        
        # Update recommendations text
        rec_text = "RECOMMENDATIONS\n" + "="*50 + "\n\n"
        if all_recommendations:
            for i, rec in enumerate(all_recommendations, 1):
                rec_text += f"{i}. {rec}\n"
        else:
            rec_text += "No specific recommendations at this time.\n"
        
        self._update_text_widget(self.recommendations_text, rec_text)
    
    def _generate_distribution_text(self, report: DatasetQualityReport) -> str:
        """Generate distribution summary text."""
        text = "QUALITY LEVEL DISTRIBUTION\n" + "="*40 + "\n\n"
        
        # Count columns by quality level
        level_counts = {}
        for profile in report.column_profiles.values():
            level = profile.overall_level
            level_counts[level] = level_counts.get(level, 0) + 1
        
        total_columns = len(report.column_profiles)
        
        for level in QualityLevel:
            count = level_counts.get(level, 0)
            percentage = (count / total_columns * 100) if total_columns > 0 else 0
            
            # Visual bar
            bar_length = int(percentage / 5)  # Scale to 20 chars max
            bar = "█" * bar_length + "░" * (20 - bar_length)
            
            text += f"{level.value.upper():>10}: {bar} {count:2d} ({percentage:5.1f}%)\n"
        
        text += "\n" + "="*40 + "\n"
        text += f"Total Columns: {total_columns}\n"
        text += f"Average Score: {report.overall_score:.1f}/100\n"
        
        return text
    
    def _show_column_details(self, event):
        """Show detailed information for a selected column."""
        selection = self.columns_tree.selection()
        if not selection or not self.current_report:
            return
        
        item = selection[0]
        column_name = self.columns_tree.item(item, 'text')
        
        if column_name in self.current_report.column_profiles:
            profile = self.current_report.column_profiles[column_name]
            self._show_column_detail_dialog(profile)
    
    def _show_column_detail_dialog(self, profile: ColumnQualityProfile):
        """Show detailed column information in a dialog."""
        dialog = tk.Toplevel(self)
        dialog.title(f"Column Details: {profile.column_name}")
        dialog.geometry("600x500")
        dialog.transient(self)
        dialog.grab_set()
        
        # Main frame with padding
        main_frame = ttk.Frame(dialog, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Column info
        info_frame = ttk.LabelFrame(main_frame, text="Column Information", padding="10")
        info_frame.pack(fill=tk.X, pady=(0, 10))
        
        info_text = f"""Column Name: {profile.column_name}
Data Type: {profile.data_type}
Total Records: {profile.total_records:,}
Null Count: {profile.null_count:,}
Unique Count: {profile.unique_count:,}
Overall Score: {profile.overall_score:.1f}/100 ({profile.overall_level.value.upper()})"""
        
        ttk.Label(info_frame, text=info_text, justify=tk.LEFT).pack(anchor='w')
        
        # Statistics
        stats_frame = ttk.LabelFrame(main_frame, text="Statistics", padding="10")
        stats_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        stats_text = tk.Text(stats_frame, height=10, wrap=tk.WORD, font=('Consolas', 9))
        stats_text.pack(fill=tk.BOTH, expand=True)
        
        # Format statistics
        stats_content = "COLUMN STATISTICS\n" + "="*30 + "\n\n"
        for key, value in profile.statistics.items():
            if isinstance(value, dict):
                stats_content += f"{key.replace('_', ' ').title()}:\n"
                for k, v in value.items():
                    stats_content += f"  {k}: {v}\n"
            else:
                stats_content += f"{key.replace('_', ' ').title()}: {value}\n"
        
        stats_text.insert('1.0', stats_content)
        stats_text.config(state='disabled')
        
        # Close button
        ttk.Button(main_frame, text="Close", command=dialog.destroy).pack(pady=(10, 0))
    
    def _refresh_analysis(self):
        """Refresh the current analysis."""
        if hasattr(self, '_current_df') and self._current_df is not None:
            self.analyse_data(self._current_df, getattr(self, '_current_dataset_name', 'Dataset'))
    
    def _show_error(self, message: str):
        """Show error message."""
        self.status_label.config(text="Analysis failed")
        self.refresh_btn.config(state='normal')
        messagebox.showerror("Analysis Error", message)
    
    def _clear_text_widget(self, widget):
        """Clear a text widget."""
        widget.config(state='normal')
        widget.delete('1.0', tk.END)
        widget.config(state='disabled')
    
    def _update_text_widget(self, widget, content: str):
        """Update a text widget with new content."""
        widget.config(state='normal')
        widget.delete('1.0', tk.END)
        widget.insert('1.0', content)
        widget.config(state='disabled')
    
    def _get_quality_level(self, score: float) -> QualityLevel:
        """Convert numeric score to quality level."""
        if score >= 90:
            return QualityLevel.EXCELLENT
        elif score >= 75:
            return QualityLevel.GOOD
        elif score >= 60:
            return QualityLevel.FAIR
        elif score >= 40:
            return QualityLevel.POOR
        else:
            return QualityLevel.CRITICAL
    
    def set_callbacks(self, **callbacks):
        """Set callback functions for various events."""
        self.callbacks.update(callbacks)
    
    def get_current_report(self) -> Optional[DatasetQualityReport]:
        """Get the current quality report."""
        return self.current_report
    
    def export_report(self, format: str = 'dict'):
        """Export the current report."""
        if self.current_report:
            return self.scorer.export_report(self.current_report, format)
        return None
    
    def _on_dataset_changed(self, event=None):
        """Handle dataset selection change."""
        selected_dataset = self.dataset_var.get()
        
        if selected_dataset == "source" and self.source_df is not None:
            self.analyse_data(self.source_df, "Source File")
        elif selected_dataset == "target" and self.target_df is not None:
            self.analyse_data(self.target_df, "Target File")
        else:
            # Show message if selected dataset is not available
            dataset_name = "Source" if selected_dataset == "source" else "Target"
            self.status_label.config(text=f"{dataset_name} dataset not loaded")
            self._show_loading_state()
    
    def set_dataframes(self, source_df: Optional[pd.DataFrame] = None, 
                      target_df: Optional[pd.DataFrame] = None):
        """
        Set the source and target DataFrames for analysis.
        
        Args:
            source_df: Source DataFrame
            target_df: Target DataFrame
        """
        if source_df is not None:
            self.source_df = source_df
        if target_df is not None:
            self.target_df = target_df
        
        # If current selection is available, refresh the analysis
        current_selection = self.dataset_var.get()
        if ((current_selection == "source" and self.source_df is not None) or
            (current_selection == "target" and self.target_df is not None)):
            self._on_dataset_changed()
        elif self.source_df is not None:
            # Default to source if available
            self.dataset_var.set("source")
            self._on_dataset_changed()
        elif self.target_df is not None:
            # Fall back to target if only target is available
            self.dataset_var.set("target")
            self._on_dataset_changed()