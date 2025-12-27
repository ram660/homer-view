"""
PDF Generation Service
Converts buyer reports to professional PDFs with HomerView AI branding
Uses ReportLab for cross-platform PDF generation
"""

import base64
from typing import Dict, Any, Optional, List
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
import logging
from io import BytesIO
import requests
import os

logger = logging.getLogger(__name__)

# Import Google-style PDF components
from services.pdf_components import (
    GoogleColors,
    Layout,
    create_google_styles,
    create_google_table,
    create_callout_box,
    create_cover_page,
    create_header_footer,
    create_product_links_table,
    create_source_links_table,
    create_specifications_table
)


# HomerView.AI Brand Colors (from logo gradient)
BRAND_CYAN = HexColor('#00D4FF')
BRAND_BLUE = HexColor('#0099FF')       # Primary
BRAND_PURPLE = HexColor('#9D4EDD')     # Secondary
BRAND_MAGENTA = HexColor('#FF006E')
BRAND_CORAL = HexColor('#FF7C43')      # Accent

# Neutral colors
DARK_GRAY = HexColor('#1E293B')
MEDIUM_GRAY = HexColor('#64748B')
LIGHT_GRAY = HexColor('#E2E8F0')


class PDFGenerationService:
    """Generate professional PDFs from buyer reports using ReportLab with HomerView.AI branding"""
    
    def __init__(self):
        # Use Google styles alongside legacy styles for compatibility
        self.styles = create_google_styles()
        self._setup_custom_styles()  # Legacy styles for visual aids section
        self.logo_path = os.path.join(os.path.dirname(__file__), '..', 'static', 'logo.png')
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles for PDFs with HomerView.AI branding"""
        # Title style - using brand gradient concept with primary blue
        self.styles.add(ParagraphStyle(
            name='BuyerReportTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=BRAND_BLUE,  # Brand primary color
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))

        # Section header style - using brand purple
        self.styles.add(ParagraphStyle(
            name='BuyerReportSection',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=BRAND_PURPLE,  # Brand secondary color
            spaceAfter=12,
            spaceBefore=20,
            fontName='Helvetica-Bold'
        ))

        # Body text style
        self.styles.add(ParagraphStyle(
            name='BuyerReportBody',
            parent=self.styles['Normal'],
            fontSize=11,
            leading=16,
            alignment=TA_JUSTIFY,
            spaceAfter=12,
            textColor=DARK_GRAY
        ))

        # Recommendation style (highlighted) - using brand coral accent
        self.styles.add(ParagraphStyle(
            name='BuyerReportRecommendation',
            parent=self.styles['Normal'],
            fontSize=11,
            leading=16,
            alignment=TA_JUSTIFY,
            spaceAfter=12,
            leftIndent=20,
            rightIndent=20,
            borderColor=BRAND_CORAL,  # Brand accent color
            borderWidth=2,
            borderPadding=10,
            backColor=HexColor('#FFF3ED')  # Light coral background
        ))

    def generate_buyer_report_pdf(
        self,
        report_data: Dict[str, Any],
        logo_base64: Optional[str] = None
    ) -> bytes:
        """
        Generate a PDF from buyer report data using ReportLab
        
        Args:
            report_data: Complete buyer report dictionary
            logo_base64: Optional base64-encoded HomerView AI logo
            
        Returns:
            PDF file as bytes
        """
        try:
            product_name = report_data.get('product_overview', {}).get('name', 'Product')
            logger.info(f"Generating buyer report PDF for: {product_name}")
            
            # Create PDF buffer
            buffer = BytesIO()
            doc = SimpleDocTemplate(
                buffer,
                pagesize=letter,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=72
            )
            
            # Build PDF content
            story = []
            
            # Cover page
            story.extend(self._build_cover_page(product_name, logo_base64))
            story.append(PageBreak())
            
            # Product overview
            story.extend(self._build_product_overview(report_data))
            
            # Visual aids (if available)
            visual_aids = report_data.get('visual_aids', {})
            if visual_aids:
                story.append(PageBreak())
                story.extend(self._build_visual_aids_section(visual_aids))
            
            # Report sections
            story.extend(self._build_report_sections(report_data))
            
            # Sources
            sources = report_data.get('sources', [])
            if sources:
                story.append(PageBreak())
                story.extend(self._build_sources_section(sources))
            
            # Build PDF
            doc.build(story)
            
            pdf_bytes = buffer.getvalue()
            buffer.close()
            
            logger.info(f"Buyer report PDF generated successfully ({len(pdf_bytes)} bytes)")
            return pdf_bytes
            
        except Exception as e:
            logger.error(f"Buyer report PDF generation failed: {str(e)}", exc_info=True)
            raise

    def _build_cover_page(self, product_name: str, logo_base64: Optional[str]) -> List:
        """Build cover page elements with HomerView.AI branding"""
        elements = []

        # Add logo from static directory or base64
        try:
            if logo_base64:
                # Decode base64 logo
                if logo_base64.startswith('data:image'):
                    logo_base64 = logo_base64.split(',')[1]
                logo_data = base64.b64decode(logo_base64)
                logo_img = Image(BytesIO(logo_data), width=3*inch, height=1*inch)
                elements.append(logo_img)
            elif os.path.exists(self.logo_path):
                # Use logo from static directory
                logo_img = Image(self.logo_path, width=3*inch, height=0.8*inch)
                elements.append(logo_img)
            elements.append(Spacer(1, 0.5*inch))
        except Exception as e:
            logger.warning(f"Failed to add logo: {e}")

        # Title
        elements.append(Spacer(1, 2*inch))
        title = Paragraph("Buyer Report", self.styles['BuyerReportTitle'])
        elements.append(title)
        elements.append(Spacer(1, 0.3*inch))

        # Product name
        product_para = Paragraph(f"<b>{product_name}</b>", self.styles['Heading2'])
        elements.append(product_para)
        elements.append(Spacer(1, 0.5*inch))

        # Tagline with brand color
        tagline = Paragraph(
            "<i>EMPOWERING INFORMED DECISIONS</i>",
            ParagraphStyle(
                'Tagline',
                parent=self.styles['Normal'],
                fontSize=12,
                textColor=BRAND_CORAL,  # Brand accent color
                alignment=TA_CENTER
            )
        )
        elements.append(tagline)

        return elements

    def _build_product_overview(self, report_data: Dict[str, Any]) -> List:
        """Build product overview section"""
        elements = []
        product_overview = report_data.get('product_overview', {})

        if not product_overview:
            return elements

        # Section header
        header = Paragraph("Product Overview", self.styles['BuyerReportSection'])
        elements.append(header)
        elements.append(Spacer(1, 0.2*inch))

        # Create table data
        table_data = [
            ['Product Name:', product_overview.get('name', 'Unknown')],
            ['Brand:', product_overview.get('brand', 'Unknown')],
            ['Model:', product_overview.get('model', 'Unknown')],
            ['Category:', product_overview.get('category', 'Unknown')],
            ['Price Range:', product_overview.get('price_range', 'Unknown')]
        ]

        # Create table
        table = Table(table_data, colWidths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f7fafc')),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#718096')),
            ('TEXTCOLOR', (1, 0), (1, -1), colors.HexColor('#2d3748')),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('PADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e2e8f0')),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))

        elements.append(table)
        elements.append(Spacer(1, 0.3*inch))

        return elements

    def _build_visual_aids_section(self, visual_aids: Dict[str, str]) -> List:
        """Build visual aids section with AI-generated infographics"""
        elements = []

        # Section header
        header = Paragraph("AI-Generated Visual Aids", self.styles['BuyerReportSection'])
        elements.append(header)
        elements.append(Spacer(1, 0.1*inch))

        description = Paragraph(
            "Visual infographics to help you understand the product better",
            self.styles['BuyerReportBody']
        )
        elements.append(description)
        elements.append(Spacer(1, 0.2*inch))

        # Add each infographic
        for key, url in visual_aids.items():
            if url:
                try:
                    # Download image
                    if url.startswith('http'):
                        response = requests.get(url, timeout=10)
                        img_data = BytesIO(response.content)
                    elif url.startswith('data:image'):
                        # Base64 encoded image
                        img_base64 = url.split(',')[1]
                        img_data = BytesIO(base64.b64decode(img_base64))
                    else:
                        continue

                    # Add image
                    img = Image(img_data, width=5*inch, height=5*inch)
                    elements.append(img)

                    # Add caption
                    caption_text = {
                        'feature_highlights': 'Feature Highlights',
                        'installation_diagram': 'Installation Guide',
                        'comparison_chart': 'Comparison Chart'
                    }.get(key, key.replace('_', ' ').title())

                    caption = Paragraph(
                        f"<i>{caption_text}</i>",
                        ParagraphStyle(
                            'Caption',
                            parent=self.styles['Normal'],
                            fontSize=9,
                            textColor=colors.HexColor('#4a5568'),
                            alignment=TA_CENTER
                        )
                    )
                    elements.append(caption)
                    elements.append(Spacer(1, 0.3*inch))

                except Exception as e:
                    logger.warning(f"Failed to add visual aid {key}: {e}")

        return elements

    def _build_report_sections(self, report_data: Dict[str, Any]) -> List:
        """Build all report sections"""
        elements = []

        sections = [
            ('design_aesthetics', 'Design & Aesthetics'),
            ('installation_compatibility', 'Installation & Compatibility'),
            ('performance_efficiency', 'Performance & Efficiency'),
            ('durability_materials', 'Durability & Materials'),
            ('certifications_compliance', 'Certifications & Compliance'),
            ('warranty', 'Warranty'),
            ('user_feedback', 'User Feedback'),
            ('comparison_alternatives', 'Comparison with Alternatives'),
            ('final_recommendation', 'Final Recommendation'),
        ]

        for key, title in sections:
            content = report_data.get(key, '')
            if content:
                # Section header
                header = Paragraph(title, self.styles['BuyerReportSection'])
                elements.append(header)

                # Content
                style = self.styles['BuyerReportRecommendation'] if key == 'final_recommendation' else self.styles['BuyerReportBody']
                para = Paragraph(content, style)
                elements.append(para)
                elements.append(Spacer(1, 0.2*inch))

        return elements

    def _build_sources_section(self, sources: List[Dict[str, Any]]) -> List:
        """Build sources section with clickable links"""
        elements = []

        # Section header
        header = Paragraph("Research Sources", self.styles['BuyerReportSection'])
        elements.append(header)
        elements.append(Spacer(1, 0.1*inch))

        description = Paragraph(
            "Research sources used to compile this buyer report. Click links to view original sources.",
            self.styles['BuyerReportBody']
        )
        elements.append(description)
        elements.append(Spacer(1, 0.2*inch))

        # Format sources for table with clickable links
        source_list = []
        for source in sources[:20]:  # Limit to 20
            source_list.append({
                'title': source.get('title', 'Source'),
                'url': source.get('uri', source.get('url', '#'))
            })
        
        if source_list:
            # Use Google-style source links table
            source_table = create_source_links_table(source_list)
            if source_table:
                elements.append(source_table)
            else:
                # Fallback to paragraph format if table creation fails
                for idx, source in enumerate(source_list, 1):
                    title = source.get('title', 'Source')
                    url = source.get('url', '#')
                    source_text = f"<b>{idx}.</b> {title}<br/><font size=8 color='#4299e1'><link href='{url}'>{url}</link></font>"
                    source_para = Paragraph(source_text, self.styles['Normal'])
                    elements.append(source_para)
                    elements.append(Spacer(1, 0.1*inch))

        return elements

    def generate_material_calculator_pdf(
        self,
        report_data: Dict[str, Any],
        logo_base64: Optional[str] = None
    ) -> bytes:
        """Generate a PDF from material calculator report data using ReportLab"""
        try:
            room_name = report_data.get('room_name', 'Room')
            project_type = report_data.get('project_type', 'Project')
            logger.info(f"Generating material calculator PDF for: {room_name} - {project_type}")

            # Create PDF buffer
            buffer = BytesIO()
            doc = SimpleDocTemplate(
                buffer,
                pagesize=letter,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=72
            )

            # Build PDF content
            story = []

            # Cover page
            story.extend(self._build_material_calc_cover(room_name, project_type, logo_base64))
            story.append(PageBreak())

            # Room analysis
            story.extend(self._build_room_analysis_section(report_data))

            # Material calculations
            story.extend(self._build_material_calculations_section(report_data))

            # Visual aids (if available)
            visual_aids = report_data.get('visual_aids', {})
            if visual_aids:
                story.append(PageBreak())
                story.extend(self._build_material_visual_aids_section(visual_aids))

            # Shopping list
            story.append(PageBreak())
            story.extend(self._build_shopping_list_section(report_data))

            # Cost estimate
            story.extend(self._build_cost_estimate_section(report_data))

            # Build PDF
            doc.build(story)

            pdf_bytes = buffer.getvalue()
            buffer.close()

            logger.info(f"Material calculator PDF generated successfully ({len(pdf_bytes)} bytes)")
            return pdf_bytes

        except Exception as e:
            logger.error(f"Material calculator PDF generation failed: {str(e)}", exc_info=True)
            raise

    def _build_material_calc_cover(
        self,
        room_name: str,
        project_type: str,
        logo_base64: Optional[str]
    ) -> List:
        """Build cover page for material calculator PDF"""
        elements = []

        # Title
        elements.append(Spacer(1, 2*inch))
        title = Paragraph("Material Calculator Report", self.styles['BuyerReportTitle'])
        elements.append(title)
        elements.append(Spacer(1, 0.3*inch))

        # Room and project info
        info_para = Paragraph(f"<b>{room_name}</b><br/>{project_type.replace('_', ' ').title()}", self.styles['Heading2'])
        elements.append(info_para)
        elements.append(Spacer(1, 0.5*inch))

        # Date
        from datetime import datetime
        date_para = Paragraph(f"Generated: {datetime.now().strftime('%B %d, %Y')}", self.styles['Normal'])
        elements.append(date_para)

        return elements

    def _build_room_analysis_section(self, report_data: Dict[str, Any]) -> List:
        """Build room analysis section"""
        elements = []

        # Section header
        header = Paragraph("Room Analysis", self.styles['BuyerReportSection'])
        elements.append(header)
        elements.append(Spacer(1, 0.2*inch))

        room_analysis = report_data.get('room_analysis', {})
        room_dims = room_analysis.get('room_dimensions', {})
        areas = room_analysis.get('areas', {})

        # Create table with measurements
        data = [
            ['Measurement', 'Value'],
            ['Length', f"{room_dims.get('length_ft', 0):.1f} ft ({room_dims.get('length_m', 0):.1f} m)"],
            ['Width', f"{room_dims.get('width_ft', 0):.1f} ft ({room_dims.get('width_m', 0):.1f} m)"],
            ['Height', f"{room_dims.get('height_ft', 0):.1f} ft ({room_dims.get('height_m', 0):.1f} m)"],
            ['Floor Area', f"{areas.get('floor_sqft', 0):.1f} sqft ({areas.get('floor_sqm', 0):.1f} sqm)"],
            ['Wall Area', f"{areas.get('wall_total_sqft', 0):.1f} sqft"],
            ['Perimeter', f"{areas.get('perimeter_ft', 0):.1f} ft"],
        ]

        table = Table(data, colWidths=[3*inch, 3*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2d9f7c')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))

        elements.append(table)
        elements.append(Spacer(1, 0.3*inch))

        # Confidence note
        confidence = room_analysis.get('confidence_score', 0.5)
        note = Paragraph(
            f"<i>Measurement confidence: {confidence*100:.0f}%</i>",
            self.styles['Normal']
        )
        elements.append(note)
        elements.append(Spacer(1, 0.3*inch))

        return elements

    def _build_material_calculations_section(self, report_data: Dict[str, Any]) -> List:
        """Build material calculations section"""
        elements = []

        # Section header
        header = Paragraph("Material Calculations", self.styles['BuyerReportSection'])
        elements.append(header)
        elements.append(Spacer(1, 0.2*inch))

        material_calc = report_data.get('material_calculations', {})

        # Create table
        data = [
            ['Item', 'Value'],
            ['Total Area', f"{material_calc.get('total_area_sqft', 0):.1f} sqft"],
            ['Coverage per Unit', f"{material_calc.get('coverage_per_unit', 0):.1f} sqft"],
            ['Waste Factor', f"{material_calc.get('waste_factor', 1.0):.0%}"],
            ['Quantity Needed', f"{material_calc.get('quantity_needed', 0):.1f} {material_calc.get('unit', 'units')}"],
            ['Recommended to Buy', f"{material_calc.get('quantity_recommended', 0)} {material_calc.get('unit', 'units')}"],
        ]

        table = Table(data, colWidths=[3*inch, 3*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2d9f7c')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))

        elements.append(table)
        elements.append(Spacer(1, 0.3*inch))

        return elements

    def _build_material_visual_aids_section(self, visual_aids: Dict[str, str]) -> List:
        """Build visual aids section for material calculator"""
        elements = []

        # Section header
        header = Paragraph("Visual Aids", self.styles['BuyerReportSection'])
        elements.append(header)
        elements.append(Spacer(1, 0.1*inch))

        description = Paragraph(
            "AI-generated diagrams to help you visualize and plan your project",
            self.styles['BuyerReportBody']
        )
        elements.append(description)
        elements.append(Spacer(1, 0.2*inch))

        # Add each visual aid
        for aid_name, aid_url in visual_aids.items():
            if aid_url:
                try:
                    img = self._load_image_from_url(aid_url)
                    if img:
                        # Add title
                        title = aid_name.replace('_', ' ').title()
                        title_para = Paragraph(f"<b>{title}</b>", self.styles['Normal'])
                        elements.append(title_para)
                        elements.append(Spacer(1, 0.1*inch))

                        # Add image
                        elements.append(img)
                        elements.append(Spacer(1, 0.2*inch))
                except Exception as e:
                    logger.warning(f"Failed to load visual aid {aid_name}: {str(e)}")

        return elements

    def _build_shopping_list_section(self, report_data: Dict[str, Any]) -> List:
        """Build shopping list section"""
        elements = []

        # Section header
        header = Paragraph("Shopping List", self.styles['BuyerReportSection'])
        elements.append(header)
        elements.append(Spacer(1, 0.2*inch))

        shopping_list = report_data.get('shopping_list', [])

        # Group by category
        categories = {}
        for item in shopping_list:
            category = item.get('category', 'Other')
            if category not in categories:
                categories[category] = []
            categories[category].append(item)

        # Build table for each category
        for category, items in categories.items():
            # Category header
            cat_para = Paragraph(f"<b>{category}</b>", self.styles['Heading3'])
            elements.append(cat_para)
            elements.append(Spacer(1, 0.1*inch))

            # Items table
            data = [['Item', 'Quantity', 'Priority']]
            for item in items:
                data.append([
                    item.get('item', ''),
                    f"{item.get('quantity', 0)} {item.get('unit', '')}",
                    item.get('priority', '').title()
                ])

            table = Table(data, colWidths=[3*inch, 1.5*inch, 1.5*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4299e1')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))

            elements.append(table)
            elements.append(Spacer(1, 0.2*inch))

        return elements

    def _build_cost_estimate_section(self, report_data: Dict[str, Any]) -> List:
        """Build cost estimate section"""
        elements = []

        # Section header
        header = Paragraph("Cost Estimate", self.styles['BuyerReportSection'])
        elements.append(header)
        elements.append(Spacer(1, 0.2*inch))

        cost_estimate = report_data.get('cost_estimate', {})
        material_cost = cost_estimate.get('material_cost_range', {})
        supplies_cost = cost_estimate.get('supplies_tools_cost_range', {})
        total_cost = cost_estimate.get('total_cost_range', {})

        # Create table
        data = [
            ['Category', 'Low Estimate', 'High Estimate'],
            ['Materials', f"${material_cost.get('low', 0):.2f}", f"${material_cost.get('high', 0):.2f}"],
            ['Tools & Supplies', f"${supplies_cost.get('low', 0):.2f}", f"${supplies_cost.get('high', 0):.2f}"],
            ['TOTAL', f"${total_cost.get('low', 0):.2f}", f"${total_cost.get('high', 0):.2f}"],
        ]

        table = Table(data, colWidths=[2.5*inch, 1.75*inch, 1.75*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2d9f7c')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#f0f9ff')),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))

        elements.append(table)
        elements.append(Spacer(1, 0.2*inch))

        # Note
        note = Paragraph(
            f"<i>{cost_estimate.get('notes', 'Estimates based on typical retail prices.')}</i>",
            self.styles['Normal']
        )
        elements.append(note)

        return elements

    async def generate_product_comparison_pdf(
        self,
        comparison_data: Dict[str, Any],
        logo_base64: Optional[str] = None
    ) -> bytes:
        """
        Generate a PDF for product comparison.

        Args:
            comparison_data: Product comparison data from product_comparison_service
            logo_base64: Optional base64-encoded logo image

        Returns:
            PDF file as bytes
        """
        logger.info("📄 Generating product comparison PDF...")

        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=1*inch,
            bottomMargin=0.75*inch
        )

        elements = []

        # Title
        title = Paragraph("Product Comparison Report", self.styles['Title'])
        elements.append(title)
        elements.append(Spacer(1, 0.3*inch))

        # Comparison criteria
        criteria = comparison_data.get('comparison_criteria', 'overall value')
        criteria_text = Paragraph(
            f"<b>Comparison Criteria:</b> {criteria}",
            self.styles['Heading2']
        )
        elements.append(criteria_text)
        elements.append(Spacer(1, 0.2*inch))

        # Product details
        product_details = comparison_data.get('product_details', [])

        # AI Recommendation section
        ai_rec = comparison_data.get('ai_recommendation', {})
        if ai_rec:
            elements.append(Paragraph("🏆 AI Recommendation", self.styles['Heading1']))
            elements.append(Spacer(1, 0.1*inch))

            rec_data = [
                ['Recommended Product:', ai_rec.get('recommended_product', 'N/A')],
                ['Best For:', ai_rec.get('best_for', 'N/A')],
                ['Runner Up:', ai_rec.get('runner_up', 'N/A')],
            ]

            rec_table = Table(rec_data, colWidths=[2*inch, 4.5*inch])
            rec_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E8F5E9')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ]))
            elements.append(rec_table)
            elements.append(Spacer(1, 0.1*inch))

            reasoning = Paragraph(
                f"<b>Reasoning:</b> {ai_rec.get('reasoning', 'N/A')}",
                self.styles['Normal']
            )
            elements.append(reasoning)
            elements.append(Spacer(1, 0.3*inch))

        # Price Comparison section
        price_comp = comparison_data.get('price_comparison', {})
        if price_comp:
            elements.append(Paragraph("💰 Price Comparison", self.styles['Heading1']))
            elements.append(Spacer(1, 0.1*inch))

            price_data = [
                ['Metric', 'Value'],
                ['Lowest Price Product', price_comp.get('lowest_price_product', 'N/A')],
                ['Highest Price Product', price_comp.get('highest_price_product', 'N/A')],
                ['Best Value Product', price_comp.get('best_value_product', 'N/A')],
                ['Price Difference', f"{price_comp.get('price_difference_percentage', 0):.1f}%"],
            ]

            price_table = Table(price_data, colWidths=[2.5*inch, 4*inch])
            price_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976D2')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F5F5')]),
            ]))
            elements.append(price_table)
            elements.append(Spacer(1, 0.3*inch))

        # Individual Product Details
        elements.append(Paragraph("📦 Product Details", self.styles['Heading1']))
        elements.append(Spacer(1, 0.1*inch))

        for idx, product in enumerate(product_details, 1):
            basic_info = product.get('basic_info', {})
            ratings = product.get('ratings', {})
            pricing = product.get('pricing', {})
            specs = product.get('specifications', {})

            # Product header
            product_name = basic_info.get('name', f'Product {idx}')
            elements.append(Paragraph(f"<b>{idx}. {product_name}</b>", self.styles['Heading2']))
            elements.append(Spacer(1, 0.1*inch))

            # Basic info
            info_data = [
                ['Brand:', basic_info.get('brand', 'Unknown')],
                ['Model:', basic_info.get('model', 'Unknown')],
                ['Category:', basic_info.get('category', 'Unknown')],
                ['Rating:', f"{ratings.get('average_rating', 'N/A')}★ ({ratings.get('total_reviews', 0)} reviews)"],
            ]

            info_table = Table(info_data, colWidths=[1.5*inch, 5*inch])
            info_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                ('TOPPADDING', (0, 0), (-1, -1), 4),
            ]))
            elements.append(info_table)
            elements.append(Spacer(1, 0.1*inch))

            # Pricing by retailer
            elements.append(Paragraph("<b>Pricing:</b>", self.styles['Normal']))
            retailer_prices = []
            for retailer, data in pricing.items():
                if data.get('price'):
                    stock_status = "✓ In Stock" if data.get('in_stock') else "✗ Out of Stock"
                    retailer_prices.append([
                        retailer.replace('_', ' ').title(),
                        f"${data['price']:.2f}",
                        stock_status
                    ])

            if retailer_prices:
                price_table = Table(
                    [['Retailer', 'Price', 'Availability']] + retailer_prices,
                    colWidths=[2*inch, 1.5*inch, 2.5*inch]
                )
                price_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E0E0E0')),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ]))
                elements.append(price_table)

            elements.append(Spacer(1, 0.2*inch))

        # Pros & Cons
        pros_cons = comparison_data.get('pros_cons', [])
        if pros_cons:
            elements.append(Paragraph("⚖️ Pros & Cons", self.styles['Heading1']))
            elements.append(Spacer(1, 0.1*inch))

            for pc in pros_cons:
                product_name = pc.get('product_name', 'Unknown')
                elements.append(Paragraph(f"<b>{product_name}</b>", self.styles['Heading3']))

                pros = pc.get('pros', [])
                cons = pc.get('cons', [])

                if pros:
                    elements.append(Paragraph("<b>Pros:</b>", self.styles['Normal']))
                    for pro in pros:
                        elements.append(Paragraph(f"  ✓ {pro}", self.styles['Normal']))

                if cons:
                    elements.append(Paragraph("<b>Cons:</b>", self.styles['Normal']))
                    for con in cons:
                        elements.append(Paragraph(f"  ✗ {con}", self.styles['Normal']))

                elements.append(Spacer(1, 0.15*inch))

        # Build PDF
        doc.build(elements)

        pdf_bytes = buffer.getvalue()
        buffer.close()

        logger.info("✅ Product comparison PDF generated successfully")
        return pdf_bytes

    async def generate_cost_estimator_pdf(
        self,
        report_data: Dict[str, Any],
        logo_base64: Optional[str] = None
    ) -> bytes:
        """Generate PDF from cost estimator report data."""
        try:
            project_description = report_data.get('project_description', 'Project')
            logger.info(f"Generating cost estimator PDF for: {project_description[:100]}")

            # Create PDF buffer
            buffer = BytesIO()
            doc = SimpleDocTemplate(
                buffer,
                pagesize=letter,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=72
            )

            # Build PDF content
            elements = []

            # Cover page
            elements.extend(self._build_cost_estimator_cover(project_description, logo_base64))
            elements.append(PageBreak())

            # Project Analysis Section
            project_analysis = report_data.get('project_analysis', {})
            if project_analysis:
                elements.append(Paragraph("📋 Project Analysis", self.styles['BuyerReportSection']))
                elements.append(Spacer(1, 0.1*inch))

                # Project details table
                project_details = [
                    ["Project Type", project_analysis.get('project_type', 'N/A')],
                    ["Complexity Level", project_analysis.get('complexity_level', 'N/A')],
                    ["Estimated Area", project_analysis.get('estimated_square_footage', 'N/A')],
                    ["Skill Level Required", project_analysis.get('skill_level_required', 'N/A')],
                    ["Project Category", project_analysis.get('project_category', 'N/A')]
                ]

                table = Table(project_details, colWidths=[2*inch, 4*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
                    ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                    ('TOPPADDING', (0, 0), (-1, -1), 8),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
                ]))
                elements.append(table)
                elements.append(Spacer(1, 0.2*inch))

                # Key tasks
                key_tasks = project_analysis.get('key_tasks', [])
                if key_tasks:
                    elements.append(Paragraph("<b>Key Tasks:</b>", self.styles['Normal']))
                    for task in key_tasks[:10]:
                        elements.append(Paragraph(f"  • {task}", self.styles['Normal']))
                    elements.append(Spacer(1, 0.2*inch))

            # Material Costs Section
            material_costs = report_data.get('material_costs', {})
            if material_costs:
                elements.append(PageBreak())
                elements.append(Paragraph("🛠️ Material Costs", self.styles['BuyerReportSection']))
                elements.append(Spacer(1, 0.1*inch))

                # Primary materials table
                primary_materials = material_costs.get('primary_materials', [])
                if primary_materials:
                    elements.append(Paragraph("<b>Primary Materials:</b>", self.styles['Normal']))
                    elements.append(Spacer(1, 0.1*inch))

                    material_data = [["Material", "Quantity", "Unit Cost", "Total Cost"]]
                    for material in primary_materials[:15]:
                        material_data.append([
                            material.get('item', 'N/A'),
                            material.get('quantity', 'N/A'),
                            f"${material.get('unit_cost_low', 0):.2f} - ${material.get('unit_cost_high', 0):.2f}",
                            f"${material.get('total_cost_low', 0):.2f} - ${material.get('total_cost_high', 0):.2f}"
                        ])

                    table = Table(material_data, colWidths=[2*inch, 1.5*inch, 1.5*inch, 1.5*inch])
                    table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2d9f7c')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, -1), 9),
                        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                        ('TOPPADDING', (0, 0), (-1, -1), 6),
                        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
                    ]))
                    elements.append(table)
                    elements.append(Spacer(1, 0.2*inch))

                # Total material cost
                total_material = material_costs.get('total_material_cost', {})
                if total_material:
                    elements.append(Paragraph(
                        f"<b>Total Material Cost: ${total_material.get('low', 0):,.2f} - ${total_material.get('high', 0):,.2f}</b>",
                        self.styles['Normal']
                    ))
                    elements.append(Spacer(1, 0.2*inch))

            # Labor Costs Section
            labor_costs = report_data.get('labor_costs', {})
            if labor_costs:
                elements.append(PageBreak())
                elements.append(Paragraph("👷 Labor Costs", self.styles['BuyerReportSection']))
                elements.append(Spacer(1, 0.1*inch))

                # DIY Option
                diy_option = labor_costs.get('diy_option', {})
                if diy_option:
                    elements.append(Paragraph("<b>DIY Option:</b>", self.styles['Normal']))
                    diy_data = [
                        ["Estimated Hours", f"{diy_option.get('estimated_hours', 0)} hours"],
                        ["Skill Level Required", diy_option.get('skill_level_required', 'N/A')],
                        ["Time Commitment", diy_option.get('time_commitment', 'N/A')],
                        ["Difficulty Rating", diy_option.get('difficulty_rating', 'N/A')]
                    ]

                    table = Table(diy_data, colWidths=[2*inch, 4*inch])
                    table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
                        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, -1), 10),
                        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                        ('TOPPADDING', (0, 0), (-1, -1), 8),
                        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
                    ]))
                    elements.append(table)
                    elements.append(Spacer(1, 0.2*inch))

                # Professional Option
                professional_option = labor_costs.get('professional_option', {})
                if professional_option:
                    elements.append(Paragraph("<b>Professional Option:</b>", self.styles['Normal']))
                    prof_data = [
                        ["Estimated Cost", f"${professional_option.get('estimated_cost_low', 0):,.2f} - ${professional_option.get('estimated_cost_high', 0):,.2f}"],
                        ["Typical Hourly Rate", f"${professional_option.get('typical_hourly_rate', 0):.2f}/hour"],
                        ["Estimated Hours", f"{professional_option.get('estimated_hours', 0)} hours"],
                        ["Contractor Type", professional_option.get('contractor_type', 'N/A')]
                    ]

                    table = Table(prof_data, colWidths=[2*inch, 4*inch])
                    table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
                        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, -1), 10),
                        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                        ('TOPPADDING', (0, 0), (-1, -1), 8),
                        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
                    ]))
                    elements.append(table)
                    elements.append(Spacer(1, 0.2*inch))

                # Cost Comparison
                cost_comparison = labor_costs.get('cost_comparison', {})
                if cost_comparison:
                    elements.append(Paragraph(
                        f"<b>Potential DIY Savings: ${cost_comparison.get('diy_savings', 0):,.2f} ({cost_comparison.get('diy_savings_percentage', 0):.0f}%)</b>",
                        self.styles['Normal']
                    ))
                    elements.append(Spacer(1, 0.1*inch))
                    elements.append(Paragraph(
                        f"<i>{cost_comparison.get('recommendation', '')}</i>",
                        self.styles['Normal']
                    ))
                    elements.append(Spacer(1, 0.2*inch))

            # Tool Costs Section
            tool_costs = report_data.get('tool_costs', {})
            if tool_costs:
                elements.append(PageBreak())
                elements.append(Paragraph("🔧 Tool Costs", self.styles['BuyerReportSection']))
                elements.append(Spacer(1, 0.1*inch))

                required_tools = tool_costs.get('required_tools', [])
                if required_tools:
                    tool_data = [["Tool", "Purchase", "Rental/Day", "Recommendation"]]
                    for tool in required_tools[:15]:
                        tool_data.append([
                            tool.get('tool_name', 'N/A'),
                            f"${tool.get('purchase_cost', 0):.2f}",
                            f"${tool.get('rental_cost_per_day', 0):.2f}",
                            "Rent" if tool.get('rental_recommended', False) else "Buy"
                        ])

                    table = Table(tool_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch, 1*inch])
                    table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2d9f7c')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, -1), 9),
                        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                        ('TOPPADDING', (0, 0), (-1, -1), 6),
                        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
                    ]))
                    elements.append(table)
                    elements.append(Spacer(1, 0.2*inch))

            # Cost Scenarios Section
            cost_scenarios = report_data.get('cost_scenarios', {})
            if cost_scenarios:
                elements.append(PageBreak())
                elements.append(Paragraph("💰 Cost Scenarios", self.styles['BuyerReportSection']))
                elements.append(Spacer(1, 0.1*inch))

                # DIY Scenarios
                diy_scenarios = cost_scenarios.get('diy_scenarios', {})
                if diy_scenarios:
                    elements.append(Paragraph("<b>DIY Cost Scenarios:</b>", self.styles['Normal']))
                    elements.append(Spacer(1, 0.1*inch))

                    scenario_data = [
                        ["Scenario", "Total Cost"],
                        ["Low Estimate", f"${diy_scenarios.get('low', 0):,.2f}"],
                        ["Medium Estimate", f"${diy_scenarios.get('medium', 0):,.2f}"],
                        ["High Estimate", f"${diy_scenarios.get('high', 0):,.2f}"]
                    ]

                    table = Table(scenario_data, colWidths=[3*inch, 3*inch])
                    table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2d9f7c')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, -1), 10),
                        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                        ('TOPPADDING', (0, 0), (-1, -1), 8),
                        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey)
                    ]))
                    elements.append(table)
                    elements.append(Spacer(1, 0.2*inch))

            # Timeline Section
            timeline_estimate = report_data.get('timeline_estimate', {})
            if timeline_estimate:
                elements.append(PageBreak())
                elements.append(Paragraph("📅 Project Timeline", self.styles['BuyerReportSection']))
                elements.append(Spacer(1, 0.1*inch))

                elements.append(Paragraph(
                    f"<b>Total Duration:</b> {timeline_estimate.get('total_duration_days', 0)} days ({timeline_estimate.get('total_working_hours', 0)} hours)",
                    self.styles['Normal']
                ))
                elements.append(Spacer(1, 0.1*inch))

                phases = timeline_estimate.get('phases', [])
                if phases:
                    elements.append(Paragraph("<b>Project Phases:</b>", self.styles['Normal']))
                    for phase in phases[:10]:
                        elements.append(Paragraph(
                            f"  • <b>{phase.get('phase_name', 'Phase')}:</b> {phase.get('duration_days', 0)} days",
                            self.styles['Normal']
                        ))
                    elements.append(Spacer(1, 0.2*inch))

            # Visual Aids Section
            visual_aids = report_data.get('visual_aids', {})
            if visual_aids:
                elements.append(PageBreak())
                elements.append(Paragraph("📊 Visual Aids", self.styles['BuyerReportSection']))
                elements.append(Spacer(1, 0.2*inch))

                for aid_name, aid_data in visual_aids.items():
                    if aid_data and aid_data.startswith('data:image'):
                        try:
                            # Extract base64 data
                            base64_data = aid_data.split(',')[1]
                            image_bytes = base64.b64decode(base64_data)

                            # Create image
                            img_buffer = BytesIO(image_bytes)
                            img = Image(img_buffer, width=6*inch, height=4*inch)
                            elements.append(img)
                            elements.append(Spacer(1, 0.3*inch))
                        except Exception as e:
                            logger.warning(f"Failed to add visual aid {aid_name}: {e}")

            # Build PDF
            doc.build(elements)

            pdf_bytes = buffer.getvalue()
            buffer.close()

            logger.info("✅ Cost estimator PDF generated successfully")
            return pdf_bytes

        except Exception as e:
            logger.error(f"❌ Cost estimator PDF generation failed: {str(e)}", exc_info=True)
            raise

    def _build_cost_estimator_cover(self, project_description: str, logo_base64: Optional[str] = None) -> List:
        """Build cover page for cost estimator PDF."""
        elements = []

        # Logo if provided
        if logo_base64:
            try:
                logo_bytes = base64.b64decode(logo_base64)
                logo_buffer = BytesIO(logo_bytes)
                logo = Image(logo_buffer, width=2*inch, height=2*inch)
                elements.append(logo)
                elements.append(Spacer(1, 0.3*inch))
            except Exception as e:
                logger.warning(f"Failed to add logo: {e}")

        # Title
        elements.append(Paragraph("Cost Estimate Report", self.styles['BuyerReportTitle']))
        elements.append(Spacer(1, 0.2*inch))

        # Project description
        elements.append(Paragraph(f"<b>Project:</b> {project_description}", self.styles['Normal']))
        elements.append(Spacer(1, 0.5*inch))

        # Disclaimer
        elements.append(Paragraph(
            "<i>This cost estimate is provided for informational purposes only. Actual costs may vary based on location, materials, labor rates, and project complexity. Always obtain multiple quotes from licensed professionals before starting any project.</i>",
            self.styles['Normal']
        ))

        return elements

    async def generate_installation_assessment_pdf(
        self,
        report_data: Dict[str, Any],
        logo_base64: Optional[str] = None
    ) -> bytes:
        """Generate PDF from installation assessment report data."""
        logger.info("📄 Generating installation assessment PDF...")

        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )

        elements = []

        # Cover page
        elements.extend(self._build_installation_assessment_cover(report_data, logo_base64))
        elements.append(PageBreak())

        # Product Analysis Section
        product_analysis = report_data.get('product_analysis', {})
        if product_analysis:
            elements.append(Paragraph("📋 Product Analysis", self.styles['BuyerReportSection']))
            elements.append(Spacer(1, 0.2*inch))

            # Product details table
            product_data = [
                ['Product Type', product_analysis.get('product_type', 'N/A')],
                ['Category', product_analysis.get('product_category', 'N/A')],
                ['Installation Type', product_analysis.get('installation_type', 'N/A')],
                ['Mounting', product_analysis.get('mounting_requirements', 'N/A')],
                ['Weight', product_analysis.get('product_weight', 'N/A')],
                ['Dimensions', product_analysis.get('dimensions', 'N/A')]
            ]

            product_table = Table(product_data, colWidths=[2*inch, 4.5*inch])
            product_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('LEFTPADDING', (0, 0), (-1, -1), 8),
                ('RIGHTPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            elements.append(product_table)
            elements.append(Spacer(1, 0.3*inch))

        # Difficulty Assessment Section
        difficulty = report_data.get('difficulty_assessment', {})
        if difficulty:
            elements.append(Paragraph("📊 Difficulty Assessment", self.styles['BuyerReportSection']))
            elements.append(Spacer(1, 0.2*inch))

            # Difficulty overview
            difficulty_text = f"""
            <b>Overall Difficulty:</b> {difficulty.get('overall_difficulty', 'N/A')}<br/>
            <b>Difficulty Score:</b> {difficulty.get('difficulty_score', 0)}/10<br/>
            <b>Skill Level Required:</b> {difficulty.get('skill_level_required', 'N/A')}<br/>
            <b>Suitable for DIY:</b> {'Yes' if difficulty.get('suitable_for_diy') else 'No'}<br/>
            <b>Professional Recommended:</b> {'Yes' if difficulty.get('professional_recommended') else 'No'}<br/>
            <br/>
            <b>Assessment:</b> {difficulty.get('reasoning', 'N/A')}
            """
            elements.append(Paragraph(difficulty_text, self.styles['Normal']))
            elements.append(Spacer(1, 0.2*inch))

            # Complexity factors
            complexity_factors = difficulty.get('complexity_factors', [])
            if complexity_factors:
                elements.append(Paragraph("<b>Complexity Factors:</b>", self.styles['Normal']))
                for factor in complexity_factors:
                    elements.append(Paragraph(f"• {factor}", self.styles['Normal']))
                elements.append(Spacer(1, 0.1*inch))

            # Simplicity factors
            simplicity_factors = difficulty.get('simplicity_factors', [])
            if simplicity_factors:
                elements.append(Paragraph("<b>What Makes It Easier:</b>", self.styles['Normal']))
                for factor in simplicity_factors:
                    elements.append(Paragraph(f"• {factor}", self.styles['Normal']))

            elements.append(Spacer(1, 0.3*inch))

        # Required Tools Section
        tools = report_data.get('required_tools', {})
        if tools:
            elements.append(Paragraph("🔧 Required Tools", self.styles['BuyerReportSection']))
            elements.append(Spacer(1, 0.2*inch))

            # Basic tools
            basic_tools = tools.get('basic_tools', [])
            if basic_tools:
                elements.append(Paragraph("<b>Basic Tools:</b>", self.styles['Normal']))
                elements.append(Spacer(1, 0.1*inch))

                tool_data = [['Tool', 'Purpose', 'Commonly Owned']]
                for tool in basic_tools[:10]:
                    tool_data.append([
                        tool.get('tool_name', 'N/A'),
                        tool.get('purpose', 'N/A'),
                        'Yes' if tool.get('commonly_owned') else 'No'
                    ])

                tool_table = Table(tool_data, colWidths=[2*inch, 3*inch, 1.5*inch])
                tool_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4A90E2')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 11),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                    ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 1), (-1, -1), 9),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                    ('LEFTPADDING', (0, 0), (-1, -1), 8),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 8),
                ]))
                elements.append(tool_table)
                elements.append(Spacer(1, 0.2*inch))

            # Specialty tools
            specialty_tools = tools.get('specialty_tools', [])
            if specialty_tools:
                elements.append(Paragraph("<b>Specialty Tools:</b>", self.styles['Normal']))
                elements.append(Spacer(1, 0.1*inch))

                for tool in specialty_tools[:5]:
                    tool_text = f"<b>{tool.get('tool_name', 'N/A')}</b>: {tool.get('purpose', 'N/A')}"
                    if tool.get('rental_option'):
                        tool_text += " (Rental available)"
                    elements.append(Paragraph(f"• {tool_text}", self.styles['Normal']))

                elements.append(Spacer(1, 0.3*inch))

        elements.append(PageBreak())

        # Continue with more sections...
        elements.extend(self._build_installation_assessment_continuation(report_data))

        # Build PDF
        doc.build(elements)

        pdf_bytes = buffer.getvalue()
        buffer.close()

        logger.info("✅ Installation assessment PDF generated successfully")
        return pdf_bytes

    def _build_installation_assessment_cover(
        self,
        report_data: Dict[str, Any],
        logo_base64: Optional[str] = None
    ) -> list:
        """Build cover page for installation assessment PDF."""
        elements = []

        # Logo (if provided)
        if logo_base64:
            try:
                logo_data = base64.b64decode(logo_base64.split(',')[1] if ',' in logo_base64 else logo_base64)
                logo_image = Image(BytesIO(logo_data), width=2*inch, height=0.5*inch)
                elements.append(logo_image)
                elements.append(Spacer(1, 0.3*inch))
            except Exception as e:
                logger.warning(f"Failed to add logo to PDF: {e}")

        # Title
        elements.append(Spacer(1, 1.5*inch))
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=28,
            textColor=colors.HexColor('#4A90E2'),
            spaceAfter=30,
            alignment=1  # Center
        )
        elements.append(Paragraph("🔧 Installation Assessment", title_style))

        # Product description
        product_desc = report_data.get('product_description', 'Product Installation Guide')
        subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=self.styles['Normal'],
            fontSize=14,
            textColor=colors.HexColor('#666666'),
            spaceAfter=20,
            alignment=1  # Center
        )
        elements.append(Paragraph(product_desc, subtitle_style))

        # Difficulty badge
        difficulty = report_data.get('difficulty_assessment', {})
        difficulty_level = difficulty.get('overall_difficulty', 'Moderate')
        difficulty_score = difficulty.get('difficulty_score', 5)

        badge_style = ParagraphStyle(
            'DifficultyBadge',
            parent=self.styles['Normal'],
            fontSize=16,
            textColor=colors.white,
            alignment=1,
            spaceAfter=10
        )

        # Color based on difficulty
        if difficulty_score <= 3:
            badge_color = colors.HexColor('#4CAF50')  # Green
        elif difficulty_score <= 6:
            badge_color = colors.HexColor('#FF9800')  # Orange
        else:
            badge_color = colors.HexColor('#F44336')  # Red

        elements.append(Spacer(1, 0.5*inch))
        badge_table = Table([[Paragraph(f"Difficulty: {difficulty_level}", badge_style)]], colWidths=[4*inch])
        badge_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), badge_color),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('ROUNDEDCORNERS', [10, 10, 10, 10]),
        ]))
        elements.append(badge_table)

        # Time estimate
        time_estimate = report_data.get('time_estimate', {})
        user_skill = report_data.get('user_skill_level', 'intermediate')
        estimated_hours = time_estimate.get(f'{user_skill}_time_hours', 0)

        if estimated_hours:
            elements.append(Spacer(1, 0.3*inch))
            time_text = f"Estimated Time: {estimated_hours} hours ({user_skill.title()} level)"
            elements.append(Paragraph(time_text, subtitle_style))

        # Generated date
        elements.append(Spacer(1, 1*inch))
        from datetime import datetime
        date_text = f"Generated on {datetime.now().strftime('%B %d, %Y')}"
        elements.append(Paragraph(date_text, self.styles['Normal']))

        return elements

    def _build_installation_assessment_continuation(self, report_data: Dict[str, Any]) -> list:
        """Build continuation sections for installation assessment PDF."""
        elements = []

        # Safety Considerations Section
        safety = report_data.get('safety_considerations', {})
        if safety:
            elements.append(Paragraph("⚠️ Safety Considerations", self.styles['BuyerReportSection']))
            elements.append(Spacer(1, 0.2*inch))

            # Critical warnings
            critical_warnings = safety.get('critical_warnings', [])
            if critical_warnings:
                warning_style = ParagraphStyle(
                    'Warning',
                    parent=self.styles['Normal'],
                    textColor=colors.HexColor('#F44336'),
                    fontName='Helvetica-Bold'
                )
                elements.append(Paragraph("<b>⚠️ CRITICAL WARNINGS:</b>", warning_style))
                for warning in critical_warnings:
                    elements.append(Paragraph(f"• {warning}", warning_style))
                elements.append(Spacer(1, 0.2*inch))

            # Safety categories
            safety_categories = [
                ('electrical_safety', '⚡ Electrical Safety'),
                ('plumbing_safety', '💧 Plumbing Safety'),
                ('structural_safety', '🏗️ Structural Safety'),
                ('chemical_hazards', '☣️ Chemical Hazards'),
                ('physical_hazards', '🤕 Physical Hazards')
            ]

            for key, title in safety_categories:
                items = safety.get(key, [])
                if items:
                    elements.append(Paragraph(f"<b>{title}:</b>", self.styles['Normal']))
                    for item in items:
                        elements.append(Paragraph(f"• {item}", self.styles['Normal']))
                    elements.append(Spacer(1, 0.1*inch))

            elements.append(Spacer(1, 0.3*inch))

        # Installation Steps Section
        installation_steps = report_data.get('installation_steps', {})
        if installation_steps:
            elements.append(PageBreak())
            elements.append(Paragraph("📝 Installation Steps", self.styles['BuyerReportSection']))
            elements.append(Spacer(1, 0.2*inch))

            # Preparation steps
            prep_steps = installation_steps.get('preparation_steps', [])
            if prep_steps:
                elements.append(Paragraph("<b>Preparation:</b>", self.styles['Normal']))
                elements.append(Spacer(1, 0.1*inch))
                for step in prep_steps[:5]:
                    step_text = f"<b>Step {step.get('step_number', '')}:</b> {step.get('title', '')}<br/>{step.get('description', '')}"
                    elements.append(Paragraph(step_text, self.styles['Normal']))
                    elements.append(Spacer(1, 0.1*inch))
                elements.append(Spacer(1, 0.2*inch))

            # Main installation steps
            main_steps = installation_steps.get('installation_steps', [])
            if main_steps:
                elements.append(Paragraph("<b>Installation:</b>", self.styles['Normal']))
                elements.append(Spacer(1, 0.1*inch))
                for step in main_steps[:10]:
                    step_text = f"<b>Step {step.get('step_number', '')}:</b> {step.get('title', '')}<br/>{step.get('description', '')}"
                    elements.append(Paragraph(step_text, self.styles['Normal']))

                    # Warnings for this step
                    warnings = step.get('warnings', [])
                    if warnings:
                        for warning in warnings:
                            elements.append(Paragraph(f"⚠️ {warning}", self.styles['Normal']))

                    elements.append(Spacer(1, 0.1*inch))

        # Common Mistakes Section
        common_mistakes = report_data.get('common_mistakes', [])
        if common_mistakes:
            elements.append(PageBreak())
            elements.append(Paragraph("❌ Common Mistakes to Avoid", self.styles['BuyerReportSection']))
            elements.append(Spacer(1, 0.2*inch))

            for mistake in common_mistakes[:8]:
                mistake_text = f"<b>{mistake.get('mistake', '')}</b><br/>"
                mistake_text += f"<i>Consequence:</i> {mistake.get('consequence', '')}<br/>"
                mistake_text += f"<i>How to avoid:</i> {mistake.get('how_to_avoid', '')}"
                elements.append(Paragraph(mistake_text, self.styles['Normal']))
                elements.append(Spacer(1, 0.15*inch))

        # Tips and Tricks Section
        tips = report_data.get('tips_and_tricks', [])
        if tips:
            elements.append(Spacer(1, 0.3*inch))
            elements.append(Paragraph("💡 Pro Tips & Tricks", self.styles['BuyerReportSection']))
            elements.append(Spacer(1, 0.2*inch))

            for tip in tips[:8]:
                tip_text = f"<b>{tip.get('tip', '')}</b><br/>"
                tip_text += f"{tip.get('benefit', '')}"
                elements.append(Paragraph(f"• {tip_text}", self.styles['Normal']))
                elements.append(Spacer(1, 0.1*inch))

        # Visual Aids Section
        visual_aids = report_data.get('visual_aids', {})
        if visual_aids:
            elements.append(PageBreak())
            elements.append(Paragraph("🎨 Visual Guides", self.styles['BuyerReportSection']))
            elements.append(Spacer(1, 0.2*inch))

            visual_order = [
                ('installation_diagram', 'Installation Diagram'),
                ('tool_checklist', 'Tool Checklist'),
                ('safety_infographic', 'Safety Guide'),
                ('step_by_step_guide', 'Step-by-Step Guide')
            ]

            for key, title in visual_order:
                visual_data = visual_aids.get(key)
                if visual_data:
                    try:
                        elements.append(Paragraph(f"<b>{title}</b>", self.styles['Normal']))
                        elements.append(Spacer(1, 0.1*inch))

                        # Decode base64 image
                        if visual_data.startswith('data:image'):
                            image_data = base64.b64decode(visual_data.split(',')[1])
                        else:
                            image_data = base64.b64decode(visual_data)

                        img = Image(BytesIO(image_data), width=6*inch, height=4*inch)
                        elements.append(img)
                        elements.append(Spacer(1, 0.3*inch))
                    except Exception as e:
                        logger.warning(f"Failed to add visual aid {key}: {e}")

        return elements


# Create singleton instance
pdf_service = PDFGenerationService()

