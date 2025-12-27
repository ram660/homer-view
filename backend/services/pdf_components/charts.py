"""
PDF Charts Module - Google-style data visualization with matplotlib.

Creates professional charts matching Google's Material Design 3 palette.
"""

import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from typing import List, Dict, Any, Optional
import io
import logging

from .styles import GoogleColors, get_chart_colors, FontSizes

logger = logging.getLogger(__name__)


# ============================================================================
# CHART CONFIGURATION
# ============================================================================

def configure_google_chart_style():
    """Configure matplotlib to use Google Material Design 3 styling."""
    
    plt.rcParams.update({
        # Font settings
        'font.family': 'sans-serif',
        'font.sans-serif': ['Roboto', 'Arial', 'DejaVu Sans'],
        'font.size': FontSizes.BODY,
        
        # Axes settings
        'axes.labelsize': FontSizes.BODY,
        'axes.titlesize': FontSizes.H3,
        'axes.labelcolor': GoogleColors.TEXT_PRIMARY.hexval(),
        'axes.edgecolor': GoogleColors.BORDER_LIGHT.hexval(),
        'axes.linewidth': 0.8,
        'axes.grid': True,
        'axes.axisbelow': True,
        
        # Grid settings
        'grid.color': GoogleColors.BORDER_LIGHT.hexval(),
        'grid.linestyle': '-',
        'grid.linewidth': 0.5,
        'grid.alpha': 0.7,
        
        # Tick settings
        'xtick.labelsize': FontSizes.CAPTION,
        'ytick.labelsize': FontSizes.CAPTION,
        'xtick.color': GoogleColors.TEXT_SECONDARY.hexval(),
        'ytick.color': GoogleColors.TEXT_SECONDARY.hexval(),
        
        # Legend settings
        'legend.fontsize': FontSizes.CAPTION,
        'legend.frameon': False,
        
        # Figure settings
        'figure.facecolor': 'white',
        'figure.edgecolor': 'white',
        'savefig.dpi': 150,
        'savefig.bbox': 'tight',
        'savefig.pad_inches': 0.1,
    })


# ============================================================================
# CHART GENERATORS
# ============================================================================

def create_bar_chart(
    data: Dict[str, float],
    title: str,
    ylabel: str = '',
    xlabel: str = '',
    color_scheme: str = 'blue',
    figsize: tuple = (8, 5)
) -> bytes:
    """
    Create a Google-style bar chart.
    
    Args:
        data: Dictionary of {label: value}
        title: Chart title
        ylabel: Y-axis label
        xlabel: X-axis label
        color_scheme: 'blue', 'green', 'multi'
        figsize: Figure size in inches
        
    Returns:
        PNG image as bytes
    """
    configure_google_chart_style()
    
    fig, ax = plt.subplots(figsize=figsize)
    
    labels = list(data.keys())
    values = list(data.values())
    
    # Color selection
    if color_scheme == 'blue':
        colors = [GoogleColors.GOOGLE_BLUE.hexval()] * len(labels)
    elif color_scheme == 'green':
        colors = [GoogleColors.GOOGLE_GREEN.hexval()] * len(labels)
    else:  # multi
        chart_colors = get_chart_colors(len(labels))
        colors = [c.hexval() for c in chart_colors]
    
    # Create bars
    bars = ax.bar(labels, values, color=colors, alpha=0.9, edgecolor='none')
    
    # Add value labels on top of bars
    for bar in bars:
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2.,
            height,
            f'${height:,.0f}' if height > 1000 else f'{height:.1f}',
            ha='center',
            va='bottom',
            fontsize=FontSizes.CAPTION,
            color=GoogleColors.TEXT_SECONDARY.hexval()
        )
    
    # Styling
    ax.set_title(title, fontsize=FontSizes.H3, pad=15, color=GoogleColors.TEXT_PRIMARY.hexval())
    ax.set_ylabel(ylabel, fontsize=FontSizes.BODY)
    ax.set_xlabel(xlabel, fontsize=FontSizes.BODY)
    
    # Remove top and right spines
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    # Rotate x labels if needed
    if len(max(labels, key=len)) > 10:
        plt.xticks(rotation=45, ha='right')
    
    plt.tight_layout()
    
    # Save to bytes
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
    buffer.seek(0)
    plt.close(fig)
    
    return buffer.getvalue()


