"""
Material Calculator Service - Robust, Production-Ready Material Quantity Calculator

This service provides comprehensive material quantity calculations for ANY home improvement project.
It accepts natural language project descriptions and 1-10 images, then:
1. Analyzes room dimensions and features from images
2. Interprets project requirements from natural language
3. Calculates precise material quantities with industry-standard waste factors
4. Generates shopping lists with product recommendations
5. Estimates costs with realistic ranges
Material Calculator Service - Calculate required materials for projects

Provides:
- Accurate material quantity calculations
- Shopping lists with real-time pricing
- Visual aids (layout diagrams, shopping list infographics)
- Budget-friendly and premium material options
- Waste factor calculations

MODERNIZATION: Integrated with unified prompt architecture
- Auto-detects project category (flooring/painting/tiling/etc)
- Budget-aware material selection (economical vs premium)
- Skill-aware installation tips (beginner friendly)
- Cost-conscious waste calculations
"""

import logging
import asyncio
from typing import Dict, Any, Optional, List, Union
from dataclasses import dataclass, asdict
from io import BytesIO
from PIL import Image
import google.generativeai as genai
from google import genai as genai_sdk
from google.genai import types
from config import settings
from adk_config import get_gemini_client
from services.image_generation_service import image_generation_service
from utils.json_parser import extract_json_from_response
from utils.gemini_generate_config import build_generate_config

# Import unified prompt architecture
from services.prompt_engine import select_prompter
from models.prompt_parameters import PromptParameters
from services.youtube_helper import add_material_calc_videos
from utils.json_parser import extract_json_from_response

# Opik observability
from services.opik_service import get_opik_service, track

logger = logging.getLogger(__name__)


# ============================================================================
# Data Classes for Type Safety
# ============================================================================

@dataclass
class ProjectContext:
    """Flexible project context that adapts to any project type"""
    project_type: str  # "interior_room", "exterior_stairs", "deck", "fence", "driveway", etc.
    detected_from_image: str  # What the AI detected in the image
    user_intent: str  # What the user wants to do (from description)
    relevant_measurements: Dict[str, Any]  # Flexible measurements based on project type
    confidence_score: float
    reference_objects: List[str]
    notes: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)


@dataclass
class RoomDimensions:
    """Validated room dimension data (legacy - kept for backward compatibility)"""
    length_ft: float
    width_ft: float
    height_ft: float
    length_m: float
    width_m: float
    height_m: float
    floor_sqft: float
    floor_sqm: float
    wall_total_sqft: float
    wall_total_sqm: float
    ceiling_sqft: float
    ceiling_sqm: float
    perimeter_ft: float
    confidence_score: float
    reference_objects: List[str]
    notes: str = ""


@dataclass
class MaterialItem:
    """Validated material calculation item"""
    material_name: str
    surfaces: List[str]
    total_area_sqft: float
    quantity_needed: float
    quantity_recommended: int
    unit: str
    waste_factor: float
    notes: str
    coverage_rate: Optional[float] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)


@dataclass
class ShoppingListItem:
    """Validated shopping list item"""
    category: str
    item: str
    quantity: Union[int, float]
    unit: str
    priority: str
    notes: str = ""
    estimated_price: Optional[float] = None
    product_recommendations: List[Dict[str, Any]] = None

    def __post_init__(self):
        if self.product_recommendations is None:
            self.product_recommendations = []

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)


# ============================================================================
# Material Calculation Standards (Industry-Standard Coverage & Waste Factors)
# ============================================================================

MATERIAL_STANDARDS = {
    "paint": {
        "coverage_sqft_per_gallon": 350,
        "waste_factor": 1.10,
        "typical_coats": 2,
        "unit": "gallons"
    },
    "primer": {
        "coverage_sqft_per_gallon": 375,
        "waste_factor": 1.10,
        "typical_coats": 1,
        "unit": "gallons"
    },
    "hardwood_flooring": {
        "coverage_sqft_per_box": 20,
        "waste_factor": 1.15,
        "unit": "boxes"
    },
    "laminate_flooring": {
        "coverage_sqft_per_box": 18,
        "waste_factor": 1.10,
        "unit": "boxes"
    },
    "vinyl_flooring": {
        "coverage_sqft_per_box": 24,
        "waste_factor": 1.10,
        "unit": "boxes"
    },
    "tile_floor": {
        "coverage_sqft_per_box": 12,
        "waste_factor": 1.20,
        "unit": "boxes"
    },
    "tile_wall": {
        "coverage_sqft_per_box": 10,
        "waste_factor": 1.15,
        "unit": "boxes"
    },
    "drywall": {
        "sqft_per_sheet": 32,  # 4x8 sheet
        "waste_factor": 1.15,
        "unit": "sheets"
    },
    "wallpaper": {
        "coverage_sqft_per_roll": 30,
        "waste_factor": 1.25,  # Higher for pattern matching
        "unit": "rolls"
    },
    "grout": {
        "coverage_sqft_per_lb": 50,  # Varies by joint width
        "waste_factor": 1.20,
        "unit": "lbs"
    },
    "thinset": {
        "coverage_sqft_per_bag": 95,  # 50lb bag
        "waste_factor": 1.15,
        "unit": "bags"
    },
    "baseboard": {
        "waste_factor": 1.15,
        "unit": "linear_ft"
    },
    "crown_molding": {
        "waste_factor": 1.20,  # Higher for corner cuts
        "unit": "linear_ft"
    }
}


# ============================================================================
# Validation Helpers
# ============================================================================

def validate_dict(data: Any, context: str = "data") -> Dict[str, Any]:
    """
    Validate that data is a dictionary. Returns empty dict if invalid.

    Args:
        data: Data to validate
        context: Context for logging

    Returns:
        Validated dictionary or empty dict
    """
    if not isinstance(data, dict):
        logger.warning(f"Invalid {context}: expected dict, got {type(data).__name__}")
        return {}
    return data


def validate_list(data: Any, context: str = "data") -> List[Any]:
    """
    Validate that data is a list. Returns empty list if invalid.

    Args:
        data: Data to validate
        context: Context for logging

    Returns:
        Validated list or empty list
    """
    if not isinstance(data, list):
        logger.warning(f"Invalid {context}: expected list, got {type(data).__name__}")
        return []
    return data


def safe_float(value: Any, default: float = 0.0, context: str = "value") -> float:
    """
    Safely convert value to float with fallback.

    Args:
        value: Value to convert
        default: Default value if conversion fails
        context: Context for logging

    Returns:
        Float value or default
    """
    try:
        return float(value)
    except (TypeError, ValueError):
        logger.warning(f"Could not convert {context} to float: {value}, using {default}")
        return default


def safe_int(value: Any, default: int = 0, context: str = "value") -> int:
    """
    Safely convert value to int with fallback.

    Args:
        value: Value to convert
        default: Default value if conversion fails
        context: Context for logging

    Returns:
        Int value or default
    """
    try:
        return int(value)
    except (TypeError, ValueError):
        logger.warning(f"Could not convert {context} to int: {value}, using {default}")
        return default


# ============================================================================
# Main Service Class
# ============================================================================

