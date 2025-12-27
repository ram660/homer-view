"""
PDF Export Service - Generate professional PDF documents with Google Material Design 3 styling.

Uses Google-style components for consistent, professional PDF generation.
"""

import logging
import io
from typing import Dict, Any, Optional, List
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Image as RLImage
from PIL import Image
import base64
import requests

# Import Google-style PDF components
from services.pdf_components import (
    GoogleColors,
    Layout,
    create_google_styles,
    create_google_table,
    create_cost_table,
    create_callout_box,
    create_score_card,
    create_spacer,
    create_cover_page,
    create_header_footer,
    get_standard_frames,
    create_product_links_table,
    create_source_links_table,
    create_specifications_table
)

logger = logging.getLogger(__name__)


class PDFExportService:
    """Service for generating professional PDF exports with Google Material Design 3 styling."""

    def __init__(self):
        self.styles = create_google_styles()
        logger.info("✅ PDF Export Service initialized with Google Material Design 3")

    def _download_image(self, url: str) -> Optional[io.BytesIO]:
        """Download image from URL and return as BytesIO."""
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            return io.BytesIO(response.content)
        except Exception as e:
            logger.warning(f"Failed to download image from {url}: {e}")
            return None

    def _decode_base64_image(self, base64_str: str) -> Optional[io.BytesIO]:
        """Decode base64 image string to BytesIO."""
        try:
            # Remove data:image prefix if present
            if 'base64,' in base64_str:
                base64_str = base64_str.split('base64,')[1]
            
            image_data = base64.b64decode(base64_str)
            return io.BytesIO(image_data)
        except Exception as e:
            logger.warning(f"Failed to decode base64 image: {e}")
            return None

    def _add_image_to_story(self, story: List, image_url: str, width: float = 4*inch, caption: str = ""):
        """Add an image to the PDF story."""
        try:
            # Handle base64 or URL
            if image_url.startswith('data:image'):
                img_data = self._decode_base64_image(image_url)
            else:
                img_data = self._download_image(image_url)
            
            if img_data:
                img = RLImage(img_data, width=width, height=width*0.75)  # Maintain aspect ratio
                story.append(img)
                
                if caption:
                    story.append(Paragraph(caption, self.styles['CustomBody']))
                
                story.append(Spacer(1, 0.2*inch))
        except Exception as e:
            logger.error(f"Failed to add image to PDF: {e}")
            story.append(Paragraph(f"[Image unavailable: {caption}]", self.styles['CustomBody']))

    def generate_design_ideas_pdf(self, result: Dict[str, Any]) -> bytes:
        """Generate Google-style PDF for Design Ideas workflow results."""
        logger.info("📄 Generating Design Ideas PDF (Google Material Design 3)")
        
        buffer = io.BytesIO()
        
        # Create document with Google-style cover page callback
        def cover_and_pages(canvas, doc):
            if doc.page == 1:
                create_cover_page(
                    canvas, doc,
                    title="Design Ideas Report",
                    subtitle="AI-Powered Design Analysis & Recommendations",
                    metadata=f"Generated on {datetime.now().strftime('%B %d, %Y')}"
                )
            else:
                create_header_footer(canvas, doc, title="Design Ideas Report")
        
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=Layout.MARGIN_RIGHT,
            leftMargin=Layout.MARGIN_LEFT,
            topMargin=Layout.MARGIN_TOP + 30,  # Extra space for header
            bottomMargin=Layout.MARGIN_BOTTOM
        )
        
        story = []
        
        # Cover page takes page 1, start content on page 2
        story.append(PageBreak())
        
        # Current Space Analysis Section
        if result.get('current_analysis'):
            analysis = result['current_analysis']
            
            story.append(Paragraph("Current Space Analysis", self.styles['GoogleH2']))
            story.append(create_spacer('normal'))
            
            # Analysis metadata in table
            meta_data = [
                ['Analysis Mode', result.get('user_segment', 'HOMEOWNER')],
                ['Transformation Potential', f"{analysis.get('potential_score', 'N/A')}/10"]
            ]
            meta_table = create_google_table(meta_data, col_widths=[2.5*inch, 3*inch], has_header=False)
            story.append(meta_table)
            story.append(create_spacer('relaxed'))
            
            # Issues callout
            if analysis.get('problems'):
                story.extend(create_callout_box(
                    content="<br/>".join([f"• {issue}" for issue in analysis['problems']]),
                    callout_type='warning',
                    title="Issues Found"
                ))
            
            # Strengths callout
            if analysis.get('strengths'):
                story.extend(create_callout_box(
                    content="<br/>".join([f"• {strength}" for strength in analysis['strengths']]),
                    callout_type='success',
                    title="Strengths"
                ))
        
        # AI Recommendation Section
        if result.get('recommendation'):
            rec = result['recommendation']
            story.append(PageBreak())
            
            story.append(Paragraph("⭐ AI Recommendation", self.styles['GoogleH2']))
            story.append(create_spacer('normal'))
            
            story.extend(create_callout_box(
                content=rec.get('reasoning', ''),
                callout_type='info',
                title="Why This Choice?"
            ))
            
            if rec.get('decision_factors'):
                story.append(Paragraph("Key Decision Factors:", self.styles['GoogleH3']))
                for factor in rec['decision_factors']:
                    story.append(Paragraph(f"✓ {factor}", self.styles['GoogleBodyLeft']))
                story.append(create_spacer('relaxed'))
        
        # Design Options Section
        if result.get('design_options'):
            story.append(PageBreak())
            story.append(Paragraph("Design Options Comparison", self.styles['GoogleH2']))
            story.append(create_spacer('normal'))
            
            for idx, option in enumerate(result['design_options']):
                # Option header
                is_recommended = option.get('option_id') == result.get('recommendation', {}).get('top_pick')
                title_text = f"{'⭐ ' if is_recommended else ''}{option.get('name', f'Option {idx+1}')}"
                
                story.append(Paragraph(title_text, self.styles['GoogleH3']))
                story.append(Paragraph(option.get('tagline', ''), self.styles['GoogleBody']))
                story.append(create_spacer('tight'))
                
                # Cost table
                cost_data = option.get('cost_breakdown', {})
                diy_cost = cost_data.get('total_diy', 0)
                prof_cost = cost_data.get('total_professional', 0)
                
                cost_items = [
                    {'name': 'DIY Cost', 'cost': diy_cost}
                ]
                if prof_cost:
                    cost_items.append({'name': 'Professional Cost', 'cost': prof_cost})
                
                cost_table = create_cost_table(cost_items, show_total=False)
                story.append(cost_table)
                story.append(create_spacer('normal'))
                
                # Scores as score card
                scores = option.get('scores', {})
                if scores:
                    story.extend(create_score_card(scores, title="Design Scores"))
                
                # Images
                if option.get('before_image'):
                    try:
                        self._add_image_to_story(story, option['before_image'], width=3*inch, caption="Before")
                    except Exception as e:
                        logger.warning(f"Failed to add before image: {e}")
                
                if option.get('after_image'):
                    try:
                        self._add_image_to_story(story, option['after_image'], width=3*inch, caption="After")
                    except Exception as e:
                        logger.warning(f"Failed to add after image: {e}")
                
                # Product sourcing with clickable links (if available)
                if option.get('recommended_products') or option.get('materials_needed'):
                    story.append(Paragraph("🛒 Product Recommendations", self.styles['GoogleH3']))
                    story.append(create_spacer('tight'))
                    
                    products = option.get('recommended_products') or option.get('materials_needed', [])
                    product_list = []
                    
                    for p in products:
                        product_list.append({
                            'name': p.get('name', p.get('item', p.get('material', 'Unknown'))),
                            'price': p.get('price', p.get('estimated_cost', 0)),
                            'retailer': p.get('retailer', p.get('store', 'Various')),
                            'url': p.get('url', p.get('product_url', p.get('link', '#'))),
                            'in_stock': p.get('in_stock', True)
                        })
                    
                    if product_list:
                        product_table = create_product_links_table(product_list)
                        if product_table:
                            story.append(product_table)
                            story.append(create_spacer('normal'))
                
                story.append(PageBreak())
        
        # Build PDF with Google-style pages
        doc.build(story, onFirstPage=cover_and_pages, onLaterPages=cover_and_pages)
        
        pdf_bytes = buffer.getvalue()
        buffer.close()
        
        logger.info(f"✅ Generated Google-style PDF ({len(pdf_bytes)} bytes)")
        return pdf_bytes

    def generate_product_comparison_pdf(self, result: Dict[str, Any]) -> bytes:
        """Generate Google-style PDF for Product Comparison workflow results."""
        logger.info("📄 Generating Product Comparison PDF (Google Material Design 3)")
        
        buffer = io.BytesIO()
        
        def cover_and_pages(canvas, doc):
            if doc.page == 1:
                create_cover_page(canvas, doc, title="Product Comparison",
                                subtitle="AI-Powered Product Analysis",
                                metadata=f"Generated on {datetime.now().strftime('%B %d, %Y')}")
            else:
                create_header_footer(canvas, doc, title="Product Comparison")
        
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=Layout.MARGIN_RIGHT,
            leftMargin=Layout.MARGIN_LEFT,
            topMargin=Layout.MARGIN_TOP + 30,
            bottomMargin=Layout.MARGIN_BOTTOM
        )
        
        story = []
        
        # Cover page
        story.append(PageBreak())
        
        # Products being compared
        products = result.get('products', [])
        if products:
            story.append(Paragraph("Products Compared", self.styles['CustomHeading']))
            for product in products:
                story.append(Paragraph(f"• {product.get('name', 'Unknown Product')}", self.styles['CustomBody']))
            story.append(Spacer(1, 0.2*inch))
        
        # Battle Card
        if result.get('battle_card'):
            story.append(Paragraph("Battle Card", self.styles['CustomHeading']))
            battle = result['battle_card']
            
            # Winner
            if battle.get('winner'):
                story.append(Paragraph(f"⭐ <b>Winner:</b> {battle['winner']}", self.styles['CustomBody']))
                story.append(Spacer(1, 0.1*inch))
            
            # Product comparisons
            for product in products:
                name = product.get('name', '')
                story.append(Paragraph(f"<b>{name}</b>", self.styles['CustomSubheading']))
                
                # Strengths
                strengths = product.get('strengths', [])
                if strengths:
                    story.append(Paragraph("Strengths:", self.styles['CustomBody']))
                    for strength in strengths[:5]:  # Limit to top 5
                        story.append(Paragraph(f"  ✓ {strength}", self.styles['CustomBody']))
                
                # Weaknesses
                weaknesses = product.get('weaknesses', [])
                if weaknesses:
                    story.append(Paragraph("Weaknesses:", self.styles['CustomBody']))
                    for weakness in weaknesses[:5]:
                        story.append(Paragraph(f"  ✗ {weakness}", self.styles['CustomBody']))
                
                # Price
                if product.get('price'):
                    story.append(Paragraph(f"<b>Price:</b> ${product['price']}", self.styles['CustomBody']))
                
                story.append(Spacer(1, 0.15*inch))
        
        # Feasibility Scores
        if result.get('feasibility'):
            story.append(PageBreak())
            story.append(Paragraph("Feasibility Analysis", self.styles['CustomHeading']))
            
            for product in products:
                feasibility = next((f for f in result['feasibility'] if f.get('product_name') == product.get('name')), None)
                if feasibility:
                    story.append(Paragraph(f"<b>{product.get('name')}</b>", self.styles['CustomSubheading']))
                    story.append(Paragraph(f"Overall Score: {feasibility.get('overall_score', 'N/A')}/10", self.styles['CustomBody']))
                    
                    # Breakdown
                    breakdown = feasibility.get('feasibility_breakdown', {})
                    if breakdown:
                        breakdown_data = [[k.replace('_', ' ').title(), f"{v}/10"] for k, v in breakdown.items()]
                        breakdown_table = Table(breakdown_data, colWidths=[2.5*inch, 0.8*inch])
                        breakdown_table.setStyle(TableStyle([
                            ('BACKGROUND', (0, 0), (-1, -1), BRAND_LIGHT),
                            ('TEXTCOLOR', (0, 0), (-1, -1), BRAND_DARK),
                            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                            ('FONTSIZE', (0, 0), (-1, -1), 9),
                            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                        ]))
                        story.append(breakdown_table)
                    
                    story.append(Spacer(1, 0.15*inch))
        
        # AI Recommendation
        if result.get('ai_recommendation'):
            story.append(PageBreak())
            story.append(Paragraph("🤖 AI Recommendation", self.styles['CustomHeading']))
            rec = result['ai_recommendation']
            
            if rec.get('recommended_product'):
                story.append(Paragraph(f"<b>Recommended:</b> {rec['recommended_product']}", self.styles['CustomBody']))
            
            if rec.get('reasoning'):
                story.append(Paragraph(rec['reasoning'], self.styles['CustomBody']))
            
            if rec.get('key_factors'):
                story.append(Paragraph("Key Factors:", self.styles['CustomSubheading']))
                for factor in rec['key_factors']:
                    story.append(Paragraph(f"• {factor}", self.styles['CustomBody']))
        
        # Build PDF
        doc.build(story, onFirstPage=cover_and_pages, onLaterPages=cover_and_pages)
        
        pdf_bytes = buffer.getvalue()
        buffer.close()
        
        logger.info(f"✅ Generated Google-style Product Comparison PDF ({len(pdf_bytes)} bytes)")
        return pdf_bytes

    def generate_material_calculator_pdf(self, result: Dict[str, Any]) -> bytes:
        """Generate Google-style PDF for Material Calculator workflow results."""
        logger.info("📄 Generating Material Calculator PDF (Google Material Design 3)")
        
        buffer = io.BytesIO()
        
        def cover_and_pages(canvas, doc):
            if doc.page == 1:
                create_cover_page(canvas, doc, title="Material Calculator",
                                subtitle="Smart Material Estimation & Cost Breakdown",
                                metadata=f"Generated on {datetime.now().strftime('%B %d, %Y')}")
            else:
                create_header_footer(canvas, doc, title="Material Calculator")
        
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=Layout.MARGIN_RIGHT,
            leftMargin=Layout.MARGIN_LEFT,
            topMargin=Layout.MARGIN_TOP + 30,
            bottomMargin=Layout.MARGIN_BOTTOM
        )
        
        story = []
        
        # Cover page
        story.append(PageBreak())
        
        # Project Details
        if result.get('project_details'):
            details = result['project_details']
            story.append(Paragraph("Project Details", self.styles['CustomHeading']))
            story.append(Paragraph(f"<b>Description:</b> {details.get('description', 'N/A')}", self.styles['CustomBody']))
            if details.get('dimensions'):
                story.append(Paragraph(f"<b>Dimensions:</b> {details['dimensions']}", self.styles['CustomBody']))
            story.append(Spacer(1, 0.2*inch))
        
        # Materials List
        if result.get('materials'):
            story.append(Paragraph("Materials Required", self.styles['CustomHeading']))
            
            # Create table
            material_data = [['Material', 'Quantity', 'Unit', 'Unit Cost', 'Total Cost']]
            total_cost = 0
            
            for material in result['materials']:
                name = material.get('name', 'Unknown')
                qty = material.get('quantity', 0)
                unit = material.get('unit', '')
                unit_cost = material.get('unit_cost', 0)
                total = material.get('total_cost', qty * unit_cost)
                total_cost += total
                
                material_data.append([
                    name,
                    str(qty),
                    unit,
                    f"${unit_cost:.2f}",
                    f"${total:.2f}"
                ])
            
            # Add total row
            material_data.append(['', '', '', 'Total:', f"${total_cost:.2f}"])
            
            material_table = Table(material_data, colWidths=[2.5*inch, 0.8*inch, 0.6*inch, inch, inch])
            material_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), BRAND_PURPLE),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                ('BACKGROUND', (0, 1), (-1, -2), BRAND_LIGHT),
                ('GRID', (0, 0), (-1, -2), 0.5, colors.grey),
                ('BACKGROUND', (0, -1), (-1, -1), BRAND_BLUE),
                ('TEXTCOLOR', (0, -1), (-1, -1), colors.white),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ]))
            story.append(material_table)
            story.append(Spacer(1, 0.3*inch))
        
        # Cost Breakdown
        if result.get('cost_breakdown'):
            story.append(PageBreak())
            story.append(Paragraph("Cost Breakdown", self.styles['CustomHeading']))
            
            breakdown = result['cost_breakdown']
            if breakdown.get('materials'):
                story.append(Paragraph(f"<b>Materials:</b> ${breakdown['materials']:.2f}", self.styles['CustomBody']))
            if breakdown.get('labor'):
                story.append(Paragraph(f"<b>Labor (DIY):</b> ${breakdown.get('labor_diy', 0):.2f}", self.styles['CustomBody']))
                story.append(Paragraph(f"<b>Labor (Professional):</b> ${breakdown.get('labor_professional', 0):.2f}", self.styles['CustomBody']))
            if breakdown.get('total'):
                story.append(Spacer(1, 0.1*inch))
                story.append(Paragraph(f"<b>Total Estimated Cost:</b> ${breakdown['total']:.2f}", self.styles['CustomSubheading']))
            
            story.append(Spacer(1, 0.2*inch))
        
        # Shopping List
        if result.get('shopping_list'):
            story.append(Paragraph("Shopping List", self.styles['CustomHeading']))
            
            for store, items in result['shopping_list'].items():
                story.append(Paragraph(f"<b>{store}</b>", self.styles['CustomSubheading']))
                for item in items:
                    story.append(Paragraph(f"• {item}", self.styles['CustomBody']))
                story.append(Spacer(1, 0.1*inch))
        
        # Build PDF
        doc.build(story, onFirstPage=self._add_header_footer, onLaterPages=self._add_header_footer)
        
        pdf_bytes = buffer.getvalue()
        buffer.close()
        
        logger.info(f"✅ Generated PDF ({len(pdf_bytes)} bytes)")
        return pdf_bytes


# Singleton instance
pdf_export_service = PDFExportService()
