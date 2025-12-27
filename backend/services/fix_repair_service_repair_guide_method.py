    async def generate_repair_guide(
        self,
        problem_description: str,
        diagnosis: Dict[str, Any],
        image_bytes: Optional[bytes] = None
    ) -> Optional[DIYGuide]:
        """
        Generate comprehensive DIY repair guide with step images and YouTube videos.
        
        Args:
            problem_description: Original problem description
            diagnosis: Diagnosis result from _diagnose_problem
            image_bytes: Optional image of the problem
            
        Returns:
            DIYGuide with steps, images, videos, and instructions
        """
        try:
            logger.info("📖 Generating comprehensive DIY repair guide...")
            
            # Extract key info
            issue_type = diagnosis.get('likely_cause', 'Unknown')
            severity = diagnosis.get('severity', 'Unknown')
            safety_level = diagnosis.get('safety_level', 'caution_required')
            diy_feasible = severity.lower() not in ['critical', 'severe', 'dangerous']
            
            # Skip if professional required
            if not diy_feasible:
                logger.info(f"Professional required (severity: {severity}) - skipping guide")
                return None
            
            # Build comprehensive prompt with image and video generation
            prompt = f"""Generate a comprehensive DIY repair guide with visual aids and video tutorials for:

PROBLEM: {problem_description}
DIAGNOSIS: {issue_type}
SEVERITY: {severity}
SAFETY: {safety_level}

IMPORTANT: This guide must include:
1. Step-by-step images (AI-generated for each step)
2. YouTube video tutorials
3. Before/after transformation images
4. Progress visualization images

Generate complete JSON with:

1. **Title**: Clear action-oriented title
2. **Summary**: Brief overview (2-3 sentences)
3. **Project Details**:
   - project_type: "technical_repair"
   - total_time_minutes: Total estimated time
   - difficulty_level: 1-10 scale
   - estimated_cost_diy: Materials cost only
   - estimated_cost_professional: Including labor

4. **Before/After Transformation** (REQUIRED):
   - transformation_before_image: Original image (if provided)
   - transformation_after_image: AI-generated showing completed repair
   - transformation_prompt: Description of what changed

5. **Progress Images**: Generate 3-4 progress images showing:
   - Initial state
   - Mid-repair
   - Near completion
   - Final result

6. **Things You Need**:
   Materials:
   - item, quantity, purpose, estimated_cost
   - supplier_links: [{{name: "Home Depot", url: "product_url", price: X, in_stock: true}}]
   
   Tools:
   - name, required, alternative, can_rent, rental_cost_per_day
   
   Safety Equipment:
   - name, required, note

7. **Steps** (5-10 steps) - EACH STEP MUST HAVE:
   - step_number
   - title (action-oriented)
   - estimated_time_minutes
   - difficulty (easy/medium/hard)
   - instructions: [numbered sub-steps]
   - why_it_matters
   - safety_warnings: []
   - tools_needed: []
   - materials_needed: []
   - common_mistakes: []
   - pro_tips: []
   - visual_checkpoint: "What success looks like"
   
   **VISUAL AIDS FOR EACH STEP**:
   - image_prompt: "Detailed prompt for AI to generate step visualization"
   - generated_image_url: "base64_data_or_url" (AI-generated image showing this step)
   - video_tutorial_url: "YouTube URL showing this specific technique"

8. **YouTube Videos**: Find 3-5 relevant tutorials:
   - title, url, channel_name, thumbnail_url, duration, view_count
   - Focus on repair tutorials for this specific issue

9. **Safety Overview**:
   - List all safety_hazards with type, severity, precautions
   - required_ppe: []

10. **When to Call Professional**:
    - List situations requiring licensed contractor
    - permits_required: true/false
    - permit_details if applicable

11. **Building Codes** (BC Building Code):
    - Relevant code references if applicable

12. **Quality Checks**: Post-repair verification steps

13. **Troubleshooting**: Common issues and solutions

14. **References**: Include YouTube videos and building codes

VISUAL REQUIREMENTS:
- Each step needs an image_prompt for AI generation
- Generate before/after transformation
- Include 3-4 progress visualization images
- Use youtube_search_tool to find relevant tutorials

Location: Vancouver, BC, Canada
Building Codes: BC Building Code
Measurements: Imperial and Metric
Suppliers: Home Depot, Lowes, Canadian Tire"""

            # Prepare content
            content_parts = [types.Part.from_text(text=prompt)]
            
            if image_bytes:
                content_parts.append(
                    types.Part.from_bytes(
                        data=image_bytes,
                        mime_type='image/jpeg'
                    )
                )
            
            # Call DIY guide agent (has youtube_search_tool and image generation)
            logger.info("Calling DIY guide agent with visual aids...")
            response = await asyncio.to_thread(
                self.diy_guide_agent.generate_content,
                contents=[types.Content(role='user', parts=content_parts)]
            )
            
            if response and response.text:
                # Parse JSON
                guide_data = extract_json_from_response(response.text)
                
                if guide_data:
                    guide = DIYGuide(**guide_data)
                    
                    # Log what we got
                    logger.info(f"✅ Guide generated:")
                    logger.info(f"  - {len(guide.steps)} steps")
                    logger.info(f"  - Difficulty: {guide.difficulty_level}/10")
                    logger.info(f"  - YouTube videos: {len(guide.youtube_videos or [])}")
                    logger.info(f"  - Progress images: {len(guide.progress_images or [])}")
                    
                    # Count steps with images
                    steps_with_images = sum(1 for s in guide.steps if s.generated_image_url)
                    logger.info(f"  - Steps with images: {steps_with_images}/{len(guide.steps)}")
                    
                    return guide
                else:
                    logger.warning("Failed to parse guide JSON")
                    return None
            else:
                logger.warning("Empty response from DIY guide agent")
                return None
                
        except Exception as e:
            logger.error(f"DIY guide generation failed: {e}", exc_info=True)
            return None
