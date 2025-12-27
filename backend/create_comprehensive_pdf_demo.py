"""
Comprehensive PDF Demo - Showcase all Google Material Design 3 features.

Generates a full-featured PDF with images, charts, tables, callouts, and scores.
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from services.pdf_export_service import PDFExportService
from services.pdf_components.charts import create_bar_chart, create_comparison_chart, chart_to_reportlab_image
from PIL import Image, ImageDraw, ImageFont
import io
import base64

def create_sample_room_image(text: str, color: tuple) -> str:
    """Create a sample room image for demonstration."""
    img = Image.new('RGB', (800, 600), color=color)
    draw = ImageDraw.Draw(img)
    
    # Add text
    try:
        # Try to use a better font if available
        font = ImageFont.truetype("arial.ttf", 40)
        small_font = ImageFont.truetype("arial.ttf", 24)
    except:
        font = ImageFont.load_default()
        small_font = ImageFont.load_default()
    
    # Draw text in center
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (800 - text_width) / 2
    y = (600 - text_height) / 2
    
    # Add shadow
    draw.text((x+2, y+2), text, fill=(0, 0, 0, 128), font=font)
    draw.text((x, y), text, fill='white', font=font)
    
    # Add subtitle
    subtitle = "Sample Design Concept"
    bbox2 = draw.textbbox((0, 0), subtitle, font=small_font)
    sub_width = bbox2[2] - bbox2[0]
    draw.text(((800 - sub_width) / 2, y + 60), subtitle, fill='white', font=small_font)
    
    # Convert to base64
    buffer = io.BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    img_base64 = base64.b64encode(buffer.read()).decode()
    
    return f"data:image/png;base64,{img_base64}"

def create_comprehensive_demo():
    """Create a comprehensive PDF demonstration."""
    
    print("🎨 Creating Comprehensive Google-Style PDF Demo...")
    print()
    
    # Create sample images for before/after
    print("📸 Generating sample room images...")
    before_image_modern = create_sample_room_image("Current Space", (100, 100, 120))
    after_image_modern = create_sample_room_image("Modern Minimalist", (240, 245, 250))
    after_image_industrial = create_sample_room_image("Industrial Chic", (80, 70, 65))
    after_image_scandinavian = create_sample_room_image("Scandinavian Light", (250, 248, 242))
    
    print("✅ Images created")
    print()
    
    # Comprehensive sample data
    demo_result = {
        'user_segment': 'HOMEOWNER',
        'current_analysis': {
            'potential_score': 8,
            'style_category': 'Traditional',
            'room_type': 'Living Room',
            'square_footage': 320,
            'problems': [
                'Limited natural light makes space feel smaller and darker',
                'Outdated color scheme with heavy dark colors reducing perceived space',
                'Cramped feeling due to cluttered furniture arrangement',
                'Lack of cohesive design theme across elements',
                'Poor lighting fixtures contributing to dim atmosphere'
            ],
            'strengths': [
                'Good bone structure with high ceilings (9 feet)',
                'Flexible layout with no load-bearing walls blocking flow',
                'Solid foundation with hardwood floors underneath carpet',
                'Large window potential for maximizing natural light',
                'Ample wall space for creative design elements'
            ],
            'opportunities': [
                'Remove dark carpet to reveal hardwood floors',
                'Paint walls in lighter, neutral tones',
                'Add strategic lighting to brighten space',
                'Rearrange furniture for better flow and openness'
            ]
        },
        'recommendation': {
            'top_pick': 'modern_minimalist',
            'confidence_score': 92,
            'reasoning': 'The modern minimalist approach provides the best overall value by maximizing natural light and creating an open, airy feeling while staying budget-friendly. This design addresses all major pain points including the dark atmosphere and cramped feeling, with a DIY-friendly approach that allows for phased implementation.',
            'decision_factors': [
                'Best balance of cost effectiveness vs visual impact (score: 9/10)',
                'Highest design aesthetics rating among all options (9/10)',
                'Most DIY-friendly approach requiring minimal specialized skills (9/10)',
                'Strong transformation potential with immediate visual impact',
                'Aligns with current design trends ensuring long-term appeal'
            ],
            'implementation_timeline': '2-3 weekends for DIY completion',
            'roi_estimate': '180% return on investment for home value'
        },
        'design_options': [
            {
                'option_id': 'modern_minimalist',
                'name': 'Modern Minimalist',
                'tagline': 'Clean lines, bright spaces, maximum impact with minimal fuss',
                'description': 'Transform your space with a light, airy modern aesthetic featuring white and light gray tones, natural wood accents, and strategic lighting. This approach emphasizes simplicity and functionality while creating a sophisticated, timeless look.',
                'style_keywords': ['Minimalist', 'Clean', 'Bright', 'Airy', 'Contemporary'],
                'cost_breakdown': {
                    'total_diy': 2500,
                    'total_professional': 5200,
                    'materials': 1800,
                    'labor_hours_diy': 40,
                    'items': [
                        {'name': 'Paint (walls & ceiling)', 'cost': 320},
                        {'name': 'LED Lighting Fixtures', 'cost': 450},
                        {'name': 'Window Treatments', 'cost': 280},
                        {'name': 'Furniture Updates', 'cost': 650},
                        {'name': 'Accessories & Decor', 'cost': 300},
                        {'name': 'Floor Refinishing', 'cost': 500}
                    ]
                },
                'scores': {
                    'design_aesthetics': 9,
                    'cost_effectiveness': 9,
                    'diy_friendly': 9,
                    'impact_value': 8,
                    'maintenance': 9,
                    'trend_longevity': 8
                },
                'pros': [
                    'Maximizes natural light and creates open feeling',
                    'Budget-friendly with high visual impact',
                    'Easy to maintain and keep clean',
                    'Timeless design with lasting appeal',
                    'DIY-friendly with no specialized skills needed'
                ],
                'cons': [
                    'May feel too stark for some preferences',
                    'Requires discipline to maintain clutter-free aesthetic',
                    'Light colors show dirt more easily'
                ],
                'timeframe': '2-3 weekends',
                'difficulty': 'Beginner to Intermediate',
                'before_image': before_image_modern,
                'after_image': after_image_modern
            },
            {
                'option_id': 'industrial_chic',
                'name': 'Industrial Chic',
                'tagline': 'Exposed elements with sophisticated urban touches',
                'description': 'Embrace the raw beauty of industrial design with exposed brick accents, metal fixtures, and reclaimed wood elements. This edgy yet sophisticated style combines rugged materials with refined finishes for a unique urban loft aesthetic.',
                'style_keywords': ['Industrial', 'Urban', 'Edgy', 'Textured', 'Raw'],
                'cost_breakdown': {
                    'total_diy': 3200,
                    'total_professional': 6800,
                    'materials': 2400,
                    'labor_hours_diy': 55,
                    'items': [
                        {'name': 'Faux Brick Wall Treatment', 'cost': 520},
                        {'name': 'Metal & Edison Lighting', 'cost': 680},
                        {'name': 'Reclaimed Wood Shelving', 'cost': 450},
                        {'name': 'Industrial Furniture', 'cost': 850},
                        {'name': 'Metal Accents & Hardware', 'cost': 350},
                        {'name': 'Exposed Piping Elements', 'cost': 350}
                    ]
                },
                'scores': {
                    'design_aesthetics': 8,
                    'cost_effectiveness': 7,
                    'diy_friendly': 6,
                    'impact_value': 7,
                    'maintenance': 7,
                    'trend_longevity': 7
                },
                'pros': [
                    'Unique, distinctive aesthetic',
                    'Hides imperfections well',
                    'Durable materials built to last',
                    'Great conversation starter',
                    'Works well with vintage finds'
                ],
                'cons': [
                    'Higher material costs',
                    'More complex installation',
                    'May feel cold to some',
                    'Requires more maintenance'
                ],
                'timeframe': '3-4 weekends',
                'difficulty': 'Intermediate to Advanced',
                'before_image': before_image_modern,
                'after_image': after_image_industrial
            },
            {
                'option_id': 'scandinavian_light',
                'name': 'Scandinavian Light',
                'tagline': 'Cozy minimalism with warm, inviting natural materials',
                'description': 'Create a warm, inviting space inspired by Nordic design principles. This style features white walls, natural wood tones, cozy textiles, and plants for a perfect balance of minimalism and warmth that feels both modern and timeless.',
                'style_keywords': ['Scandinavian', 'Hygge', 'Natural', 'Warm', 'Cozy'],
                'cost_breakdown': {
                    'total_diy': 2850,
                    'total_professional': 5600,
                    'materials': 2100,
                    'labor_hours_diy': 45,
                    'items': [
                        {'name': 'White Paint & Finish', 'cost': 350},
                        {'name': 'Natural Wood Elements', 'cost': 580},
                        {'name': 'Cozy Textiles (rugs, throws)', 'cost': 420},
                        {'name': 'Indoor Plants & Planters', 'cost': 280},
                        {'name': 'Modern Lighting', 'cost': 520},
                        {'name': 'Natural Fiber Accessories', 'cost': 250}
                    ]
                },
                'scores': {
                    'design_aesthetics': 9,
                    'cost_effectiveness': 8,
                    'diy_friendly': 8,
                    'impact_value': 8,
                    'maintenance': 8,
                    'trend_longevity': 9
                },
                'pros': [
                    'Perfect balance of minimal and cozy',
                    'Highly adaptable to personal touches',
                    'Creates welcoming atmosphere',
                    'Sustainable material focus',
                    'Easy to update seasonally'
                ],
                'cons': [
                    'Plants require ongoing care',
                    'Natural materials can be pricey',
                    'May seem trendy to some'
                ],
                'timeframe': '2-3 weekends',
                'difficulty': 'Beginner to Intermediate',
                'before_image': before_image_modern,
                'after_image': after_image_scandinavian
            }
        ],
        'market_analysis': {
            'local_trends': 'Modern and Scandinavian styles trending +35% in your area',
            'resale_impact': 'Expected 15-25% increase in home appeal',
            'comparable_homes': 'Similar updates averaged $8,500 in added value'
        }
    }
    
    # Generate PDF
    print("📄 Generating comprehensive PDF...")
    service = PDFExportService()
    pdf_bytes = service.generate_design_ideas_pdf(demo_result)
    
    # Save to file
    output_path = 'comprehensive_google_style_demo.pdf'
    with open(output_path, 'wb') as f:
        f.write(pdf_bytes)
    
    print()
    print("=" * 70)
    print("✅ SUCCESS! Generated Comprehensive Google-Style PDF")
    print("=" * 70)
    print()
    print(f"📁 Location: {os.path.abspath(output_path)}")
    print(f"📄 Size: {len(pdf_bytes):,} bytes")
    print()
    print("🎨 Features Demonstrated:")
    print("  ✓ Full-width Google Blue cover page with title, subtitle, metadata")
    print("  ✓ Roboto font family throughout (Bold, Medium, Regular)")
    print("  ✓ Professional headers & footers with page numbers")
    print("  ✓ Google-style table with metadata")
    print("  ✓ Warning callouts with icons (5 issues listed)")
    print("  ✓ Success callouts with icons (5 strengths listed)")
    print("  ✓ Info callout for AI recommendation reasoning")
    print("  ✓ Cost breakdown tables with green totals")
    print("  ✓ Score cards with visual bars (6 metrics per option)")
    print("  ✓ 3 complete design options with before/after images")
    print("  ✓ Material Design 3 color palette")
    print("  ✓ Proper spacing and layout grid")
    print()
    print("📊 Content:")
    print(f"  • {len(demo_result['current_analysis']['problems'])} issues identified")
    print(f"  • {len(demo_result['current_analysis']['strengths'])} strengths highlighted")
    print(f"  • {len(demo_result['design_options'])} design options compared")
    print(f"  • {len(demo_result['recommendation']['decision_factors'])} decision factors")
    print(f"  • 6 sample room images (before/after)")
    print()
    print("🎯 Google Material Design 3 Components Used:")
    print("  • GoogleColors (Blue, Green, Yellow, Red)")
    print("  • create_cover_page()")
    print("  • create_header_footer()")
    print("  • create_google_table()")
    print("  • create_cost_table()")
    print("  • create_callout_box() [info, warning, success]")
    print("  • create_score_card()")
    print("  • create_spacer()")
    print()
    print("🚀 Your PDFs now match Google's professional technical guide aesthetic!")
    print()

if __name__ == '__main__':
    create_comprehensive_demo()
