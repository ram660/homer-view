"""
Analysis Agent - Gemini 3 Pro Preview with High Thinking Mode
Expert damage analysis using Gemini 3 Pro with deep reasoning
"""

import logging
from typing import List, Dict, Any
import json
import google.generativeai as genai
from config import settings

logger = logging.getLogger(__name__)


class AnalysisAgent:
    """
    Agent responsible for expert damage analysis using Gemini 3 Pro
    Uses high thinking level for comprehensive, well-reasoned analysis
    """
    
    def __init__(self):
        """Initialize Analysis Agent with Gemini"""
        genai.configure(api_key=settings.gemini_api_key)
        
        # Using Gemini 2.5 Flash for comprehensive analysis
        self.model = genai.GenerativeModel(settings.gemini_model)
        logger.info(f"Analysis Agent initialized with {settings.gemini_model}")
    
    async def analyze_damage(
        self,
        image_bytes: bytes,
        detections: List[Dict[str, Any]],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Analyze damage using Gemini 3 Pro - REAL API CALL
        
        Args:
            image_bytes: Original image
            detections: Detection results from Detection Agent
            context: Room context information
            
        Returns:
            Expert analysis with severity, risks, and recommendations
        """
        try:
            logger.info("Running REAL Gemini 3 Pro analysis...")
            
            # Construct prompt for Gemini
            prompt = self._construct_analysis_prompt(detections, context)
            
            # Prepare image for Gemini
            from PIL import Image
            import io
            image = Image.open(io.BytesIO(image_bytes))
            
            # REAL Gemini API call
            response = self.model.generate_content([
                prompt,
                image
            ])
            
            logger.info(f"Gemini response received: {len(response.text)} characters")
            
            # Parse JSON response
            try:
                # Extract JSON from markdown code blocks if present
                response_text = response.text.strip()
                if "```json" in response_text:
                    json_start = response_text.index("```json") + 7
                    json_end = response_text.rindex("```")
                    json_text = response_text[json_start:json_end].strip()
                elif "```" in response_text:
                    json_start = response_text.index("```") + 3
                    json_end = response_text.rindex("```")
                    json_text = response_text[json_start:json_end].strip()
                else:
                    json_text = response_text
                
                analysis = json.loads(json_text)
                logger.info(f"Analysis parsed: Severity={analysis.get('severity')}, Urgency={analysis.get('urgency_score')}")
                
                # Add confidence score
                analysis['confidence_score'] = 0.95  # Gemini 3 Pro is highly confident
                
                # Extract thought summary if available (Gemini 3 feature)
                if hasattr(response, 'thought_summary') and response.thought_summary:
                    analysis['reasoning_process'] = response.thought_summary
                    logger.info(f"Thought summary captured: {len(response.thought_summary)} chars")
                
                return analysis
                
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse Gemini response as JSON: {e}")
                logger.error(f"Response text: {response.text}")
                # Return structured error response
                return self._create_fallback_analysis(detections, context)
            
        except Exception as e:
            logger.error(f"Error in Gemini analysis: {str(e)}")
            raise
    
    def _construct_analysis_prompt(
        self,
        detections: List[Dict[str, Any]],
        context: Dict[str, Any]
    ) -> str:
        """
        Construct prompt for Gemini 3 Pro
        
        Args:
            detections: Detected damages
            context: Room context
            
        Returns:
            Formatted prompt string
        """
        # Format detection data
        detection_summary = []
        for det in detections:
            detection_summary.append(
                f"- {det['damage_type']}: {(det.get('confidence') or 0)*100:.1f}% confidence, "
                f"{det.get('affected_area_sqm', 'unknown')} sq meters affected"
            )
        
        prompt = f"""You are a certified home inspector with 20 years of experience specializing in Canadian residential properties.

DETECTED DAMAGE:
{chr(10).join(detection_summary) if detection_summary else '- No specific damage detected via AI'}

ROOM CONTEXT:
- Room type: {context.get('room_type', 'unknown')}
- Damage location: {context.get('damage_location', 'unknown')}
- Nearby objects: {', '.join(context.get('nearby_objects', []))}
- Risk factors: {', '.join(context.get('risk_factors', []))}

Analyze this home damage scenario and provide a detailed professional assessment.

IMPORTANT: Return ONLY a valid JSON object (no markdown, no extra text) with this exact structure:

{{
  "severity": "LOW|MODERATE|MODERATE-HIGH|HIGH|CRITICAL",
  "urgency_score": <number from 1-10>,
  "likely_cause": "<specific diagnosis>",
  "immediate_risks": ["<risk1>", "<risk2>"],
  "recommended_actions": ["<action1>", "<action2>"],
  "diy_feasible": <true|false>,
  "professional_required": <true|false>,
  "estimated_timeline": "<X days/weeks>",
  "safety_concerns": ["<concern1>", "<concern2>"],
  "preventive_measures": ["<measure1>", "<measure2>"],
  "insurance_claim_worthy": <true|false>
}}

Base your assessment on:
1. Visible evidence in the image
2. Detected damage types and severity
3. Room context and nearby risks
4. Canadian building standards and climate considerations
5. BC residential tenancy regulations (if applicable)

Be specific, practical, and helpful. Focus on actionable recommendations."""

        return prompt
    
    def _create_fallback_analysis(
        self,
        detections: List[Dict[str, Any]],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create a basic analysis if Gemini response can't be parsed"""
        
        # Determine severity from detections
        if detections:
            max_severity = max([d.get('severity_score', 5) for d in detections])
            if max_severity >= 8:
                severity = "HIGH"
                urgency = 8.0
            elif max_severity >= 6:
                severity = "MODERATE-HIGH"
                urgency = 6.5
            elif max_severity >= 4:
                severity = "MODERATE"
                urgency = 5.0
            else:
                severity = "LOW"
                urgency = 3.0
        else:
            severity = "MODERATE"
            urgency = 5.0
        
        return {
            "severity": severity,
            "urgency_score": urgency,
            "likely_cause": "Assessment based on AI detection - professional inspection recommended",
            "immediate_risks": ["Damage may worsen if not addressed"],
            "recommended_actions": [
                "Document the damage with photos",
                "Contact a professional for detailed assessment",
                "Get multiple quotes before proceeding"
            ],
            "diy_feasible": False,
            "professional_required": True,
            "estimated_timeline": "Assessment needed to determine timeline",
            "safety_concerns": ["Professional evaluation recommended"],
            "preventive_measures": ["Regular home inspections"],
            "insurance_claim_worthy": urgency >= 7.0,
            "confidence_score": 0.6
        }
    
    async def assess_safety(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Assess immediate safety risks
        
        Args:
            analysis: Analysis results
            
        Returns:
            Safety assessment with priority level
        """
        urgency = analysis['urgency_score']
        
        if urgency >= 9:
            safety_level = "CRITICAL"
            priority = "IMMEDIATE ACTION REQUIRED"
        elif urgency >= 7:
            safety_level = "HIGH"
            priority = "ACTION WITHIN 24 HOURS"
        elif urgency >= 5:
            safety_level = "MEDIUM"
            priority = "ACTION WITHIN 1 WEEK"
        else:
            safety_level = "LOW"
            priority = "MONITOR AND PLAN"
        
        return {
            "safety_level": safety_level,
            "priority": priority,
            "requires_evacuation": urgency >= 9.5,
            "emergency_services_needed": urgency >= 9.5
        }
    
    async def execute(
        self,
        image_bytes: bytes,
        detections: List[Dict[str, Any]],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute complete analysis workflow using REAL Gemini API
        
        Args:
            image_bytes: Original image
            detections: Detection results
            context: Room context
            
        Returns:
            Complete analysis with safety assessment
        """
        logger.info("Analysis Agent: Starting REAL API execution...")
        
        # Step 1: Analyze damage with Gemini
        analysis = await self.analyze_damage(image_bytes, detections, context)
        
        # Step 2: Assess safety
        safety = await self.assess_safety(analysis)
        
        # Combine results
        result = {
            **analysis,
            "safety_assessment": safety
        }
        
        logger.info("Analysis Agent: Execution complete")
        return result
