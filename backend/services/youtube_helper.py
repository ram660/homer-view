"""
YouTube Integration Helper
Provides consistent YouTube video search across all workflows
"""
import logging
from typing import Dict, Any, List
from services.youtube_service import youtube_service

logger = logging.getLogger(__name__)


async def add_youtube_videos(
    service_result: Dict[str, Any],
    query: str,
    max_results: int = 3,
    result_key: str = 'youtube_videos'
) -> Dict[str, Any]:
    """
    Add YouTube tutorial videos to any service result.
    
    Args:
        service_result: The service result dictionary to enhance
        query: YouTube search query
        max_results: Maximum number of videos to return (default: 3)
        result_key: Key to use in result dict (default: 'youtube_videos')
    
    Returns:
        Enhanced service result with YouTube videos
    
    Example:
        result = await add_youtube_videos(
            result,
            query="kitchen renovation tutorial",
            max_results=3
        )
    """
    try:
        logger.info(f"🎥 Searching YouTube for: {query}")
        videos = await youtube_service.search_videos(query, max_results=max_results)
        
        if videos:
            service_result[result_key] = videos
            logger.info(f"✅ Added {len(videos)} YouTube videos to result")
        else:
            service_result[result_key] = []
            logger.warning(f"⚠️ No YouTube videos found for: {query}")
            
    except Exception as e:
        logger.error(f"❌ Failed to fetch YouTube videos for '{query}': {e}")
        service_result[result_key] = []
    
    return service_result


def build_youtube_query(
    workflow_type: str,
    project_type: str = None,
    room_type: str = None,
    style: str = None,
    problem: str = None,
    **kwargs
) -> str:
    """
    Build optimized YouTube search query based on workflow context.
    
    Args:
        workflow_type: Type of workflow (material_calc, design, repair, etc.)
        project_type: Project type (deck, flooring, etc.)
        room_type: Room type (kitchen, bathroom, etc.)
        style: Design style (modern, farmhouse, etc.)
        problem: Problem description for repairs
        **kwargs: Additional context
    
    Returns:
        Optimized YouTube search query
    """
    # Query templates per workflow
    templates = {
        'material_calculator': "{project_type} material calculator DIY tutorial installation",
        'design_ideas': "{room_type} {style} design transformation before after ideas",
        'product_comparison': "{product} review comparison guide 2024",
        'cost_estimator': "{project_type} cost breakdown DIY vs professional",
        'space_filler': "{space_type} furniture arrangement layout ideas",
        'landscaping': "{landscape_type} landscaping tutorial DIY guide",
        'transformation': "{room_type} {style} renovation transformation",
        'fix_repair': "{problem} repair tutorial how to fix",
        'installation': "{product} installation tutorial step by step"
    }
    
    template = templates.get(workflow_type, "{project_type} DIY tutorial")
    
    # Build query from available parameters
    query = template.format(
        project_type=project_type or '',
        room_type=room_type or '',
        style=style or '',
        problem=problem or '',
        space_type=kwargs.get('space_type', ''),
        landscape_type=kwargs.get('landscape_type', ''),
        product=kwargs.get('product', '')
    )
    
    # Clean up query
    query = ' '.join(query.split())  # Remove extra spaces
    
    logger.info(f"📝 Built YouTube query: {query}")
    return query


async def add_contextual_youtube_videos(
    service_result: Dict[str, Any],
    workflow_type: str,
    context: Dict[str, Any],
    max_results: int = 3
) -> Dict[str, Any]:
    """
    Add YouTube videos with automatic query building based on context.
    
    Args:
        service_result: Service result to enhance
        workflow_type: Type of workflow
        context: Context dictionary with project details
        max_results: Maximum videos to fetch
    
    Returns:
        Enhanced result with YouTube videos
    
    Example:
        result = await add_contextual_youtube_videos(
            result,
            workflow_type='design_ideas',
            context={'room_type': 'kitchen', 'style': 'modern'}
        )
    """
    query = build_youtube_query(workflow_type, **context)
    return await add_youtube_videos(service_result, query, max_results)


# Workflow-specific helpers for convenience

async def add_material_calc_videos(result: Dict, project_type: str) -> Dict:
    """Add YouTube videos for material calculator workflow."""
    query = f"{project_type} material calculator installation tutorial"
    return await add_youtube_videos(result, query, max_results=3)


async def add_design_videos(result: Dict, room_type: str, style: str = None) -> Dict:
    """Add YouTube videos for design ideas workflow."""
    style_part = f"{style} " if style else ""
    query = f"{room_type} {style_part}design transformation ideas"
    return await add_youtube_videos(result, query, max_results=4)


async def add_repair_videos(result: Dict, problem: str) -> Dict:
    """Add YouTube videos for fix & repair workflow."""
    query = f"{problem} repair tutorial how to fix"
    return await add_youtube_videos(result, query, max_results=3)


async def add_product_compare_videos(result: Dict, products: List[str]) -> Dict:
    """Add YouTube videos for product comparison workflow."""
    if len(products) >= 2:
        query = f"{products[0]} vs {products[1]} review comparison 2024"
    else:
        query = f"{products[0]} review guide" if products else "product review"
    return await add_youtube_videos(result, query, max_results=3)


async def add_landscaping_videos(result: Dict, landscape_type: str) -> Dict:
    """Add YouTube videos for landscaping workflow."""
    query = f"{landscape_type} landscaping tutorial DIY guide"
    return await add_youtube_videos(result, query, max_results=3)


async def add_transformation_videos(result: Dict, room_type: str, style: str = None) -> Dict:
    """Add YouTube videos for transformation workflow."""
    style_part = f"{style} " if style else ""
    query = f"{room_type} {style_part}renovation transformation before after"
    return await add_youtube_videos(result, query, max_results=3)


async def add_cost_estimator_videos(result: Dict, project_type: str) -> Dict:
    """Add YouTube videos for cost estimator workflow."""
    query = f"{project_type} cost breakdown DIY vs contractor"
    return await add_youtube_videos(result, query, max_results=3)
