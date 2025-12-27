"""
PDF Styles Module - Google Material Design 3 System

Defines the complete design system for HomerView.AI PDFs following Google's
technical guide aesthetic with Material Design 3 principles.
"""

from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os
import logging

logger = logging.getLogger(__name__)


# ============================================================================
# GOOGLE MATERIAL DESIGN 3 COLOR PALETTE
# ============================================================================

class GoogleColors:
    """Google Material Design 3 color system."""
    
    # Primary palette (Google brand colors)
    GOOGLE_BLUE = HexColor('#1A73E8')
    GOOGLE_GREEN = HexColor('#34A853')
    GOOGLE_YELLOW = HexColor('#FBBC04')
    GOOGLE_RED = HexColor('#EA4335')
    
    # Text colors
    TEXT_PRIMARY = HexColor('#202124')
    TEXT_SECONDARY = HexColor('#5F6368')
    TEXT_DISABLED = HexColor('#9AA0A6')
    TEXT_INVERSE = colors.white
    
    # Background colors
    BG_WHITE = colors.white
    BG_SURFACE = HexColor('#F8F9FA')
    BG_HOVER = HexColor('#F1F3F4')
    BG_DARK = HexColor('#202124')
    
    # Border colors
    BORDER_LIGHT = HexColor('#DADCE0')
    BORDER_MEDIUM = HexColor('#BDC1C6')
    BORDER_DARK = HexColor('#80868B')
    
    # Semantic colors
    SUCCESS = HexColor('#34A853')
    WARNING = HexColor('#FBBC04')
    ERROR = HexColor('#EA4335')
    INFO = HexColor('#1A73E8')
    
    # Chart colors (muted palette for data visualization)
    CHART_BLUE = HexColor('#4285F4')
    CHART_RED = HexColor('#DB4437')
    CHART_YELLOW = HexColor('#F4B400')
    CHART_GREEN = HexColor('#0F9D58')
    CHART_PURPLE = HexColor('#AB47BC')
    CHART_TEAL = HexColor('#00ACC1')
    CHART_ORANGE = HexColor('#FF6F00')
    CHART_CYAN = HexColor('#00BCD4')


# ============================================================================
# TYPOGRAPHY SYSTEM
# ============================================================================

class FontSizes:
    """Google-style font size scale."""
    H1 = 32
    H2 = 24
    H3 = 18
    H4 = 14
    BODY = 11
    CAPTION = 9
    CODE = 10
    SMALL = 8


class FontWeights:
    """Font weight definitions."""
    LIGHT = 'Light'
    REGULAR = 'Regular'
    MEDIUM = 'Medium'
    BOLD = 'Bold'


# ============================================================================
# LAYOUT SYSTEM
# ============================================================================

class Layout:
    """Google-style layout and spacing system."""
    
    # Page margins
    MARGIN_TOP = 72  # 1 inch
    MARGIN_BOTTOM = 72
    MARGIN_LEFT = 72
    MARGIN_RIGHT = 72
    
    # Grid system
    GRID_COLUMNS = 12
    GUTTER = 24
    
    # Spacing scale
    SPACING_TIGHT = 8
    SPACING_NORMAL = 16
    SPACING_RELAXED = 24
    SPACING_LOOSE = 32
    SPACING_SECTION = 48
    
    # Card/Box styling
    CARD_PADDING = 24
    CARD_RADIUS = 8
    CARD_BORDER_WIDTH = 4


# ============================================================================
# FONT REGISTRATION
# ============================================================================