class MaterialCalculatorService:
    """
    Production-ready material calculator service.

    Handles ANY home improvement project with robust error handling,
    comprehensive validation, and graceful degradation.
    """

    def __init__(self):
        """Initialize the service with Gemini AI clients"""
        try:
            self.gemini_client = get_gemini_client()
            base_genai_sdk_client = genai_sdk.Client(api_key=settings.gemini_api_key)
            genai.configure(api_key=settings.gemini_api_key)
            self.model = genai.GenerativeModel('gemini-2.5-flash')
            
            # Wrap with Opik observability
            opik_service = get_opik_service()
            self.genai_sdk_client = opik_service.wrap_genai_client(
                base_genai_sdk_client,
                project_name="homerview-material-calculator"
            )
            
            logger.info("✅ Material Calculator Service initialized with Opik observability")
        except Exception as e:
            logger.error(f"Failed to initialize Material Calculator Service: {e}")
            raise
    
    @track
    async def analyze_room_only(
        self,
        image_bytes_list: List[bytes],
        project_description: str,
        room_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Step 1: Analyze room images for customer review.
        Does NOT perform material calculations - just returns dimension analysis.
        """
        logger.info(f"🔍 Analyzing room for review: '{project_description[:50]}...'")
        
        try:
            # Load images
            images: List[Image.Image] = []
            for idx, img_bytes in enumerate(image_bytes_list):
                try:
                    image = Image.open(BytesIO(img_bytes))
                    images.append(image)
                except Exception as e:
                    logger.error(f"Failed to load image {idx + 1}: {e}")
                    raise ValueError(f"Invalid image at index {idx}")

            # Detect project context first (helps avoid forcing exterior scenes into "room" dimensions)
            try:
                project_context = await self._detect_project_context(
                    images=images,
                    project_description=project_description,
                    room_name=room_name
                )
            except Exception as e:
                logger.warning(f"Project context detection failed during analyze step: {e}")
                project_context = self._get_fallback_project_context(project_description, room_name)

            project_type = project_context.get("project_type", "interior_room")
            is_interior = project_type in [
                "interior_room",
                "bathroom",
                "kitchen",
                "painting_only",
                "flooring_only",
            ]

            if is_interior:
                # Analyze room dimensions for interior projects
                room_analysis = await self._analyze_room_dimensions(
                    images=images,
                    project_description=project_description,
                    room_name=room_name
                )
            else:
                # Exterior/non-room projects: don't fabricate "room" dimensions.
                room_analysis = {
                    "room_dimensions": {
                        "length_ft": 0.0,
                        "width_ft": 0.0,
                        "height_ft": 0.0,
                        "length_m": 0.0,
                        "width_m": 0.0,
                        "height_m": 0.0,
                    },
                    "areas": {
                        "floor_sqft": 0.0,
                        "floor_sqm": 0.0,
                        "wall_total_sqft": 0.0,
                        "wall_total_sqm": 0.0,
                        "ceiling_sqft": 0.0,
                        "ceiling_sqm": 0.0,
                    },
                    "perimeter_ft": 0.0,
                    "confidence_score": 0.0,
                    "reference_objects": [],
                    "notes": "Image appears to depict an exterior/non-room scene; room dimensions are not applicable.",
                    "not_a_room": True,
                }

            # Return analysis for customer review
            return {
                "room_analysis": room_analysis,
                "project_context": project_context,
                "project_description": project_description,
                "room_name": room_name or "Room",
                "num_images": len(images),
            }

        except Exception as e:
            logger.error(f"Room analysis failed: {e}")
            raise

    @track
    async def calculate_from_analysis(
        self,
        room_analysis: Dict[str, Any],
        project_description: str,
        room_name: Optional[str] = None,
        project_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Step 2: Calculate materials from customer-reviewed analysis.
        Skips image analysis and uses provided room_analysis directly.
        Works with flexible project descriptions instead of fixed types.
        """
        logger.info(f"🧮 Calculating materials from reviewed analysis: '{project_description[:50]}...'")
        
        try:
            # Step 1: Calculate material quantities
            # Prefer context-aware calculation when project_context is provided (works for both interior and exterior).
            if project_context and isinstance(project_context, dict):
                material_calculations = await self._calculate_quantities_with_context(
                    project_context=project_context,
                    project_description=project_description
                )
            else:
                material_calculations = await self._calculate_quantities(
                    room_analysis=room_analysis,
                    project_description=project_description
                )
            
            # Step 2: Generate shopping list
            shopping_list = await self._generate_shopping_list(
                material_calculations=material_calculations,
                project_description=project_description,
                room_analysis=room_analysis
            )
            
            # Step 3: Estimate costs
            cost_estimate = await self._estimate_costs(
                shopping_list=shopping_list,
                project_description=project_description
            )
            
            # Build report
            report = {
                "room_analysis": room_analysis,
                "project_context": project_context,
                "material_calculations": material_calculations,
                "shopping_list": shopping_list,
                "cost_estimate": cost_estimate,
                "project_description": project_description,
                "room_name": room_name or "Room"
            }
            
            # Add YouTube tutorial videos
            try:
                project_type_str = project_context.get('project_type', 'renovation') if project_context else 'renovation'
                logger.info(f"🎥 Adding YouTube videos for {project_type_str}")
                report = await add_material_calc_videos(report, project_type_str)
            except Exception as e:
                logger.warning(f"Failed to add YouTube videos: {e}")
            
            logger.info(f"✅ Material calculation from reviewed data completed")
            return report
            
        except Exception as e:
            logger.error(f"Material calculation from analysis failed: {e}")
            raise

    async def calculate_materials(
        self,
        image_bytes_list: List[bytes],
        project_description: str,
        room_name: Optional[str] = None,
        include_visuals: bool = True,
        progress_callback: Optional[callable] = None
    ) -> Dict[str, Any]:
        """
        Calculate material quantities for ANY home improvement project.

        This is the main entry point for the material calculator workflow.
        It orchestrates all phases with comprehensive error handling.

        Args:
            image_bytes_list: List of 1-10 room photo bytes (more images = better accuracy)
            project_description: Natural language description (e.g., "paint walls and ceiling")
            room_name: Optional room name for context
            include_visuals: Whether to generate AI-powered visual aids

        Returns:
            Complete material calculation report with:
            - room_analysis: Comprehensive dimensional analysis
            - material_calculations: Precise quantity calculations
            - shopping_list: Detailed shopping list with recommendations
            - cost_estimate: Realistic cost estimates
            - visual_aids: AI-generated diagrams (if include_visuals=True)
            - warnings: List of any issues encountered
        """
        logger.info(f"📐 Starting material calculation")
        logger.info(f"   Project: '{project_description[:60]}...'")
        logger.info(f"   Images: {len(image_bytes_list)}")
        logger.info(f"   Room: {room_name or 'Not specified'}")

        warnings = []

        try:
            # ================================================================
            # PHASE 1: Image Loading & Validation
            # ================================================================
            logger.info("📸 Phase 1: Loading and validating images...")
            images = []

            for idx, img_bytes in enumerate(image_bytes_list):
                try:
                    image = Image.open(BytesIO(img_bytes))
                    images.append(image)
                    logger.info(f"  ✓ Image {idx + 1}/{len(image_bytes_list)}: {image.size} {image.format}")
                except Exception as e:
                    error_msg = f"Failed to load image {idx + 1}: {e}"
                    logger.error(f"  ✗ {error_msg}")
                    warnings.append(error_msg)
                    # Continue with other images rather than failing completely

            if not images:
                raise ValueError("No valid images could be loaded")

            logger.info(f"✅ Loaded {len(images)}/{len(image_bytes_list)} images successfully")

            # ================================================================
            # PHASE 2: Intelligent Project Context Detection (NEW)
            # ================================================================
            logger.info("🔍 Phase 2: Detecting project context...")
            try:
                project_context = await self._detect_project_context(
                    images=images,
                    project_description=project_description,
                    room_name=room_name
                )
                logger.info(f"✅ Project context detected: {project_context.get('project_type', 'unknown')}")
                logger.info(f"   Confidence: {project_context.get('confidence_score', 0):.0%}")
                # Emit progress
                if progress_callback:
                    await progress_callback({"phase": "project_context", "status": "complete", "data": project_context})
            except Exception as e:
                error_msg = f"Project context detection failed: {e}"
                logger.error(f"❌ {error_msg}", exc_info=True)
                warnings.append(error_msg)
                # Use fallback context
                project_context = self._get_fallback_project_context(project_description, room_name)
                logger.warning("⚠️  Using fallback project context")
                if progress_callback:
                    await progress_callback({"phase": "project_context", "status": "fallback", "data": project_context})

            # Also generate legacy room_analysis for backward compatibility
            # Skip for exterior projects that don't have traditional room dimensions
            project_type = project_context.get('project_type', 'interior_room')
            exterior_projects = ['exterior_stairs', 'deck', 'fence', 'driveway', 'patio', 'walkway', 'exterior_door', 'exterior_window']
            
            if project_type in exterior_projects:
                logger.info(f"⚠️  Skipping room dimension analysis for {project_type} (exterior project)")
                # Use project context measurements instead
                room_analysis = {
                    "room_dimensions": {
                        "length_ft": 0,
                        "width_ft": 0,
                        "height_ft": 0,
                        "length_m": 0,
                        "width_m": 0,
                        "height_m": 0
                    },
                    "areas": {
                        "floor_sqft": 0,
                        "floor_sqm": 0,
                        "wall_total_sqft": 0,
                        "wall_total_sqm": 0,
                        "ceiling_sqft": 0,
                        "ceiling_sqm": 0
                    },
                    "perimeter_ft": 0,
                    "confidence_score": project_context.get('confidence_score', 0.5),
                    "reference_objects": project_context.get('reference_objects', []),
                    "notes": f"Exterior project - measurements extracted from project context",
                    "project_type": project_type
                }
            else:
                # Traditional room dimension analysis for interior projects
                try:
                    room_analysis = await self._analyze_room_dimensions(
                        images=images,
                        project_description=project_description,
                        room_name=room_name
                    )
                except Exception as e:
                    logger.warning(f"Legacy room analysis failed: {e}")
                    room_analysis = self._get_fallback_room_analysis()

            # ================================================================
            # PHASE 3: Context-Aware Material Quantity Calculations (NEW)
            # ================================================================
            logger.info("🧮 Phase 3: Calculating material quantities with context...")
            try:
                material_calculations = await self._calculate_quantities_with_context(
                    project_context=project_context,
                    project_description=project_description
                )
                materials_count = len(material_calculations.get('materials', []))
                logger.info(f"✅ Calculated {materials_count} material(s)")
                if progress_callback:
                    await progress_callback({"phase": "material_calculations", "status": "complete", "data": material_calculations})
            except Exception as e:
                error_msg = f"Material calculation failed: {e}"
                logger.error(f"❌ {error_msg}", exc_info=True)
                warnings.append(error_msg)
                # Use fallback calculation
                material_calculations = self._get_fallback_material_calculations_with_context(
                    project_context.get('project_type', 'interior_room'),
                    project_context.get('measurements', {}),
                    project_description
                )
                logger.warning("⚠️  Using fallback material calculations")

            # ================================================================
            # PHASE 4: Shopping List Generation
            # ================================================================
            logger.info("🛒 Phase 4: Generating shopping list...")
            try:
                shopping_list = await self._generate_shopping_list(
                    material_calculations=material_calculations,
                    project_description=project_description,
                    room_analysis=room_analysis
                )
                logger.info(f"✅ Generated shopping list with {len(shopping_list)} items")
                if progress_callback:
                    await progress_callback({"phase": "shopping_list", "status": "complete", "data": shopping_list})
            except Exception as e:
                error_msg = f"Shopping list generation failed: {e}"
                logger.error(f"❌ {error_msg}", exc_info=True)
                warnings.append(error_msg)
                # Use fallback shopping list
                shopping_list = self._get_fallback_shopping_list(material_calculations)
                logger.warning("⚠️  Using fallback shopping list")

            # ================================================================
            # PHASE 5: Cost Estimation
            # ================================================================
            logger.info("💰 Phase 5: Estimating costs...")
            try:
                cost_estimate = await self._estimate_costs(
                    shopping_list=shopping_list,
                    project_description=project_description
                )
                logger.info(f"✅ Cost estimate complete")
                if progress_callback:
                    await progress_callback({"phase": "cost_estimate", "status": "complete", "data": cost_estimate})
            except Exception as e:
                error_msg = f"Cost estimation failed: {e}"
                logger.error(f"❌ {error_msg}", exc_info=True)
                warnings.append(error_msg)
                # Use fallback cost estimate
                cost_estimate = self._get_fallback_cost_estimate(shopping_list)
                logger.warning("⚠️  Using fallback cost estimate")

            # ================================================================
            # PHASE 5.5: Tiered Pricing (NEW - Cost Estimator Feature)
            # ================================================================
            logger.info("💰 Phase 5.5: Calculating tiered pricing...")
            try:
                tiered_pricing = await self._calculate_tiered_pricing(
                    shopping_list=shopping_list,
                    project_description=project_description,
                    location="Vancouver, BC"
                )
                logger.info(f"✅ Tiered pricing calculated")
                if progress_callback:
                    await progress_callback({"phase": "tiered_pricing", "status": "complete", "data": tiered_pricing})
            except Exception as e:
                error_msg = f"Tiered pricing calculation failed: {e}"
                logger.error(f"❌ {error_msg}", exc_info=True)
                warnings.append(error_msg)
                tiered_pricing = None

            # ================================================================
            # PHASE 5.6: Labor Cost Analysis (NEW - Cost Estimator Feature)
            # ================================================================
            logger.info("👷 Phase 5.6: Analyzing labor costs...")
            try:
                labor_costs = await self._analyze_labor_costs(
                    project_description=project_description,
                    material_calculations=material_calculations,
                    project_context=project_context
                )
                logger.info(f"✅ Labor costs analyzed")
                if progress_callback:
                    await progress_callback({"phase": "labor_costs", "status": "complete", "data": labor_costs})
            except Exception as e:
                error_msg = f"Labor cost analysis failed: {e}"
                logger.error(f"❌ {error_msg}", exc_info=True)
                warnings.append(error_msg)
                labor_costs = None

            # ================================================================
            # PHASE 5.7: Safety Hazard Detection (NEW - Cost Estimator Feature)
            # ================================================================
            logger.info("⚠️  Phase 5.7: Detecting safety hazards...")
            try:
                safety_observations = await self._detect_safety_hazards(
                    images=images,
                    project_description=project_description
                )
                logger.info(f"✅ Safety hazards checked")
                if progress_callback:
                    await progress_callback({"phase": "safety_observations", "status": "complete", "data": safety_observations})
            except Exception as e:
                error_msg = f"Safety hazard detection failed: {e}"
                logger.error(f"❌ {error_msg}", exc_info=True)
                warnings.append(error_msg)
                safety_observations = None

            # ================================================================
            # PHASE 5.8: Tool Requirements Analysis (NEW - Cost Estimator Feature)
            # ================================================================
            logger.info("🔧 Phase 5.8: Analyzing required tools...")
            try:
                tool_costs = await self._analyze_required_tools(
                    project_description=project_description,
                    material_calculations=material_calculations
                )
                logger.info(f"✅ Tool requirements analyzed")
                if progress_callback:
                    await progress_callback({"phase": "tool_costs", "status": "complete", "data": tool_costs})
            except Exception as e:
                error_msg = f"Tool analysis failed: {e}"
                logger.error(f"❌ {error_msg}", exc_info=True)
                warnings.append(error_msg)
                tool_costs = None

            # ================================================================
            # PHASE 5.9: Timeline Estimation (NEW - Cost Estimator Feature)
            # ================================================================
            if labor_costs:
                logger.info("⏱️ Phase 5.9: Estimating project timeline...")
                try:
                    timeline_estimate = await self._estimate_timeline(
                        project_description=project_description,
                        labor_costs=labor_costs
                    )
                    logger.info(f"✅ Timeline estimated")
                    if progress_callback:
                        await progress_callback({"phase": "timeline_estimate", "status": "complete", "data": timeline_estimate})
                except Exception as e:
                    error_msg = f"Timeline estimation failed: {e}"
                    logger.error(f"❌ {error_msg}", exc_info=True)
                    warnings.append(error_msg)
                    timeline_estimate = None
            else:
                timeline_estimate = None

            # ================================================================
            # Build Enhanced Report with New Features
            # ================================================================
            report = {
                "project_context": project_context,  # NEW: Intelligent project context
                "room_analysis": room_analysis,  # LEGACY: Kept for backward compatibility
                "material_calculations": material_calculations,
                "shopping_list": shopping_list,
                "cost_estimate": cost_estimate,
                "tiered_pricing": tiered_pricing,  # NEW: Budget/Mid/Premium pricing
                "labor_costs": labor_costs,  # NEW: DIY vs Professional
                "safety_observations": safety_observations,  # NEW: Safety hazards
                "tool_costs": tool_costs,  # NEW: Required tools
                "timeline_estimate": timeline_estimate,  # NEW: Project timeline
                "project_description": project_description,
                "room_name": room_name or "Room",
                "warnings": warnings if warnings else None
            }

            # ================================================================
            # PHASE 6: Visual Aids Generation (Optional)
            # ================================================================
            if include_visuals:
                logger.info("🎨 Phase 6: Generating AI-powered visual aids (with 60s timeout)...")
                try:
                    visual_aids = await asyncio.wait_for(
                        self._generate_visual_aids(
                            report=report,
                            image_bytes_list=image_bytes_list  # Pass all images for before/after selection
                        ),
                        timeout=60  # 60 second timeout for quality visual aids
                    )
                    report["visual_aids"] = visual_aids
                    logger.info(f"✅ Generated {len(visual_aids)} visual aids")
                    if progress_callback:
                        await progress_callback({"phase": "visual_aids", "status": "complete", "data": visual_aids})
                except asyncio.TimeoutError:
                    error_msg = "Visual aids generation timed out (60s limit)"
                    logger.warning(f"⏱️ {error_msg}")
                    warnings.append(error_msg)
                    report["visual_aids"] = {}
                except Exception as e:
                    error_msg = f"Visual aids generation failed: {e}"
                    logger.error(f"❌ {error_msg}", exc_info=True)
                    warnings.append(error_msg)
                    report["visual_aids"] = {}
                    logger.warning("⚠️  Continuing without visual aids")
                    if progress_callback:
                        await progress_callback({"phase": "visual_aids", "status": "error", "data": {}})

            logger.info(f"✅ Material calculation workflow completed successfully")
            if warnings:
                logger.warning(f"⚠️  Completed with {len(warnings)} warning(s)")

            # Add YouTube tutorial videos
            try:
                project_type_str = project_context.get('project_type', 'renovation')
                logger.info(f"🎥 Adding YouTube videos for {project_type_str}")
                report = await add_material_calc_videos(report, project_type_str)
            except Exception as e:
                logger.warning(f"Failed to add YouTube videos: {e}")

            # Emit final report
            if progress_callback:
                await progress_callback({"phase": "final_report", "status": "complete", "data": report})

            return report

        except Exception as e:
            logger.error(f"❌ Material calculation workflow failed: {str(e)}", exc_info=True)
            # Return partial results if possible
            return {
                "error": str(e),
                "warnings": warnings,
                "project_description": project_description,
                "room_name": room_name or "Room",
                "room_analysis": self._get_fallback_room_analysis(),
                "material_calculations": {"materials": [], "error": str(e)},
                "shopping_list": [],
                "cost_estimate": {"total_cost_range": {"min": 0, "max": 0}, "error": str(e)}
            }

    # ========================================================================
    # Fallback Helpers (Graceful Degradation)
    # ========================================================================

    def _get_fallback_room_analysis(self) -> Dict[str, Any]:
        """Return fallback room dimensions when analysis fails"""
        return {
            "room_dimensions": {
                "length_ft": 12.0,
                "width_ft": 10.0,
                "height_ft": 8.0,
                "length_m": 3.66,
                "width_m": 3.05,
                "height_m": 2.44
            },
            "areas": {
                "floor_sqft": 120.0,
                "floor_sqm": 11.15,
                "wall_total_sqft": 352.0,
                "wall_total_sqm": 32.70,
                "ceiling_sqft": 120.0,
                "ceiling_sqm": 11.15
            },
            "confidence_score": 0.3,
            "notes": "Using typical room dimensions (analysis failed)",
            "reference_objects": ["fallback"]
        }

    def _get_fallback_material_calculations(
        self,
        room_analysis: Dict[str, Any],
        project_description: str
    ) -> Dict[str, Any]:
        """Return fallback material calculations"""
        areas = validate_dict(room_analysis.get("areas", {}), "areas")
        total_area = safe_float(areas.get("floor_sqft", 120), context="floor_sqft")

        return {
            "materials": [{
                "material_name": "Materials",
                "surfaces": ["general"],
                "total_area_sqft": total_area,
                "quantity_needed": 1.0,
                "quantity_recommended": 1,
                "unit": "units",
                "waste_factor": 1.1,
                "notes": "Calculation failed - manual review required"
            }],
            "work_interpretation": project_description,
            "error": "AI calculation failed, using fallback"
        }

    def _get_fallback_shopping_list(
        self,
        material_calculations: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Return fallback shopping list"""
        materials = validate_list(material_calculations.get("materials", []), "materials")

        shopping_list = []
        for material in materials:
            if not isinstance(material, dict):
                continue

            shopping_list.append({
                "category": "Material",
                "item": material.get("material_name", "Material"),
                "quantity": material.get("quantity_recommended", 1),
                "unit": material.get("unit", "units"),
                "priority": "essential",
                "notes": material.get("notes", ""),
                "product_recommendations": []
            })

        return shopping_list

    def _get_fallback_cost_estimate(
        self,
        shopping_list: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Return fallback cost estimate"""
        return {
            "total_materials_cost": 0.0,
            "total_cost_range": {"min": 0.0, "max": 0.0},
            "notes": "Cost estimation failed - please get quotes from local suppliers",
            "error": "AI cost estimation unavailable"
        }

    # ========================================================================
    # Phase 0: Intelligent Project Context Detection (NEW)
    # ========================================================================

    async def _detect_project_context(
        self,
        images: List[Image.Image],
        project_description: str,
        room_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Intelligently detect project type and extract relevant measurements.
        Adapts to ANY project type (interior, exterior, construction, etc.)

        Args:
            images: List of PIL Image objects
            project_description: Natural language description of what user wants to do
            room_name: Optional context name

        Returns:
            Dictionary containing project context and relevant measurements
        """
        try:
            logger.info("🔍 Detecting project context from images...")

            # Build intelligent context detection prompt
            prompt = f"""You are an expert construction analyst. Analyze the provided image(s) to understand the project context.

**USER'S PROJECT DESCRIPTION**: {project_description}
**CONTEXT NAME**: {room_name or 'Not specified'}

**YOUR TASK**:
1. **Identify what's shown in the image**: Is this an interior room, exterior stairs, deck, fence, driveway, bathroom, kitchen, etc.?
2. **Determine the project type** based on BOTH the image AND the user's description (user's description takes priority for intent)
3. **Extract ONLY the measurements relevant to this specific project type**
4. **Provide confidence score** based on image quality and visibility

**PROJECT TYPE CATEGORIES**:
- **interior_room**: Bedroom, living room, office, etc. → Extract: length, width, height, floor area, wall area, ceiling area, perimeter
- **exterior_stairs**: Outdoor or indoor stairs → Extract: number_of_steps, step_width, step_rise, step_run, total_height, landing_size
- **deck**: Outdoor deck or patio → Extract: deck_length, deck_width, deck_height_from_ground, railing_length, post_count
- **fence**: Perimeter fencing → Extract: fence_length, fence_height, post_spacing, gate_count
- **bathroom**: Bathroom-specific → Extract: room dimensions + shower/tub dimensions, vanity size
- **kitchen**: Kitchen-specific → Extract: room dimensions + counter length, cabinet dimensions
- **driveway**: Driveway or parking area → Extract: length, width, area, thickness
- **flooring_only**: Just floor replacement → Extract: floor_length, floor_width, floor_area
- **painting_only**: Just painting → Extract: wall_area, ceiling_area
- **other**: Any other project → Extract: relevant dimensions you can identify

**MEASUREMENT EXTRACTION RULES**:
- Only extract measurements you can reasonably estimate from the image
- Use reference objects (doors, people, furniture) for scale
- For construction projects (stairs, decks), estimate typical residential dimensions if not clearly visible
- Provide measurements in BOTH imperial (ft, in) and metric (m, cm)
- Include confidence score (0.0-1.0) for each measurement
- If measurements aren't visible, use "null" and note in the description

**IMPORTANT**:
- The user's description indicates their INTENT - use it to determine project_type
- The image shows the CURRENT STATE - use it to extract measurements
- If there's a mismatch (e.g., user says "paint room" but image shows stairs), note it and prioritize user intent

Return ONLY valid JSON (no markdown, no code blocks):
{{
  "project_type": "exterior_stairs",
  "detected_from_image": "Exterior construction site showing wooden stairs being built with visible foundation work",
  "user_intent": "Build exterior stairs with concrete foundation and wooden steps",
  "measurements": {{
    "number_of_steps": 4,
    "step_width_ft": 3.0,
    "step_width_m": 0.91,
    "step_rise_in": 7.0,
    "step_rise_cm": 17.8,
    "step_run_in": 10.0,
    "step_run_cm": 25.4,
    "total_height_ft": 2.33,
    "total_height_m": 0.71,
    "landing_length_ft": 4.0,
    "landing_width_ft": 3.0,
    "foundation_area_sqft": 12.0,
    "measurement_confidence": 0.7
  }},
  "reference_objects": ["existing house siding", "construction materials", "ground level"],
  "confidence_score": 0.75,
  "notes": "Stairs appear to be in early construction phase. Estimated 4 steps based on visible height. Foundation area estimated at 3ft x 4ft."
}}

CRITICAL: Return ONLY the JSON object. No markdown, no explanations."""

            # Generate response with vision model
            response = await self.model.generate_content_async(
                [prompt] + images,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3,
                    max_output_tokens=8192,  # Increased for complex responses
                    candidate_count=1
                )
            )

            logger.info(f"🤖 Received project context response ({len(response.text)} chars)")

            # Parse response
            result = extract_json_from_response(response.text, fallback_schema=None)

            if not result or not isinstance(result, dict):
                logger.warning("Failed to parse project context, using fallback")
                return self._get_fallback_project_context(project_description, room_name)

            # Validate and structure the response
            project_context = {
                "project_type": result.get("project_type", "interior_room"),
                "detected_from_image": result.get("detected_from_image", "Unable to analyze image"),
                "user_intent": result.get("user_intent", project_description),
                "measurements": validate_dict(result.get("measurements", {}), "measurements"),
                "reference_objects": result.get("reference_objects", []),
                "confidence_score": safe_float(result.get("confidence_score", 0.5), 0.5, "confidence_score"),
                "notes": result.get("notes", "")
            }

            logger.info(f"✅ Project type detected: {project_context['project_type']}")
            return project_context

        except Exception as e:
            logger.error(f"Error detecting project context: {e}")
            return self._get_fallback_project_context(project_description, room_name)

    def _get_fallback_project_context(
        self,
        project_description: str,
        room_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """Return fallback project context when detection fails"""
        return {
            "project_type": "interior_room",  # Default assumption
            "detected_from_image": "Unable to analyze image",
            "user_intent": project_description,
            "measurements": {},
            "reference_objects": [],
            "confidence_score": 0.3,
            "notes": "Using fallback context due to analysis failure"
        }

    def _build_material_calculation_prompt(
        self,
        project_type: str,
        measurements: Dict[str, Any],
        project_description: str,
        user_intent: str
    ) -> str:
        """
        Build context-aware material calculation prompt based on project type.
        Adapts the prompt to include only relevant measurements and material types.
        """
        # Format measurements for display
        measurements_text = self._format_measurements_for_prompt(project_type, measurements)

        # Get relevant material standards for this project type
        material_standards_text = self._get_material_standards_for_project_type(project_type)

        prompt = f"""You are a professional construction estimator calculating material quantities for a home improvement project.

**PROJECT TYPE**: {project_type}
**USER'S INTENT**: {user_intent}
**PROJECT DESCRIPTION**: {project_description}

**AVAILABLE MEASUREMENTS**:
{measurements_text}

**YOUR TASK**:
1. Interpret the project description to determine what materials are needed
2. Calculate realistic quantities based on the project type and available measurements
3. For measurements not provided, estimate from typical standards for this project type
4. Provide both exact quantities needed and recommended purchase quantities (rounded up)

{material_standards_text}

**CALCULATION METHODOLOGY**:
1. Determine total area/length/volume to be covered for each material
2. Apply coverage rate: quantity_needed = (measurement × waste_factor) / coverage_rate
3. Round up to get recommended purchase quantity
4. Include detailed notes explaining the calculation and any assumptions

**IMPORTANT RULES**:
- Support ANY type of project (not limited to predefined categories)
- Handle multi-material projects (e.g., "paint walls and install tile floor")
- Be specific about which surfaces/components each material covers
- Always round UP purchase quantities (can't buy partial boxes/gallons/boards)
- Include helpful notes for each material explaining calculations and assumptions
- If measurements are missing, estimate from typical standards and note the assumption
- NEVER respond with explanatory text - ONLY return the JSON object

**REQUIRED OUTPUT FORMAT**:
You MUST return ONLY a valid JSON object with this exact structure:
{{
  "materials": [
    {{
      "material_name": "string (specific material with size/type)",
      "surfaces": ["string (what area this covers)"],
      "total_area_sqft": number (total area/length/volume to cover),
      "coverage_rate": number (coverage per unit),
      "quantity_needed": number (calculated exact quantity),
      "quantity_recommended": number (rounded up purchase quantity),
      "unit": "string (bags, linear feet, sqft, etc.)",
      "waste_factor": number (1.1 = 10% waste),
      "notes": "string (explain calculation with specific numbers)"
    }}
  ],
  "work_interpretation": "string (what project involves)"
}}

**EXAMPLE** (for exterior stairs with 4 steps, 3ft wide):
{{
  "materials": [
    {{
      "material_name": "Concrete Mix (80lb bags)",
      "surfaces": ["foundation"],
      "total_area_sqft": 12.0,
      "coverage_rate": 0.6,
      "quantity_needed": 22.0,
      "quantity_recommended": 25,
      "unit": "bags",
      "waste_factor": 1.1,
      "notes": "Foundation 3ft×4ft×6in = 6 cubic ft. 6÷0.6×1.1 = 22 bags, rounded to 25"
    }},
    {{
      "material_name": "Pressure-Treated 2×12 Lumber (Stringers)",
      "surfaces": ["structure"],
      "total_area_sqft": 0,
      "coverage_rate": 1.0,
      "quantity_needed": 36.0,
      "quantity_recommended": 40,
      "unit": "linear feet",
      "waste_factor": 1.2,
      "notes": "3 stringers × 10ft each × 1.2 waste = 36 linear feet, rounded to 40"
    }}
  ],
  "work_interpretation": "Building 4-step exterior stairs with concrete foundation and wooden structure"
}}

CRITICAL: Return ONLY the JSON object shown above. NO explanatory text. NO apologies. NO questions. JUST THE JSON."""

        return prompt

    def _format_measurements_for_prompt(
        self,
        project_type: str,
        measurements: Dict[str, Any]
    ) -> str:
        """Format measurements in a readable way for the AI prompt"""
        if not measurements:
            return "No measurements available - please estimate from typical standards"

        lines = []
        for key, value in measurements.items():
            if value is not None and key != "measurement_confidence":
                lines.append(f"- {key.replace('_', ' ').title()}: {value}")

        return "\n".join(lines) if lines else "No measurements available"

    def _get_material_standards_for_project_type(self, project_type: str) -> str:
        """Get relevant material standards based on project type"""

        # Common standards for all projects
        common = """**COMMON MATERIAL STANDARDS**:
- **Fasteners (screws/nails)**: 1 lb per 100 sqft, 25% waste
- **Adhesives**: Follow manufacturer coverage rates, 15% waste"""

        if project_type in ["exterior_stairs", "deck", "fence"]:
            return f"""{common}

**CONSTRUCTION/EXTERIOR STANDARDS**:
- **Concrete (80lb bags)**: 0.6 cubic ft per bag, 10% waste
  * Calculate volume in cubic feet, convert to bags
  * Typical foundation: 4-6 inches thick
- **Lumber (2×4, 2×6, 2×8, 2×10, 2×12)**: Sold by linear foot, 20% waste for cuts
  * Stair stringers: 2×12, typically 3 stringers per 3-4ft width
  * Treads: 2×10 or 2×12, one per step
  * Risers: 2×6 or 2×8, one per step
  * Deck boards: 2×6, calculate from deck area
  * Fence pickets: Calculate from fence length and spacing
- **Pressure-treated lumber**: Same as regular lumber, for outdoor use
- **Deck boards**: 16 sqft per board (typical 12ft × 6"), 15% waste
- **Rebar**: #4 rebar, 2ft grid spacing for slabs/foundations
- **Gravel base**: 4" depth typical, 1.5 tons per cubic yard
- **Concrete forms**: 2×6 or 2×8 lumber, calculate perimeter"""

        elif project_type in ["interior_room", "bathroom", "kitchen", "painting_only"]:
            return f"""{common}

**INTERIOR FINISH STANDARDS**:
- **Paint**: 350 sqft/gallon, 2 coats typical, 10% waste
- **Primer**: 375 sqft/gallon, 1 coat, 10% waste
- **Drywall**: 32 sqft/sheet (4'×8'), 15% waste
- **Wallpaper**: 30 sqft/roll, 25% waste (pattern matching)
- **Baseboard/Trim**: Use perimeter, 15% waste
- **Crown molding**: Use perimeter, 20% waste (corner cuts)"""

        elif project_type in ["flooring_only", "interior_room", "bathroom", "kitchen"]:
            return f"""{common}

**FLOORING STANDARDS**:
- **Hardwood flooring**: 20 sqft/box, 15% waste
- **Laminate flooring**: 18 sqft/box, 10% waste
- **Vinyl flooring**: 24 sqft/box, 10% waste
- **Floor tile**: 12 sqft/box, 20% waste (cuts + breakage)
- **Wall tile**: 10 sqft/box, 15% waste
- **Grout**: 50 sqft/lb (varies by joint width), 20% waste
- **Thinset/Mortar**: 95 sqft/50lb bag, 15% waste"""

        else:
            return f"""{common}

**GENERAL STANDARDS** (adapt to your specific project):
- Estimate material coverage rates from manufacturer specifications
- Apply appropriate waste factors (10-25% depending on material)
- Round up to purchasable quantities"""

    def _get_fallback_material_calculations_with_context(
        self,
        project_type: str,
        measurements: Dict[str, Any],
        project_description: str
    ) -> Dict[str, Any]:
        """Return fallback material calculations when AI parsing fails"""
        return {
            "materials": [
                {
                    "material_name": "Materials",
                    "surfaces": ["general"],
                    "total_area_sqft": 0.0,
                    "quantity_needed": 1.0,
                    "quantity_recommended": 1,
                    "unit": "units",
                    "waste_factor": 1.1,
                    "notes": f"AI parsing failed for {project_type} project - manual review required"
                }
            ],
            "work_interpretation": project_description,
            "error": "Response parsing failed - using fallback"
        }

    # ========================================================================
    # Phase 1: Room Dimensional Analysis (LEGACY - kept for compatibility)
    # ========================================================================

    async def _analyze_room_dimensions(
        self,
        images: List[Image.Image],
        project_description: str,
        room_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analyze room dimensions from multiple images using AI vision.

        Uses Gemini's multimodal capabilities to extract comprehensive
        dimensional data from 1-10 images with cross-validation.

        Args:
            images: List of PIL Image objects
            project_description: User's project description for context
            room_name: Optional room name

        Returns:
            Comprehensive room analysis with dimensions, areas, and confidence scores
        """
        logger.info(f"📏 Analyzing room dimensions from {len(images)} image(s)...")

        try:
            # Build comprehensive prompt for dimensional analysis
            prompt = f"""You are a professional construction estimator analyzing room images to extract precise dimensions.

**PROJECT CONTEXT**: {project_description}
**NUMBER OF IMAGES**: {len(images)} (analyze ALL images for best accuracy)

**YOUR TASK**: Extract comprehensive room dimensions using reference objects and spatial analysis.

**REFERENCE OBJECTS FOR SCALE**:
- Standard interior door: 80" (6.67 ft) tall × 36" (3 ft) wide
- Standard window: 60" (5 ft) tall × 36" (3 ft) wide
- Ceiling height: typically 8-10 ft (residential)
- Floor tiles: 12"×12" or 18"×18" common
- Baseboards: 3-4" tall
- Light switches/outlets: 48" from floor (switches), 12" from floor (outlets)
- Kitchen counters: 36" tall
- Standard bathtub: 60" long × 30" wide

**ANALYSIS METHODOLOGY**:
1. Identify visible reference objects in the images
2. Use proportional scaling to estimate room dimensions
3. Cross-validate measurements across multiple images if available
4. Calculate all surface areas (floor, walls, ceiling)
5. Provide confidence score based on visibility and reference objects found

**CALCULATIONS REQUIRED**:
- Room length, width, height (in feet AND meters)
- Floor area (sqft AND sqm)
- Total wall area (sqft AND sqm) = perimeter × height
- Ceiling area (sqft AND sqm)
- Perimeter (feet)

**CONFIDENCE SCORING**:
- 0.9-1.0: Multiple clear reference objects visible, good lighting
- 0.7-0.8: Some reference objects visible, reasonable estimate
- 0.5-0.6: Limited references, using typical room sizes
- 0.3-0.4: Poor visibility, using standard fallback dimensions

Return ONLY valid JSON (no markdown, no code blocks, no extra text):
{{
  "room_dimensions": {{
    "length_ft": 15.0,
    "width_ft": 12.0,
    "height_ft": 9.0,
    "length_m": 4.57,
    "width_m": 3.66,
    "height_m": 2.74
  }},
  "areas": {{
    "floor_sqft": 180.0,
    "floor_sqm": 16.72,
    "wall_total_sqft": 486.0,
    "wall_total_sqm": 45.15,
    "ceiling_sqft": 180.0,
    "ceiling_sqm": 16.72
  }},
  "perimeter_ft": 54.0,
  "confidence_score": 0.75,
  "reference_objects": ["door", "window"],
  "notes": "Estimated from visible door (80 inches tall) and window proportions. Good lighting and clear view of room."
}}

CRITICAL: Return ONLY the JSON object. Do not include markdown code blocks, explanations, or any other text."""

            # Send prompt + ALL images to Gemini
            content_parts = [prompt] + images

            logger.debug(f"Sending {len(images)} images to Gemini for analysis...")

            response = await self.model.generate_content_async(
                content_parts,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.2,  # Low temperature for factual analysis
                    max_output_tokens=8192,  # Increased to prevent truncation
                    candidate_count=1
                )
            )

            logger.info(f"🤖 Received Gemini response ({len(response.text)} chars)")
            
            # Log first 500 chars for debugging if response seems short or problematic
            if len(response.text) < 1000:
                logger.warning(f"Short response detected. First 500 chars: {response.text[:500]}")

            # Parse response with robust error handling
            result = self._parse_room_analysis_response(response.text)
            
            # Log parsed result for debugging
            if result and isinstance(result, dict):
                has_dims = "room_dimensions" in result
                logger.debug(f"Parsed result has room_dimensions: {has_dims}")
                if has_dims:
                    dims = result.get("room_dimensions", {})
                    logger.debug(f"  Dimensions keys: {list(dims.keys()) if isinstance(dims, dict) else 'NOT A DICT'}")

            # Validate and enrich the result
            result = self._validate_room_analysis(result)

            areas = validate_dict(result.get("areas", {}), "areas")
            floor_sqft = safe_float(areas.get("floor_sqft", 0), context="floor_sqft")
            confidence = safe_float(result.get("confidence_score", 0), context="confidence_score")

            logger.info(f"✅ Room analysis complete:")
            logger.info(f"   Floor area: {floor_sqft:.1f} sqft")
            logger.info(f"   Confidence: {confidence:.0%}")
            logger.info(f"   References: {result.get('reference_objects', [])}")

            return result

        except Exception as e:
            logger.error(f"Room dimension analysis failed: {str(e)}", exc_info=True)
            raise  # Let the caller handle with fallback

    def _parse_room_analysis_response(self, response_text: str) -> Dict[str, Any]:
        """
        Parse room analysis response with multiple fallback strategies.

        Args:
            response_text: Raw text from Gemini

        Returns:
            Parsed dictionary with room analysis data
        """
        logger.debug(f"Parsing room analysis response ({len(response_text)} chars)")

        # Strategy 1: Try extract_json_from_response (handles markdown, etc.)
        result = extract_json_from_response(response_text, fallback_schema=None)

        if result and isinstance(result, dict):
            logger.debug("✓ Parsed using extract_json_from_response")
            # Validate structure has expected keys
            if "room_dimensions" in result or "areas" in result:
                return result
            else:
                logger.warning(f"Parsed JSON lacks expected keys. Keys present: {list(result.keys())}")

        # Strategy 2: Manual JSON extraction
        import json
        import re

        # Remove markdown code blocks
        cleaned = response_text.replace("```json", "").replace("```", "").strip()

        # Try direct parse
        try:
            result = json.loads(cleaned)
            if isinstance(result, dict):
                logger.debug("✓ Parsed using direct JSON.loads")
                return result
        except json.JSONDecodeError as e:
            logger.debug(f"Direct JSON parse failed: {e}")

        # Strategy 3: Find JSON object in text
        json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', cleaned, re.DOTALL)
        if json_match:
            try:
                result = json.loads(json_match.group(0))
                if isinstance(result, dict):
                    logger.debug("✓ Parsed using regex extraction")
                    return result
            except json.JSONDecodeError:
                pass

        # All strategies failed
        logger.warning(f"All parsing strategies failed. Response preview: {response_text[:500]}")
        return self._get_fallback_room_analysis()

    def _validate_room_analysis(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate and enrich room analysis data.

        Ensures all required fields are present and values are reasonable.
        Adds missing metric/imperial conversions.

        Args:
            data: Raw room analysis data

        Returns:
            Validated and enriched room analysis
        """
        logger.debug("Validating room analysis data...")

        # Validate top-level structure
        data = validate_dict(data, "room_analysis")

        # Extract and validate room dimensions
        room_dims = validate_dict(data.get("room_dimensions", {}), "room_dimensions")

        notes_raw = data.get("notes", "")
        notes_text = notes_raw.lower() if isinstance(notes_raw, str) else ""
        confidence_raw = data.get("confidence_score", 0.5)
        confidence = safe_float(confidence_raw, 0.5, "confidence_score")
        confidence = max(0.0, min(1.0, confidence))  # Clamp to [0, 1]

        # Detect non-room/exterior responses (avoid fabricating room dimensions)
        raw_len = room_dims.get("length_ft")
        raw_wid = room_dims.get("width_ft")
        raw_hgt = room_dims.get("height_ft")
        zeroish_dims = (raw_len in [0, 0.0, "0", "0.0", None]) and (raw_wid in [0, 0.0, "0", "0.0", None]) and (raw_hgt in [0, 0.0, "0", "0.0", None])
        notes_indicate_non_room = any(
            phrase in notes_text
            for phrase in [
                "exterior",
                "not an interior",
                "not an interior room",
                "not a room",
                "construction site",
            ]
        )
        is_non_room = bool(data.get("not_a_room")) or (notes_indicate_non_room and confidence <= 0.05 and zeroish_dims)

        if is_non_room:
            ref_objects = data.get("reference_objects", [])
            if not isinstance(ref_objects, list):
                ref_objects = []

            return {
                "room_dimensions": {
                    "length_ft": 0.0,
                    "width_ft": 0.0,
                    "height_ft": 0.0,
                    "length_m": 0.0,
                    "width_m": 0.0,
                    "height_m": 0.0,
                },
                "areas": {
                    "floor_sqft": 0.0,
                    "floor_sqm": 0.0,
                    "wall_total_sqft": 0.0,
                    "wall_total_sqm": 0.0,
                    "ceiling_sqft": 0.0,
                    "ceiling_sqm": 0.0,
                },
                "perimeter_ft": 0.0,
                "confidence_score": round(confidence, 2),
                "reference_objects": ref_objects,
                "notes": notes_raw if isinstance(notes_raw, str) and notes_raw else "Image appears to depict an exterior/non-room scene; room dimensions are not applicable.",
                "not_a_room": True,
            }

        # Get dimensions with fallbacks
        length_ft = safe_float(room_dims.get("length_ft", 12.0), 12.0, "length_ft")
        width_ft = safe_float(room_dims.get("width_ft", 10.0), 10.0, "width_ft")
        height_ft = safe_float(room_dims.get("height_ft", 8.0), 8.0, "height_ft")

        # Validate ranges (sanity checks)
        if not (5.0 <= length_ft <= 50.0):
            logger.warning(f"Length {length_ft} ft seems unrealistic, capping")
            length_ft = max(5.0, min(50.0, length_ft))

        if not (5.0 <= width_ft <= 50.0):
            logger.warning(f"Width {width_ft} ft seems unrealistic, capping")
            width_ft = max(5.0, min(50.0, width_ft))

        if not (7.0 <= height_ft <= 20.0):
            logger.warning(f"Height {height_ft} ft seems unrealistic, capping")
            height_ft = max(7.0, min(20.0, height_ft))

        # Calculate metric equivalents if missing
        length_m = safe_float(room_dims.get("length_m", length_ft * 0.3048), context="length_m")
        width_m = safe_float(room_dims.get("width_m", width_ft * 0.3048), context="width_m")
        height_m = safe_float(room_dims.get("height_m", height_ft * 0.3048), context="height_m")

        # Build validated room_dimensions
        validated_dims = {
            "length_ft": round(length_ft, 2),
            "width_ft": round(width_ft, 2),
            "height_ft": round(height_ft, 2),
            "length_m": round(length_m, 2),
            "width_m": round(width_m, 2),
            "height_m": round(height_m, 2)
        }

        # Calculate areas
        floor_sqft = length_ft * width_ft
        floor_sqm = length_m * width_m
        perimeter_ft = 2 * (length_ft + width_ft)
        wall_total_sqft = perimeter_ft * height_ft
        wall_total_sqm = wall_total_sqft * 0.0929
        ceiling_sqft = floor_sqft
        ceiling_sqm = floor_sqm

        validated_areas = {
            "floor_sqft": round(floor_sqft, 2),
            "floor_sqm": round(floor_sqm, 2),
            "wall_total_sqft": round(wall_total_sqft, 2),
            "wall_total_sqm": round(wall_total_sqm, 2),
            "ceiling_sqft": round(ceiling_sqft, 2),
            "ceiling_sqm": round(ceiling_sqm, 2)
        }

        # Validate reference objects
        ref_objects = data.get("reference_objects", [])
        if not isinstance(ref_objects, list):
            ref_objects = []

        # Build validated result
        validated = {
            "room_dimensions": validated_dims,
            "areas": validated_areas,
            "perimeter_ft": round(perimeter_ft, 2),
            "confidence_score": round(confidence, 2),
            "reference_objects": ref_objects,
            "notes": data.get("notes", "Room analysis completed")
        }

        logger.debug(f"✓ Validation complete: {floor_sqft:.1f} sqft, confidence {confidence:.0%}")

        return validated

    # ========================================================================
    # Phase 2: Material Quantity Calculations
    # ========================================================================

    async def _calculate_quantities_with_context(
        self,
        project_context: Dict[str, Any],
        project_description: str
    ) -> Dict[str, Any]:
        """
        Calculate material quantities using intelligent project context.
        Adapts to ANY project type (interior, exterior, construction, etc.)

        Args:
            project_context: Project context with type and relevant measurements
            project_description: Natural language project description

        Returns:
            Material calculations with detailed quantities and recommendations
        """
        logger.info(f"🧮 Calculating material quantities with context...")
        logger.info(f"   Project Type: {project_context.get('project_type', 'unknown')}")
        logger.info(f"   Description: '{project_description[:60]}...'")

        # Extract project type and measurements
        project_type = project_context.get("project_type", "interior_room")
        measurements = validate_dict(project_context.get("measurements", {}), "measurements")

        # Build context-aware prompt based on project type
        prompt = self._build_material_calculation_prompt(
            project_type=project_type,
            measurements=measurements,
            project_description=project_description,
            user_intent=project_context.get("user_intent", project_description)
        )

        try:
            # Generate material calculations with strict JSON mode
            response = await self.model.generate_content_async(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.1,  # Very low temperature for consistent JSON formatting
                    max_output_tokens=8192,  # Increased for complex projects
                    candidate_count=1,
                    response_mime_type="application/json"  # Force JSON response
                )
            )

            logger.info(f"🤖 Received material calculation response ({len(response.text)} chars)")

            # Parse and validate response
            result = self._parse_material_calculation_response(
                response.text,
                project_type,
                measurements,
                project_description
            )

            # Validate materials list
            result = self._validate_material_calculations(result)

            materials_count = len(result.get('materials', []))
            logger.info(f"✅ Calculated {materials_count} material(s)")

            return result

        except Exception as e:
            logger.error(f"Error calculating quantities: {e}")
            return self._get_fallback_material_calculations_with_context(
                project_type, measurements, project_description
            )

    async def _calculate_quantities(
        self,
        room_analysis: Dict[str, Any],
        project_description: str
    ) -> Dict[str, Any]:
        """
        Calculate precise material quantities using AI interpretation.
        LEGACY METHOD - Use _calculate_quantities_with_context for new code.

        This method uses Gemini to:
        1. Interpret the natural language project description
        2. Determine which materials are needed
        3. Calculate quantities using industry-standard formulas
        4. Apply appropriate waste factors

        Args:
            room_analysis: Validated room analysis with dimensions and areas
            project_description: Natural language project description

        Returns:
            Material calculations with detailed quantities and recommendations
        """
        logger.info(f"🧮 Calculating material quantities (legacy method)...")
        logger.info(f"   Project: '{project_description[:60]}...'")

        # Extract areas with validation
        areas = validate_dict(room_analysis.get("areas", {}), "areas")
        floor_sqft = safe_float(areas.get("floor_sqft", 120), context="floor_sqft")
        wall_sqft = safe_float(areas.get("wall_total_sqft", 352), context="wall_sqft")
        ceiling_sqft = safe_float(areas.get("ceiling_sqft", 120), context="ceiling_sqft")

        logger.info(f"   Areas: Floor={floor_sqft:.1f}, Walls={wall_sqft:.1f}, Ceiling={ceiling_sqft:.1f} sqft")

        # Build comprehensive prompt
        prompt = f"""You are a professional construction estimator calculating material quantities for ANY home improvement or construction project.

**PROJECT DESCRIPTION**: {project_description}

**AVAILABLE MEASUREMENTS** (may not apply to all projects):
- Floor area: {floor_sqft:.1f} sq ft
- Total wall area: {wall_sqft:.1f} sq ft
- Ceiling area: {ceiling_sqft:.1f} sq ft

**YOUR TASK**:
1. Interpret the project description to determine what materials are needed
2. Calculate realistic quantities based on the project type
3. For construction projects (stairs, decks, etc.), estimate dimensions from typical standards
4. Provide both exact quantities needed and recommended purchase quantities (rounded up)

**MATERIAL COVERAGE RATES & STANDARDS**:

**INTERIOR PROJECTS**:
- **Paint**: 350 sqft/gallon, 2 coats typical, 10% waste
- **Primer**: 375 sqft/gallon, 1 coat, 10% waste
- **Hardwood flooring**: 20 sqft/box, 15% waste
- **Laminate flooring**: 18 sqft/box, 10% waste
- **Vinyl flooring**: 24 sqft/box, 10% waste
- **Floor tile**: 12 sqft/box, 20% waste
- **Wall tile**: 10 sqft/box, 15% waste
- **Drywall**: 32 sqft/sheet (4'×8'), 15% waste
- **Wallpaper**: 30 sqft/roll, 25% waste
- **Grout**: 50 sqft/lb, 20% waste
- **Thinset/Mortar**: 95 sqft/50lb bag, 15% waste
- **Baseboard/Trim**: Use perimeter, 15% waste
- **Crown molding**: Use perimeter, 20% waste

**EXTERIOR/CONSTRUCTION PROJECTS**:
- **Concrete (80lb bags)**: 0.6 cubic ft per bag, 10% waste
  * Typical stair: 3-5 steps, each ~3ft wide × 1ft deep × 6" thick
  * Foundation: Calculate volume in cubic feet, convert to bags
- **Lumber (2×6, 2×10, 2×12)**: Sold by linear foot, 20% waste for cuts
  * Stair stringers: 2×12, typically 3 stringers per 3ft width
  * Treads: 2×10 or 2×12, one per step
  * Risers: 2×6 or 2×8, one per step
- **Deck boards**: 16 sqft per board (typical 12ft × 6"), 15% waste
- **Pressure-treated lumber**: Same as regular lumber, for outdoor use
- **Screws/Nails**: 1 lb per 100 sqft, 25% extra
- **Concrete forms**: 2×6 or 2×8 lumber, calculate perimeter
- **Rebar**: #4 rebar, 2ft grid spacing for slabs/foundations
- **Gravel base**: 4" depth typical, 1.5 tons per cubic yard

**CALCULATION METHODOLOGY**:
1. Interpret project type (interior finish vs. exterior construction)
2. For construction projects, estimate typical dimensions if not provided
3. Calculate material quantities using appropriate formulas
4. Apply waste factors
5. Round up to purchasable quantities
6. Provide clear notes explaining assumptions

**IMPORTANT RULES**:
- Support ANY project type (interior, exterior, construction, finish work)
- For construction projects without room dimensions, estimate from typical standards
- Make reasonable assumptions and document them in notes
- Always round UP purchase quantities
- Be specific about material types and sizes
- Include helpful calculation notes

**EXAMPLE FOR CONSTRUCTION PROJECT**:
If project is "build exterior stairs", estimate:
- Number of steps (typically 3-5 for residential)
- Width (typically 3-4 feet)
- Calculate concrete for foundation
- Calculate lumber for stringers, treads, risers
- Include fasteners and finishing materials

Return ONLY valid JSON (no markdown, no code blocks, no explanations):
{{
  "materials": [
    {{
      "material_name": "Concrete Mix (80lb bags)",
      "surfaces": ["foundation"],
      "total_area_sqft": 12.0,
      "coverage_rate": 0.6,
      "quantity_needed": 22.0,
      "quantity_recommended": 25,
      "unit": "bags",
      "waste_factor": 1.1,
      "notes": "Foundation 3ft×4ft×6in = 6 cubic ft. 6÷0.6×1.1 = 22 bags, rounded to 25"
    }},
    {{
      "material_name": "Pressure-Treated 2×12 Lumber (Stringers)",
      "surfaces": ["structure"],
      "total_area_sqft": 0,
      "coverage_rate": 1.0,
      "quantity_needed": 36.0,
      "quantity_recommended": 45,
      "unit": "linear feet",
      "waste_factor": 1.2,
      "notes": "3 stringers × 10ft each × 1.2 waste = 36 linear feet, rounded to 45"
    }}
  ],
  "work_interpretation": "Building exterior stairs with concrete foundation and wooden steps"
}}

CRITICAL: Return ONLY the JSON object. Do not include any other text."""

        try:
            response = await self.model.generate_content_async(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.2,  # Low temperature for precise calculations
                    max_output_tokens=4096,  # Increased for complex construction projects
                    candidate_count=1
                )
            )

            logger.info(f"🤖 Received material calculation response ({len(response.text)} chars)")

            # Parse and validate response
            result = self._parse_material_calculation_response(response.text, floor_sqft, wall_sqft, ceiling_sqft, project_description)

            # Validate materials list
            result = self._validate_material_calculations(result)

            materials_count = len(result.get('materials', []))
            logger.info(f"✅ Calculated {materials_count} material(s)")

            # Log summary
            for idx, material in enumerate(result.get('materials', [])[:3]):  # Log first 3
                if isinstance(material, dict):
                    name = material.get('material_name', 'Unknown')
                    qty = material.get('quantity_recommended', 0)
                    unit = material.get('unit', 'units')
                    logger.info(f"   {idx+1}. {name}: {qty} {unit}")

            return result

        except Exception as e:
            logger.error(f"Material calculation failed: {str(e)}", exc_info=True)
            raise  # Let caller handle with fallback

    def _parse_material_calculation_response(
        self,
        response_text: str,
        project_type_or_floor: Union[str, float],  # Can be project_type (str) or floor_sqft (float) for backward compat
        measurements_or_wall: Union[Dict, float],  # Can be measurements (dict) or wall_sqft (float)
        project_description_or_ceiling: Union[str, float],  # Can be project_description (str) or ceiling_sqft (float)
        project_description: Optional[str] = None  # For backward compatibility
    ) -> Dict[str, Any]:
        """
        Parse material calculation response with fallback strategies.
        Supports both new context-aware and legacy signatures.

        New signature:
            response_text, project_type, measurements, project_description

        Legacy signature:
            response_text, floor_sqft, wall_sqft, ceiling_sqft, project_description

        Returns:
            Parsed material calculations
        """
        logger.debug(f"Parsing material calculation response ({len(response_text)} chars)")

        # Detect which signature is being used
        if isinstance(project_type_or_floor, str):
            # New context-aware signature
            project_type = project_type_or_floor
            measurements = measurements_or_wall if isinstance(measurements_or_wall, dict) else {}
            desc = project_description_or_ceiling if isinstance(project_description_or_ceiling, str) else project_description
            # Extract dimensions from measurements for fallback
            floor_sqft = measurements.get("floor_sqft", measurements.get("area", 0.0))
            wall_sqft = measurements.get("wall_sqft", 0.0)
            ceiling_sqft = measurements.get("ceiling_sqft", 0.0)
        else:
            # Legacy signature
            floor_sqft = project_type_or_floor
            wall_sqft = measurements_or_wall if isinstance(measurements_or_wall, (int, float)) else 0.0
            ceiling_sqft = project_description_or_ceiling if isinstance(project_description_or_ceiling, (int, float)) else 0.0
            desc = project_description if project_description else ""
            project_type = "interior_room"
            measurements = {
                "floor_sqft": floor_sqft,
                "wall_sqft": wall_sqft,
                "ceiling_sqft": ceiling_sqft
            }

        # Try extract_json_from_response first
        result = extract_json_from_response(response_text, fallback_schema=None)

        if result and isinstance(result, dict) and 'materials' in result:
            logger.debug("✓ Parsed using extract_json_from_response")
            return result

        # Manual parsing fallback
        import json
        import re

        cleaned = response_text.replace("```json", "").replace("```", "").strip()

        try:
            result = json.loads(cleaned)
            if isinstance(result, dict):
                logger.debug("✓ Parsed using direct JSON.loads")
                return result
        except json.JSONDecodeError:
            pass

        # Try regex extraction
        json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', cleaned, re.DOTALL)
        if json_match:
            try:
                result = json.loads(json_match.group(0))
                if isinstance(result, dict):
                    logger.debug("✓ Parsed using regex extraction")
                    return result
            except json.JSONDecodeError:
                pass

        # All parsing failed - use fallback
        logger.warning(f"All parsing strategies failed. Using fallback calculation.")
        return {
            "materials": [{
                "material_name": "Materials",
                "surfaces": ["general"],
                "total_area_sqft": floor_sqft + wall_sqft + ceiling_sqft,
                "quantity_needed": 1.0,
                "quantity_recommended": 1,
                "unit": "units",
                "waste_factor": 1.1,
                "notes": "AI parsing failed - manual review required"
            }],
            "work_interpretation": project_description,
            "error": "Response parsing failed"
        }

    def _validate_material_calculations(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate and clean material calculation data.

        Ensures all materials are properly structured dictionaries with required fields.
        Filters out invalid entries and provides fallbacks.

        Args:
            data: Raw material calculation data

        Returns:
            Validated material calculations
        """
        logger.debug("Validating material calculations...")

        # Validate top-level structure
        data = validate_dict(data, "material_calculations")

        # Extract materials list
        materials_raw = data.get("materials", [])

        # Handle case where AI returns a list directly instead of wrapped in dict
        if not isinstance(materials_raw, list):
            logger.warning(f"Materials is not a list: {type(materials_raw).__name__}")
            materials_raw = []

        # Validate each material
        validated_materials = []

        for idx, material in enumerate(materials_raw):
            # Skip non-dictionary items
            if not isinstance(material, dict):
                logger.warning(f"Skipping material {idx}: not a dictionary ({type(material).__name__})")
                continue

            # Extract and validate fields
            material_name = material.get("material_name", f"Material {idx+1}")
            if not isinstance(material_name, str) or not material_name.strip():
                material_name = f"Material {idx+1}"

            surfaces = material.get("surfaces", ["general"])
            if not isinstance(surfaces, list):
                surfaces = ["general"]

            total_area = safe_float(material.get("total_area_sqft", 0), 0, "total_area_sqft")
            quantity_needed = safe_float(material.get("quantity_needed", 1), 1, "quantity_needed")
            quantity_recommended = safe_int(material.get("quantity_recommended", 1), 1, "quantity_recommended")

            # Ensure recommended >= needed (rounded up)
            if quantity_recommended < quantity_needed:
                quantity_recommended = int(quantity_needed) + 1

            unit = material.get("unit", "units")
            if not isinstance(unit, str):
                unit = "units"

            waste_factor = safe_float(material.get("waste_factor", 1.1), 1.1, "waste_factor")
            # Clamp waste factor to reasonable range
            waste_factor = max(1.0, min(2.0, waste_factor))

            notes = material.get("notes", "")
            if not isinstance(notes, str):
                notes = ""

            coverage_rate = material.get("coverage_rate")
            if coverage_rate is not None:
                coverage_rate = safe_float(coverage_rate, context="coverage_rate")

            # Build validated material
            validated_material = {
                "material_name": material_name,
                "surfaces": surfaces,
                "total_area_sqft": round(total_area, 2),
                "quantity_needed": round(quantity_needed, 2),
                "quantity_recommended": quantity_recommended,
                "unit": unit,
                "waste_factor": round(waste_factor, 2),
                "notes": notes
            }

            if coverage_rate is not None:
                validated_material["coverage_rate"] = round(coverage_rate, 2)

            validated_materials.append(validated_material)
            logger.debug(f"  ✓ Validated: {material_name} - {quantity_recommended} {unit}")

        # Ensure we have at least one material
        if not validated_materials:
            logger.warning("No valid materials found, adding fallback")
            validated_materials.append({
                "material_name": "Materials",
                "surfaces": ["general"],
                "total_area_sqft": 0.0,
                "quantity_needed": 1.0,
                "quantity_recommended": 1,
                "unit": "units",
                "waste_factor": 1.1,
                "notes": "No materials could be calculated - manual review required"
            })

        # Build validated result
        validated = {
            "materials": validated_materials,
            "work_interpretation": data.get("work_interpretation", "Project work")
        }

        # Preserve error field if present
        if "error" in data:
            validated["error"] = data["error"]

        logger.debug(f"✓ Validation complete: {len(validated_materials)} material(s)")

        return validated

    # ========================================================================
    # Product Recommendations & Shopping List
    # ========================================================================

    async def _find_product_recommendations(
        self,
        item_name: str,
        quantity: int,
        unit: str
    ) -> Dict[str, Any]:
        """Find actual product recommendations with prices using Canadian product search."""
        logger.info(f"🇨🇦 Searching: {item_name}")

        try:
            # Use Canadian product search service without timeout to allow complete results
            product_data = await asyncio.to_thread(
                canadian_product_search_service.search_canadian_products,
                item_name=item_name,
                quantity=quantity,
                unit=unit,
                location="Vancouver, BC"
                # Removed timeout - let it complete fully
            )
            
            # Check if we got valid products
            products = product_data.get("products", [])
            if products and len(products) > 0:
                logger.info(f"✅ Found {len(products)} products")
                return product_data
            else:
                logger.warning(f"⚠️ No products found")
                return product_data  # Still return with search suggestions
        
        except asyncio.TimeoutError:
            logger.warning(f"⏱️ Search timed out for {item_name}")
            return self._create_search_error_response(item_name)
        except Exception as e:
            logger.error(f"❌ Canadian product search failed: {str(e)}", exc_info=True)
            return self._create_search_error_response(item_name)

    def _create_search_error_response(self, item_name: str) -> Dict[str, Any]:
        """Create response when search fails - guide user to Canadian retailers."""
        import urllib.parse
        search_query = urllib.parse.quote(item_name)
        
        return {
            "products": [],
            "error": "Unable to find current pricing - please search manually",
            "manual_search_required": True,
            "search_suggestions": [
                {
                    "retailer": "Home Depot Canada",
                    "search_url": f"https://www.homedepot.ca/search?q={search_query}",
                    "icon": "🏠"
                },
                {
                    "retailer": "Lowe's Canada",
                    "search_url": f"https://www.lowes.ca/search?searchTerm={search_query}",
                    "icon": "🔨"
                },
                {
                    "retailer": "Canadian Tire",
                    "search_url": f"https://www.canadiantire.ca/en/search-results.html?q={search_query}",
                    "icon": "🍁"
                },
                {
                    "retailer": "RONA",
                    "search_url": f"https://www.rona.ca/en/search/{search_query}",
                    "icon": "🏗️"
                },
                {
                    "retailer": "Amazon.ca",
                    "search_url": f"https://www.amazon.ca/s?k={search_query}",
                    "icon": "📦"
                }
            ],
            "user_message": f"We couldn't find current pricing for '{item_name}'. Please use these Canadian retailer links to search manually."
        }

    # ========================================================================
    # Phase 3: Shopping List Generation
    # ========================================================================

    async def _generate_shopping_list(
        self,
        material_calculations: Dict[str, Any],
        project_description: str,
        room_analysis: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Generate comprehensive shopping list from material calculations.

        Creates a detailed shopping list with:
        - Primary materials from calculations
        - Product recommendations with pricing
        - Additional tools and supplies needed
        - Priority levels (essential vs recommended)

        Args:
            material_calculations: Validated material calculations
            project_description: Project description for context
            room_analysis: Room analysis for additional context

        Returns:
            List of shopping list items with product recommendations
        """
        logger.info("🛒 Generating shopping list...")

        shopping_list = []

        # Validate and extract materials
        material_calculations = validate_dict(material_calculations, "material_calculations")
        materials = validate_list(material_calculations.get("materials", []), "materials")

        logger.info(f"   Processing {len(materials)} material(s)...")

        # ====================================================================
        # Part 1: Primary Materials with PARALLEL Product Search (optimized!)
        # ====================================================================
        # Collect materials first
        materials_to_search = []
        for idx, material in enumerate(materials):
            # Validate material is a dictionary
            if not isinstance(material, dict):
                logger.warning(f"Skipping invalid material at index {idx}: {type(material).__name__}")
                continue

            # Extract material details with validation
            material_name = material.get("material_name", f"Material {idx+1}")
            if not isinstance(material_name, str):
                material_name = f"Material {idx+1}"

            quantity = safe_int(material.get("quantity_recommended", 1), 1, "quantity_recommended")
            unit = material.get("unit", "units")
            if not isinstance(unit, str):
                unit = "units"

            total_area = safe_float(material.get("total_area_sqft", 0), 0, "total_area_sqft")
            notes = material.get("notes", "")
            if not isinstance(notes, str):
                notes = f"Covers {total_area:.1f} sqft"
            elif not notes and total_area > 0:
                notes = f"Covers {total_area:.1f} sqft"

            materials_to_search.append({
                "material_name": material_name,
                "quantity": quantity,
                "unit": unit,
                "notes": notes,
                "total_area": total_area,
                "idx": idx
            })

        # Run product searches IN PARALLEL for first 3 materials (much faster!)
        logger.info(f"   🔍 Searching {min(3, len(materials_to_search))} products in PARALLEL...")
        search_tasks = []
        for idx, item in enumerate(materials_to_search[:3]):  # Increased from 2 to 3
            search_tasks.append(
                self._find_product_recommendations(
                    item_name=item["material_name"],
                    quantity=item["quantity"],
                    unit=item["unit"]
                )
            )
        
        # Execute searches in parallel
        product_results = []
        if search_tasks:
            try:
                product_results = await asyncio.gather(*search_tasks, return_exceptions=True)
                logger.info(f"   ✅ Parallel search completed")
            except Exception as e:
                logger.warning(f"   ⚠️ Parallel search failed: {e}")
                product_results = [{} for _ in search_tasks]

        # Build shopping list with product data
        shopping_list = []
        for idx, item in enumerate(materials_to_search):
            material_name = item["material_name"]
            quantity = item["quantity"]
            unit = item["unit"]
            notes = item["notes"]
            
            # Get product data from parallel search (if available)
            product_data = {}
            if idx < len(product_results):
                result = product_results[idx]
                if isinstance(result, Exception):
                    logger.warning(f"      Search failed for {material_name}: {result}")
                    product_data = {}
                else:
                    product_data = result if isinstance(result, dict) else {}
                    products_found = len(product_data.get("products", []))

            # Build shopping list item
            shopping_item = {
                "category": "Primary Material" if idx == 0 else "Material",
                "item": material_name,
                "quantity": quantity,
                "unit": unit,
                "notes": notes,
                "priority": "essential",
                "product_recommendations": product_data.get("products", [])
            }

            # Add price comparison if available
            if "price_comparison" in product_data:
                shopping_item["price_comparison"] = product_data["price_comparison"]

            shopping_list.append(shopping_item)
            logger.debug(f"   ✓ Added: {material_name} ({quantity} {unit})")

        # ====================================================================
        # Part 2: AI-Suggested Tools & Supplies
        # ====================================================================
        logger.info("   🤖 Generating tools & supplies suggestions...")

        try:
            # Build material names list for context
            material_names = []
            for m in materials:
                if isinstance(m, dict):
                    name = m.get("material_name", "")
                    if isinstance(name, str) and name:
                        material_names.append(name)

            materials_str = ", ".join(material_names) if material_names else "materials"

            prompt = f"""You are a home improvement expert. Suggest essential tools and supplies needed for this project.

**PROJECT**: {project_description}
**MAIN MATERIALS**: {materials_str}

**YOUR TASK**: List essential tools, supplies, and accessories needed (beyond the main materials listed above).

**GUIDELINES**:
- Focus on ESSENTIAL items only (not optional/nice-to-have)
- Maximum 5 items
- Include quantities
- Prioritize items as "essential" or "recommended"
- Consider: application tools, prep supplies, safety equipment, finishing supplies

Return ONLY valid JSON (no markdown, no code blocks):
{{
  "additional_items": [
    {{"item": "Paint roller and tray set", "quantity": 1, "unit": "set", "priority": "essential"}},
    {{"item": "Painter's tape", "quantity": 2, "unit": "rolls", "priority": "essential"}},
    {{"item": "Drop cloths", "quantity": 2, "unit": "sheets", "priority": "recommended"}}
  ]
}}

CRITICAL: Return ONLY the JSON object."""

            response = await self.model.generate_content_async(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3,
                    max_output_tokens=4096,  # Increased to prevent JSON truncation (was 2048)
                    candidate_count=1
                )
            )

            # Parse response
            result = extract_json_from_response(response.text, fallback_schema={"additional_items": []})
            result = validate_dict(result, "additional_items_response")

            additional_items = validate_list(result.get("additional_items", []), "additional_items")

            # Add each suggested item
            for item_data in additional_items:
                if not isinstance(item_data, dict):
                    continue

                item_name = item_data.get("item", "")
                if not isinstance(item_name, str) or not item_name.strip():
                    continue

                quantity = safe_int(item_data.get("quantity", 1), 1, "quantity")
                unit = item_data.get("unit", "items")
                if not isinstance(unit, str):
                    unit = "items"

                priority = item_data.get("priority", "recommended")
                if priority not in ["essential", "recommended"]:
                    priority = "recommended"

                # Create search fallback for tools/supplies
                fallback = self._create_search_error_response(item_name)

                shopping_list.append({
                    "category": "Tools & Supplies",
                    "item": item_name,
                    "quantity": quantity,
                    "unit": unit,
                    "priority": priority,
                    "notes": "",
                    "product_recommendations": fallback.get("search_suggestions", [])
                })

                logger.debug(f"   ✓ Added tool/supply: {item_name}")

            logger.info(f"   Added {len(additional_items)} tool(s)/supply item(s)")

        except Exception as e:
            logger.warning(f"   Additional items suggestion failed: {e}")
            # Continue without additional items rather than failing

        logger.info(f"✅ Shopping list complete: {len(shopping_list)} total items")
        return shopping_list

    # ========================================================================
    # Phase 4: Cost Estimation
    # ========================================================================

    async def _estimate_costs(
        self,
        shopping_list: List[Dict[str, Any]],
        project_description: str
    ) -> Dict[str, Any]:
        """
        Estimate project costs from shopping list.

        Calculates cost estimates using:
        - Real product prices when available from product search
        - Generic estimates for items without pricing
        - Separate breakdowns for materials vs tools/supplies

        Args:
            shopping_list: Validated shopping list with items
            project_description: Project description (for context, currently unused)

        Returns:
            Cost estimate with ranges and breakdowns
        """
        logger.info("💰 Estimating project costs...")

        # Validate shopping list
        shopping_list = validate_list(shopping_list, "shopping_list")

        # Initialize cost accumulators
        material_cost_low = 0.0
        material_cost_high = 0.0
        supplies_cost_low = 0.0
        supplies_cost_high = 0.0
        items_with_real_prices = 0
        total_material_items = 0
        total_supply_items = 0

        logger.info(f"   Analyzing {len(shopping_list)} shopping list items...")

        # ====================================================================
        # Calculate costs from shopping list items
        # ====================================================================
        for idx, item in enumerate(shopping_list):
            # Validate item is a dictionary
            if not isinstance(item, dict):
                logger.warning(f"Skipping invalid shopping item {idx}: {type(item).__name__}")
                continue

            # Extract item details
            category = item.get("category", "")
            if not isinstance(category, str):
                category = ""

            item_name = item.get("item", "Item")
            quantity = safe_int(item.get("quantity", 1), 1, "quantity")

            # Determine if this is a material or supply/tool
            is_material = category in ["Primary Material", "Material"]

            if is_material:
                total_material_items += 1
            else:
                total_supply_items += 1

            # Try to use real prices from price comparison
            price_comp = item.get("price_comparison")
            if isinstance(price_comp, dict):
                lowest = safe_float(price_comp.get("lowest_price"), context="lowest_price")
                highest = safe_float(price_comp.get("highest_price"), context="highest_price")

                if lowest > 0 and highest > 0:
                    # We have real prices!
                    item_cost_low = quantity * lowest
                    item_cost_high = quantity * highest
                    items_with_real_prices += 1

                    if is_material:
                        material_cost_low += item_cost_low
                        material_cost_high += item_cost_high
                    else:
                        supplies_cost_low += item_cost_low
                        supplies_cost_high += item_cost_high

                    logger.debug(f"   ✓ {item_name}: ${item_cost_low:.2f}-${item_cost_high:.2f} (real prices)")
                    continue

            # No real prices - use generic estimates based on category
            if is_material:
                # Generic material estimates (varies widely by type)
                item_cost_low = quantity * 30.0
                item_cost_high = quantity * 100.0
                material_cost_low += item_cost_low
                material_cost_high += item_cost_high
            else:
                # Generic tool/supply estimates (usually cheaper)
                item_cost_low = quantity * 10.0
                item_cost_high = quantity * 40.0
                supplies_cost_low += item_cost_low
                supplies_cost_high += item_cost_high

            logger.debug(f"   ~ {item_name}: ${item_cost_low:.2f}-${item_cost_high:.2f} (estimated)")

        # ====================================================================
        # Add baseline supplies cost if no supplies in list
        # ====================================================================
        if total_supply_items == 0:
            # Add generic supplies estimate
            supplies_cost_low += 50.0
            supplies_cost_high += 150.0
            logger.debug("   + Added baseline supplies estimate: $50-$150")

        # ====================================================================
        # Calculate totals
        # ====================================================================
        total_low = material_cost_low + supplies_cost_low
        total_high = material_cost_high + supplies_cost_high

        has_real_prices = items_with_real_prices > 0

        logger.info(f"   Materials: ${material_cost_low:.2f}-${material_cost_high:.2f}")
        logger.info(f"   Supplies/Tools: ${supplies_cost_low:.2f}-${supplies_cost_high:.2f}")
        logger.info(f"✅ Total estimate: ${total_low:.2f}-${total_high:.2f}")
        logger.info(f"   ({items_with_real_prices}/{len(shopping_list)} items with real prices)")

        # Build cost estimate result
        return {
            "material_cost_range": {
                "min": round(material_cost_low, 2),
                "max": round(material_cost_high, 2)
            },
            "supplies_tools_cost_range": {
                "min": round(supplies_cost_low, 2),
                "max": round(supplies_cost_high, 2)
            },
            "total_cost_range": {
                "min": round(total_low, 2),
                "max": round(total_high, 2)
            },
            "currency": "USD",
            "has_real_prices": has_real_prices,
            "items_with_pricing": items_with_real_prices,
            "total_items": len(shopping_list),
            "notes": (
                f"Estimates based on {'current retail prices' if has_real_prices else 'typical retail prices'}. "
                f"Actual costs may vary by location, brand, and retailer. "
                f"{items_with_real_prices} of {len(shopping_list)} items have real pricing data."
            )
        }

    async def _generate_visual_aids(
        self,
        report: Dict[str, Any],
        image_bytes_list: List[bytes]
    ) -> Dict[str, str]:
        """Generate AI-powered visual aids for the material calculator report."""
        logger.info("🎨 Generating visual aids...")

        visual_aids = {}
        
        # Use first image for measurement diagram if available
        first_image_bytes = image_bytes_list[0] if image_bytes_list and len(image_bytes_list) > 0 else None

        # Generate visual aids in parallel for speed
        tasks = [
            self._generate_measurement_diagram(report, first_image_bytes) if first_image_bytes else None,
            self._generate_shopping_list_infographic(report),
            self._generate_cost_breakdown_chart(report),
            self._generate_material_layout(report),
            self._generate_before_after_transformation(report, image_bytes_list)  # Pass all images for selection
        ]
        
        # Filter out None tasks
        tasks = [t for t in tasks if t is not None]

        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Process results with error handling (adjust indices based on filtered tasks)
        result_idx = 0
        if first_image_bytes and result_idx < len(results) and not isinstance(results[result_idx], Exception):
            visual_aids["measurement_diagram"] = results[result_idx]
        result_idx += 1 if first_image_bytes else 0
        
        if result_idx < len(results) and not isinstance(results[result_idx], Exception):
            visual_aids["shopping_list_infographic"] = results[result_idx]
        result_idx += 1
        
        if result_idx < len(results) and not isinstance(results[result_idx], Exception):
            visual_aids["cost_breakdown_chart"] = results[result_idx]
        result_idx += 1
        
        if result_idx < len(results) and not isinstance(results[result_idx], Exception):
            visual_aids["material_layout"] = results[result_idx]
        result_idx += 1
        
        if result_idx < len(results) and not isinstance(results[result_idx], Exception):
            visual_aids["before_after_transformation"] = results[result_idx]

        logger.info(f"✅ Generated {len(visual_aids)} visual aids")
        return visual_aids

    async def _generate_measurement_diagram(
        self,
        report: Dict[str, Any],
        image_bytes: bytes
    ) -> str:
        """Generate annotated measurement diagram."""
        room_dims = report["room_analysis"].get("room_dimensions", {})
        areas = report["room_analysis"].get("areas", {})

        # Extract rich context
        project_desc = report.get("project_description", "Room renovation")
        project_context = report.get("project_context", {})
        project_type = project_context.get("project_type", "renovation")
        reference_objects = report["room_analysis"].get("reference_objects", [])
        perimeter_ft = report["room_analysis"].get("perimeter_ft", 0)
        confidence = report["room_analysis"].get("confidence_score", 0.8)
        
        # Build reference objects context
        ref_objects_str = ", ".join(reference_objects[:5]) if reference_objects else "standard room features"
        
        prompt = f"""Create a HIGHLY DETAILED professional architectural measurement diagram for a real room.

PROJECT CONTEXT:
- Project: {project_desc}
- Type: {project_type}
- Detected Features: {ref_objects_str}
- Measurement Confidence: {confidence*100:.0f}%

ROOM MEASUREMENTS (PRECISE):
- Length: {room_dims.get('length_ft', 12):.1f} ft ({room_dims.get('length_m', 3.7):.2f} m)
- Width: {room_dims.get('width_ft', 10):.1f} ft ({room_dims.get('width_m', 3.0):.2f} m)
- Height (Ceiling): {room_dims.get('height_ft', 8):.1f} ft ({room_dims.get('height_m', 2.4):.2f} m)
- Perimeter: {perimeter_ft:.1f} ft
- Floor Area: {areas.get('floor_sqft', 120):.1f} sq ft ({areas.get('floor_sqm', 11):.2f} sq m)
- Total Wall Area: {areas.get('wall_total_sqft', 352):.1f} sq ft
- Ceiling Area: {areas.get('ceiling_sqft', 120):.1f} sq ft

DETECTED ROOM FEATURES TO SHOW:
{chr(10).join([f"- {obj.title()}" for obj in reference_objects[:8]]) if reference_objects else "- Standard room layout"}

VISUAL REQUIREMENTS:
✓ TECHNICAL BLUEPRINT STYLE: Professional architectural drawing with grid background
✓ TOP-DOWN FLOOR PLAN VIEW: Show room from above with all features marked
✓ DIMENSION CALLOUTS: All measurements labeled with arrows and leader lines
✓ SCALE INDICATOR: Include scale ruler (e.g., 1:50)
✓ REFERENCE OBJECTS: Show detected features (doors, windows, fixtures) with labels
✓ MULTIPLE VIEWS: Small elevation view showing wall height
✓ AREA CALCULATIONS: Show floor and wall area calculations visually
✓ GRID OVERLAY: 1ft x 1ft grid for easy reference
✓ COLOR CODING: Blue lines for walls, green for openings, red for key measurements
✓ NORTH ARROW: Include orientation indicator
✓ PROFESSIONAL QUALITY: Print-ready, CAD-style precision

MANDATORY EXCLUSIONS (CRITICAL):
✗ NO marketing logos, brand names, or company watermarks
✗ NO people, hands, faces, or human figures
✗ NO furniture, decorative items, or non-structural objects
✗ NO text except measurements and labels
✗ NO photorealistic textures - use clean vector lines only
✗ NO depth of field, bokeh, or artistic blur
✗ NO shadows or shading -flat technical drawing

QUALITY STANDARDS:
• Pure white background (#FFFFFF) - no gradients
• Black vector lines (#000000) for walls and features
• Blue (#2563eb) for dimension lines and callouts
• Green (#059669) for door/window openings
• Red (#dc2626) for key measurements
• Clean sans-serif font (Arial/Helvetica) for all labels
• Sharp focus throughout - no blur zones
• Print-ready quality at 1024x1024
• Consistent line weight (2px walls, 1px dimensions)

Create a measurement diagram that looks like it was created by a professional contractor - detailed, accurate, immediately useful for planning the {project_type} project, and completely focused on technical accuracy with zero marketing or decorative elements."""

        try:
            result = await image_generation_service.generate_from_text(
                text_prompt=prompt,
                creativity=0.3,  # Low creativity for technical accuracy
                resolution="1024x1024"
            )

            # Extract image bytes from result
            generated_image_bytes = result.get("generated_images", [None])[0]
            if not generated_image_bytes:
                raise Exception("No image generated")

            # Convert to base64 data URL for frontend
            import base64
            base64_image = base64.b64encode(generated_image_bytes).decode('utf-8')
            return f"data:image/png;base64,{base64_image}"

        except Exception as e:
            logger.error(f"Measurement diagram generation failed: {str(e)}")
            raise

    async def _generate_shopping_list_infographic(self, report: Dict[str, Any]) -> str:
        """Generate visual shopping list infographic."""
        shopping_list = report.get("shopping_list", [])
        project_description = report.get("project_description", "Project")

        # Build shopping list text
        essential_items = [item for item in shopping_list if item.get("priority") == "essential"]
        recommended_items = [item for item in shopping_list if item.get("priority") == "recommended"]

        # Extract comprehensive shopping context
        materials = report.get("material_calculations", {}).get("materials", [])
        cost_est = report.get("cost_estimate", {})
        total_cost_range = cost_est.get("total_cost_range", {})
        project_context = report.get("project_context", {})
        
        # Get product details if available
        product_count = sum(1 for item in shopping_list if item.get("product_recommendations"))
        
        # Build detailed item list with prices where available
        item_details = []
        for idx, item in enumerate(essential_items[:10]):
            price_info = ""
            if item.get("estimated_cost"):
                price_info = f" - ${item['estimated_cost']}"
            products = item.get("product_recommendations", [])
            if products and len(products) > 0:
                avg_price = sum(p.get("price", 0) or p.get("price_cad", 0) for p in products) / len(products)
                if avg_price > 0:
                    price_info = f" - ~${avg_price:.0f}"
            item_details.append(f"✓ {item['item']}: {item['quantity']} {item['unit']}{price_info}")
        
        rec_details = [f"○ {item['item']}: {item['quantity']} {item['unit']}" for item in recommended_items[:8]]
        
        prompt = f"""Create a PROFESSIONAL, STORE-READY shopping list infographic for a Canadian home improvement project.

PROJECT OVERVIEW:
- Project: {project_description}
- Type: {project_context.get('project_type', 'renovation')}
- Budget Range: ${total_cost_range.get('low', 0):.0f} - ${total_cost_range.get('high', 0):.0f} CAD
- Main Materials: {', '.join([m.get('material_name', '') for m in materials[:3]])}
- Products Found: {product_count} items with Canadian pricing

ESSENTIAL ITEMS - MUST PURCHASE ({len(essential_items)} items):
{chr(10).join(item_details)}

RECOMMENDED ITEMS - NICE TO HAVE ({len(recommended_items)} items):
{chr(10).join(rec_details)}

VISUAL DESIGN REQUIREMENTS:
✓ PROFESSIONAL INFOGRAPHIC: Magazine-quality, colorful, eye-catching design
✓ CATEGORY ORGANIZATION: Group by Materials, Tools, Supplies with color-coded sections
✓ CHECKBOXES: Large, clear checkboxes for marking off items while shopping
✓ PRIORITY CODING: Green badges for ESSENTIAL, blue for RECOMMENDED
✓ PRICE INDICATORS: Show estimated costs where available
✓ ICONS & SYMBOLS: Small relevant icons for each category (hammer, paint brush, etc.)
✓ QTY BUBBLES: Quantity in prominent circles/badges
✓ CANADIAN FLAGS: Small 🍁 icons to indicate Canadian retailer items
✓ BUDGET SUMMARY: Total estimated cost in prominent callout box
✓ TIPS SECTION: Small "Pro Tips" callout with shopping suggestions
✓ BARCODE PLACEHOLDER: Space for product barcodes/SKUs
✓ PRINT-OPTIMIZED: High contrast, readable at 8.5x11" size
✓ MODERN AESTHETIC: Clean sans-serif fonts, rounded corners, subtle shadows

MANDATORY EXCLUSIONS (CRITICAL):
✗ NO retail store logos (Home Depot, Lowe's, etc.)
✗ NO brand mascots or promotional graphics
✗ NO people, shopping carts, or store imagery
✗ NO product packaging with brand names visible
✗ NO decorative clipart or stock photos
✗ NO QR codes or barcodes (reserve space only)
✗ NO photorealistic images - infographic style only

QUALITY STANDARDS:
• Clean white background (#FFFFFF)
• Primary color: Deep blue (#2563eb) for headers
• Essential items: Emerald green (#059669) badges
• Recommended items: Sky blue (#0ea5e9) badges
• Accent: Amber (#f59e0b) for prices/totals
• Typography: Clean sans-serif (Inter/Roboto)
• Icons: Simple line icons only - no photographs
• Canadian flag 🍁 emoji for Canadian retailers
• Checkboxes: Large squares (24px) for easy marking
• Grid layout: Organized sections with clear hierarchy
• Print-optimized: High contrast, readable at 8.5"x11"

Create a professional shopping list infographic focused entirely on helping customers organize their purchase - clean, functional, print-ready, with zero marketing content or brand promotions."""

        try:
            result = await image_generation_service.generate_from_text(
                text_prompt=prompt,
                creativity=0.5,
                resolution="1024x1024"
            )

            # Extract image bytes from result
            generated_image_bytes = result.get("generated_images", [None])[0]
            if not generated_image_bytes:
                raise Exception("No image generated")

            # Convert to base64 data URL for frontend
            import base64
            base64_image = base64.b64encode(generated_image_bytes).decode('utf-8')
            return f"data:image/png;base64,{base64_image}"

        except Exception as e:
            logger.error(f"Shopping list infographic generation failed: {str(e)}")
            raise

    async def _generate_cost_breakdown_chart(self, report: Dict[str, Any]) -> str:
        """Generate cost breakdown pie chart."""
        cost_estimate = report.get("cost_estimate", {})
        material_cost = cost_estimate.get("material_cost_range", {})
        supplies_cost = cost_estimate.get("supplies_tools_cost_range", {})
        total_cost = cost_estimate.get("total_cost_range", {})

        # Extract detailed cost context
        project_desc = report.get("project_description", "Project")
        materials = report.get("material_calculations", {}).get("materials", [])
        shopping_list = report.get("shopping_list", [])
        cost_breakdown = cost_estimate.get("breakdown", {})
        
        # Calculate material-by-material costs
        material_costs = []
        for mat in materials[:5]:
            mat_name = mat.get("material_name", "Material")
            # Try to find in shopping list for price
            for item in shopping_list:
                if mat_name.lower() in item.get("item", "").lower():
                    if item.get("estimated_cost"):
                        material_costs.append(f"  • {mat_name}: ${item['estimated_cost']}")
                        break
        
        materials_str = chr(10).join(material_costs) if material_costs else "  • Materials costs calculated based on project scope"
        
        prompt = f"""Create a DETAILED, PROFESSIONAL cost breakdown visualization for a Canadian home improvement project.

PROJECT DETAILS:
- Project: {project_desc}
- Total Items: {len(shopping_list)}
- Main Materials: {', '.join([m.get('material_name', '') for m in materials[:3]])}

COMPREHENSIVE COST BREAKDOWN (CAD):

💰 MATERIALS COST:
{materials_str}
Range: ${material_cost.get('low', 100):.0f} - ${material_cost.get('high', 300):.0f} CAD
Percentage: ~{(material_cost.get('low', 100) / (total_cost.get('low', 1) or 1) * 100):.0f}%

🔧 TOOLS & SUPPLIES:
- Essential tools for installation
- Safety equipment
- Consumables and supplies
Range: ${supplies_cost.get('low', 50):.0f} - ${supplies_cost.get('high', 150):.0f} CAD
Percentage: ~{(supplies_cost.get('low', 50) / (total_cost.get('low', 1) or 1) * 100):.0f}%

📊 TOTAL PROJECT ESTIMATE:
Budget Option: ${total_cost.get('low', 150):.0f} CAD
Premium Option: ${total_cost.get('high', 450):.0f} CAD
Mid-Range: ${(total_cost.get('low', 150) + total_cost.get('high', 450)) / 2:.0f} CAD

VISUAL DESIGN REQUIREMENTS:
✓ DUAL CHART DISPLAY: Show both pie chart AND horizontal bar chart side-by-side
✓ PIE CHART: Clean, modern donut chart with percentage labels
✓ BAR CHART: Comparison bars showing Budget vs Premium options
✓ COLOR SCHEME: 
  - Materials: Deep blue (#2563eb)
  - Tools/Supplies: Emerald green (#059669)
  - Total: Gold accent (#f59e0b)
✓ DATA LABELS: Large, clear dollar amounts on each segment
✓ PERCENTAGES: Show % of total for each category
✓ BUDGET COMPARISON: Visual indicators for low/mid/high estimates
✓ CANADIAN PRICING: Include 🍁 and "CAD" labels prominently
✓ SAVINGS CALLOUT: Highlight potential DIY savings vs contractor pricing
✓ BREAKDOWN TABLE: Small detailed table listing major line items
✓ ICONS: Small relevant icons for each category (materials, tools, total)
✓ PROFESSIONAL FINISH: Corporate infographic quality, suitable for presentations
✓ GRID BACKGROUND: Subtle grid for professional business aesthetic

MANDATORY EXCLUSIONS (CRITICAL):
✗ NO company logos or branding
✗ NO people, photos, or imagery
✗ NO promotional graphics or marketing elements
✗ NO stock photography or clipart
✗ NO decorative backgrounds - solid colors only
✗ NO 3D effects or excessive gradients
✗ NO artistic interpretations - data visualization only

QUALITY STANDARDS:
• Background: Light gray (#f8fafc) or white (#FFFFFF)
• Materials color: Deep blue (#2563eb)
• Tools/Supplies color: Emerald green (#059669)
• Total/Accent color: Gold (#f59e0b)
• Text: Dark gray (#1e293b) for labels
• Typography: Clean sans-serif (Inter/Roboto)
• Chart styles: Modern flat design, no 3D
• Grid lines: Subtle gray (#e2e8f0)
• Data labels: Bold, large font (16-20px)
• Percentages: Clearly visible on each segment
• Canadian flag 🍁 near "CAD" labels
• Corporate presentation quality
• Print-ready at high resolution

Create a cost breakdown chart focused purely on conveying budget information clearly and professionally - data-driven, clean, and instantly understandable without any marketing or branding elements."""

        try:
            result = await image_generation_service.generate_from_text(
                text_prompt=prompt,
                creativity=0.4,
                resolution="1024x1024"
            )

            # Extract image bytes from result
            generated_image_bytes = result.get("generated_images", [None])[0]
            if not generated_image_bytes:
                raise Exception("No image generated")

            # Convert to base64 data URL for frontend
            import base64
            base64_image = base64.b64encode(generated_image_bytes).decode('utf-8')
            return f"data:image/png;base64,{base64_image}"

        except Exception as e:
            logger.error(f"Cost breakdown chart generation failed: {str(e)}")
            raise

    async def _generate_material_layout(self, report: Dict[str, Any]) -> str:
        """Generate material layout visualization."""
        project_description = report.get("project_description", "Home improvement project")
        room_dims = report["room_analysis"].get("room_dimensions", {})
        material_calc = report.get("material_calculations", {})
        
        # Get first material for display
        materials = material_calc.get("materials", [])
        first_material = materials[0] if materials else {}

        # Extract comprehensive layout context
        project_context = report.get("project_context", {})
        project_type = project_context.get("project_type", "renovation")
        detected_from_image = project_context.get("detected_from_image", "room")
        areas = report["room_analysis"].get("areas", {})
        reference_objects = report["room_analysis"].get("reference_objects", [])
        perimeter = report["room_analysis"].get("perimeter_ft", 0)
        
        # Build detailed material list with coverage
        material_details = []
        total_coverage = 0
        for idx, mat in enumerate(materials[:5]):
            mat_name = mat.get("material_name", "Material")
            qty = mat.get("quantity_recommended", 0)
            unit = mat.get("unit", "units")
            coverage = mat.get("total_area_sqft", 0)
            waste = mat.get("waste_factor", 0.1)
            total_coverage += coverage
            material_details.append(
                f"  {idx+1}. {mat_name}: {qty} {unit} (covers {coverage:.0f} sq ft, {waste*100:.0f}% waste factor)"
            )
        
        materials_str = chr(10).join(material_details) if material_details else "  - Materials calculated for full room coverage"
        
        # Determine installation pattern based on project type
        pattern_hints = ""
        if "floor" in project_type or "flooring" in project_description.lower():
            pattern_hints = "Show plank/tile layout pattern, starting from longest wall, stagger pattern for stability"
        elif "wall" in project_type or "paint" in project_description.lower():
            pattern_hints = "Show wall coverage pattern, indicate cutting/taping areas, show paint direction"
        elif "tile" in project_description.lower():
            pattern_hints = "Show tile grid pattern, grout lines, cutting layout for edges, starting center point"
        else:
            pattern_hints = "Show optimal material layout pattern for this specific space"
        
        prompt = f"""Create a HIGHLY DETAILED professional installation layout diagram for a real room renovation project.

PROJECT COMPREHENSIVE DETAILS:
- Project: {project_description}
- Project Type: {project_type}
- Detected Space: {detected_from_image}
- Room Features: {', '.join(reference_objects[:5]) if reference_objects else 'Standard room'}

ROOM SPECIFICATIONS:
- Dimensions: {room_dims.get('length_ft', 12):.1f} ft × {room_dims.get('width_ft', 10):.1f} ft × {room_dims.get('height_ft', 8):.1f} ft (H)
- Floor Area: {areas.get('floor_sqft', 120):.1f} sq ft
- Wall Area: {areas.get('wall_total_sqft', 352):.1f} sq ft
- Perimeter: {perimeter:.1f} ft
- Coverage Needed: {total_coverage:.0f} sq ft total

MATERIALS TO LAYOUT:
{materials_str}

INSTALLATION PATTERN REQUIREMENTS:
{pattern_hints}

VISUAL LAYOUT REQUIREMENTS:
✓ DETAILED FLOOR PLAN: Accurate scale drawing showing exact room dimensions
✓ MATERIAL PLACEMENT: Show precisely where each material goes with pattern/grain direction
✓ STARTING POINT: Clear "START HERE" marker with numbered sequence
✓ INSTALLATION ARROWS: Directional arrows showing workflow from start to finish
✓ CUT ZONES: Highlight areas requiring material cuts in orange/red
✓ WASTE AREAS: Show expected waste zones in hatched pattern
✓ GRID OVERLAY: 12-inch grid for precise measurements and alignment
✓ OBSTACLE MARKERS: Mark detected features (doors, windows, fixtures) with labels
✓ PATTERN DETAIL: Show actual material pattern (planks, tiles, etc.) to scale
✓ MEASUREMENT CALLOUTS: Key measurements with dimension lines
✓ SEAM LOCATIONS: Show where material pieces join (for flooring/tiles)
✓ EXPANSION GAPS: Indicate required expansion gaps with measurements
✓ MATERIAL ORIENTATION: Show optimal direction for visual appeal
✓ STEP-BY-STEP ZONES: Number installation zones in recommended order (1, 2, 3...)
✓ SPECIAL NOTES: Callout boxes for critical installation tips
✓ TOOLS NEEDED: Small legend showing required tools for each zone
✓ TIME ESTIMATES: Approximate time per zone in corner labels
✓ COLOR CODING: Materials in different colors, cuts in red, waste in gray
✓ PROFESSIONAL QUALITY: Contractor-grade installation diagram

MANDATORY EXCLUSIONS (CRITICAL):
✗ NO brand logos on materials or tools
✗ NO people, hands, or human figures
✗ NO furniture or decorative elements (unless detected from photo)
✗ NO product packaging or brand names
✗ NO photorealistic textures - technical drawing only
✗ NO artistic shadows or lighting effects
✗ NO marketing graphics or promotional elements
✗ NO decorative borders or backgrounds

QUALITY STANDARDS:
• Background: Pure white (#FFFFFF)
• Walls/structure: Black (#000000) solid lines
• Materials: Deep blue (#2563eb) for primary material
• Cut zones: Orange-red (#ea580c) hatched pattern
• Waste areas: Light gray (#cbd5e1) hatched
• Dimension lines: Dark gray (#475569) with arrows
• Text labels: Sans-serif (Arial), black, clear
• Grid overlay: Light gray (#e2e8f0), 12-inch spacing
• Arrows: Bold, clear directional indicators
• Numbering: Large circled numbers (1, 2, 3...) for zones
• Line weights: 3px walls, 2px materials, 1px dimensions
• Technical blueprint aesthetic - flat, clean, precise
• Scale indicator in corner
• Professional contractor-grade quality

Create an installation layout diagram focused entirely on guiding the customer through installation - technical, precise, professional, with zero marketing content and complete focus on actionable guidance."""

        try:
            result = await image_generation_service.generate_from_text(
                text_prompt=prompt,
                creativity=0.4,
                resolution="1024x1024"
            )

            # Extract image bytes from result
            generated_image_bytes = result.get("generated_images", [None])[0]
            if not generated_image_bytes:
                raise Exception("No image generated")

            # Convert to base64 data URL for frontend
            import base64
            base64_image = base64.b64encode(generated_image_bytes).decode('utf-8')
            return f"data:image/png;base64,{base64_image}"

        except Exception as e:
            logger.error(f"Material layout generation failed: {str(e)}")
            raise

    async def _generate_before_after_transformation(
        self,
        report: Dict[str, Any],
        image_bytes_list: List[bytes]
    ) -> Dict[str, Any]:
        """
        Generate before/after transformation using customer's actual image.
        
        Uses the real customer image as 'before' and generates only the 'after'
        showing the completed renovation. Similar to virtual staging/studio transformations.
        
        Args:
            report: Material calculator report
            image_bytes_list: List of customer images (1-10)
            
        Returns:
            Dict with before_image (base64) and after_image (base64)
        """
        import base64
        
        if not image_bytes_list or len(image_bytes_list) == 0:
            logger.warning("No images provided for before/after transformation")
            return None
        
        # Select best image for transformation
        # If multiple images, pick the first one (usually the best/primary view)
        # TODO: Could add AI selection logic to pick best image angle
        selected_image_bytes = image_bytes_list[0]
        logger.info(f"📸 Using customer image 1/{len(image_bytes_list)} for before/after transformation")
        
        # Extract project details
        project_desc = report.get("project_description", "renovation")
        project_context = report.get("project_context", {})
        project_type = project_context.get("project_type", "renovation")
        materials = report.get("material_calculations", {}).get("materials", [])
        
        # Build materials description
        materials_str = ", ".join([m.get("material_name", "") for m in materials[:5]])
        
        # Build detailed transformation prompt
        transformation_prompt = f"""Transform this room to show the COMPLETED renovation project.

PROJECT: {project_desc}
MATERIALS TO APPLY: {materials_str}

TRANSFORMATION REQUIREMENTS:
✅ Apply the new materials/finishes: {materials_str}
✅ Show professional, high-quality installation
✅ Maintain exact same room layout, furniture placement, and camera angle
✅ Update ONLY the surfaces being renovated (walls/floors/ceilings as applicable)
✅ Keep everything else identical (furniture, windows, doors, fixtures)
✅ Professional, clean, freshly completed look
✅ Natural lighting, realistic colors
✅ Photorealistic quality

CRITICAL PRESERVATION (DO NOT CHANGE):
✗ NO architectural changes (same room shape, size, layout)
✗ NO furniture changes (keep exact same furniture in exact same positions)
✗ NO camera angle changes (same perspective and viewpoint)
✗ NO decorative additions (no new artwork, plants, accessories)
✗ NO people, pets, or living creatures
✗ NO brand logos or marketing text
✗ NO text overlays or watermarks

FOCUS:
Transform ONLY the {project_desc} aspects. Everything else stays identical to the original image.
Show a realistic, achievable renovation result using {materials_str}."""

        try:
            logger.info("🎨 Generating 'after' transformation from customer image...")
            
            # Generate the "after" transformation using image-to-image
            result = await image_generation_service.generate_room_transformation(
                input_image_bytes=selected_image_bytes,
                transformation_prompt=transformation_prompt,
                style="photorealistic interior photography",
                creativity=0.7,  # Balanced creativity for realistic but attractive result
                resolution="1024x1024",
                use_grounding=True
            )
            
            # Extract generated after image
            after_image_bytes = result.get("generated_images", [None])[0]
            if not after_image_bytes:
                raise Exception("No after image generated")
            
            # Convert both to base64 for frontend
            before_base64 = base64.b64encode(selected_image_bytes).decode('utf-8')
            after_base64 = base64.b64encode(after_image_bytes).decode('utf-8')
            
            logger.info("✅ Before/after transformation generated successfully")
            
            return {
                "before_image": f"data:image/jpeg;base64,{before_base64}",
                "after_image": f"data:image/png;base64,{after_base64}",
                "transformation_description": project_desc,
                "materials_applied": materials_str
            }

        except Exception as e:
            logger.error(f"Before/after transformation generation failed: {str(e)}")
            raise

    # ========================================================================
    # Enhancement Methods: Cost Estimator Features Integration
    # ========================================================================

    async def _calculate_tiered_pricing(
        self,
        shopping_list: List[Dict[str, Any]],
        project_description: str,
        location: str = "Vancouver, BC"
    ) -> Dict[str, Any]:
        """
        Calculate tiered pricing (Budget/Mid-Range/Premium) for materials.
        
        Args:
            shopping_list: Shopping list with materials
            project_description: Project description
            location: User location for regional pricing
            
        Returns:
            Tiered pricing breakdown
        """
        logger.info("💰 Calculating tiered pricing (Budget/Mid-Range/Premium)...")
        
        # Regional multipliers
        regional_multipliers = {
            "Vancouver": 1.17,  # 17% premium
            "British Columbia": 1.15,
            "BC": 1.15,
            "West Coast": 1.09,
            "California": 1.10,
            "Seattle": 1.08,
            "default": 1.0
        }
        
        # Determine regional multiplier
        multiplier = regional_multipliers.get("default", 1.0)
        for region, mult in regional_multipliers.items():
            if region.lower() in location.lower():
                multiplier = mult
                break
        
        # Calculate base material cost from shopping list
        base_cost = 0.0
        for item in shopping_list:
            # Extract price from product recommendations
            products = item.get("product_recommendations", [])
            if products and len(products) > 0:
                prices = [p.get("price", 0) for p in products if p.get("price")]
                if prices:
                    avg_price = sum(prices) / len(prices)
                    quantity = item.get("quantity", 1)
                    base_cost += avg_price * quantity
        
        # If no real pricing, use estimated cost
        if base_cost == 0:
            for item in shopping_list:
                est_cost = item.get("estimated_cost")
                if est_cost:
                    try:
                        base_cost += float(est_cost)
                    except (ValueError, TypeError):
                        pass
        
        # Apply regional multiplier
        base_cost *= multiplier
        
        # Calculate tiers
        budget = {
            "low": base_cost * 0.7,
            "high": base_cost * 0.85,
            "currency": "CAD",
            "description": "Basic quality materials, good for DIY projects",
            "material_quality": "Standard/Economy grade materials"
        }
        
        mid_range = {
            "low": base_cost * 0.95,
            "high": base_cost * 1.15,
            "currency": "CAD",
            "description": "Mid-tier materials with good durability",
            "material_quality": "Mid-grade materials with better warranties"
        }
        
        premium = {
            "low": base_cost * 1.25,
            "high": base_cost * 1.6,
            "currency": "CAD",
            "description": "Premium materials for maximum durability and aesthetics",
            "material_quality": "Professional/Premium grade materials"
        }
        
        logger.info(f"✅ Tiered pricing: Budget ${budget['low']:.0f}-${budget['high']:.0f}, Mid ${mid_range['low']:.0f}-${mid_range['high']:.0f}, Premium ${premium['low']:.0f}-${premium['high']:.0f}")
        
        return {
            "budget": budget,
            "mid_range": mid_range,
            "premium": premium,
            "regional_multiplier": multiplier,
            "location": location
        }

    async def calculate_materials(
        self,
        project_description: str,
        dimensions: Dict[str, float],
        image_bytes: Optional[bytes] = None,
        material_preference: Optional[str] = None,
        prompt_parameters: Optional[PromptParameters] = None  # NEW
    ) -> Dict[str, Any]:
        """
        Calculate required materials for a project.
        
        MODERNIZED: Budget-aware material recommendations with cost optimization
        
        Args:
            project_description: Description of the project
            dimensions: Project dimensions (length, width, height, etc.)
            image_bytes: Optional project area image
            material_preference: Optional material type preference
            prompt_parameters: PromptParameters from workflow router (NEW)
            
        Returns:
            Material calculations with quantities, costs, and shopping lists
        """
        # STEP 0: Auto-detect category and parameters if not provided
        if prompt_parameters is None:
            logger.info("🎯 Auto-detecting category with PromptSelector...")
            question = f"{project_description} materials for {dimensions}"
            prompter, prompt_parameters = select_prompter(question)
            logger.info(f"✅ Detected: {prompt_parameters.detected_category} | Budget: {prompt_parameters.budget_tier}")
        
        # Enable cost-conscious mode
        prompt_parameters.show_alternatives = True  # Show budget vs premium options

    async def _analyze_labor_costs(
        self,
        project_description: str,
        material_calculations: Dict[str, Any],
        project_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Analyze DIY vs Professional labor costs.
        
        Args:
            project_description: Project description
            material_calculations: Material calculations
            project_context: Project context
            
        Returns:
            Labor cost analysis with DIY and Professional options
        """
        logger.info("👷 Analyzing labor costs (DIY vs Professional)...")
        
        prompt = f"""Analyze labor requirements for this home improvement project:

PROJECT: {project_description}
PROJECT TYPE: {project_context.get('project_type', 'unknown')}
MATERIALS NEEDED: {len(material_calculations.get('materials', []))} items

Provide labor cost analysis in JSON format:

{{
  "diy_option": {{
    "estimated_hours": number,
    "skill_level_required": "Beginner" | "Intermediate" | "Advanced" | "Expert",
    "difficulty_rating": "Easy" | "Moderate" | "Challenging" | "Very Difficult",
    "time_commitment": "One weekend" | "2-3 days" | "1 week" | "2+ weeks",
    "learning_curve": "Minimal - straightforward DIY" | "Moderate - watch tutorials" | "Steep - significant skill needed",
    "tools_needed": ["tool1", "tool2"],
    "notes": "Key considerations for DIY"
  }},
  "professional_option": {{
    "estimated_cost_low": number (CAD),
    "estimated_cost_high": number (CAD),
    "typical_hourly_rate": number (CAD per hour, Vancouver rates),
    "estimated_hours": number,
    "contractor_type": "General Contractor" | "Specialist" | "Handyman",
    "notes": "What professional brings"
  }},
  "cost_comparison": {{
    "diy_savings": number (CAD),
    "diy_savings_percentage": number (0-100),
    "recommendation": "DIY recommended if..." | "Professional recommended because..."
  }}
}}

Use realistic Vancouver, BC labor rates ($50-150/hr depending on specialty)."""

        try:
            response = await self.model.generate_content_async(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3,
                    max_output_tokens=2048,
                    response_mime_type="application/json"
                )
            )
            
            result = extract_json_from_response(response.text)
            
            if result and isinstance(result, dict):
                logger.info(f"✅ Labor analysis: DIY {result.get('diy_option', {}).get('estimated_hours', 0)}hrs, Pro ${result.get('professional_option', {}).get('estimated_cost_low', 0):.0f}-${result.get('professional_option', {}).get('estimated_cost_high', 0):.0f}")
                return result
            
        except Exception as e:
            logger.error(f"Labor cost analysis failed: {e}")
        
        # Fallback
        return {
            "diy_option": {
                "estimated_hours": 8,
                "skill_level_required": "Intermediate",
                "difficulty_rating": "Moderate",
                "time_commitment": "One weekend",
                "learning_curve": "Moderate - watch tutorials"
            },
            "professional_option": {
                "estimated_cost_low": 500,
                "estimated_cost_high": 1500,
                "typical_hourly_rate": 75,
                "estimated_hours": 8,
                "contractor_type": "General Contractor"
            },
            "cost_comparison": {
                "diy_savings": 800,
                "diy_savings_percentage": 60,
                "recommendation": "Consider your skill level and time availability"
            }
        }

    async def _detect_safety_hazards(
        self,
        images: List[Any],
        project_description: str
    ) -> Dict[str, Any]:
        """
        Detect safety hazards from images and project description.
        
        Args:
            images: PIL images
            project_description: Project description
            
        Returns:
            Safety observations
        """
        logger.info("⚠️  Detecting safety hazards...")
        
        prompt = f"""Analyze these images for safety hazards related to: {project_description}

Return JSON:
{{
  "immediate_hazards": ["Hazard 1", "Hazard 2"] or [],
  "potential_issues": ["Issue 1", "Issue 2"],
  "testing_recommended": ["Test type 1"] or [],
  "safety_notes": "Key safety considerations"
}}

Look for:
- Electrical hazards (exposed wiring, old outlets)
- Structural concerns (cracks, sagging, water damage)
- Asbestos potential (old tiles, popcorn ceiling, insulation)
- Lead paint (pre-1978 homes)
- Mold or water damage
- Ventilation issues
- Fall hazards

Be specific but don't over-warn. Only flag real concerns visible in images."""

        try:
            content_parts = [prompt] + images if images else [prompt]
            
            response = await self.model.generate_content_async(
                content_parts,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.2,
                    max_output_tokens=2048,  # Increased to prevent JSON truncation (was 1024)
                    response_mime_type="application/json"
                )
            )
            
            result = extract_json_from_response(response.text)
            
            if result and isinstance(result, dict):
                hazards_count = len(result.get("immediate_hazards", []))
                issues_count = len(result.get("potential_issues", []))
                logger.info(f"✅ Safety check: {hazards_count} hazards, {issues_count} potential issues")
                return result
                
        except Exception as e:
            logger.error(f"Safety hazard detection failed: {e}")
        
        # Fallback - no hazards detected
        return {
            "immediate_hazards": [],
            "potential_issues": [],
            "testing_recommended": [],
            "safety_notes": "No obvious hazards detected in images. Always follow safety guidelines."
        }

    async def _analyze_required_tools(
        self,
        project_description: str,
        material_calculations: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Analyze required tools for the project.
        
        Args:
            project_description: Project description
            material_calculations: Material calculations
            
        Returns:
            Tool requirements and costs
        """
        logger.info("🔧 Analyzing required tools...")
        
        prompt = f"""List tools needed for: {project_description}

Materials: {[m.get('material_name', '') for m in material_calculations.get('materials', [])[:5]]}

Return JSON:
{{
  "required_tools": [
    {{
      "tool_name": "Tool name",
      "category": "basic" | "specialty",
      "purchase_cost": number (CAD) or null,
      "rental_cost_per_day": number (CAD) or null,
      "recommendation": "Purchase" | "Rent" | "Borrow",
      "notes": "Why needed"
    }}
  ],
  "total_tool_cost": {{
    "purchase_all": number (CAD),
    "rental_recommended": number (CAD),
    "assuming_basic_tools": number (CAD)
  }},
  "basic_tools_assumed": ["hammer", "tape measure", ...],
  "specialty_tools_needed": ["tool1", "tool2"]
}}

Assume DIYer has basic hand tools. Focus on specialty/power tools needed.
Use realistic Canadian home improvement store pricing (Home Depot, RONA)."""

        try:
            response = await self.model.generate_content_async(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3,
                    max_output_tokens=2048,
                    response_mime_type="application/json"
                )
            )
            
            result = extract_json_from_response(response.text)
            
            if result and isinstance(result, dict):
                tools_count = len(result.get("required_tools", []))
                logger.info(f"✅ Tool analysis: {tools_count} tools identified")
                return result
                
        except Exception as e:
            logger.error(f"Tool analysis failed: {e}")
        
        # Fallback
        return {
            "required_tools": [],
            "total_tool_cost": {
                "purchase_all": 0,
                "rental_recommended": 0,
                "assuming_basic_tools": 0
            },
            "basic_tools_assumed": ["hammer", "tape measure", "level", "safety glasses"],
            "specialty_tools_needed": []
        }

    async def _estimate_timeline(
        self,
        project_description: str,
        labor_costs: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Estimate project timeline for DIY and Professional.
        
        Args:
            project_description: Project description
            labor_costs: Labor cost analysis
            
        Returns:
            Timeline estimates
        """
        logger.info("⏱️ Estimating project timeline...")
        
        diy_hours = labor_costs.get("diy_option", {}).get("estimated_hours", 8)
        pro_hours = labor_costs.get("professional_option", {}).get("estimated_hours", 4)
        
        # Convert hours to timeline
        def hours_to_timeline(hours: float, is_diy: bool) -> str:
            if is_diy:
                # DIY: Assume 4-6 hours per day on weekends
                days = hours / 5
                if days <= 2:
                    return "One weekend"
                elif days <= 5:
                    return "2-3 days"
                elif days <= 10:
                    return "1-2 weeks"
                else:
                    return f"{int(days / 5)} weeks"
            else:
                # Professional: Full work days
                days = hours / 8
                if days < 1:
                    return "1 day"
                elif days <= 3:
                    return f"{int(days)} days"
                elif days <= 7:
                    return "1 week"
                else:
                    return f"{int(days / 5)} weeks"
        
        return {
            "diy": hours_to_timeline(diy_hours, True),
            "professional": hours_to_timeline(pro_hours, False),
            "diy_hours": diy_hours,
            "professional_hours": pro_hours,
            "notes": "Timelines are estimates and may vary based on skill level, unforeseen issues, and weather (for exterior projects)"
        }


# Create singleton instance
material_calculator_service = MaterialCalculatorService()

