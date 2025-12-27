"""PDF Components Package - Google-style reusable PDF elements."""

from .styles import (
    GoogleColors,
    FontSizes,
    FontWeights,
    Layout,
    create_google_styles,
    get_chart_colors,
    register_roboto_fonts
)

from .components import (
    create_google_table,
    create_cost_table,
    create_callout_box,
    create_score_card,
    create_spacer
)

from .templates import (
    create_cover_page,
    create_header_footer,
    create_section_header,
    GooglePageTemplate,
    get_standard_frames
)

from .product_tables import (
    create_product_links_table,
    create_source_links_table,
    create_specifications_table
)

__all__ = [
    # Styles
    'GoogleColors',
    'FontSizes',
    'FontWeights',
    'Layout',
    'create_google_styles',
    'get_chart_colors',
    'register_roboto_fonts',
    # Components
    'create_google_table',
    'create_cost_table',
    'create_callout_box',
    'create_score_card',
    'create_spacer',
    # Templates
    'create_cover_page',
    'create_header_footer',
    'create_section_header',
    'GooglePageTemplate',
    'get_standard_frames',
    # Product Tables
    'create_product_links_table',
    'create_source_links_table',
    'create_specifications_table',
]
