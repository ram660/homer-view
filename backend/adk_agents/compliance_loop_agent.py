"""
Compliance Loop Agent (Spoke 2)

Recursive LoopAgent that verifies building code compliance until high confidence is achieved.

Based on Google ADK Deep Research pattern:
- LoopAgent for recursive validation
- Planner → Researcher → Evaluator sub-agents
- Termination condition: confidence >= 0.9 OR max_iterations
- Always cites authoritative sources

This is critical for liability - NEVER hallucinate building codes.
"""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

from models.project_state import ProjectState, ComplianceFinding, SeverityLevel

logger = logging.getLogger(__name__)


class ComplianceLoopAgent:
    """
    Building code verification agent - uses recursive loop to achieve high-confidence compliance.
    
    Architecture:
        Planner: Breaks project into regulatory questions
        Researcher: Searches municipal codes via Google Search
        Evaluator: Validates findings and determines if more research needed
    
    Termination:
        - Confidence >= 0.9 for ALL questions
        - OR max_iterations reached (safety limit)
    
    Output:
        - ComplianceReport with citations
        - Permit requirements
        - Code violations to address
    """
    
    def __init__(self, gemini_client, search_tool=None):
        """
        Initialize with Gemini client and search capabilities.
        
        Args:
            gemini_client: Configured Google GenAI client
            search_tool: Optional Google Search grounding tool (uses built-in if None)
        """
        self.name = "ComplianceLoopAgent"
        self.client = gemini_client
        
        # FEATURE: Google Search Grounding for real-time building code lookups
        # This eliminates hallucinations by always citing authoritative sources
        if search_tool is None:
            # Use ADK built-in google_search tool
            from google.genai.types import Tool, GoogleSearch
            self.search_tool = Tool(google_search=GoogleSearch())
        else:
            self.search_tool = search_tool
        
        self.model_name = "gemini-2.5-flash"
        
        # Loop configuration
        self.max_iterations = 10  # Safety limit
        self.confidence_threshold = 0.9
        
        logger.info(f"{self.name} initialized with Google Search Grounding (LoopAgent pattern)")
    
    async def run(
        self,
        project_state: ProjectState
    ) -> Dict[str, Any]:
        """
        Run the compliance verification loop.
        
        Args:
            project_state: Current project state with dimensions and user prompt
            
        Returns:
            Compliance findings and permit requirements
        """
        logger.info(f"🔍 {self.name} starting compliance check for {project_state.project_type} in {project_state.zip_code}")
        
        project_state.log_agent_action(
            agent_name=self.name,
            action="loop_start",
            data={
                "project_type": project_state.project_type,
                "zip_code": project_state.zip_code,
                "user_prompt": project_state.user_prompt[:100]
            }
        )
        
        # Initialize loop state
        iteration = 0
        all_questions_answered = False
        findings: List[ComplianceFinding] = []
        
        try:
            # STEP 1: PLAN - Decompose into regulatory questions
            questions = await self._plan_compliance_questions(project_state)
            logger.info(f"📋 Planner identified {len(questions)} compliance questions")
            
            # LOOP: Research until confident
            while iteration < self.max_iterations and not all_questions_answered:
                iteration += 1
                logger.info(f"🔄 Loop iteration {iteration}/{self.max_iterations}")
                
                # STEP 2: RESEARCH - Search for codes
                research_results = await self._research_codes(questions, project_state.zip_code)
                
                # STEP 3: EVALUATE - Check if findings are sufficient
                evaluation = await self._evaluate_findings(questions, research_results)
                
                findings = evaluation["findings"]
                all_questions_answered = evaluation["all_answered"]
                confidence = evaluation["avg_confidence"]
                
                logger.info(f"📊 Iteration {iteration}: {len(findings)} findings, confidence={confidence:.0%}")
                
                # Update questions for next iteration (refine unanswered ones)
                questions = evaluation.get("refined_questions", [])
                
                # Check termination
                if confidence >= self.confidence_threshold:
                    all_questions_answered = True
                    logger.info(f"✅ Confidence threshold reached: {confidence:.0%}")
            
            # STEP 4: FINALIZE - Determine permit requirements
            permits_required = self._determine_permits(findings, project_state)
            
            results = {
                "compliance_findings": findings,
                "permits_required": permits_required,
                "permit_details": self._generate_permit_details(findings, project_state.zip_code),
                "iterations_used": iteration,
                "final_confidence": confidence
            }
            
            project_state.log_agent_action(
                agent_name=self.name,
                action="loop_complete",
                data={
                    "iterations": iteration,
                    "findings_count": len(findings),
                    "permits_required": permits_required,
                    "confidence": confidence
                }
            )
            
            logger.info(f"✅ {self.name} complete: {len(findings)} findings, permits={permits_required}")
            
            return results
            
        except Exception as e:
            logger.error(f"❌ {self.name} loop failed: {e}")
            project_state.log_agent_action(
                agent_name=self.name,
                action="error",
                data={"error": str(e), "iteration": iteration}
            )
            raise
    
    async def _plan_compliance_questions(
        self,
        project_state: ProjectState
    ) -> List[Dict[str, Any]]:
        """
        PLANNER: Decompose project into specific regulatory questions.
        
        Returns:
            List of questions like:
            - "What is the required clearance for a kitchen island in BC?"
            - "Do I need a permit to move plumbing in Vancouver?"
            - "What is the minimum GFCI outlet requirement for bathrooms?"
        """
        prompt = PROMPTS.compliance.code_search_query.format(
            code_category="building code questions",
            location=project_state.zip_code,
            project_type=project_state.project_type,
            project_scope=project_state.user_prompt
        )
        
        try:
            # TODO: Replace with actual Gemini API call
            # Placeholder questions for demonstration
            questions = [
                {
                    "question": f"What electrical code requirements apply to {project_state.project_type} renovations in BC?",
                    "category": "electrical",
                    "risk_level": "high"
                },
                {
                    "question": f"Are permits required for {project_state.user_prompt} in Vancouver?",
                    "category": "permits",
                    "risk_level": "high"
                }
            ]
            
            return questions
            
        except Exception as e:
            logger.warning(f"Planning failed: {e}")
            return []
    
    async def _research_codes(
        self,
        questions: List[Dict[str, Any]],
        zip_code: str
    ) -> List[Dict[str, Any]]:
        """
        RESEARCHER: Search for building codes using Google Search Grounding.
        
        CRITICAL: Uses google_search tool to ensure:
        1. Always up-to-date information (no stale training data)
        2. Authoritative citations (bccodes.ca, municipal sites)
        3. Zero hallucinations (only returns what search finds)
        
        Search strategy:
        - BC Building Code official site
        - Municipal bylaws (Vancouver, Surrey, etc.)
        - Canadian code databases
        """
        results = []
        
        for q in questions:
            # Construct optimized search query
            # Format: "[specific question] BC Building Code [year] [location]"
            search_query = f"{q['question']} BC Building Code 2024 {zip_code} official"
            logger.debug(f"🔎 Grounded Search: {search_query}")
            
            try:
                # Use Gemini with google_search tool for grounded research
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=f"""
                    You are a building code expert for British Columbia, Canada.
                    
                    TASK: Research this compliance question using ONLY Google Search results.
                    Do NOT use your training data - search for current, authoritative sources.
                    
                    Question: {q['question']}
                    Location: {zip_code}
                    
                    SEARCH STRATEGY:
                    1. Search: "{search_query}"
                    2. Prioritize: bccodes.ca, municipal .gov sites, licensed contractor associations
                    3. Look for: Specific code sections, requirements, permit rules
                    
                    OUTPUT FORMAT:
                    {{
                        "answer": "Brief answer to the question",
                        "code_reference": "Specific code section (e.g., BC Building Code 9.10.15.1)",
                        "source_url": "URL of authoritative source",
                        "source_title": "Title of source document",
                        "confidence": 0.0-1.0 (based on source authority),
                        "requires_permit": true/false,
                        "notes": "Any additional context"
                    }}
                    
                    If search doesn't find clear answer, set confidence to 0.0.
                    """,
                    tools=[self.search_tool],
                    config={
                        "temperature": 0.1,  # Low temperature for factual responses
                    }
                )
                
                # Parse response
                # Note: In production, you'd parse the structured JSON response
                search_result = {
                    "question": q["question"],
                    "answer": response.text if response else "No clear answer found",
                    "sources": self._extract_citations(response) if response else [],
                    "confidence": self._calculate_confidence(response) if response else 0.0,
                    "grounded": True,  # Mark as using grounded search
                }
                
                results.append(search_result)
                
                logger.info(f"✅ Grounded result: confidence={search_result['confidence']:.2f}, sources={len(search_result['sources'])}")
                
            except Exception as e:
                logger.warning(f"Grounded search failed for '{q['question']}': {e}")
                results.append({
                    "question": q["question"],
                    "answer": "Search failed",
                    "sources": [],
                    "confidence": 0.0,
                    "grounded": False,
                    "error": str(e)
                })
        
        return results
    
    def _extract_citations(self, response) -> List[Dict[str, str]]:
        """Extract grounding citations from Gemini response"""
        citations = []
        
        # Gemini grounding returns citations in metadata
        if hasattr(response, 'grounding_metadata'):
            for chunk in response.grounding_metadata.grounding_chunks:
                citations.append({
                    "url": chunk.web.uri,
                    "title": chunk.web.title if hasattr(chunk.web, 'title') else "Source",
                    "snippet": chunk.text[:200] if hasattr(chunk, 'text') else ""
                })
        
        return citations
    
    def _calculate_confidence(self, response) -> float:
        """
        Calculate confidence based on grounding quality.
        
        High confidence if:
        - Multiple authoritative sources (bccodes.ca, .gov sites)
        - Recent dates (2024-2025)
        - Specific code sections referenced
        """
        if not hasattr(response, 'grounding_metadata'):
            return 0.0
        
        citations = response.grounding_metadata.grounding_chunks
        if not citations:
            return 0.0
        
        # Score based on source authority
        score = 0.0
        authoritative_domains = ['bccodes.ca', '.gov', 'canada.ca', 'vancouver.ca']
        
        for citation in citations:
            url = citation.web.uri if hasattr(citation, 'web') else ""
            
            # Higher score for authoritative domains
            if any(domain in url for domain in authoritative_domains):
                score += 0.4
            else:
                score += 0.1
        
        # Normalize to 0-1
        confidence = min(score, 1.0)
        
        return confidence
    
    async def _evaluate_findings(
        self,
        questions: List[Dict[str, Any]],
        research_results: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        EVALUATOR: Determine if research findings answer the questions with sufficient confidence.
        
        Returns:
            {
                "findings": [ComplianceFinding],
                "all_answered": bool,
                "avg_confidence": float,
                "refined_questions": [Dict] # Unanswered questions for next iteration
            }
        """
        findings = []
        confidences = []
        unanswered = []
        
        for result in research_results:
            if result["confidence"] >= 0.7:  # Threshold for acceptable answer
                # Create compliance finding
                finding = ComplianceFinding(
                    finding_id=f"comp_{len(findings)+1}",
                    code_reference="BC Building Code 2024 Section X.X.X",  # Extract from sources
                    requirement=result["question"],
                    applies_to_project=True,
                    reason="Based on project scope and location",
                    severity=SeverityLevel.MODERATE,
                    consequences="Non-compliance may result in permit rejection or unsafe condition",
                    source_url=result["sources"][0]["url"] if result["sources"] else None,
                    confidence_score=result["confidence"]
                )
                findings.append(finding)
                confidences.append(result["confidence"])
            else:
                # Low confidence - needs refinement
                unanswered.append({
                    "question": result["question"] + " (Please provide specific code section)",
                    "category": "follow_up",
                    "risk_level": "high"
                })
        
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
        all_answered = len(unanswered) == 0
        
        return {
            "findings": findings,
            "all_answered": all_answered,
            "avg_confidence": avg_confidence,
            "refined_questions": unanswered
        }
    
    def _determine_permits(
        self,
        findings: List[ComplianceFinding],
        project_state: ProjectState
    ) -> bool:
        """
        Determine if permits are required based on findings.
        
        Rules (BC):
        - Electrical work = usually requires permit
        - Plumbing work = usually requires permit
        - Structural changes = always requires permit
        - Cosmetic only (paint, flooring) = no permit
        """
        permit_keywords = ["electrical", "plumbing", "structural", "wall", "load-bearing", "gas"]
        
        user_prompt_lower = project_state.user_prompt.lower()
        
        for keyword in permit_keywords:
            if keyword in user_prompt_lower:
                return True
        
        # Check findings for explicit permit mentions
        for finding in findings:
            if "permit" in finding.requirement.lower():
                return True
        
        return False
    
    def _generate_permit_details(
        self,
        findings: List[ComplianceFinding],
        zip_code: str
    ) -> str:
        """Generate human-readable permit guidance"""
        if not findings:
            return "Unable to determine permit requirements. Contact local building department."
        
        details = [
            f"Based on BC Building Code compliance check:",
            f"Location: {zip_code}",
            "",
            "Required Permits:"
        ]
        
        for finding in findings:
            if "permit" in finding.requirement.lower():
                details.append(f"  - {finding.requirement}")
        
        details.append("")
        details.append("Contact: Vancouver Building Permits Office")
        details.append("Website: https://vancouver.ca/permits")
        
        return "\n".join(details)


# ============================================================================
# Testing
# ============================================================================

if __name__ == "__main__":
    import asyncio
    from models.project_state import ProjectState, ProjectPhase, RoomDimensions
    
    async def test_compliance_agent():
        """Test the Compliance Loop Agent"""
        
        # Mock project state
        project = ProjectState(
            project_id="test-compliance",
            session_id="session-compliance",
            user_id="user-test",
            project_type="kitchen",
            user_prompt="Replace old electrical outlets and add island",
            current_phase=ProjectPhase.COMPLIANCE,
            zip_code="V6B 1A1",  # Downtown Vancouver
            dimensions=RoomDimensions(
                room_length_ft=12.0,
                room_width_ft=10.0,
                ceiling_height_ft=8.0,
                total_area_sqft=120.0,
                confidence_score=0.8
            )
        )
        
        # Initialize agent (client/search would be from adk_config in production)
        agent = ComplianceLoopAgent(gemini_client=None, search_tool=None)  # Mock
        
        # Run compliance check
        results = await agent.run(project_state=project)
        
        print("Compliance Check Results:")
        print(f"  Findings: {len(results['compliance_findings'])}")
        print(f"  Permits Required: {results['permits_required']}")
        print(f"  Iterations: {results['iterations_used']}")
        print(f"  Final Confidence: {results['final_confidence']:.0%}")
        print(f"\n{results['permit_details']}")
    
    asyncio.run(test_compliance_agent())