def register_roboto_fonts():
    """
    Register Roboto font family with ReportLab.
    
    Downloads from Google Fonts if not present locally.
    """
    font_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'static', 'fonts')
    
    fonts_to_register = {
        'Roboto-Regular': 'Roboto-Regular.ttf',
        'Roboto-Bold': 'Roboto-Bold.ttf',
        'Roboto-Medium': 'Roboto-Medium.ttf',
        'Roboto-Light': 'Roboto-Light.ttf',
        'RobotoMono-Regular': 'RobotoMono-Regular.ttf',
    }
    
    registered = []
    
    for font_name, font_file in fonts_to_register.items():
        font_path = os.path.join(font_dir, font_file)
        
        if os.path.exists(font_path):
            try:
                pdfmetrics.registerFont(TTFont(font_name, font_path))
                registered.append(font_name)
                logger.debug(f"✅ Registered font: {font_name}")
            except Exception as e:
                logger.warning(f"Failed to register {font_name}: {e}")
        else:
            logger.warning(f"Font file not found: {font_path}")
    
    if not registered:
        logger.warning("⚠️ No Roboto fonts registered, falling back to Helvetica")
        return False
    
    logger.info(f"✅ Registered {len(registered)} Roboto fonts")
    return True


# ============================================================================
# PARAGRAPH STYLES
# ============================================================================