def create_pie_chart(
    data: Dict[str, float],
    title: str,
    figsize: tuple = (7, 7)
) -> bytes:
    """
    Create a Google-style pie chart.
    
    Args:
        data: Dictionary of {label: value}
        title: Chart title
        figsize: Figure size in inches
        
    Returns:
        PNG image as bytes
    """
    configure_google_chart_style()
    
    fig, ax = plt.subplots(figsize=figsize)
    
    labels = list(data.keys())
    values = list(data.values())
    
    # Get Google colors
    chart_colors = get_chart_colors(len(labels))
    colors = [c.hexval() for c in chart_colors]
    
    # Create pie chart
    wedges, texts, autotexts = ax.pie(
        values,
        labels=labels,
        colors=colors,
        autopct='%1.1f%%',
        startangle=90,
        pctdistance=0.85
    )
    
    # Style text
    for text in texts:
        text.set_fontsize(FontSizes.BODY)
        text.set_color(GoogleColors.TEXT_PRIMARY.hexval())
    
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontsize(FontSizes.CAPTION)
        autotext.set_weight('bold')
    
    ax.set_title(title, fontsize=FontSizes.H3, pad=15, color=GoogleColors.TEXT_PRIMARY.hexval())
    
    plt.tight_layout()
    
    # Save to bytes
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
    buffer.seek(0)
    plt.close(fig)
    
    return buffer.getvalue()


def create_line_chart(
    data: Dict[str, List[float]],
    x_labels: List[str],
    title: str,
    ylabel: str = '',
    xlabel: str = '',
    figsize: tuple = (10, 5)
) -> bytes:
    """
    Create a Google-style line chart.
    
    Args:
        data: Dictionary of {series_name: values_list}
        x_labels: Labels for x-axis
        title: Chart title
        ylabel: Y-axis label
        xlabel: X-axis label
        figsize: Figure size in inches
        
    Returns:
        PNG image as bytes
    """
    configure_google_chart_style()
    
    fig, ax = plt.subplots(figsize=figsize)
    
    # Get colors
    chart_colors = get_chart_colors(len(data))
    
    # Plot lines
    for idx, (series_name, values) in enumerate(data.items()):
        ax.plot(
            x_labels,
            values,
            label=series_name,
            color=chart_colors[idx].hexval(),
            linewidth=2.5,
            marker='o',
            markersize=6
        )
    
    # Styling
    ax.set_title(title, fontsize=FontSizes.H3, pad=15, color=GoogleColors.TEXT_PRIMARY.hexval())
    ax.set_ylabel(ylabel, fontsize=FontSizes.BODY)
    ax.set_xlabel(xlabel, fontsize=FontSizes.BODY)
    
    # Legend
    ax.legend(loc='best', frameon=False)
    
    # Remove top and right spines
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    # Rotate x labels if needed
    if len(x_labels) > 8:
        plt.xticks(rotation=45, ha='right')
    
    plt.tight_layout()
    
    # Save to bytes
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
    buffer.seek(0)
    plt.close(fig)
    
    return buffer.getvalue()


def create_comparison_chart(
    categories: List[str],
    series_data: Dict[str, List[float]],
    title: str,
    ylabel: str = 'Score',
    figsize: tuple = (10, 6)
) -> bytes:
    """
    Create a grouped bar chart for comparing multiple options.
    
    Args:
        categories: Category names (e.g., ['Design', 'Cost', 'DIY'])
        series_data: {option_name: [score1, score2, ...]}
        title: Chart title
        ylabel: Y-axis label
        figsize: Figure size in inches
        
    Returns:
        PNG image as bytes
    """
    configure_google_chart_style()
    
    fig, ax = plt.subplots(figsize=figsize)
    
    x = range(len(categories))
    width = 0.8 / len(series_data)  # Bar width
    
    # Get colors
    chart_colors = get_chart_colors(len(series_data))
    
    # Plot bars for each series
    for idx, (series_name, values) in enumerate(series_data.items()):
        offset = width * idx - (width * len(series_data) / 2) + (width / 2)
        ax.bar(
            [i + offset for i in x],
            values,
            width,
            label=series_name,
            color=chart_colors[idx].hexval(),
            alpha=0.9
        )
    
    # Styling
    ax.set_title(title, fontsize=FontSizes.H3, pad=15, color=GoogleColors.TEXT_PRIMARY.hexval())
    ax.set_ylabel(ylabel, fontsize=FontSizes.BODY)
    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.legend(loc='upper right', frameon=False)
    
    # Remove top and right spines
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    # Set y-axis limit
    ax.set_ylim(0, max([max(v) for v in series_data.values()]) * 1.15)
    
    plt.tight_layout()
    
    # Save to bytes
    buffer = io.BytesIO()
    plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
    buffer.seek(0)
    plt.close(fig)
    
    return buffer.getvalue()


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def chart_to_reportlab_image(chart_bytes: bytes, width: float = 6) -> 'Image':
    """
    Convert chart bytes to ReportLab Image object.
    
    Args:
        chart_bytes: PNG image bytes from chart generator
        width: Width in inches
        
    Returns:
        ReportLab Image object
    """
    from reportlab.platypus import Image
    from reportlab.lib.units import inch
    
    img_buffer = io.BytesIO(chart_bytes)
    img = Image(img_buffer, width=width*inch, height=(width*0.6)*inch)
    
    return img
