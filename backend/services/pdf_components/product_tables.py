"""
PDF Product Tables Component - Comprehensive product information with clickable links.

Creates detailed product tables for PDF reports with links, specifications, and metadata.
"""

from reportlab.platypus import Table, TableStyle, Paragraph
from reportlab.lib.units import inch
from reportlab.lib import colors
from typing import List, Dict, Any
import logging

from .styles import GoogleColors, FontSizes, create_google_styles

logger = logging.getLogger(__name__)

# Initialize styles
styles = create_google_styles()


def create_product_links_table(products: List[Dict[str, Any]], col_widths: List[float] = None) -> Table:
    """
    Create comprehensive product table with clickable links.
    
    Args:
        products: List of product dicts with name, price, url, retailer, etc.
        col_widths: Column widths in inches
        
    Returns:
        Styled Table with product information and links
    """
    if not products:
        return None
    
    # Default column widths
    if col_widths is None:
        col_widths = [2.5*inch, 0.8*inch, 1.2*inch, 1.5*inch, 0.8*inch]
    
    # Build table data
    data = [['Product', 'Price', 'Retailer', 'Link', 'Status']]
    
    for product in products:
        name = product.get('name', 'Unknown Product')
        price = product.get('price', 0)
        retailer = product.get('retailer', 'N/A')
        url = product.get('url', '#')
        in_stock = product.get('in_stock', True)
        
        # Create clickable link
        if url and url != '#':
            link_para = Paragraph(
                f'<link href="{url}" color="blue"><u>View Product</u></link>',
                styles['GoogleCaption']
            )
        else:
            link_para = Paragraph('N/A', styles['GoogleCaption'])
        
        # Status indicator
        status = '✅ In Stock' if in_stock else '⏳ Check'
        
        data.append([
            name,
            f'${price:.2f}',
            retailer,
            link_para,
            status
        ])
    
    # Create table
    table = Table(data, colWidths=col_widths)
    
    # Style table
    table.setStyle(TableStyle([
        # Header
        ('BACKGROUND', (0, 0), (-1, 0), GoogleColors.GOOGLE_BLUE),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Roboto-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), FontSizes.BODY),
        ('TOPPADDING', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        
        # Body
        ('FONTNAME', (0, 1), (-1, -1), 'Roboto-Regular'),
        ('FONTSIZE', (0, 1), (-1, -1), FontSizes.CAPTION),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#FAFAFA')]),
        ('TOPPADDING', (0, 1), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 10),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        
        # Alignment
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),  # Price
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        
        # Grid
        ('GRID', (0, 0), (-1, -1), 0.5, GoogleColors.BORDER_LIGHT),
    ]))
    
    return table


def create_source_links_table(sources: List[Dict[str, str]]) -> Table:
    """
    Create table of research source links.
    
    Args:
        sources: List of source dicts with title and url
        
    Returns:
        Styled table with source links
    """
    if not sources:
        return None
    
    data = [['#', 'Source', 'Link']]
    
    for idx, source in enumerate(sources[:20], 1):  # Limit to 20
        title = source.get('title', 'Source')
        url = source.get('url') or source.get('uri', '#')
        
        # Create clickable link
        if url and url != '#':
            link_para = Paragraph(
                f'<link href="{url}" color="blue"><u>Visit Source</u></link>',
                styles['GoogleCaption']
            )
        else:
            link_para = Paragraph('N/A', styles['GoogleCaption'])
        
        data.append([
            str(idx),
            title[:60] + '...' if len(title) > 60 else title,
            link_para
        ])
    
    # Create table
    table = Table(data, colWidths=[0.4*inch, 4*inch, 1.5*inch])
    
    # Style
    table.setStyle(TableStyle([
        # Header
        ('BACKGROUND', (0, 0), (-1, 0), GoogleColors.GOOGLE_GREEN),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Roboto-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), FontSizes.BODY),
        ('TOPPADDING', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        
        # Body
        ('FONTNAME', (0, 1), (-1, -1), 'Roboto-Regular'),
        ('FONTSIZE', (0, 1), (-1, -1), FontSizes.CAPTION),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F0FFF4')]),
        ('TOPPADDING', (0, 1), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        
        # Alignment
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),  # Index
        ('ALIGN', (1, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        
        # Grid
        ('GRID', (0, 0), (-1, -1), 0.5, GoogleColors.BORDER_LIGHT),
    ]))
    
    return table


def create_specifications_table(specs: Dict[str, Any]) -> Table:
    """
    Create technical specifications table.
    
    Args:
        specs: Dictionary of specification key-value pairs
        
    Returns:
        Styled specifications table
    """
    if not specs:
        return None
    
    data = [['Specification', 'Value']]
    
    for key, value in specs.items():
        # Format key
        formatted_key = key.replace('_', ' ').title()
        
        # Format value
        if isinstance(value, (list, tuple)):
            formatted_value = ', '.join(str(v) for v in value)
        else:
            formatted_value = str(value)
        
        data.append([formatted_key, formatted_value])
    
    # Create table
    table = Table(data, colWidths=[2.5*inch, 4*inch])
    
    # Style
    table.setStyle(TableStyle([
        # Header
        ('BACKGROUND', (0, 0), (-1, 0), GoogleColors.TEXT_PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Roboto-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), FontSizes.BODY),
        ('TOPPADDING', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        
        # Body
        ('FONTNAME', (0, 1), (0, -1), 'Roboto-Medium'),  # Keys bold
        ('FONTNAME', (1, 1), (1, -1), 'Roboto-Regular'),  # Values regular
        ('FONTSIZE', (0, 1), (-1, -1), FontSizes.CAPTION),
        ('BACKGROUND', (0, 1), (0, -1), colors.HexColor('#F8F9FA')),
        ('BACKGROUND', (1, 1), (1, -1), colors.white),
        ('TOPPADDING', (0, 1), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 10),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
        ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        
        # Alignment
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        
        # Grid
        ('GRID', (0, 0), (-1, -1), 0.5, GoogleColors.BORDER_LIGHT),
    ]))
    
    return table
