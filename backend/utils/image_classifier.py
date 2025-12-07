"""
Image Classification Helper
Smart classification of uploaded images for optimal multi-image processing
"""

from typing import List, Dict, Any, Tuple
from models.diy_guide import ImageContext
import logging

logger = logging.getLogger(__name__)


class ImageClassifier:
    """Classify uploaded images by quality, purpose, and optimal usage"""
    
    @staticmethod
    def classify_images(
        image_contexts: List[ImageContext],
        max_references: int = 14
    ) -> Dict[str, Any]:
        """
        Classify images into primary, references, and grid groups.
        
        Args:
            image_contexts: List of analyzed image contexts
            max_references: Max reference images supported (14 for Pro, 3 for Flash)
            
        Returns:
            Dictionary with classification results
        """
        
        if not image_contexts:
            raise ValueError("No image contexts provided")
        
        # Sort by quality score (highest first)
        sorted_indices = sorted(
            range(len(image_contexts)),
            key=lambda i: image_contexts[i].quality_score,
            reverse=True
        )
        
        # Find best wide-angle view for primary transformation
        primary_idx = ImageClassifier._select_primary_image(
            image_contexts, sorted_indices
        )
        
        # Remaining high-quality images as references
        reference_indices = [
            idx for idx in sorted_indices
            if idx != primary_idx and image_contexts[idx].quality_score > 0.5
        ]
        
        # Check if we need gridding
        needs_gridding = len(reference_indices) > max_references
        grid_groups = []
        
        if needs_gridding:
            grid_groups = ImageClassifier._create_grid_groups(
                reference_indices, max_grids=max_references
            )
            logger.info(f"Created {len(grid_groups)} grid groups from {len(reference_indices)} references")
        
        result = {
            'primary_idx': primary_idx,
            'primary_description': image_contexts[primary_idx].angle_description,
            'reference_indices': reference_indices[:max_references] if not needs_gridding else [],
            'needs_gridding': needs_gridding,
            'grid_groups': grid_groups,
            'total_images': len(image_contexts),
            'quality_images': len([ctx for ctx in image_contexts if ctx.quality_score > 0.7])
        }
        
        logger.info(
            f"Classified {len(image_contexts)} images: "
            f"primary={primary_idx}, references={len(reference_indices)}, "
            f"gridding={needs_gridding}"
        )
        
        return result
    
    @staticmethod
    def _select_primary_image(
        contexts: List[ImageContext],
        sorted_indices: List[int]
    ) -> int:
        """
        Select the best image for primary transformation.
        
        Priority:
        1. Highest quality wide-angle view
        2. Highest quality front view
        3. Highest quality overall
        """
        
        # Look for wide-angle views
        for idx in sorted_indices:
            desc = contexts[idx].angle_description.lower()
            if any(keyword in desc for keyword in ['wide', 'full', 'overall', 'complete']):
                if contexts[idx].quality_score > 0.6:
                    logger.info(f"Selected wide-angle image {idx} as primary")
                    return idx
        
        # Look for front views
        for idx in sorted_indices:
            desc = contexts[idx].angle_description.lower()
            if 'front' in desc and contexts[idx].quality_score > 0.6:
                logger.info(f"Selected front view image {idx} as primary")
                return idx
        
        # Fallback: highest quality
        primary = sorted_indices[0]
        logger.info(f"Selected highest quality image {primary} as primary")
        return primary
    
    @staticmethod
    def _create_grid_groups(
        reference_indices: List[int],
        max_grids: int = 14,
        images_per_grid: int = 4
    ) -> List[List[int]]:
        """
        Group reference images into grids to stay within limits.
        
        Args:
            reference_indices: List of reference image indices
            max_grids: Maximum number of grids allowed
            images_per_grid: Images per grid (4 for 2x2, 9 for 3x3)
            
        Returns:
            List of groups, each group is a list of image indices
        """
        
        groups = []
        
        # Calculate how many images we can process
        total_capacity = max_grids * images_per_grid
        
        # Take only what we can handle
        processable_refs = reference_indices[:total_capacity]
        
        # Create groups
        for i in range(0, len(processable_refs), images_per_grid):
            group = processable_refs[i:i + images_per_grid]
            if len(group) > 0:  # Only add non-empty groups
                groups.append(group)
        
        logger.info(f"Created {len(groups)} groups from {len(reference_indices)} references")
        
        return groups
    
    @staticmethod
    def get_multi_angle_candidates(
        image_contexts: List[ImageContext],
        classification: Dict[str, Any],
        max_angles: int = 2
    ) -> List[Tuple[int, str]]:
        """
        Select best additional angles for multi-view transformation.
        
        Args:
            image_contexts: All image contexts
            classification: Result from classify_images()
            max_angles: Maximum additional angles to generate
            
        Returns:
            List of (index, description) tuples
        """
        
        primary_idx = classification['primary_idx']
        reference_indices = classification['reference_indices']
        
        candidates = []
        
        # Look for high-quality different-angle views
        for idx in reference_indices:
            if idx == primary_idx:
                continue
            
            ctx = image_contexts[idx]
            
            # Only high quality
            if ctx.quality_score > 0.7:
                # Prefer different angles
                desc = ctx.angle_description.lower()
                
                # Skip if too similar to primary
                primary_desc = image_contexts[primary_idx].angle_description.lower()
                if desc == primary_desc:
                    continue
                
                candidates.append((idx, ctx.angle_description))
            
            if len(candidates) >= max_angles:
                break
        
        logger.info(f"Selected {len(candidates)} additional angle candidates")
        
        return candidates


# Singleton instance
image_classifier = ImageClassifier()
