"""
Image Grid Utility for Multi-Image Compositing
Combines multiple images into grid layouts for efficient context caching
"""

from PIL import Image
import io
from typing import List, Tuple
import logging

logger = logging.getLogger(__name__)


def create_image_grid(
    images: List[bytes],
    grid_size: Tuple[int, int] = None,
    cell_size: Tuple[int, int] = (512, 512),
    add_labels: bool = True
) -> bytes:
    """
    Combine multiple images into a grid layout.
    
    Args:
        images: List of image bytes to combine
        grid_size: Optional (rows, cols). Auto-calculated if None
        cell_size: Size of each cell in pixels (width, height)
        add_labels: Add position labels (A, B, C, etc.)
        
    Returns:
        Combined grid image as bytes
        
    Examples:
        - 4 images → 2x2 grid
        - 6 images → 2x3 grid
        - 9 images → 3x3 grid
    """
    
    if not images:
        raise ValueError("No images provided for grid")
    
    num_images = len(images)
    
    # Auto-calculate grid size if not provided
    if grid_size is None:
        # Prefer square or near-square grids
        if num_images <= 4:
            grid_size = (2, 2)
        elif num_images <= 6:
            grid_size = (2, 3)
        elif num_images <= 9:
            grid_size = (3, 3)
        elif num_images <= 12:
            grid_size = (3, 4)
        else:
            # For larger sets, use 4 columns
            rows = (num_images + 3) // 4
            grid_size = (rows, 4)
    
    rows, cols = grid_size
    
    # Open all images
    try:
        pil_images = [Image.open(io.BytesIO(img)) for img in images]
    except Exception as e:
        logger.error(f"Failed to open images for grid: {e}")
        raise
    
    # Resize to uniform size while preserving aspect ratio
    resized = []
    for img in pil_images:
        # Calculate resize to fit within cell while maintaining aspect
        img_ratio = img.width / img.height
        cell_ratio = cell_size[0] / cell_size[1]
        
        if img_ratio > cell_ratio:
            # Image is wider - fit to width
            new_width = cell_size[0]
            new_height = int(cell_size[0] / img_ratio)
        else:
            # Image is taller - fit to height
            new_height = cell_size[1]
            new_width = int(cell_size[1] * img_ratio)
        
        resized_img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        resized.append(resized_img)
    
    # Calculate grid dimensions
    grid_width = cols * cell_size[0]
    grid_height = rows * cell_size[1]
    
    # Create blank canvas with white background
    grid_img = Image.new('RGB', (grid_width, grid_height), 'white')
    
    # Paste images into grid
    for idx, img in enumerate(resized):
        if idx >= rows * cols:
            break  # Don't exceed grid capacity
        
        row = idx // cols
        col = idx % cols
        
        # Calculate position (center image in cell)
        cell_x = col * cell_size[0]
        cell_y = row * cell_size[1]
        
        # Center the image in the cell
        offset_x = (cell_size[0] - img.width) // 2
        offset_y = (cell_size[1] - img.height) // 2
        
        paste_x = cell_x + offset_x
        paste_y = cell_y + offset_y
        
        grid_img.paste(img, (paste_x, paste_y))
        
        # Optionally add labels
        if add_labels:
            from PIL import ImageDraw, ImageFont
            draw = ImageDraw.Draw(grid_img)
            
            # Position labels (A, B, C, etc.)
            label = chr(65 + idx)  # A, B, C...
            
            # Draw label in top-left corner of cell
            label_pos = (cell_x + 10, cell_y + 10)
            
            try:
                # Try to use a nice font
                font = ImageFont.truetype("arial.ttf", 24)
            except:
                # Fallback to default
                font = ImageFont.load_default()
            
            # Draw background for label
            bbox = draw.textbbox(label_pos, label, font=font)
            draw.rectangle(bbox, fill='black', outline='white')
            
            # Draw label text
            draw.text(label_pos, label, fill='white', font=font)
    
    # Convert back to bytes
    buffer = io.BytesIO()
    grid_img.save(buffer, format='PNG', quality=95)
    
    logger.info(f"Created {rows}x{cols} grid from {num_images} images")
    
    return buffer.getvalue()


def get_grid_description(num_images: int, grid_size: Tuple[int, int] = None) -> str:
    """
    Generate a text description of grid layout for prompts.
    
    Args:
        num_images: Number of images in grid
        grid_size: Optional (rows, cols)
        
    Returns:
        Description string for AI prompts
    """
    
    if grid_size is None:
        if num_images <= 4:
            grid_size = (2, 2)
        elif num_images <= 6:
            grid_size = (2, 3)
        elif num_images <= 9:
            grid_size = (3, 3)
        else:
            rows = (num_images + 3) // 4
            grid_size = (rows, 4)
    
    rows, cols = grid_size
    
    description = f"Reference Grid ({rows}x{cols} layout):\n"
    
    # Generate position descriptions
    positions = [
        "Top-left", "Top-center", "Top-right",
        "Middle-left", "Center", "Middle-right",
        "Bottom-left", "Bottom-center", "Bottom-right"
    ]
    
    for idx in range(min(num_images, rows * cols)):
        row = idx // cols
        col = idx % cols
        
        # Simple position naming
        if rows == 2 and cols == 2:
            pos_names = ["Top-left", "Top-right", "Bottom-left", "Bottom-right"]
            pos = pos_names[idx] if idx < len(pos_names) else f"Position {idx+1}"
        elif rows == 2 and cols == 3:
            pos_names = ["Top-left", "Top-center", "Top-right", "Bottom-left", "Bottom-center", "Bottom-right"]
            pos = pos_names[idx] if idx < len(pos_names) else f"Position {idx+1}"
        else:
            pos = f"Row {row+1}, Col {col+1}"
        
        label = chr(65 + idx)
        description += f"- Position {label} ({pos}): View {idx+1}\n"
    
    description += "\nUse all perspectives to understand the complete space.\n"
    
    return description


# Singleton helper
def should_use_grid(num_images: int, reference_limit: int = 14) -> bool:
    """
    Determine if images should be combined into grids.
    
    Args:
        num_images: Total number of images
        reference_limit: Max references supported by model (14 for Pro, 3 for Flash)
        
    Returns:
        True if gridding recommended
    """
    return num_images > reference_limit
