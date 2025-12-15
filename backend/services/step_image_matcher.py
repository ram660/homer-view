"""
Step-to-Image Matcher for Multi-Reference DIY Guide Generation

Intelligently selects 1-3 most relevant images for each DIY step based on:
- Step action type (install, remove, paint, etc.)
- Focus area (floor, wall, cabinet, etc.)
- Image classifications from ImageClassifier

Enables Gemini 3.0 Pro to generate step images with optimal context references.
"""

from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class StepImageMatcher:
    """
    Selects optimal reference images for each DIY step.
    
    Strategy:
    1. Always include primary geometry (room structure preservation)
    2. Add step-specific images based on focus area
    3. Add material reference if installing new material
    4. Maximum 3 images per step (balance quality vs context window)
    """
    
    def __init__(self):
        """Initialize matcher with focus area keywords."""
        self.focus_keywords = {
            "floor": ["floor", "flooring", "carpet", "tile floor", "vinyl", "hardwood", "laminate"],
            "wall": ["wall", "paint", "drywall", "wallpaper", "primer"],
            "ceiling": ["ceiling", "overhead", "soffit"],
            "cabinet": ["cabinet", "cupboard", "pantry"],
            "counter": ["counter", "countertop", "worktop"],
            "backsplash": ["backsplash", "tile wall", "wall tile"],
            "fixture": ["fixture", "light", "faucet", "sink", "outlet", "switch"],
            "trim": ["trim", "molding", "baseboard", "crown"]
        }
    
    def select_for_step(
        self,
        step: Dict,
        all_images: List[bytes],
        image_roles: Dict
    ) -> List[int]:
        """
        Select 1-3 most relevant image indices for this step.
        
        Args:
            step: DIY step dict with title, description, instructions
            all_images: List of all uploaded image bytes
            image_roles: Classification results from ImageClassifier
            
        Returns:
            List of image indices (0-based) to use for this step
        """
        if not image_roles:
            # Fallback: use first image if no classification
            return [0]
        
        step_number = step.get('step_number', 0)
        step_title = step.get('title', '')
        step_desc = step.get('description', '')
        
        logger.info(f"🎯 Selecting images for Step {step_number}: {step_title}")
        
        selected = []
        
        # 1. Always start with primary geometry (best wide room shot)
        if image_roles.get("primary_geometry"):
            primary_idx = image_roles["primary_geometry"][0]
            selected.append(primary_idx)
            logger.info(f"  ✅ Primary geometry: Image {primary_idx}")
        
        # 2. Analyze step to determine focus area
        focus_areas = self._analyze_step_focus(step_title, step_desc)
        logger.info(f"  📍 Focus areas: {focus_areas}")
        
        # 3. Add step-specific images based on focus
        for focus in focus_areas:
            step_specific_idx = self._find_image_for_focus(
                focus, 
                image_roles, 
                all_images,
                exclude=selected
            )
            if step_specific_idx is not None:
                selected.append(step_specific_idx)
                logger.info(f"  ✅ {focus.title()} focus: Image {step_specific_idx}")
                if len(selected) >= 2:  # Limit to 2 so far
                    break
        
        # 4. Add material reference if installing/applying new material
        if len(selected) < 3 and self._is_installation_step(step_title, step_desc):
            if image_roles.get("materials"):
                material_idx = image_roles["materials"][0]
                if material_idx not in selected:
                    selected.append(material_idx)
                    logger.info(f"  ✅ Material reference: Image {material_idx}")
        
        # Ensure we have at least one image
        if not selected:
            selected = [0]
            logger.warning(f"  ⚠️ No optimal images found, defaulting to Image 0")
        
        logger.info(f"  🎬 Final selection: {len(selected)} images - Indices {selected}")
        return selected[:3]  # Hard limit at 3
    
    def _analyze_step_focus(self, title: str, description: str) -> List[str]:
        """
        Determine what areas this step focuses on.
        
        Args:
            title: Step title
            description: Step description
            
        Returns:
            List of focus area names (e.g., ["floor", "wall"])
        """
        text = (title + " " + description).lower()
        matched_areas = []
        
        for area, keywords in self.focus_keywords.items():
            if any(keyword in text for keyword in keywords):
                matched_areas.append(area)
        
        # Return in priority order (most specific first)
        priority_order = ["backsplash", "counter", "cabinet", "floor", "wall", "ceiling", "fixture", "trim"]
        return sorted(matched_areas, key=lambda a: priority_order.index(a) if a in priority_order else 99)
    
    def _find_image_for_focus(
        self,
        focus_area: str,
        image_roles: Dict,
        all_images: List[bytes],
        exclude: List[int] = None
    ) -> Optional[int]:
        """
        Find best image showing the specified focus area.
        
        Strategy:
        - For floor/wall/counter: Look in detail shots first, then corners
        - For cabinet/fixture: Look in corners, then details
        
        Args:
            focus_area: Area name (floor, wall, etc.)
            image_roles: Image classifications
            all_images: All images
            exclude: Indices to exclude (already selected)
            
        Returns:
            Image index or None if not found
        """
        exclude = exclude or []
        
        # Define search order per focus area
        search_order = {
            "floor": ["details", "wide_room", "corners"],
            "wall": ["corners", "wide_room", "details"],
            "ceiling": ["wide_room", "corners"],
            "cabinet": ["corners", "details"],
            "counter": ["details", "corners"],
            "backsplash": ["details", "corners"],
            "fixture": ["details", "corners"],
            "trim": ["corners", "wide_room"]
        }
        
        order = search_order.get(focus_area, ["details", "corners", "wide_room"])
        
        # Search through image categories in priority order
        for category in order:
            candidates = image_roles.get(category, [])
            for idx in candidates:
                if idx not in exclude:
                    return idx
        
        return None
    
    def _is_installation_step(self, title: str, description: str) -> bool:
        """Check if step is installing/applying new material."""
        text = (title + " " + description).lower()
        install_keywords = [
            "install", "apply", "attach", "mount", "place",
            "put", "lay", "set", "add new", "new material"
        ]
        return any(keyword in text for keyword in install_keywords)
    
    def get_selection_summary(
        self,
        step: Dict,
        selected_indices: List[int],
        image_roles: Dict
    ) -> str:
        """
        Generate human-readable summary of why these images were selected.
        
        Args:
            step: DIY step
            selected_indices: Selected image indices
            image_roles: Image classifications
            
        Returns:
            Summary string for logging
        """
        lines = [f"Image selection for Step {step.get('step_number')}:"]
        
        for idx in selected_indices:
            # Find which category this image belongs to
            category = "unknown"
            if idx in image_roles.get("wide_room", []):
                category = "Wide Room (geometry)"
            elif idx in image_roles.get("corners", []):
                category = "Corner/Angle View"
            elif idx in image_roles.get("details", []):
                category = "Detail Closeup"
            elif idx in image_roles.get("materials", []):
                category = "Material Reference"
            
            lines.append(f"  - Image {idx}: {category}")
        
        return "\n".join(lines)


# Helper function for easy integration
def select_images_for_step(
    step: Dict,
    all_images: List[bytes],
    image_roles: Optional[Dict]
) -> List[int]:
    """
    Convenience function to select images for a step.
    
    Args:
        step: Step dictionary
        all_images: All uploaded images
        image_roles: Image classification results (can be None)
        
    Returns:
        List of selected image indices
    """
    matcher = StepImageMatcher()
    return matcher.select_for_step(step, all_images, image_roles)


if __name__ == "__main__":
    # Test helper
    print("StepImageMatcher initialized successfully")
    
    # Example usage
    test_step = {
        "step_number": 2,
        "title": "Remove Existing Ceramic Tile Flooring",
        "description": "Use a pry bar to carefully remove the old 12x12 ceramic tile from the floor. Start in a corner and work your way across the room."
    }
    
    test_roles = {
        "wide_room": [0],
        "corners": [1, 2],
        "details": [3, 4],
        "materials": [5],
        "primary_geometry": [0]
    }
    
    matcher = StepImageMatcher()
    selected = matcher.select_for_step(test_step, [b""] * 6, test_roles)
    print(f"\nTest: Selected images {selected} for floor removal step")
    print(matcher.get_selection_summary(test_step, selected, test_roles))
