"""
PDF Components - Reusable visual elements with Google Material Design 3 styling.

Provides high-level components for tables, callouts, charts, and other visual elements.
"""

from reportlab.platypus import Table, TableStyle, Paragraph, Spacer, KeepTogether, Image
from reportlab.lib.units import inch
from reportlab.lib import colors
from typing import List, Dict, Any, Optional
import logging

from .styles import GoogleColors, Layout, FontSizes

logger = logging.getLogger(__name__)


# ============================================================================
# TABLE COMPONENTS
# ============================================================================

def create_google_table(
    data: List[List[str]],
    col_widths: Optional[List[float]] = None,
    has_header: bool = True,
    zebra_stripe: bool = True
) -> Table:
    """
    Create a Google-style table with proper styling.
    
    Args:
        data: 2D list of table data
        col_widths: Column widths in inches (optional)
        has_header: Whether first row is a header
        zebra_stripe: Whether to alternate row colors
        
    Returns:
        Styled Table object
    """
    table = Table(data, colWidths=col_widths)
    
    style_commands = []
    
    if has_header:
        # Header row styling
        style_commands.extend([
            ('BACKGROUND', (0, 0), (-1, 0), GoogleColors.BG_SURFACE),
            ('TEXTCOLOR', (0, 0), (-1, 0), GoogleColors.TEXT_PRIMARY),
            ('FONTNAME', (0, 0), (-1, 0), 'Roboto-Medium'),
            ('FONTSIZE', (0, 0), (-1, 0), FontSizes.BODY),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('TOPPADDING', (0, 0), (-1, 0), 12),
            ('LINEBELOW', (0, 0), (-1, 0), 1, GoogleColors.BORDER_MEDIUM),
        ])
        
        # Body rows
        start_row = 1
    else:
        start_row = 0
    
    # Body row styling
    style_commands.extend([
        ('FONTNAME', (0, start_row), (-1, -1), 'Roboto-Regular'),
        ('FONTSIZE', (0, start_row), (-1, -1), FontSizes.BODY),
        ('TEXTCOLOR', (0, start_row), (-1, -1), GoogleColors.TEXT_PRIMARY),
        ('TOPPADDING', (0, start_row), (-1, -1), 12),
        ('BOTTOMPADDING', (0, start_row), (-1, -1), 12),
        ('LEFTPADDING', (0, 0), (-1, -1), 16),
        ('RIGHTPADDING', (0, 0), (-1, -1), 16),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ])
    
    # Zebra striping
    if zebra_stripe and len(data) > start_row + 1:
        style_commands.append((
            'ROWBACKGROUNDS',
            (0, start_row), (-1, -1),
            [GoogleColors.BG_WHITE, colors.HexColor('#FAFAFA')]
        ))
    
    # Horizontal grid lines (subtle)
    style_commands.append((
        'LINEBELOW',
        (0, start_row), (-1, -1),
        0.5,
        GoogleColors.BORDER_LIGHT
    ))
    
    table.setStyle(TableStyle(style_commands))
    return table


def create_cost_table(
    items: List[Dict[str, Any]],
    item_key: str = 'name',
    cost_key: str = 'cost',
    show_total: bool = True
) -> Table:
    """
    Create a cost breakdown table.
    
    Args:
        items: List of item dicts with name and cost
        item_key: Key for item name
        cost_key: Key for item cost
        show_total: Whether to show total row
        
    Returns:
        Styled cost table
    """
    data = [[' Item', 'Cost']]
    total = 0
    
    for item in items:
        name = item.get(item_key, 'Unknown')
        cost = item.get(cost_key, 0)
        total += cost
        data.append([name, f'${cost:,.2f}'])
    
    if show_total:
        data.append(['Total', f'${total:,.2f}'])
    
    table = Table(data, colWidths=[4*inch, 1.5*inch])
    
    style_commands = [
        # Header
        ('BACKGROUND', (0, 0), (-1, 0), GoogleColors.GOOGLE_BLUE),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Roboto-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), FontSizes.BODY),
        ('TOPPADDING', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        
        # Body
        ('FONTNAME', (0, 1), (-1, -2 if show_total else -1), 'Roboto-Regular'),
        ('FONTSIZE', (0, 1), (-1, -2 if show_total else -1), FontSizes.BODY),
        ('BACKGROUND', (0, 1), (-1, -2 if show_total else -1), GoogleColors.BG_SURFACE),
        ('TOPPADDING', (0, 1), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 10),
        ('LEFTPADDING', (0, 0), (-1, -1), 16),
        ('RIGHTPADDING', (0, 0), (-1, -1), 16),
        
        # Alignment
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        
        # Grid
        ('GRID', (0, 0), (-1, -2 if show_total else -1), 0.5, GoogleColors.BORDER_LIGHT),
    ]
    
    if show_total:
        # Total row
        style_commands.extend([
            ('BACKGROUND', (0, -1), (-1, -1), GoogleColors.GOOGLE_GREEN),
            ('TEXTCOLOR', (0, -1), (-1, -1), colors.white),
            ('FONTNAME', (0, -1), (-1, -1), 'Roboto-Bold'),
            ('LINEABOVE', (0, -1), (-1, -1), 2, GoogleColors.GOOGLE_GREEN),
        ])
    
    table.setStyle(TableStyle(style_commands))
    return table


