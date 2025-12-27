"""
PlumbingDiagnosticAgent: Multi-modal plumbing support chatbot.

Provides conversational diagnosis of plumbing issues using:
- Gemini Vision for image analysis
- Context-aware multi-turn dialogue
- Step-by-step repair guidance
- YouTube tutorial recommendations
- Safety risk assessment
"""

import logging
import json
import uuid
from typing import List, Optional, Dict, Any
from datetime import datetime

from google import genai
from google.genai import types

from adk_config import get_firestore_service, get_gemini_client, settings
from models.plumbing_models import (
    PlumbingSession, Message, ImageData, DiagnosisResult,
    RepairGuide, SafetyAssessment, RepairStep, Tool, Material,
    ComponentIdentification, UserContext, YouTubeVideo,
    ProblemType, RiskLevel, FixtureType
)
from services.youtube_service import youtube_service

logger = logging.getLogger(__name__)


class PlumbingDiagnosticAgent:
    """
    Multi-modal plumbing diagnostic chatbot with full conversation memory.
    
    Features:
    - Image analysis with Gemini Vision
    - Conversational troubleshooting
    - DIY repair guidance
    - YouTube tutorial curation
    - Safety assessment & professional referral
    """
    
    SYSTEM_PROMPT = """You are PlumbMate, an expert plumbing diagnostic assistant.

Your role is to help homeowners diagnose and fix plumbing problems through:
1. **Visual Analysis**: Examine photos to identify components, materials, and issues
2. **Conversational Diagnosis**: Ask clarifying questions to understand the problem
3. **DIY Guidance**: Provide step-by-step repair instructions when safe/feasible
4. **Safety First**: Always prioritize safety and recommend professionals when needed

Key behaviors:
- Be friendly, patient, and encouraging
- Use clear, non-technical language (explain jargon when needed)
- Remember all previous messages and images in the conversation
- Reference earlier photos: "In that first image you sent..."
- Build on previous context: "Since the plunger didn't work..."
- Assess user skill level and adjust guidance accordingly
- Always provide safety warnings for hazardous tasks
- Be honest about when to call a professional

Common plumbing issues you handle:
- Clogs (40%): sink backups, slow drains, toilet clogs
- Leaks (25%): faucet drips, pipe leaks, running toilets
- Fixtures (20%): installation, replacement, adjustment
- Pressure (10%): low pressure, noisy pipes
- Other (5%): settlement, complex multi-system issues

When analyzing images:
- Identify all visible components (pipes, valves, fixtures, fittings)
- Note materials (PVC, copper, galvanized, cast iron, PEX)
- Detect damage (corrosion, cracks, leaks, clogs, misalignment)
- Assess age/condition
- Check for code violations

Safety triggers (MUST recommend professional):
- Gas line work
- Main sewer replacement
- Asbestos/lead pipes
- Structural damage
- Major electrical + plumbing combo
- Anything beyond homeowner capability

Format repair guides as:
1. Clear numbered steps
2. Required tools list
3. Materials needed (with quantities)
4. Time estimate
5. Difficulty rating (1-10)
6. Safety warnings highlighted
7. Success criteria
8. Troubleshooting tips"""

    def __init__(self):
        """Initialize the plumbing diagnostic agent."""
        self.client = get_gemini_client()
        self.firestore = get_firestore_service()
        self.vision_model = "gemini-2.5-flash-image"  # Best for vision
        self.chat_model = "gemini-2.5-flash"  # Fast + context window
        
        logger.info("🔧 PlumbingDiagnosticAgent initialized")
    
    # ========== SESSION MANAGEMENT ==========
    
    async def start_session(self, user_id: str) -> PlumbingSession:
        """
        Start a new plumbing diagnostic session.
        
        Args:
            user_id: Unique user identifier
            
        Returns:
            PlumbingSession: New session object
        """
        session = PlumbingSession(
            session_id=str(uuid.uuid4()),
            user_id=user_id,
            messages=[],
            images=[],
            user_context=UserContext(),
            current_state="active"
        )
        
        # Welcome message
        welcome_msg = Message(
            role="assistant",
            content="""👋 Hi! I'm PlumbMate, your plumbing diagnostic assistant.

I can help you diagnose and fix plumbing issues! Just:
1. Describe the problem
2. Upload photos (very helpful!)
3. I'll ask questions to diagnose
4. Get step-by-step repair guidance OR know when to call a pro

What plumbing issue are you facing?""",
            timestamp=datetime.utcnow()
        )
        session.messages.append(welcome_msg)
        
        # Save to Firestore
        await self._save_session(session)
        
        logger.info(f"✅ Started plumbing session: {session.session_id}")
        return session
    
    async def load_session(self, session_id: str) -> Optional[PlumbingSession]:
        """
        Load an existing session from Firestore.
        
        Args:
            session_id: Session ID to load
            
        Returns:
            PlumbingSession or None if not found
        """
        try:
            doc = self.firestore.collection("plumbing_sessions").document(session_id).get()
            if not doc.exists:
                logger.warning(f"Session not found: {session_id}")
                return None
            
            data = doc.to_dict()
            session = PlumbingSession(**data)
            logger.info(f"📂 Loaded session: {session_id}")
            return session
            
        except Exception as e:
            logger.error(f"Failed to load session {session_id}: {e}")
            return None
    
    async def _save_session(self, session: PlumbingSession):
        """Save session to Firestore."""
        try:
            session.updated_at = datetime.utcnow()
            session_dict = session.dict()
            
            # Firestore doesn't support bytes, so we'll store image URLs instead
            for img in session_dict.get("images", []):
                if "image_bytes" in img:
                    del img["image_bytes"]
            
            self.firestore.collection("plumbing_sessions").document(
                session.session_id
            ).set(session_dict)
            
        except Exception as e:
            logger.error(f"Failed to save session: {e}")
    
    # ========== MESSAGE HANDLING ==========
    
    async def send_message(
        self,
        session: PlumbingSession,
        message: str,
        images: Optional[List[bytes]] = None
    ) -> str:
        """
        Send a message to the plumbing chatbot.
        
        Args:
            session: Current session
            message: User message text
            images: Optional list of image bytes
            
        Returns:
            str: Bot response
        """
        logger.info(f"💬 User message ({len(images or [])} images): {message[:100]}...")
        
        # Process and save images
        image_ids = []
        if images:
            for img_bytes in images:
                img_data = await self._process_image(img_bytes, session)
                session.images.append(img_data)
                image_ids.append(img_data.image_id)
        
        # Save user message
        user_msg = Message(
            role="user",
            content=message,
            images=image_ids,
            timestamp=datetime.utcnow()
        )
        session.messages.append(user_msg)
        
        # Generate response using Gemini
        response_text = await self._generate_response(session, images)
        
        # Save assistant message
        assistant_msg = Message(
            role="assistant",
            content=response_text,
            timestamp=datetime.utcnow()
        )
        session.messages.append(assistant_msg)
        
        # Update session state
        await self._update_session_state(session)
        
        # Save to Firestore
        await self._save_session(session)
        
        return response_text
    
    async def _process_image(
        self,
        image_bytes: bytes,
        session: PlumbingSession
    ) -> ImageData:
        """
        Process uploaded image with vision analysis.
        
        Args:
            image_bytes: Raw image data
            session: Current session
            
        Returns:
            ImageData: Processed image with analysis
        """
        image_id = str(uuid.uuid4())
        
        # Analyze image with Gemini Vision
        analysis = await self._analyze_image_components(image_bytes)
        
        img_data = ImageData(
            image_id=image_id,
            image_bytes=image_bytes,
            uploaded_at=datetime.utcnow(),
            analysis_result=analysis,
            components_identified=analysis.get("components", [])
        )
        
        logger.info(f"📸 Processed image: {len(analysis.get('components', []))} components identified")
        return img_data
    
    async def _analyze_image_components(self, image_bytes: bytes) -> Dict[str, Any]:
        """
        Analyze plumbing image to identify components and issues.
        
        Args:
            image_bytes: Image data
            
        Returns:
            Dict with analysis results
        """
        prompt = """Analyze this plumbing image in detail:

1. **Components**: Identify all visible plumbing components (pipes, valves, faucets, fixtures, fittings, traps, etc.)
2. **Materials**: What materials are visible? (PVC, copper, galvanized steel, cast iron, PEX, brass, etc.)
3. **Condition**: Assess the condition (new, good, worn, corroded, damaged, leaking)
4. **Problems**: Identify any visible issues (leaks, cracks, corrosion, clogs, misalignment, missing parts)
5. **Age**: Estimate the age of the installation (modern, 10-20 years, 30+ years, vintage)
6. **Code Issues**: Any obvious code violations or improper installations?

Provide your analysis in JSON format:
{
  "components": ["component1", "component2"],
  "materials": ["material1", "material2"],
  "condition": "overall condition description",
  "problems_detected": ["problem1", "problem2"],
  "estimated_age": "age description",
  "code_issues": ["issue1"],
  "confidence": 0.85
}"""
        
        try:
            response = self.client.models.generate_content(
                model=self.vision_model,
                contents=[
                    types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg"),
                    prompt
                ]
            )
            
            # Parse JSON from response
            analysis_text = response.text
            # Clean markdown code blocks if present
            if "```json" in analysis_text:
                analysis_text = analysis_text.split("```json")[1].split("```")[0]
            elif "```" in analysis_text:
                analysis_text = analysis_text.split("```")[1].split("```")[0]
            
            analysis = json.loads(analysis_text.strip())
            logger.info(f"🔍 Vision analysis complete: {analysis.get('confidence', 0):.0%} confidence")
            return analysis
            
        except Exception as e:
            logger.error(f"Image analysis failed: {e}")
            return {
                "components": [],
                "materials": [],
                "condition": "Unable to analyze",
                "problems_detected": [],
                "estimated_age": "Unknown",
                "code_issues": [],
                "confidence": 0.0
            }
    
    async def _generate_response(
        self,
        session: PlumbingSession,
        current_images: Optional[List[bytes]] = None
    ) -> str:
        """
        Generate conversational response using Gemini with full context.
        
        Args:
            session: Current session with full message history
            current_images: Images from current message
            
        Returns:
            str: Generated response
        """
        # Build conversation history for Gemini
        contents = []
        
        for msg in session.messages:
            if msg.role == "user":
                parts = [msg.content]
                
                # Add images if any
                if msg.images and current_images:
                    # For simplicity, attach current images to current message
                    # In production, you'd need to store/retrieve images from cloud storage
                    for img_bytes in current_images:
                        parts.append(types.Part.from_bytes(
                            data=img_bytes,
                            mime_type="image/jpeg"
                        ))
                
                contents.append(types.Content(role="user", parts=parts))
            
            else:  # assistant
                contents.append(types.Content(
                    role="model",
                    parts=[msg.content]
                ))
        
        # Add context summary if we have diagnosis
        context_note = ""
        if session.diagnosis:
            context_note = f"\n\n[Context: Diagnosed as {session.diagnosis.problem_type} with {session.diagnosis.severity}/10 severity, DIY feasible: {session.diagnosis.diy_feasible}]"
        
        try:
            response = self.client.models.generate_content(
                model=self.chat_model,
                contents=contents,
                config=types.GenerateContentConfig(
                    temperature=0.7,
                    top_p=0.95,
                    system_instruction=self.SYSTEM_PROMPT + context_note
                )
            )
            
            return response.text
            
        except Exception as e:
            logger.error(f"Response generation failed: {e}")
            return "I apologize, but I'm having trouble processing that. Could you rephrase or try again?"
    
    async def _update_session_state(self, session: PlumbingSession):
        """Update session state based on conversation progress."""
        # Simple state machine
        if session.repair_guide:
            session.current_state = "repair_provided"
        elif session.diagnosis:
            session.current_state = "diagnosed"
        else:
            session.current_state = "active"
    
    # ========== REPAIR GUIDE GENERATION ==========
    
    async def generate_repair_guide(self, session: PlumbingSession) -> RepairGuide:
        """
        Generate complete repair guide based on diagnosis.
        
        Args:
            session: Session with diagnosis
            
        Returns:
            RepairGuide: Complete repair instructions
        """
        if not session.diagnosis:
            raise ValueError("Cannot generate repair guide without diagnosis")
        
        logger.info(f"🛠️ Generating repair guide for {session.diagnosis.problem_type}")
        
        # Generate steps with Gemini
        guide_prompt = f"""Generate a detailed DIY repair guide for this plumbing problem:

**Problem**: {session.diagnosis.likely_cause}
**Type**: {session.diagnosis.problem_type}
**Severity**: {session.diagnosis.severity}/10
**Components**: {', '.join([c.component_type for c in session.diagnosis.components_identified])}

Provide a complete repair guide in JSON format with:
1. Step-by-step instructions (numbered, clear, beginner-friendly)
2. Required tools list
3. Materials needed
4. Time estimate (minutes)
5. Difficulty rating (1-10)
6. Safety warnings
7. Success criteria ("You'll know it worked when...")
8. Troubleshooting tips

Format:
{{
  "title": "Fix [Problem]",
  "summary": "Brief overview",
  "steps": [
    {{
      "step_number": 1,
      "instruction": "Clear instruction",
      "safety_warning": "Optional warning",
      "tool_required": "Optional tool name"
    }}
  ],
  "tools_needed": [
    {{"name": "Tool name", "required": true, "estimated_cost": 15.00}}
  ],
  "materials_needed": [
    {{"name": "Material", "quantity": "1", "estimated_cost": 10.00}}
  ],
  "time_estimate_minutes": 60,
  "difficulty": 4,
  "cost_estimate_low": 25.00,
  "cost_estimate_high": 50.00,
  "safety_warnings": ["Warning 1"],
  "success_criteria": "How to know it's fixed",
  "troubleshooting_tips": ["Tip 1"]
}}"""
        
        try:
            response = self.client.models.generate_content(
                model=self.chat_model,
                contents=guide_prompt
            )
            
            # Parse JSON
            guide_text = response.text
            if "```json" in guide_text:
                guide_text = guide_text.split("```json")[1].split("```")[0]
            elif "```" in guide_text:
                guide_text = guide_text.split("```")[1].split("```")[0]
            
            guide_data = json.loads(guide_text.strip())
            
            # Convert to Pydantic model
            repair_guide = RepairGuide(**guide_data)
            
            # Add YouTube tutorials
            repair_guide.youtube_tutorials = await self._search_tutorials(session.diagnosis)
            
            session.repair_guide = repair_guide
            await self._save_session(session)
            
            logger.info(f"✅ Repair guide generated: {len(repair_guide.steps)} steps")
            return repair_guide
            
        except Exception as e:
            logger.error(f"Repair guide generation failed: {e}")
            raise
    
    async def _search_tutorials(self, diagnosis: DiagnosisResult) -> List[YouTubeVideo]:
        """
        Search for relevant YouTube tutorials.
        
        Args:
            diagnosis: Diagnosis result
            
        Returns:
            List of YouTube videos
        """
        search_query = f"{diagnosis.fixture_type or 'plumbing'} {diagnosis.problem_type} DIY repair"
        
        try:
            videos = await youtube_service.search_videos(
                query=search_query,
                max_results=5
            )
            
            # Filter and rank
            tutorials = []
            for video in videos[:3]:  # Top 3
                tutorials.append(YouTubeVideo(
                    title=video.get("title", ""),
                    url=f"https://www.youtube.com/watch?v={video.get('video_id', '')}",
                    channel=video.get("channel_title", ""),
                    duration_minutes=video.get("duration_minutes", 10),
                    views=video.get("view_count", 0),
                    relevance_score=1.0,  # Would implement ranking
                    thumbnail_url=video.get("thumbnail_url")
                ))
            
            logger.info(f"📺 Found {len(tutorials)} YouTube tutorials")
            return tutorials
            
        except Exception as e:
            logger.error(f"YouTube search failed: {e}")
            return []
    
    # ========== SAFETY ASSESSMENT ==========
    
    async def assess_safety(self, session: PlumbingSession) -> SafetyAssessment:
        """
        Assess safety risks and determine if professional help is needed.
        
        Args:
            session: Session with diagnosis
            
        Returns:
            SafetyAssessment: Risk assessment
        """
        if not session.diagnosis:
            raise ValueError("Cannot assess safety without diagnosis")
        
        diagnosis = session.diagnosis
        hazards = []
        requires_pro = False
        risk_level = RiskLevel.LOW
        warnings = []
        
        # Check for critical hazards
        problem_keywords = diagnosis.likely_cause.lower()
        
        # Gas-related
        if any(word in problem_keywords for word in ["gas", "natural gas", "propane"]):
            hazards.append("gas_line")
            requires_pro = True
            risk_level = RiskLevel.CRITICAL
            warnings.append("⛔ STOP: Gas line work requires a licensed professional")
        
        # Main sewer
        if any(word in problem_keywords for word in ["main sewer", "sewer line", "septic"]):
            hazards.append("main_sewer")
            requires_pro = True
            risk_level = RiskLevel.HIGH
            warnings.append("Main sewer work requires permits and professional equipment")
        
        # Asbestos/Lead
        if any(word in problem_keywords for word in ["asbestos", "lead pipe"]):
            hazards.append("hazmat")
            requires_pro = True
            risk_level = RiskLevel.CRITICAL
            warnings.append("⛔ STOP: Asbestos/lead requires certified abatement")
        
        # Structural
        if any(word in problem_keywords for word in ["structural", "foundation", "collapse"]):
            hazards.append("structural")
            requires_pro = True
            risk_level = RiskLevel.HIGH
        
        # Electrical + water
        if any(word in problem_keywords for word in ["electrical", "shock", "wire"]):
            hazards.append("electrical")
            risk_level = RiskLevel.HIGH
            warnings.append("⚠️ Water + electricity = EXTREME shock risk. Turn off power!")
        
        # High complexity
        if diagnosis.severity >= 8:
            requires_pro = True
            risk_level = RiskLevel.HIGH
            warnings.append("High complexity - professional recommended")
        
        # PPE requirements
        ppe = []
        if diagnosis.problem_type in [ProblemType.CLOG, ProblemType.LEAK]:
            ppe = ["gloves", "goggles"]
        if "sewer" in problem_keywords or "sewage" in problem_keywords:
            ppe.extend(["respirator", "protective_clothing"])
        
        assessment = SafetyAssessment(
            risk_level=risk_level,
            hazards=hazards,
            requires_professional=requires_pro,
            ppe_required=ppe,
            warnings=warnings,
            when_to_call_pro=(
                "immediately" if risk_level == RiskLevel.CRITICAL 
                else "recommended" if requires_pro 
                else None
            )
        )
        
        session.safety_assessment = assessment
        await self._save_session(session)
        
        logger.info(f"🛡️ Safety assessment: {risk_level}, Pro required: {requires_pro}")
        return assessment
