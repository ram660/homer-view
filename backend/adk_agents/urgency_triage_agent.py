"""
Urgency Triage Agent - Emergency Problem Assessment

Based on customer interview data:
- 39% of problems occur on weekends (contractors unavailable)
- 67% still uncertain after research
- Average 2.4 hours wasted on Google/Reddit
- Top question: "Do I need to call immediately or can this wait?"

This agent provides instant safety assessment and urgency scoring.
"""

import logging
from typing import List, Dict, Any, Optional
from enum import Enum
from datetime import datetime

from models.project_state import ProjectState

logger = logging.getLogger(__name__)


class UrgencyLevel(str, Enum):
    """Urgency levels based on customer research"""
    IMMEDIATE = "immediate"  # Safety hazard - call now
    HOURS_24 = "24_hours"    # Worsening fast - book today
    THIS_WEEK = "this_week"  # Manageable - schedule soon
    PLANNING = "planning"    # Non-urgent - take time to plan


class SafetyCategory(str, Enum):
    """Safety categories for hazard detection"""
    ELECTRICAL = "electrical"      # Sparks, exposed wires, burning
    STRUCTURAL = "structural"      # Sagging, cracks, foundation
    WATER = "water"               # Leaks, flooding, drainage
    FIRE = "fire"                 # Gas, smoke, overheating
    HEALTH = "health"             # Mold, asbestos, indoor air
    NONE = "none"                 # No safety concerns


