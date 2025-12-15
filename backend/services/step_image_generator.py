"""
Step Image Generation Module
Generates visual guides for DIY steps using Gemini image generation
"""

import logging
import base64
from typing import List, Optional
from PIL import Image
import io
from pathlib import Path
from datetime import datetime

from config import settings
from services.image_generation_service import image_generation_service  # Import for GCS upload

logger = logging.getLogger(__name__)


class StepImageGenerator:
    """Generate step-by-step visual guides using Gemini image generation"""
    
    def __init__(self):
        self.model_name = "gemini-2.5-flash-image"  # Nano Banana for fast 1K images
        
        # Create directory for saving generated images
        self.save_directory = Path("generated_images/diy_guides")
        self.save_directory.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Step Image Generator initialized with {self.model_name}")
        logger.info(f"Saving images to: {self.save_directory.absolute()}")
    
    async def generate_step_visualization(
        self,
        step_number: int,
        step_title: str,
        instructions: List[str],
        project_type: str,
        context_image: Optional[bytes] = None,
        all_images: Optional[List[bytes]] = None,  # NEW: All uploaded images
        image_roles: Optional[dict] = None,  # NEW: Image classifications
        annotations: Optional[List[str]] = None,
        dimensions: Optional[dict] = None,
        mode: Optional[str] = None
    ) -> Optional[str]:
        """
        Generate a visual illustration for a specific DIY step using Gemini.

        Args:
            step_number: The step number
            step_title: Title of the step
            instructions: List of instruction texts
            project_type: Type of project (kitchen, bathroom, etc.)
            context_image: Optional base image for context (enables dimension extraction)
            annotations: Optional list of annotations/callouts
            dimensions: Optional dimension dict with 'width' and 'height' keys
            mode: Optional mode override ('assembly', 'renovation', 'repair', 'landscaping')

        Returns:
            Base64 encoded image or None if generation fails
        """
        try:
            # Use google.genai client (newer API)
            from google import genai

            client = genai.Client(api_key=settings.gemini_api_key)

            # Extract dimensions from context image if not provided
            if context_image and not dimensions:
                try:
                    context_pil = Image.open(io.BytesIO(context_image))
                    dimensions = {
                        'width': context_pil.width,
                        'height': context_pil.height
                    }
                    logger.info(f"📐 Extracted dimensions from context image: {dimensions['width']}x{dimensions['height']}")
                except Exception as e:
                    logger.warning(f"⚠️ Could not extract dimensions from context image: {e}")

            # Build detailed mode-specific prompt
            prompt = self._build_step_image_prompt(
                step_number,
                step_title,
                instructions,
                project_type,
                annotations,
                dimensions,
                mode
            )

            # Log the detected/specified mode
            detected_mode = mode or self._classify_step_mode(step_title, instructions, project_type)
            logger.info(f"\n{'=' * 80}")
            logger.info(f"🎨 GENERATING STEP IMAGE {step_number}")
            logger.info(f"{'=' * 80}")
            logger.info(f"📝 Title: {step_title}")
            logger.info(f"🎯 Mode: {detected_mode.upper()}")
            logger.info(f"📋 Project Type: {project_type}")
            logger.info(f"🖼️  Context Image: {'Yes' if context_image else 'No'}")
            logger.info(f"📏 Dimensions: {dimensions if dimensions else 'None'}")
            logger.info(f"🧱 Materials Detected: {detected_materials if detected_materials else 'None'}")
            
            # NEW: Select optimal images for this step (if multi-image available)
            selected_images = []
            if all_images and image_roles:
                from services.step_image_matcher import StepImageMatcher
                matcher = StepImageMatcher()
                
                # Build step dict for matcher
                step_dict = {
                    "step_number": step_number,
                    "title": step_title,
                    "description": instruction_text
                }
                
                selected_indices = matcher.select_for_step(step_dict, all_images, image_roles)
                selected_images = [all_images[i] for i in selected_indices]
                
                # Log selection
                summary = matcher.get_selection_summary(step_dict, selected_indices, image_roles)
                logger.info(f"\n{summary}")
                logger.info(f"🖼️  Reference Images: {len(selected_images)}")
            elif context_image:
                # Fallback to single context image
                selected_images = [context_image]
                logger.info(f"🖼️  Reference Images: 1 (context_image)")
            else:
                logger.info(f"🖼️  Reference Images: 0")
            
            logger.info(f"🤖 Model: gemini-3.0-pro-image")
            logger.info(f"{'=' * 80}")

            # Generate using gemini-3.0-pro-image (supports up to 14 references)
            contents = [prompt]

            # Add all selected images as references
            if selected_images:
                for idx, img_bytes in enumerate(selected_images):
                    img_pil = Image.open(io.BytesIO(img_bytes))
                    contents.append(img_pil)
                    logger.info(f"📎 Reference {idx+1}: {img_pil.width}x{img_pil.height}")

            logger.info(f"🚀 Sending request to gemini-3.0-pro-image...")
            response = client.models.generate_content(
                model="gemini-3.0-pro-image",  # Upgrade to Pro for multi-ref
                contents=contents
            )
            logger.info(f"✅ Received response from gemini-3.0-pro-image")
            
            # Extract image from response
            # google.genai returns images in response.candidates[0].content.parts[0].inline_data
            try:
                if hasattr(response, 'candidates') and response.candidates:
                    candidate = response.candidates[0]
                    if hasattr(candidate, 'content') and hasattr(candidate.content, 'parts'):
                        for part in candidate.content.parts:
                            if hasattr(part, 'inline_data') and part.inline_data:
                                # Get the image data (raw bytes from Gemini)
                                image_data = part.inline_data.data
                                logger.info(f"🔍 Image data type: {type(image_data)}")
                                
                                # Helper to decode if needed
                                def decode_if_base64(data):
                                    """
                                    Decode base64 data if necessary. The Gemini API may return:
                                    1. Raw bytes (starts with \x89PNG)
                                    2. Base64 string (starts with 'iVBOR')
                                    3. Base64 bytes (starts with b'iVBOR')
                                    """
                                    try:
                                        # Already raw PNG bytes
                                        if isinstance(data, bytes) and data[:4] == b'\x89PNG':
                                            logger.info("✅ Data is already raw PNG bytes")
                                            return data
                                        
                                        # Base64-encoded string
                                        if isinstance(data, str):
                                            # Check for base64 PNG prefix
                                            data_stripped = data.strip()
                                            if data_stripped.startswith('iVBOR'):
                                                logger.info("🔄 Decoding Base64 string...")
                                                return base64.b64decode(data_stripped)
                                            # Try to decode anyway (might be valid base64)
                                            try:
                                                decoded = base64.b64decode(data_stripped)
                                                if decoded[:4] == b'\x89PNG':
                                                    logger.info("🔄 Decoded base64 string to PNG")
                                                    return decoded
                                            except:
                                                pass
                                        
                                        # Base64-encoded bytes
                                        if isinstance(data, (bytes, bytearray)):
                                            # Check for base64 PNG prefix (bytes version)
                                            if data[:5] == b'iVBOR':
                                                logger.info("🔄 Decoding Base64 bytes...")
                                                return base64.b64decode(data)
                                            # Also try checking after stripping (might have whitespace)
                                            try:
                                                decoded = base64.b64decode(data)
                                                if decoded[:4] == b'\x89PNG':
                                                    logger.info("🔄 Decoded base64 bytes to PNG")
                                                    return decoded
                                            except:
                                                pass
                                                
                                    except Exception as e:
                                        logger.warning(f"⚠️ Failed to decode base64: {e}")
                                    return data

                                image_bytes = decode_if_base64(image_data)
                                
                                # Double check - sometimes it's double encoded
                                image_bytes = decode_if_base64(image_bytes)
                                
                                # Verify PNG header
                                if isinstance(image_bytes, bytes) and not image_bytes.startswith(b'\x89PNG'):
                                    logger.warning(f"⚠️ Warning: Saved image does not start with PNG signature. First bytes: {image_bytes[:10]!r}")

                                logger.info(f"✅ Generated {len(image_bytes)} bytes for Step {step_number}")
                                
                                # Save image to disk for debugging/backup (optional)
                                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                                safe_title = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in step_title)
                                safe_title = safe_title.replace(' ', '_')[:50]  # Limit length
                                filename = f"step_{(step_number or 0):02d}_{safe_title}_{timestamp}.png"
                                save_path = self.save_directory / filename
                                
                                # Save to local disk for backup/debugging
                                try:
                                    with open(save_path, 'wb') as f:
                                        f.write(image_bytes)
                                    logger.info(f"💾 Backup saved locally: {save_path}")
                                except Exception as e:
                                    logger.warning(f"Could not save local backup: {str(e)}")
                                
                                # Upload to GCS or encode as base64
                                try:
                                    save_result = await image_generation_service.save_image(
                                        image_bytes, 
                                        prefix=f"diy_step_{step_number:02d}"
                                    )
                                    
                                    if save_result and save_result.get("url"):
                                        image_url = save_result["url"]
                                        storage_type = save_result.get("storage", "unknown")
                                        logger.info(f"🎨 Step {step_number} image ready: {storage_type}")
                                        
                                        # Log URL preview
                                        if storage_type == "gcs":
                                            logger.info(f"🔗 GCS URL (expires in {settings.gcs_signed_url_expiration_days} days)")
                                        else:
                                            logger.info(f"📦 Base64 embedded ({len(image_url)} chars)")
                                        
                                        return image_url
                                    else:
                                        logger.error(f"❌ Failed to save image for step {step_number}")
                                        return None
                                        
                                except Exception as save_error:
                                    logger.error(f"❌ Error saving image: {str(save_error)}")
                                    # Emergency fallback: return base64 directly
                                    logger.info("🆘 Emergency fallback: returning base64")
                                    return f"data:image/png;base64,{base64.b64encode(image_bytes).decode()}"
                            elif hasattr(part, 'text') and part.text:
                                # Sometimes model returns text explaining why it couldn't generate
                                # Only warn if we haven't found an image yet
                                logger.info(f"ℹ️ Model returned text (might be accompanying image): {part.text[:100]}...")
                
                logger.warning(f"⚠️ No image generated for Step {step_number}")
                return None
            except Exception as extract_error:
                logger.error(f"Error extracting image from response: {str(extract_error)}")
                return None

            
        except ImportError as e:
            logger.error(f"❌ Import error - google.genai not available: {str(e)}")
            logger.error(f"   Install with: python -m pip install --upgrade google-genai")
            return None
        except AttributeError as e:
            logger.error(f"❌ Attribute error (API mismatch?): {str(e)}")
            logger.error(f"   Response object: {type(response)}")
            return None
        except Exception as e:
            logger.error(f"❌ Error generating step image: {str(e)}")
            logger.error(f"   Exception type: {type(e).__name__}")
            import traceback
            logger.error(f"   Traceback: {traceback.format_exc()}")
            return None
    
    def _classify_step_mode(
        self,
        step_title: str,
        instructions: List[str],
        project_type: str
    ) -> str:
        """
        Classify the step into one of four modes based on content analysis.
        Returns: 'assembly', 'renovation', 'repair', or 'landscaping'
        """
        combined_text = f"{step_title} {' '.join(instructions)} {project_type}".lower()

        # Landscaping indicators
        landscaping_keywords = ['plant', 'garden', 'lawn', 'tree', 'shrub', 'flower', 'soil', 'mulch', 'seed', 'landscape']
        if any(keyword in combined_text for keyword in landscaping_keywords):
            return 'landscaping'

        # Technical repair indicators
        repair_keywords = ['repair', 'fix', 'replace', 'electrical', 'plumbing', 'hvac', 'wiring', 'pipe', 'circuit', 'breaker', 'valve', 'leak']
        if any(keyword in combined_text for keyword in repair_keywords):
            return 'repair'

        # Assembly indicators
        assembly_keywords = ['assemble', 'attach', 'screw', 'bolt', 'connect', 'join', 'fasten', 'mount', 'install hardware', 'piece']
        if any(keyword in combined_text for keyword in assembly_keywords):
            return 'assembly'

        # Default to renovation for room transformations
        return 'renovation'

    def _build_step_image_prompt(
        self,
        step_number: int,
        step_title: str,
        instructions: List[str],
        project_type: str,
        annotations: Optional[List[str]] = None,
        dimensions: Optional[dict] = None,
        mode: Optional[str] = None
    ) -> str:
        """
        Build mode-specific prompt for step visualization.
        Implements strategies from TheVisualDivergence.md and AI Image Prompt Engineering.md
        """

        # Auto-detect mode if not provided
        if not mode:
            mode = self._classify_step_mode(step_title, instructions, project_type)

        instruction_text = "\n".join([f"{i+1}. {inst}" for i, inst in enumerate(instructions[:3])])

        # Build dimension constraints if provided
        dimension_constraint = ""
        if dimensions:
            width = dimensions.get('width', 2048)
            height = dimensions.get('height', 2048)
            aspect_ratio = width / height
            dimension_constraint = f"\nDimension Constraint: Maintain {width}x{height} aspect ratio ({aspect_ratio:.2f}:1). Preserve spatial proportions from original image."

        # Mode-specific prompt construction
        if mode == 'assembly':
            prompt = self._build_assembly_step_prompt(
                step_number, step_title, instruction_text, annotations, dimension_constraint
            )
        elif mode == 'renovation':
            prompt = self._build_renovation_step_prompt(
                step_number, step_title, instruction_text, project_type, annotations, dimension_constraint
            )
        elif mode == 'repair':
            prompt = self._build_repair_step_prompt(
                step_number, step_title, instruction_text, annotations, dimension_constraint
            )
        elif mode == 'landscaping':
            prompt = self._build_landscaping_step_prompt(
                step_number, step_title, instruction_text, annotations, dimension_constraint
            )
        else:
            # Fallback to generic
            prompt = self._build_generic_step_prompt(
                step_number, step_title, instruction_text, project_type, annotations, dimension_constraint
            )

        return prompt

    def _build_assembly_step_prompt(
        self,
        step_number: int,
        step_title: str,
        instruction_text: str,
        annotations: Optional[List[str]],
        dimension_constraint: str
    ) -> str:
        """
        DIY Assembly Mode: Focus on tool/part clarity with exploded views.
        Based on TheVisualDivergence.md - "Action Clarity" strategy
        """
        prompt = f"""Create a technical assembly diagram for DIY furniture/hardware installation.

STEP {step_number}: {step_title}

Instructions to visualize:
{instruction_text}

SUBJECT DEFINITION:
- Render an exploded isometric view showing all components separated along the vertical Y-axis
- Each part should be clearly visible with 10cm visual separation intervals
- Show the assembly action in progress with directional arrows

GEOMETRIC CONSTRAINT:
- Isometric perspective (30° angle) for dimensional accuracy
- Components maintain consistent scale and proportion
- Parts labeled with letters (A, B, C...) using leader lines{dimension_constraint}

STYLE MODIFIER:
- Clean technical illustration with white background
- Vector line-art aesthetic, black outlines, minimal shading
- Sharp focus throughout (no depth of field blur)
- Professional assembly manual quality (IKEA-style)

TEXT RENDERING (Nano Banana capability):
- Render 'Step {step_number}' in a clean circular badge at top-left
- Add part labels (A, B, C) with legible sans-serif font
- Include measurement annotations if dimensions are mentioned
- Use arrow labels to show assembly direction

NEGATIVE PROMPTS:
- No human hands or people
- No photorealistic rendering (keep it technical)
- No cluttered backgrounds or decorative elements
- No ambiguous part positions"""

        if annotations:
            prompt += f"\n\nKEY ANNOTATIONS:\n" + "\n".join([f"• {ann}" for ann in annotations])

        return prompt

    def _build_renovation_step_prompt(
        self,
        step_number: int,
        step_title: str,
        instruction_text: str,
        project_type: str,
        annotations: Optional[List[str]],
        dimension_constraint: str
    ) -> str:
        """
        Renovation Mode: Focus on space clarity with structure preservation.
        Based on TheVisualDivergence.md - "Material Swap" and "Structural Cutaway" strategies
        """
        prompt = f"""Create a photorealistic renovation visualization for a {project_type} transformation.

STEP {step_number}: {step_title}

Instructions to visualize:
{instruction_text}

SUBJECT DEFINITION:
- Show the room/space with the specific change being made
- PRESERVE: All structural elements (walls, windows, doors, ceiling height, floor plan)
- CHANGE: Only the materials/finishes mentioned in the instructions
- Use "before-during" split view if showing demolition or preparation

GEOMETRIC CONSTRAINT:
- Wide-angle interior perspective (16-24mm equivalent)
- Maintain exact room geometry and spatial relationships
- Lock camera position and lighting from original reference{dimension_constraint}

STYLE MODIFIER:
- Photorealistic architectural visualization (4K quality)
- Accurate material physics (reflections, textures, light interaction)
- Professional interior design rendering standards
- Natural lighting that matches the space's window positions

STRUCTURE PRESERVATION (Critical):
- Do NOT alter wall positions, ceiling height, or floor plan
- Do NOT change window/door locations or sizes
- Do NOT modify architectural features unless explicitly mentioned
- Preserve all shadows, reflections, and ambient occlusion from original scene

TEXT RENDERING:
- Add 'Step {step_number}' label in bottom-right corner
- Include measurement callouts if dimensions are specified
- Label materials being installed (e.g., "New Oak Flooring", "Subway Tile")

NEGATIVE PROMPTS:
- No structural changes to the room
- No altered room dimensions
- No changed lighting conditions
- No unrealistic material physics"""

        if annotations:
            prompt += f"\n\nKEY POINTS:\n" + "\n".join([f"• {ann}" for ann in annotations])

        return prompt

    def _build_repair_step_prompt(
        self,
        step_number: int,
        step_title: str,
        instruction_text: str,
        annotations: Optional[List[str]],
        dimension_constraint: str
    ) -> str:
        """
        Technical Repair Mode: Focus on safety and accuracy with X-ray vision.
        Based on TheVisualDivergence.md - "X-Ray Vision" and "Code Compliance" strategies
        """
        prompt = f"""Create a technical repair diagram with safety compliance labeling.

STEP {step_number}: {step_title}

Instructions to visualize:
{instruction_text}

SUBJECT DEFINITION:
- Show a structural cutaway view revealing internal components
- Use "X-ray vision" to display hidden systems (wiring, pipes, ducts)
- Highlight the specific component being repaired with color coding
- Show proper tool usage and hand positioning (POV shot)

GEOMETRIC CONSTRAINT:
- Orthographic cutaway view (section cut through the system)
- Use dimension arrows to show clearances and measurements
- Maintain accurate scale for all components{dimension_constraint}

STYLE MODIFIER:
- Technical blueprint aesthetic with clean line-art
- Color coding: Blue for water, Red for hot, Yellow for electrical, Green for safe zones
- Professional technical documentation quality
- High contrast for clarity

SAFETY LABELING (ANSI/OSHA Compliance):
- Render safety warnings in YELLOW background with BLACK text
- Include "CAUTION" or "WARNING" signal words for hazards
- Add electrical safety labels (voltage warnings, lockout/tagout)
- Show required PPE (safety glasses, gloves) as icons

TEXT RENDERING:
- 'Step {step_number}' badge at top-left
- Part identification labels with model numbers
- Measurement callouts for critical dimensions
- Safety warning text in bold sans-serif font

SEARCH GROUNDING (if applicable):
- Verify part numbers and specifications via Google Search
- Ensure code compliance (NEC, UPC, IRC) for the repair type
- Use accurate manufacturer part diagrams

NEGATIVE PROMPTS:
- No unsafe practices shown
- No missing safety equipment
- No unlabeled hazards
- No ambiguous wiring/pipe colors"""

        if annotations:
            prompt += f"\n\nSAFETY NOTES:\n" + "\n".join([f"⚠️ {ann}" for ann in annotations])

        return prompt

    def _build_landscaping_step_prompt(
        self,
        step_number: int,
        step_title: str,
        instruction_text: str,
        annotations: Optional[List[str]],
        dimension_constraint: str
    ) -> str:
        """
        Landscaping Mode: Focus on biological accuracy with seasonal simulation.
        Based on Nano Banana Pro in Technical Documentation.md - "Botanical Accuracy" strategy
        """
        prompt = f"""Create a landscape design visualization with botanical accuracy.

STEP {step_number}: {step_title}

Instructions to visualize:
{instruction_text}

SUBJECT DEFINITION:
- Show the outdoor space with plants at mature size (3-5 years growth)
- Use scientific nomenclature for plant species (Latin names)
- Display proper spacing based on mature plant width
- Show seasonal appearance (specify spring/summer/fall/winter if relevant)

GEOMETRIC CONSTRAINT:
- Eye-level or slightly elevated perspective (5-6 feet height)
- Accurate scale for plant sizes and spacing
- Show property boundaries and hardscape elements{dimension_constraint}

STYLE MODIFIER:
- Natural outdoor photography aesthetic
- Soft natural lighting (golden hour or overcast)
- Photorealistic plant rendering with accurate leaf/flower details
- Professional landscape architecture visualization

BOTANICAL ACCURACY (Search Grounding):
- Verify plant species are appropriate for the USDA Hardiness Zone
- Ensure sun/shade requirements match the site conditions
- Use accurate plant morphology (leaf shape, flower color, growth habit)
- Show correct seasonal characteristics

TEXT RENDERING:
- 'Step {step_number}' label in corner
- Plant labels with common and scientific names
- Spacing measurements between plants
- USDA Zone indicator if relevant

TEMPORAL SIMULATION:
- Show plants at specified maturity (default: 3 years)
- Include seasonal indicators (blooms, fall color, winter structure)
- Display growth progression if multi-year plan

NEGATIVE PROMPTS:
- No fantasy or non-existent plant species
- No plants inappropriate for the climate zone
- No incorrect plant sizes or spacing
- No unrealistic growth rates"""

        if annotations:
            prompt += f"\n\nPLANTING NOTES:\n" + "\n".join([f"🌱 {ann}" for ann in annotations])

        return prompt

    def _build_generic_step_prompt(
        self,
        step_number: int,
        step_title: str,
        instruction_text: str,
        project_type: str,
        annotations: Optional[List[str]],
        dimension_constraint: str
    ) -> str:
        """Fallback generic prompt for unclassified steps"""
        prompt = f"""Create a clear, professional instructional diagram for a {project_type} step.

STEP {step_number}: {step_title}

Instructions to visualize:
{instruction_text}

Style Requirements:
- Technical illustration style with clean lines
- Isometric or side-view perspective (whichever shows the action best)
- Clear step numbers and labels
- Professional quality, suitable for a DIY guide
- Show the specific action being performed
- Include measurement indicators if relevant
- Use arrows and callouts to highlight key points{dimension_constraint}

Color Palette:
- Primary: Blues and whites for background
- Accents: Orange/yellow for important elements and warnings
- Tools: Realistic metallic colors
- Materials: Natural, realistic colors

Focus on:
- Clarity over artistic detail
- Showing the "before" state transitioning to "during" the step
- Clear visibility of tools and materials in use
- Safety equipment if mentioned

TEXT RENDERING:
- Render 'Step {step_number}' in a clean badge at top-left
- Add labels and measurements as needed

DO NOT include:
- People/hands (focus on the work itself)
- Text paragraphs (use minimal labels only)
- Cluttered backgrounds"""

        if annotations:
            prompt += f"\n\nKey Points to Annotate:\n" + "\n".join([f"• {ann}" for ann in annotations])

        return prompt

    async def generate_batch_step_images(
        self,
        steps: List[dict],
        project_type: str,
        context_image: Optional[bytes] = None,
        all_images: Optional[List[bytes]] = None,  # NEW
        image_roles: Optional[dict] = None,  # NEW
        max_images: int = 6,
        dimensions: Optional[dict] = None
    ) -> dict:
        """
        Generate images for multiple steps concurrently with dimension preservation.

        Args:
            steps: List of step dictionaries with step_number, title, instructions
            project_type: Type of project
            context_image: Optional base image (dimensions will be extracted if not provided)
            max_images: Maximum number of images to generate
            dimensions: Optional dimension dict with 'width' and 'height' keys

        Returns:
            Dictionary mapping step_number -> image_data
        """
        import asyncio

        # Extract dimensions from context image if not provided
        if context_image and not dimensions:
            try:
                context_pil = Image.open(io.BytesIO(context_image))
                dimensions = {
                    'width': context_pil.width,
                    'height': context_pil.height
                }
                logger.info(f"📐 Using context image dimensions: {dimensions['width']}x{dimensions['height']}")
            except Exception as e:
                logger.warning(f"⚠️ Could not extract dimensions: {e}")

        # Select most important steps (complex ones)
        important_steps = self._select_important_steps(steps, max_images)

        logger.info(f"🎨 Generating {len(important_steps)} step visualizations with mode-specific prompts")

        # Generate concurrently
        tasks = []
        for step in important_steps:
            tasks.append(
                self.generate_step_visualization(
                    step_number=step['step_number'],
                    step_title=step['title'],
                    instructions=step['instructions'],
                    project_type=project_type,
                    context_image=context_image,
                    all_images=all_images,  # NEW: Pass all images
                    image_roles=image_roles,  # NEW: Pass classifications
                    annotations=step.get('pro_tips', [])[:2],
                    dimensions=dimensions  # Pass dimensions through
                )
            )
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Map results to step numbers
        step_images = {}
        for i, result in enumerate(results):
            if isinstance(result, str) and result:  # Successfully generated
                step_images[important_steps[i]['step_number']] = result
            elif isinstance(result, Exception):
                logger.error(f"Step {important_steps[i]['step_number']} generation failed: {result}")
        
        logger.info(f"✅ Successfully generated {len(step_images)}/{len(important_steps)} images")
        return step_images
    
    def _select_important_steps(self, steps: List[dict], max_count: int) -> List[dict]:
        """
        Select the most important steps to visualize.
        Prioritize: difficult steps, safety-critical steps, complex instructions
        """
        if len(steps) <= max_count:
            return steps
        
        # Score each step
        scored_steps = []
        for step in steps:
            score = 0
            
            # Difficulty score
            difficulty_map = {"easy": 1, "medium": 2, "hard": 3, "expert": 4}
            score += difficulty_map.get(step.get('difficulty', 'medium'), 2)
            
            # Safety warnings boost priority
            score += len(step.get('safety_warnings', [])) * 2
            
            # Long instruction lists indicate complexity
            score += min(len(step.get('instructions', [])), 5)
            
            # Common mistakes indicate trickiness
            score += len(step.get('common_mistakes', []))
            
            scored_steps.append((score, step))
        
        # Sort by score descending and take top N
        scored_steps.sort(reverse=True, key=lambda x: x[0])
        return [step for score, step in scored_steps[:max_count]]
    
    def create_before_after_comparison(
        self,
        before_image: bytes,
        after_image: bytes
    ) -> str:
        """
        Create a side-by-side before/after comparison image.
        
        Returns:
            Base64 encoded comparison image
        """
        try:
            from PIL import Image, ImageDraw, ImageFont
            
            # Load images
            before = Image.open(io.BytesIO(before_image))
            after = Image.open(io.BytesIO(after_image))
            
            # Resize to same dimensions
            target_height = 800
            aspect_before = before.width / before.height
            aspect_after = after.width / after.height
            
            before = before.resize((int(target_height * aspect_before), target_height))
            after = after.resize((int(target_height * aspect_after), target_height))
            
            # Create side-by-side canvas
            total_width = before.width + after.width + 40  # 40px gap
            canvas = Image.new('RGB', (total_width, target_height + 80), color=(255, 255, 255))
            
            # Paste images
            canvas.paste(before, (20, 60))
            canvas.paste(after, (before.width + 20, 60))
            
            # Add labels
            draw = ImageDraw.Draw(canvas)
            try:
                font = ImageFont.truetype("arial.ttf", 32)
            except:
                font = ImageFont.load_default()
            
            draw.text((before.width // 2, 20), "BEFORE", fill=(100, 100, 100), font=font)
            draw.text((before.width + after.width // 2 + 20, 20), "AFTER", fill=(50, 150, 50), font=font)
            
            # Convert to base64
            buffer = io.BytesIO()
            canvas.save(buffer, format='PNG')
            image_data = base64.b64encode(buffer.getvalue()).decode('utf-8')
            
            return f"data:image/png;base64,{image_data}"
            
        except Exception as e:
            logger.error(f"Error creating before/after: {str(e)}")
            return None


# Global instance
step_image_generator = StepImageGenerator()