# ============================================================================
# CALLOUT BOXES
# ============================================================================

def create_callout_box(
    content: str,
    callout_type: str = 'info',
    title: Optional[str] = None
) -> List:
    """
    Create a Google-style callout box.
    
    Args:
        content: Callout text content
        callout_type: 'info', 'warning', 'error', or 'success'
        title: Optional title for the callout
        
    Returns:
        List of Platypus elements for the callout
    """
    # Color mapping
    color_map = {
        'info': (GoogleColors.INFO, GoogleColors.GOOGLE_BLUE),
        'warning': (GoogleColors.WARNING, GoogleColors.GOOGLE_YELLOW),
        'error': (GoogleColors.ERROR, GoogleColors.GOOGLE_RED),
        'success': (GoogleColors.SUCCESS, GoogleColors.GOOGLE_GREEN),
    }
    
    text_color, border_color = color_map.get(callout_type, color_map['info'])
    
    # Icon mapping (using Unicode)
    icon_map = {
        'info': 'ℹ️',
        'warning': '⚠️',
        'error': '❌',
        'success': '✅',
    }
    
    icon = icon_map.get(callout_type, '•')
    
    # Build callout content
    elements = []
    
    # Create table for callout with border
    if title:
        callout_text = f"<b>{icon} {title}</b><br/>{content}"
    else:
        callout_text = f"{icon} {content}"
    
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.enums import TA_LEFT
    
    callout_style = ParagraphStyle(
        'CalloutStyle',
        fontName='Roboto-Regular',
        fontSize=FontSizes.BODY,
        textColor=GoogleColors.TEXT_PRIMARY,
        alignment=TA_LEFT,
        leftIndent=0,
        rightIndent=0,
        leading=14
    )
    
    para = Paragraph(callout_text, callout_style)
    
    # Create single-cell table for background and border
    callout_table = Table([[para]], colWidths=[6.5*inch])
    callout_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F8F9FA')),
        ('LEFTPADDING', (0, 0), (-1, -1), Layout.CARD_PADDING),
        ('RIGHTPADDING', (0, 0), (-1, -1), Layout.CARD_PADDING),
        ('TOPPADDING', (0, 0), (-1, -1), Layout.SPACING_NORMAL),
        ('BOTTOMPADDING', (0, 0), (-1, -1), Layout.SPACING_NORMAL),
        ('LINEABOVE', (0, 0), (-1, 0), Layout.CARD_BORDER_WIDTH, border_color),
        ('BOX', (0, 0), (-1, -1), 0.5, GoogleColors.BORDER_LIGHT),
    ]))
    
    elements.append(callout_table)
    elements.append(Spacer(1, Layout.SPACING_NORMAL))
    
    return elements


# ============================================================================
# SCORE CARDS
# ============================================================================

def create_score_card(
    scores: Dict[str, int],
    max_score: int = 10,
    title: Optional[str] = None
) -> List:
    """
    Create a visual score card with Google styling.
    
    Args:
        scores: Dict of {metric_name: score}
        max_score: Maximum score value
        title: Optional title
        
    Returns:
        List of Platypus elements
    """
    elements = []
    
    if title:
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.enums import TA_LEFT
        
        title_style = ParagraphStyle(
            'ScoreCardTitle',
            fontName='Roboto-Medium',
            fontSize=FontSizes.H3,
            textColor=GoogleColors.TEXT_PRIMARY,
            alignment=TA_LEFT
        )
        elements.append(Paragraph(title, title_style))
        elements.append(Spacer(1, Layout.SPACING_TIGHT))
    
    # Create score table
    data = []
    for metric, score in scores.items():
        # Format metric name
        metric_name = metric.replace('_', ' ').title()
        
        # Create visual bar
        bar_width = int((score / max_score) * 10)
        bar = '█' * bar_width + '░' * (10 - bar_width)
        
        data.append([metric_name, f'{score}/{max_score}', bar])
    
    score_table = create_google_table(data, col_widths=[2.5*inch, 0.7*inch, 1.5*inch], has_header=False)
    elements.append(score_table)
    elements.append(Spacer(1, Layout.SPACING_NORMAL))
    
    return elements


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def create_spacer(height: str = 'normal') -> Spacer:
    """
    Create a spacer with predefined heights.
    
    Args:
        height: 'tight', 'normal', 'relaxed', 'loose', or 'section'
        
    Returns:
        Spacer object
    """
    height_map = {
        'tight': Layout.SPACING_TIGHT,
        'normal': Layout.SPACING_NORMAL,
        'relaxed': Layout.SPACING_RELAXED,
        'loose': Layout.SPACING_LOOSE,
        'section': Layout.SPACING_SECTION,
    }
    
    spacing = height_map.get(height, Layout.SPACING_NORMAL)
    return Spacer(1, spacing)
