"""
Quick test script for Google-style PDF generation.

Tests the new PDF export service with Google Material Design 3 components.
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from services.pdf_export_service import PDFExportService

def test_design_ideas_pdf():
    """Test Google-style Design Ideas PDF generation."""
    
    # Sample data
    sample_result = {
        'user_segment': 'HOMEOWNER',
        'current_analysis': {
            'potential_score': 8,
            'problems': [
                'Limited natural light',
                'Outdated color scheme',
                'Cramped feeling due to dark colors'
            ],
            'strengths': [
                'Good bone structure',
                'Flexible layout',
                'Solid foundation for transformation'
            ]
        },
        'recommendation': {
            'top_pick': 'modern_minimalist',
            'reasoning': 'The modern minimalist approach maximizes natural light and creates an open, airy feeling while staying budget-friendly.',
            'decision_factors': [
                'Best balance of cost vs impact',
                'Highest design aesthetics score',
                'DIY-friendly approach'
            ]
        },
        'design_options': [
            {
                'option_id': 'modern_minimalist',
                'name': 'Modern Minimalist',
                'tagline': 'Clean lines, bright spaces, maximum impact',
                'cost_breakdown': {
                    'total_diy': 2500,
                    'total_professional': 5000
                },
                'scores': {
                    'design_aesthetics': 9,
                    'cost_effectiveness': 8,
                    'diy_friendly': 9,
                    'impact_value': 8
                }
            },
            {
                'option_id': 'industrial_chic',
                'name': 'Industrial Chic',
                'tagline': 'Exposed elements with sophisticated touches',
                'cost_breakdown': {
                    'total_diy': 3200,
                    'total_professional': 6500
                },
                'scores': {
                    'design_aesthetics': 8,
                    'cost_effectiveness': 7,
                    'diy_friendly': 6,
                    'impact_value': 7
                }
            }
        ]
    }
    
    # Generate PDF
    service = PDFExportService()
    pdf_bytes = service.generate_design_ideas_pdf(sample_result)
    
    # Save to file
    output_path = 'test_google_style_design_ideas.pdf'
    with open(output_path, 'wb') as f:
        f.write(pdf_bytes)
    
    print(f"✅ Generated Google-style PDF: {output_path}")
    print(f"📄 Size: {len(pdf_bytes):,} bytes")
    print("\nFeatures:")
    print("  • Full-width Google Blue cover page")
    print("  • Roboto fonts throughout")
    print("  • Warning callouts for issues")
    print("  • Success callouts for strengths")
    print("  • Info callout for AI recommendation")
    print("  • Cost tables with green totals")
    print("  • Score cards with visual bars")
    print("  • Professional headers/footers")

if __name__ == '__main__':
    test_design_ideas_pdf()