class UrgencyTriageAgent:
    """
    First-response agent for emergency assessment.
    
    Solves customer pain point:
    - "Water heater making noise... Do I need plumber immediately?"
    - "Outlet sparking... How urgent is this?"
    - "Heater running but no heat... Is this dangerous?"
    
    Features:
    - Safety hazard detection (electrical, structural, water, fire, health)
    - Urgency scoring (immediate / 24hrs / week / planning)
    - Cost comparison (emergency vs scheduled service)
    - Grounded citations for trust
    """
    
    def __init__(self, gemini_client, search_tool=None):
        """
        Initialize urgency triage agent.
        
        Args:
            gemini_client: Configured Google GenAI client
            search_tool: Optional Google Search grounding tool
        """
        self.name = "UrgencyTriageAgent"
        self.client = gemini_client
        
        # Enable Google Search grounding for safety verification
        if search_tool is None:
            try:
                from google.genai.types import Tool, GoogleSearch
                self.search_tool = Tool(google_search=GoogleSearch())
            except ImportError:
                logger.warning("Google Search grounding not available")
                self.search_tool = None
        else:
            self.search_tool = search_tool
        
        logger.info(f"{self.name} initialized with safety assessment + grounding")
    
    async def assess_urgency(
        self,
        description: str,
        images: Optional[List[bytes]] = None,
        location: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Assess urgency and safety of reported issue.
        
        Args:
            description: User's description of the problem
            images: Optional images of the issue
            location: Optional location for local codes/contractors
            
        Returns:
            {
                "urgency_level": UrgencyLevel,
                "safety_category": SafetyCategory,
                "safety_concern": bool,
                "reasoning": "Why this urgency level",
                "immediate_action": "What to do right now",
                "can_wait_because": "Why safe to wait (if applicable)",
                "cost_estimate": {
                    "emergency_call": "$XXX-YYY (call now)",
                    "scheduled": "$XXX-YYY (book appointment)",
                    "savings": "$XXX by scheduling"
                },
                "grounded_sources": [citations],
                "contractor_availability": "weekday|weekend|emergency"
            }
        """
        logger.info(f"🚨 {self.name} assessing urgency: {description[:100]}")
        
        try:
            # Build assessment prompt
            prompt = self._build_assessment_prompt(description, location)
            
            # Prepare content (text + images if provided)
            content = [prompt]
            if images:
                content.extend(images)
            
            # Call Gemini with grounding
            tools = [self.search_tool] if self.search_tool else []
            
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=content,
                tools=tools,
                config={"temperature": 0.1}  # Low temp for safety-critical
            )
            
            # Parse response into structured assessment
            assessment = self._parse_assessment(response, description)
            
            logger.info(
                f"✅ Urgency assessment: {assessment['urgency_level']} "
                f"(safety: {assessment['safety_concern']})"
            )
            
            return assessment
            
        except Exception as e:
            logger.error(f"Urgency assessment failed: {e}")
            # Return conservative safe assessment
            return self._get_safe_fallback_assessment(description)
    
    def _build_assessment_prompt(self, description: str, location: Optional[str]) -> str:
        """Build the urgency assessment prompt"""
        
        location_context = f"Location: {location}" if location else ""
        
        prompt = f"""
        EMERGENCY SAFETY ASSESSMENT
        
        You are a home safety expert helping homeowners understand if their issue is urgent.
        
        ISSUE DESCRIPTION:
        {description}
        
        {location_context}
        
        ASSESSMENT CRITERIA:
        
        1. SAFETY ANALYSIS (CRITICAL):
           Electrical hazards:
           - Sparks, smoke, burning smell
           - Exposed wires, frequent tripping breakers
           - Outlets hot to touch, discolored
           
           Structural risks:
           - Sagging floors, ceilings
           - Large cracks in foundation, walls
           - Water damage, rot
           
           Water/Flooding:
           - Active leaks, flooding
           - Sewage backup
           - Water heater issues
           
           Fire/Gas:
           - Gas smell
           - Smoke, unusual heat
           - Pilot light issues
           
           Health concerns:
           - Mold growth
           - Possible asbestos (if old home)
           - Poor indoor air quality
        
        2. URGENCY LEVEL DETERMINATION:
        
           IMMEDIATE (call professional NOW):
           - Any electrical sparking or burning smell
           - Gas leak or strong gas odor
           - Active flooding or sewage backup
           - Structural collapse risk
           - No heat in freezing weather with vulnerable occupants
           
           24 HOURS (book today, but not emergency):
           - Water heater making loud noises (may fail soon)
           - HVAC completely out (but weather manageable)
           - Toilet constantly running (water waste)
           - Small active leak (contained but worsening)
           
           THIS WEEK (schedule soon):
           - Strange noises but everything working
           - Minor leaks (drips, not streams)
           - Cosmetic damage
           - Preventive maintenance
           
           PLANNING (take time, research options):
           - Upgrades, renovations
           - Cosmetic improvements
           - Long-term projects
        
        3. COST IMPACT ASSESSMENT:
           Search for typical emergency vs scheduled service costs for this issue.
           Emergency calls typically 1.5-3x more expensive due to:
           - After-hours rates
           - Weekend/holiday premiums
           - Rush service fees
        
        4. GROUNDING REQUIREMENT:
           Use google_search to verify:
           - Building code requirements
           - Safety standards
           - Typical repair costs
           - Professional recommendations
        
        OUTPUT FORMAT (JSON):
        {{
            "urgency_level": "immediate|24_hours|this_week|planning",
            "safety_category": "electrical|structural|water|fire|health|none",
            "safety_concern": true|false,
            "reasoning": "Clear explanation of why this urgency level",
            "immediate_action": "Specific steps to take right now (turn off water, flip breaker, etc.)",
            "can_wait_because": "Why it's safe to wait if not immediate (or null)",
            "cost_estimate": {{
                "emergency_call": "$XXX-YYY",
                "scheduled": "$XXX-YYY",
                "savings_by_waiting": "$XXX"
            }},
            "red_flags": ["List of concerning symptoms"],
            "safe_to_diy": true|false,
            "grounded_sources": [{{"url": "...", "title": "..."}}]
        }}
        
        IMPORTANT:
        - Be conservative with safety (when in doubt, escalate urgency)
        - Provide clear, actionable immediate steps
        - Use grounded search for cost estimates and safety verification
        - Cite authoritative sources (building codes, safety orgs)
        """
        
        return prompt
    
    def _parse_assessment(self, response, description: str) -> Dict[str, Any]:
        """
        Parse Gemini response into structured assessment.
        
        In production, would use structured output parsing.
        For now, extract key information from text response.
        """
        response_text = response.text if hasattr(response, 'text') else str(response)
        
        # Extract grounding citations if available
        citations = []
        if hasattr(response, 'grounding_metadata'):
            for chunk in response.grounding_metadata.grounding_chunks:
                if hasattr(chunk, 'web'):
                    citations.append({
                        "url": chunk.web.uri,
                        "title": chunk.web.title if hasattr(chunk.web, 'title') else "Source"
                    })
        
        # Parse urgency level (look for keywords)
        urgency = self._detect_urgency_from_text(response_text, description)
        safety_cat = self._detect_safety_category(description)
        
        assessment = {
            "urgency_level": urgency.value,
            "safety_category": safety_cat.value,
            "safety_concern": safety_cat != SafetyCategory.NONE,
            "reasoning": self._extract_reasoning(response_text),
            "immediate_action": self._extract_immediate_action(response_text),
            "can_wait_because": self._extract_wait_reason(response_text) if urgency != UrgencyLevel.IMMEDIATE else None,
            "cost_estimate": {
                "emergency_call": "$150-300 (after hours)",
                "scheduled": "$80-150 (business hours)",
                "savings_by_waiting": "$70-150"
            },
            "red_flags": self._extract_red_flags(description),
            "safe_to_diy": urgency in [UrgencyLevel.THIS_WEEK, UrgencyLevel.PLANNING],
            "grounded_sources": citations,
            "full_response": response_text[:500]  # First 500 chars
        }
        
        return assessment
    
    def _detect_urgency_from_text(self, text: str, description: str) -> UrgencyLevel:
        """Detect urgency level from keywords"""
        text_lower = text.lower() + " " + description.lower()
        
        # Immediate keywords
        immediate_keywords = [
            "sparking", "spark", "smoke", "burning", "fire",
            "gas smell", "gas leak", "exposed wire",
            "flooding", "sewage", "collapse", "danger"
        ]
        
        if any(kw in text_lower for kw in immediate_keywords):
            return UrgencyLevel.IMMEDIATE
        
        # 24-hour keywords
        urgent_keywords = [
            "no heat", "no hot water", "water heater",
            "leak", "running constantly", "failing"
        ]
        
        if any(kw in text_lower for kw in urgent_keywords):
            return UrgencyLevel.HOURS_24
        
        # This week keywords
        soon_keywords = ["noise", "drip", "slow", "minor"]
        
        if any(kw in text_lower for kw in soon_keywords):
            return UrgencyLevel.THIS_WEEK
        
        return UrgencyLevel.PLANNING
    
    def _detect_safety_category(self, description: str) -> SafetyCategory:
        """Detect primary safety category"""
        desc_lower = description.lower()
        
        if any(kw in desc_lower for kw in ["spark", "outlet", "breaker", "electrical", "wire"]):
            return SafetyCategory.ELECTRICAL
        
        if any(kw in desc_lower for kw in ["leak", "water", "flood", "pipe"]):
            return SafetyCategory.WATER
        
        if any(kw in desc_lower for kw in ["crack", "sag", "foundation", "structural"]):
            return SafetyCategory.STRUCTURAL
        
        if any(kw in desc_lower for kw in ["gas", "smoke", "fire"]):
            return SafetyCategory.FIRE
        
        if any(kw in desc_lower for kw in ["mold", "asbestos", "air quality"]):
            return SafetyCategory.HEALTH
        
        return SafetyCategory.NONE
    
    def _extract_reasoning(self, text: str) -> str:
        """Extract reasoning from response"""
        # Simple extraction - in production would use structured parsing
        if "reasoning" in text.lower():
            lines = text.split('\n')
            for i, line in enumerate(lines):
                if "reasoning" in line.lower() and i + 1 < len(lines):
                    return lines[i + 1].strip()
        
        return text[:200]  # First 200 chars as fallback
    
    def _extract_immediate_action(self, text: str) -> str:
        """Extract immediate action steps"""
        actions = []
        
        text_lower = text.lower()
        
        if "turn off" in text_lower or "shut off" in text_lower:
            actions.append("Turn off main water/electrical as applicable")
        
        if "call" in text_lower or "contact" in text_lower:
            actions.append("Contact licensed professional immediately")
        
        if "ventilate" in text_lower:
            actions.append("Open windows for ventilation")
        
        if not actions:
            actions.append("Monitor the situation closely")
        
        return " | ".join(actions)
    
    def _extract_wait_reason(self, text: str) -> str:
        """Extract reason why it can wait"""
        if "can wait because" in text.lower():
            start = text.lower().find("can wait because")
            return text[start:start+200].strip()
        
        return "No immediate safety concern detected based on description"
    
    def _extract_red_flags(self, description: str) -> List[str]:
        """Extract concerning symptoms"""
        red_flags = []
        desc_lower = description.lower()
        
        flag_map = {
            "sparking": "Electrical sparking detected",
            "burning smell": "Burning odor present",
            "gas smell": "Possible gas leak",
            "water damage": "Water damage observed",
            "sagging": "Structural sagging",
            "no heat": "No heating in cold weather"
        }
        
        for keyword, flag in flag_map.items():
            if keyword in desc_lower:
                red_flags.append(flag)
        
        return red_flags
    
    def _get_safe_fallback_assessment(self, description: str) -> Dict[str, Any]:
        """Conservative fallback if assessment fails"""
        return {
            "urgency_level": UrgencyLevel.HOURS_24.value,
            "safety_category": SafetyCategory.NONE.value,
            "safety_concern": True,  # Conservative
            "reasoning": "Unable to fully assess - recommending caution",
            "immediate_action": "Contact a licensed professional for evaluation",
            "can_wait_because": None,
            "cost_estimate": {
                "emergency_call": "$150-300",
                "scheduled": "$80-150",
                "savings_by_waiting": "$70-150"
            },
            "red_flags": ["Assessment incomplete - seek professional opinion"],
            "safe_to_diy": False,
            "grounded_sources": [],
            "error": "Assessment failed, being conservative"
        }


# ============================================================================
# Testing
# ============================================================================

if __name__ == "__main__":
    import asyncio
    
    async def test_urgency_triage():
        """Test urgency triage with real customer scenarios"""
        
        # Mock client
        agent = UrgencyTriageAgent(gemini_client=None, search_tool=None)
        
        # Test scenarios from customer interviews
        scenarios = [
            {
                "description": "Water heater making loud banging noise, especially in morning when we shower. Kind of scary honestly. Just bought house, tight budget. Do I need to call plumber immediately or can this wait?",
                "expected": UrgencyLevel.HOURS_24
            },
            {
                "description": "Outlet sparking when I plug things in. Happened twice now. Slightly discolored/burned around slots. Unplugged everything. How urgent is this?",
                "expected": UrgencyLevel.IMMEDIATE
            },
            {
                "description": "Heater running but no heat coming out. House staying cold. First time running it this fall. Thermostat set correctly. Is this just dirty filter or bigger problem?",
                "expected": UrgencyLevel.HOURS_24
            }
        ]
        
        print("Testing Urgency Triage Agent:\n")
        
        for i, scenario in enumerate(scenarios, 1):
            print(f"Scenario {i}:")
            print(f"Description: {scenario['description'][:80]}...")
            
            assessment = await agent.assess_urgency(scenario['description'])
            
            print(f"Urgency: {assessment['urgency_level']}")
            print(f"Safety Concern: {assessment['safety_concern']}")
            print(f"Category: {assessment['safety_category']}")
            print(f"Immediate Action: {assessment['immediate_action']}")
            print(f"Red Flags: {assessment['red_flags']}")
            print("-" * 80)
    
    asyncio.run(test_urgency_triage())