def create_google_styles():
    """
    Create complete Google-style paragraph style set.
    
    Returns:
        StyleSheet with all Google Material Design 3 styles
    """
    styles = getSampleStyleSheet()
    
    # Try to use Roboto, fallback to Helvetica
    has_roboto = register_roboto_fonts()
    
    heading_font = 'Roboto-Bold' if has_roboto else 'Helvetica-Bold'
    body_font = 'Roboto-Regular' if has_roboto else 'Helvetica'
    medium_font = 'Roboto-Medium' if has_roboto else 'Helvetica-Bold'
    code_font = 'RobotoMono-Regular' if has_roboto else 'Courier'
    
    # Cover Page Title
    styles.add(ParagraphStyle(
        name='GoogleCoverTitle',
        fontName=heading_font,
        fontSize=FontSizes.H1,
        textColor=GoogleColors.TEXT_INVERSE,
        spaceAfter=Layout.SPACING_NORMAL,
        alignment=TA_LEFT,
        leading=38
    ))
    
    # Cover Page Subtitle
    styles.add(ParagraphStyle(
        name='GoogleCoverSubtitle',
        fontName=medium_font,
        fontSize=FontSizes.H2,
        textColor=GoogleColors.TEXT_INVERSE,
        spaceAfter=Layout.SPACING_TIGHT,
        alignment=TA_LEFT,
        leading=28
    ))
    
    # H1 - Major Section Heading
    styles.add(ParagraphStyle(
        name='GoogleH1',
        fontName=heading_font,
        fontSize=FontSizes.H1,
        textColor=GoogleColors.GOOGLE_BLUE,
        spaceAfter=Layout.SPACING_RELAXED,
        spaceBefore=Layout.SPACING_SECTION,
        alignment=TA_LEFT,
        leading=38
    ))
    
    # H2 - Section Heading
    styles.add(ParagraphStyle(
        name='GoogleH2',
        fontName=heading_font,
        fontSize=FontSizes.H2,
        textColor=GoogleColors.TEXT_PRIMARY,
        spaceAfter=Layout.SPACING_NORMAL,
        spaceBefore=Layout.SPACING_LOOSE,
        alignment=TA_LEFT,
        leading=28
    ))
    
    # H3 - Subsection Heading
    styles.add(ParagraphStyle(
        name='GoogleH3',
        fontName=medium_font,
        fontSize=FontSizes.H3,
        textColor=GoogleColors.TEXT_PRIMARY,
        spaceAfter=Layout.SPACING_TIGHT,
        spaceBefore=Layout.SPACING_NORMAL,
        alignment=TA_LEFT,
        leading=22
    ))
    
    # H4 - Minor Heading
    styles.add(ParagraphStyle(
        name='GoogleH4',
        fontName=medium_font,
        fontSize=FontSizes.H4,
        textColor=GoogleColors.TEXT_SECONDARY,
        spaceAfter=Layout.SPACING_TIGHT,
        spaceBefore=Layout.SPACING_NORMAL,
        alignment=TA_LEFT,
        leading=18
    ))
    
    # Body Text
    styles.add(ParagraphStyle(
        name='GoogleBody',
        fontName=body_font,
        fontSize=FontSizes.BODY,
        textColor=GoogleColors.TEXT_PRIMARY,
        alignment=TA_JUSTIFY,
        spaceAfter=Layout.SPACING_TIGHT,
        leading=14
    ))
    
    # Body Text - Left Aligned
    styles.add(ParagraphStyle(
        name='GoogleBodyLeft',
        parent=styles['GoogleBody'],
        alignment=TA_LEFT
    ))
    
    # Caption Text
    styles.add(ParagraphStyle(
        name='GoogleCaption',
        fontName=body_font,
        fontSize=FontSizes.CAPTION,
        textColor=GoogleColors.TEXT_SECONDARY,
        alignment=TA_CENTER,
        spaceAfter=Layout.SPACING_TIGHT,
        leading=11
    ))
    
    # Code Block
    styles.add(ParagraphStyle(
        name='GoogleCode',
        fontName=code_font,
        fontSize=FontSizes.CODE,
        textColor=GoogleColors.TEXT_PRIMARY,
        alignment=TA_LEFT,
        spaceAfter=Layout.SPACING_TIGHT,
        leftIndent=Layout.SPACING_NORMAL,
        rightIndent=Layout.SPACING_NORMAL,
        leading=13
    ))
    
    # Bullet List
    styles.add(ParagraphStyle(
        name='GoogleBullet',
        fontName=body_font,
        fontSize=FontSizes.BODY,
        textColor=GoogleColors.TEXT_PRIMARY,
        alignment=TA_LEFT,
        spaceAfter=Layout.SPACING_TIGHT,
        leftIndent=Layout.SPACING_RELAXED,
        bulletIndent=Layout.SPACING_TIGHT,
        leading=14
    ))
    
    # Callout - Info
    styles.add(ParagraphStyle(
        name='GoogleCalloutInfo',
        fontName=body_font,
        fontSize=FontSizes.BODY,
        textColor=GoogleColors.INFO,
        alignment=TA_LEFT,
        spaceAfter=Layout.SPACING_TIGHT,
        leftIndent=Layout.SPACING_LOOSE,
        leading=14
    ))
    
    # Callout - Warning
    styles.add(ParagraphStyle(
        name='GoogleCalloutWarning',
        fontName=body_font,
        fontSize=FontSizes.BODY,
        textColor=GoogleColors.WARNING,
        alignment=TA_LEFT,
        spaceAfter=Layout.SPACING_TIGHT,
        leftIndent=Layout.SPACING_LOOSE,
        leading=14
    ))
    
    # Callout - Error
    styles.add(ParagraphStyle(
        name='GoogleCalloutError',
        fontName=body_font,
        fontSize=FontSizes.BODY,
        textColor=GoogleColors.ERROR,
        alignment=TA_LEFT,
        spaceAfter=Layout.SPACING_TIGHT,
        leftIndent=Layout.SPACING_LOOSE,
        leading=14
    ))
    
    # Callout - Success
    styles.add(ParagraphStyle(
        name='GoogleCalloutSuccess',
        fontName=body_font,
        fontSize=FontSizes.BODY,
        textColor=GoogleColors.SUCCESS,
        alignment=TA_LEFT,
        spaceAfter=Layout.SPACING_TIGHT,
        leftIndent=Layout.SPACING_LOOSE,
        leading=14
    ))
    
    logger.info("✅ Created Google Material Design 3 paragraph styles")
    return styles


# ============================================================================
# CHART COLORS
# ============================================================================

def get_chart_colors(count=None):
    """
    Get Google-style chart color palette.
    
    Args:
        count: Number of colors needed (optional)
        
    Returns:
        List of HexColor objects
    """
    base_colors = [
        GoogleColors.CHART_BLUE,
        GoogleColors.CHART_RED,
        GoogleColors.CHART_YELLOW,
        GoogleColors.CHART_GREEN,
        GoogleColors.CHART_PURPLE,
        GoogleColors.CHART_TEAL,
        GoogleColors.CHART_ORANGE,
        GoogleColors.CHART_CYAN,
    ]
    
    if count:
        # Cycle through colors if more are needed
        colors_list = []
        for i in range(count):
            colors_list.append(base_colors[i % len(base_colors)])
        return colors_list
    
    return base_colors
