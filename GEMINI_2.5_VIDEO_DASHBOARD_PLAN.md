# Gemini 2.5 Video Understanding - Interactive Dashboard Implementation Plan

## Executive Summary

This document outlines a comprehensive implementation plan to leverage **Gemini 2.5 Pro/Flash** video understanding capabilities to create **interactive dashboards** for home improvement projects. We'll analyze YouTube DIY videos and transform them into actionable, interactive learning experiences.

---

## 🎯 Vision: Video-to-Interactive-Dashboard Pipeline

Transform passive YouTube videos into **interactive, personalized learning dashboards** that help users:
- ✅ Learn DIY techniques step-by-step
- ✅ Track their progress through the project
- ✅ Get real-time measurements and material calculations
- ✅ Visualize the process with interactive timelines
- ✅ Access code-generated simulations and calculators

---

## 🔬 Gemini 2.5 Video Capabilities Analysis

### Core Features Available

| Capability | Use Case in HomeView | Priority |
|------------|---------------------|----------|
| **YouTube URL Direct Processing** | Analyze DIY tutorial videos without downloading | ⭐⭐⭐⭐⭐ |
| **Timestamp-based Queries** | Extract specific moments (e.g., "How to cut tile at 3:45") | ⭐⭐⭐⭐⭐ |
| **Moment Retrieval** | Identify key steps (measurement, cutting, installation) | ⭐⭐⭐⭐⭐ |
| **Temporal Reasoning** | Count repetitions, track progress, sequence steps | ⭐⭐⭐⭐ |
| **Audio-Visual Analysis** | Understand both narration and visual demonstrations | ⭐⭐⭐⭐⭐ |
| **Code Generation from Video** | Create interactive calculators, simulators, quizzes | ⭐⭐⭐⭐⭐ |
| **Long Context (6 hours @ low res)** | Analyze full project videos | ⭐⭐⭐ |
| **Custom Frame Rate (FPS)** | Optimize for static vs dynamic content | ⭐⭐⭐ |
| **Video Clipping** | Focus on specific sections | ⭐⭐⭐⭐ |

### Technical Specifications

**Models Available**:
- **Gemini 2.5 Pro**: State-of-the-art accuracy, best for complex analysis
- **Gemini 2.5 Flash**: Cost-effective, competitive performance

**Processing Details**:
- **YouTube Support**: Direct URL passing (no download needed)
- **Context Window**: 2M tokens (Pro), 1M tokens (Flash)
- **Video Length**: Up to 6 hours @ low media resolution
- **Frame Rate**: 1 FPS default (customizable)
- **Token Cost**: ~100 tokens/sec @ low res, ~300 tokens/sec @ default

**Free Tier Limits**:
- **8 hours/day** of YouTube video processing
- **10 videos per request** (Gemini 2.5+)

---

## 💡 Innovative Use Cases for HomeView AI

### 1. **Video-to-Learning-Dashboard** 🎓

**Concept**: Transform a single YouTube DIY video into a comprehensive learning dashboard.

**Features**:
```
┌─────────────────────────────────────────────────────┐
│  🎬 Video: "How to Install Ceramic Tile Flooring"   │
├─────────────────────────────────────────────────────┤
│  📋 Interactive Dashboard                           │
│                                                     │
│  ⏱️ Timeline (with timestamps)                      │
│  ├─ 00:00-02:30: Material preparation             │
│  ├─ 02:30-05:15: Surface prep & layout            │
│  ├─ 05:15-12:45: Tile cutting & placement         │
│  └─ 12:45-18:00: Grouting & finishing             │
│                                                     │
│  🧮 Auto-Generated Calculator                       │
│  [Input room dimensions] → Get tile quantity       │
│                                                     │
│  ✅ Progress Tracker                                │
│  □ Surface prepared  □ Layout marked               │
│  □ Tiles cut         □ Tiles placed                │
│  □ Grouted          □ Cleaned                      │
│                                                     │
│  📝 Interactive Quiz                                │
│  Q: What's the recommended grout line width?       │
│  [Multiple choice based on video content]          │
│                                                     │
│  🛠️ Tools Needed (extracted from video)            │
│  ✓ Tile cutter  ✓ Notched trowel  ✓ Spacers       │
│                                                     │
│  ⚠️ Safety Tips (identified in video)              │
│  • Wear knee pads  • Use wet saw safely            │
└─────────────────────────────────────────────────────┘
```

**Implementation**:
```python
async def create_video_learning_dashboard(youtube_url: str, room_dimensions: dict):
    """Transform YouTube DIY video into interactive learning dashboard."""
    
    # Step 1: Analyze video with Gemini 2.5 Pro
    video_analysis = await analyze_video_comprehensively(youtube_url)
    
    # Step 2: Generate dashboard spec
    dashboard_spec = await generate_dashboard_spec(video_analysis, room_dimensions)
    
    # Step 3: Generate code for interactive components
    calculator_code = await generate_material_calculator(video_analysis, room_dimensions)
    quiz_questions = await generate_interactive_quiz(video_analysis)
    
    # Step 4: Return complete dashboard
    return {
        "timeline": video_analysis.timeline,
        "calculator": calculator_code,
        "quiz": quiz_questions,
        "progress_tracker": video_analysis.steps,
        "tools": video_analysis.tools_identified,
        "safety_tips": video_analysis.safety_warnings
    }
```

---

### 2. **Moment-Based DIY Assistant** ⏰

**Concept**: User can ask questions about specific moments in tutorial videos.

**User Experience**:
```
User: "What technique does the installer use at 5:30 for cutting around corners?"

AI: Analyzes video at timestamp 5:30
    ↓
    Returns:
    "At 5:30, the installer demonstrates a 'notch cutting' technique:
     1. Measures the corner depth (2.5 inches shown)
     2. Marks the tile with pencil
     3. Uses a wet saw with 45-degree guide
     4. Makes relief cuts first to prevent cracking
     
     💡 Pro Tip: The video shows measuring twice before cutting.
     
     🎬 Related moments:
     - 3:15: Initial corner measurement
     - 7:45: Installing the cut tile"
```

**Implementation**:
```python
async def answer_video_question_with_timestamp(
    youtube_url: str, 
    question: str, 
    timestamp: Optional[str] = None
):
    """Answer user questions about specific moments in video."""
    
    prompt = f"""
    Analyze this DIY tutorial video: {youtube_url}
    
    User question: {question}
    {f'Focus on timestamp: {timestamp}' if timestamp else ''}
    
    Provide:
    1. Direct answer with visual + audio details
    2. Step-by-step breakdown of the technique
    3. Related timestamps for context
    4. Pro tips mentioned in the video
    5. Common mistakes warned about
    
    Format as JSON with timestamps.
    """
    
    response = await gemini_client.models.generate_content(
        model='gemini-2.5-pro',
        contents=[
            types.Part(file_data=types.FileData(file_uri=youtube_url)),
            types.Part(text=prompt)
        ]
    )
    
    return parse_video_insights(response.text)
```

---

### 3. **Project Progress Simulator** 📊

**Concept**: Generate interactive simulations showing project progression.

**Features**:
- **Visual Timeline**: Animated representation of project stages
- **Time Estimator**: Predict how long each stage takes based on video analysis
- **Resource Planner**: When to order materials, when to do each step

**Example**:
```
User uploads: Kitchen renovation video
AI generates: p5.js interactive timeline

┌────────────────────────────────────────────┐
│  Week 1: Demolition                        │
│  ████░░░░░░░░░░░░░░░░░░  20% complete     │
│                                            │
│  Week 2-3: Rough-in (plumbing/electrical) │
│  ░░░░░░░░░░░░░░░░░░░░░░  0% not started   │
│                                            │
│  Week 4-5: Drywall & Paint                │
│  ░░░░░░░░░░░░░░░░░░░░░░  0% not started   │
│                                            │
│  Week 6: Cabinets & Countertops           │
│  ░░░░░░░░░░░░░░░░░░░░░░  0% not started   │
└────────────────────────────────────────────┘

[Interactive controls: Mark step complete, skip ahead, etc.]
```

---

### 4. **Multi-Video Comparison Dashboard** 🔍

**Concept**: Compare multiple approaches to the same DIY task.

**Use Case**: User wants to install tile flooring → System analyzes 3 different tutorial videos

```
┌─────────────────────────────────────────────────────┐
│  Comparing 3 Tile Installation Methods             │
├─────────────────────────────────────────────────────┤
│                                                     │
│  Method 1: Professional contractor (18 min video)  │
│  ✓ Time: 2 days  ✓ Cost: $$  ✓ Difficulty: Medium │
│  Tools: Wet saw, laser level, professional trowel  │
│                                                     │
│  Method 2: DIY beginner (25 min video)             │
│  ✓ Time: 4 days  ✓ Cost: $  ✓ Difficulty: Easy    │
│  Tools: Tile cutter, chalk line, basic trowel      │
│                                                     │
│  Method 3: Speed install (12 min video)            │
│  ✓ Time: 1 day   ✓ Cost: $$$  ✓ Difficulty: Hard  │
│  Tools: Specialized quick-set system               │
│                                                     │
│  🎯 Recommendation for your project:                │
│  Method 2 (DIY beginner) - Best for 150 sqft       │
│  bathroom with your skill level                     │
└─────────────────────────────────────────────────────┘
```

**Implementation**:
```python
async def compare_tutorial_approaches(
    material: str,
    videos: List[str],
    user_context: dict
):
    """Compare multiple tutorial videos for the same task."""
    
    analyses = []
    for video_url in videos:
        analysis = await analyze_video_comprehensively(video_url)
        analyses.append({
            "url": video_url,
            "duration": analysis.video_duration,
            "difficulty": analysis.difficulty_level,
            "cost_estimate": analysis.cost_breakdown,
            "time_estimate": analysis.project_time,
            "tools": analysis.tools_list,
            "pros": analysis.advantages,
            "cons": analysis.disadvantages
        })
    
    # Use Gemini to recommend best approach
    recommendation = await gemini_client.models.generate_content(
        model='gemini-2.5-flash',
        contents=[
            types.Part(text=f"""
            User wants to: Install {material}
            User context: {user_context}
            
            Video analyses: {analyses}
            
            Recommend the best approach and explain why.
            """)
        ]
    )
    
    return {
        "comparisons": analyses,
        "recommendation": recommendation.text
    }
```

---

### 5. **Safety & Mistake Detector** ⚠️

**Concept**: Automatically identify safety warnings and common mistakes in videos.

**Features**:
```
Analyzing video: "DIY Electrical Outlet Installation"

⚠️ CRITICAL SAFETY WARNINGS DETECTED:

00:45 - Turn off circuit breaker (mentioned but not shown)
       ❌ Video doesn't verify power is off!
       
03:20 - Wire stripping technique shown
       ✅ Correct: Uses wire stripper, not knife
       
07:15 - Making wire connections
       ⚠️ Installer doesn't mention wire nut torque specs
       
11:30 - Testing outlet with multimeter
       ✅ Good practice: Tests before closing box

🚫 COMMON MISTAKES TO AVOID:

- Video shows loose wire connections at 08:00
- Installer doesn't explain GFCI vs regular outlet (might confuse beginners)
- No mention of local building codes

💡 IMPROVEMENTS NEEDED:
- Always use voltage tester before touching wires
- Explain when permit is required
- Show how to test GFCI functionality
```

---

## 🏗️ Technical Implementation Plan

### Phase 1: Video Analysis Foundation (Week 1-2)

**Backend Service**: `VideoAnalysisService`

```python
# backend/services/video_analysis_service.py

import google.generativeai as genai
from google.genai import types
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class VideoAnalysisService:
    """Service for analyzing YouTube DIY videos with Gemini 2.5."""
    
    def __init__(self):
        """Initialize with Gemini 2.5 Pro/Flash."""
        self.client = genai.Client(api_key=settings.gemini_api_key)
        self.model_pro = 'gemini-2.5-pro'
        self.model_flash = 'gemini-2.5-flash'
    
    async def analyze_diy_video(
        self,
        youtube_url: str,
        analysis_type: str = 'comprehensive',
        use_flash: bool = False
    ) -> Dict[str, Any]:
        """
        Analyze a YouTube DIY video comprehensively.
        
        Args:
            youtube_url: YouTube video URL
            analysis_type: 'comprehensive', 'timeline', 'safety', 'comparison'
            use_flash: Use Gemini 2.5 Flash (faster, cheaper) vs Pro
            
        Returns:
            Structured analysis with timeline, steps, tools, safety, etc.
        """
        model = self.model_flash if use_flash else self.model_pro
        
        prompt = self._build_analysis_prompt(analysis_type)
        
        try:
            response = await self.client.models.generate_content(
                model=model,
                contents=[
                    types.Part(
                        file_data=types.FileData(file_uri=youtube_url)
                    ),
                    types.Part(text=prompt)
                ],
                generation_config={
                    'temperature': 0.2,  # Deterministic analysis
                    'response_mime_type': 'application/json'
                }
            )
            
            return self._parse_video_analysis(response.text)
            
        except Exception as e:
            logger.error(f"Video analysis failed: {e}")
            raise
    
    async def extract_timeline_with_steps(
        self,
        youtube_url: str
    ) -> List[Dict[str, Any]]:
        """Extract detailed timeline with step-by-step breakdown."""
        
        prompt = """
        Analyze this DIY home improvement video and extract a detailed timeline.
        
        For each major step, provide:
        1. Start timestamp (MM:SS format)
        2. End timestamp
        3. Step title (concise)
        4. Detailed description (what's happening)
        5. Tools used in this step
        6. Materials used
        7. Key techniques demonstrated
        8. Safety considerations mentioned
        9. Pro tips shared
        10. Common mistakes warned about
        
        Return as JSON array of steps with all fields.
        """
        
        response = await self.client.models.generate_content(
            model=self.model_pro,
            contents=[
                types.Part(file_data=types.FileData(file_uri=youtube_url)),
                types.Part(text=prompt)
            ],
            generation_config={
                'response_mime_type': 'application/json'
            }
        )
        
        return json.loads(response.text)
    
    async def answer_timestamp_question(
        self,
        youtube_url: str,
        question: str,
        timestamp: Optional[str] = None
    ) -> Dict[str, Any]:
        """Answer user question about specific moment in video."""
        
        timestamp_context = f"Focus on timestamp {timestamp}." if timestamp else ""
        
        prompt = f"""
        User is watching a DIY tutorial and has a question.
        
        Question: {question}
        {timestamp_context}
        
        Provide:
        1. Direct answer with visual and audio details from the video
        2. Step-by-step breakdown of the technique shown
        3. Related timestamps for additional context
        4. Pro tips mentioned in this section
        5. Safety warnings if applicable
        
        Be specific about what is shown visually and what is said.
        Include exact measurements, tool names, material specifications.
        
        Return as JSON with structured fields.
        """
        
        response = await self.client.models.generate_content(
            model=self.model_pro,
            contents=[
                types.Part(file_data=types.FileData(file_uri=youtube_url)),
                types.Part(text=prompt)
            ],
            generation_config={
                'response_mime_type': 'application/json',
                'temperature': 0.3
            }
        )
        
        return json.loads(response.text)
    
    async def generate_interactive_dashboard_code(
        self,
        youtube_url: str,
        room_dimensions: Optional[Dict[str, float]] = None
    ) -> Dict[str, str]:
        """Generate interactive dashboard code from video."""
        
        # Step 1: Analyze video
        analysis = await self.analyze_diy_video(youtube_url)
        
        # Step 2: Generate dashboard specification
        dashboard_spec_prompt = f"""
        Based on this DIY video analysis:
        {json.dumps(analysis, indent=2)}
        
        Room dimensions: {room_dimensions}
        
        Create a detailed specification for an interactive learning dashboard that includes:
        1. Timeline component (with clickable timestamps)
        2. Material calculator (based on user's room dimensions)
        3. Progress tracker (checklist of steps)
        4. Interactive quiz (5 questions based on video content)
        5. Tools needed list
        6. Safety warnings panel
        
        Return as JSON specification.
        """
        
        spec_response = await self.client.models.generate_content(
            model=self.model_pro,
            contents=[types.Part(text=dashboard_spec_prompt)],
            generation_config={'response_mime_type': 'application/json'}
        )
        
        dashboard_spec = json.loads(spec_response.text)
        
        # Step 3: Generate React component code
        code_gen_prompt = f"""
        Generate a complete React + TypeScript component for this interactive dashboard:
        
        Specification:
        {json.dumps(dashboard_spec, indent=2)}
        
        Requirements:
        - Use Tailwind CSS for styling
        - Make timeline interactive (click to jump to video timestamp)
        - Calculator should update in real-time
        - Progress tracker should save to localStorage
        - Quiz should show correct/incorrect feedback
        - Mobile-responsive layout
        
        Return complete, production-ready code.
        """
        
        code_response = await self.client.models.generate_content(
            model=self.model_pro,
            contents=[types.Part(text=code_gen_prompt)],
            generation_config={'temperature': 0.4}
        )
        
        return {
            "specification": dashboard_spec,
            "react_code": code_response.text,
            "video_analysis": analysis
        }
    
    async def compare_multiple_videos(
        self,
        video_urls: List[str],
        task_description: str,
        user_context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Compare multiple tutorial videos for the same task."""
        
        analyses = []
        for url in video_urls:
            analysis = await self.analyze_diy_video(url, use_flash=True)
            analyses.append({"url": url, "analysis": analysis})
        
        # Generate comparison and recommendation
        comparison_prompt = f"""
        User wants to: {task_description}
        
        User context:
        - Skill level: {user_context.get('skill_level', 'beginner')}
        - Budget: {user_context.get('budget', 'medium')}
        - Timeline: {user_context.get('timeline', 'flexible')}
        - Room size: {user_context.get('room_dimensions', 'not provided')}
        
        Video analyses:
        {json.dumps(analyses, indent=2)}
        
        Compare these approaches across:
        1. Difficulty level
        2. Cost (materials + tools)
        3. Time required
        4. Quality of final result
        5. Suitability for user's context
        
        Recommend the best video for this user and explain why.
        
        Return as JSON with comparison table and recommendation.
        """
        
        response = await self.client.models.generate_content(
            model=self.model_flash,
            contents=[types.Part(text=comparison_prompt)],
            generation_config={'response_mime_type': 'application/json'}
        )
        
        return json.loads(response.text)
    
    def _build_analysis_prompt(self, analysis_type: str) -> str:
        """Build prompt based on analysis type."""
        
        base_prompt = """
        Analyze this DIY home improvement video comprehensively.
        
        Extract and structure the following information:
        """
        
        if analysis_type == 'comprehensive':
            return base_prompt + """
            1. Project overview (what's being done, difficulty level)
            2. Timeline of steps with timestamps (MM:SS format)
            3. Tools required (specific names and models if mentioned)
            4. Materials list (quantities, specifications)
            5. Cost breakdown (materials + tool rentals if discussed)
            6. Time estimate (hours/days for each phase)
            7. Safety warnings and precautions
            8. Common mistakes to avoid
            9. Pro tips and best practices
            10. Skills/techniques demonstrated
            
            Return as structured JSON.
            """
        
        elif analysis_type == 'timeline':
            return base_prompt + """
            Focus on creating a detailed, timestamped timeline.
            Each entry should have: start_time, end_time, title, description, tools, materials.
            """
        
        elif analysis_type == 'safety':
            return base_prompt + """
            Focus ONLY on safety aspects:
            - Safety warnings mentioned (with timestamps)
            - Protective equipment shown/recommended
            - Potential hazards identified (even if not mentioned)
            - Building code considerations
            - When to call a professional
            """
        
        return base_prompt
    
    def _parse_video_analysis(self, response_text: str) -> Dict[str, Any]:
        """Parse and validate video analysis response."""
        try:
            data = json.loads(response_text)
            
            # Validate required fields
            required_fields = ['project_overview', 'timeline', 'tools', 'materials']
            for field in required_fields:
                if field not in data:
                    logger.warning(f"Missing field in analysis: {field}")
            
            return data
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse video analysis JSON: {e}")
            raise
```

---

### Phase 2: API Endpoints (Week 2)

**New Routes**: `backend/api/video_dashboard_router.py`

```python
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, HttpUrl
from typing import List, Dict, Any, Optional
from services.video_analysis_service import VideoAnalysisService

router = APIRouter(prefix="/api/v1/video", tags=["video-dashboard"])
video_service = VideoAnalysisService()


class VideoAnalysisRequest(BaseModel):
    youtube_url: HttpUrl
    analysis_type: str = 'comprehensive'
    use_flash: bool = False  # Use faster/cheaper Gemini 2.5 Flash


class TimestampQuestionRequest(BaseModel):
    youtube_url: HttpUrl
    question: str
    timestamp: Optional[str] = None  # MM:SS format


class DashboardGenerationRequest(BaseModel):
    youtube_url: HttpUrl
    room_dimensions: Optional[Dict[str, float]] = None


class VideoComparisonRequest(BaseModel):
    video_urls: List[HttpUrl]
    task_description: str
    user_context: Dict[str, Any]


@router.post("/analyze")
async def analyze_video(request: VideoAnalysisRequest):
    """Analyze a YouTube DIY video comprehensively."""
    
    try:
        analysis = await video_service.analyze_diy_video(
            youtube_url=str(request.youtube_url),
            analysis_type=request.analysis_type,
            use_flash=request.use_flash
        )
        
        return {
            "success": True,
            "analysis": analysis
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/timeline")
async def get_video_timeline(request: VideoAnalysisRequest):
    """Extract detailed timeline from video."""
    
    try:
        timeline = await video_service.extract_timeline_with_steps(
            youtube_url=str(request.youtube_url)
        )
        
        return {
            "success": True,
            "timeline": timeline
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ask")
async def ask_about_timestamp(request: TimestampQuestionRequest):
    """Answer question about specific moment in video."""
    
    try:
        answer = await video_service.answer_timestamp_question(
            youtube_url=str(request.youtube_url),
            question=request.question,
            timestamp=request.timestamp
        )
        
        return {
            "success": True,
            "answer": answer
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-dashboard")
async def generate_interactive_dashboard(
    request: DashboardGenerationRequest,
    background_tasks: BackgroundTasks
):
    """Generate interactive learning dashboard from video."""
    
    try:
        dashboard = await video_service.generate_interactive_dashboard_code(
            youtube_url=str(request.youtube_url),
            room_dimensions=request.room_dimensions
        )
        
        return {
            "success": True,
            "dashboard": dashboard
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/compare")
async def compare_videos(request: VideoComparisonRequest):
    """Compare multiple tutorial videos for the same task."""
    
    try:
        comparison = await video_service.compare_multiple_videos(
            video_urls=[str(url) for url in request.video_urls],
            task_description=request.task_description,
            user_context=request.user_context
        )
        
        return {
            "success": True,
            "comparison": comparison
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

---

### Phase 3: Frontend Components (Week 3-4)

**Interactive Dashboard Component**: `frontend/src/pages/VideoDashboardPage.tsx`

```typescript
import React, { useState, useEffect } from 'react';
import { PlayCircle, Clock, CheckCircle, AlertTriangle, Wrench, DollarSign } from 'lucide-react';

interface VideoTimeline {
  start_time: string;
  end_time: string;
  title: string;
  description: string;
  tools: string[];
  materials: string[];
  safety_notes: string[];
}

interface VideoDashboard {
  project_overview: {
    title: string;
    difficulty: 'beginner' | 'intermediate' | 'advanced';
    total_time: string;
    total_cost: string;
  };
  timeline: VideoTimeline[];
  tools_needed: string[];
  materials_list: Array<{name: string; quantity: string; cost: string}>;
  safety_warnings: string[];
  pro_tips: string[];
}

export const VideoDashboardPage: React.FC = () => {
  const [youtubeUrl, setYoutubeUrl] = useState('');
  const [dashboard, setDashboard] = useState<VideoDashboard | null>(null);
  const [loading, setLoading] = useState(false);
  const [activeStep, setActiveStep] = useState(0);
  const [completedSteps, setCompletedSteps] = useState<Set<number>>(new Set());
  
  const analyzVideo = async () => {
    setLoading(true);
    
    try {
      const response = await fetch('/api/v1/video/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          youtube_url: youtubeUrl,
          analysis_type: 'comprehensive',
          use_flash: false
        })
      });
      
      const data = await response.json();
      setDashboard(data.analysis);
      
    } catch (error) {
      console.error('Analysis failed:', error);
    } finally {
      setLoading(false);
    }
  };
  
  const toggleStepComplete = (stepIndex: number) => {
    const newCompleted = new Set(completedSteps);
    if (newCompleted.has(stepIndex)) {
      newCompleted.delete(stepIndex);
    } else {
      newCompleted.add(stepIndex);
    }
    setCompletedSteps(newCompleted);
    localStorage.setItem('completed_steps', JSON.stringify([...newCompleted]));
  };
  
  // Load saved progress
  useEffect(() => {
    const saved = localStorage.getItem('completed_steps');
    if (saved) {
      setCompletedSteps(new Set(JSON.parse(saved)));
    }
  }, []);
  
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-purple-50 p-6">
      {/* Input Section */}
      <div className="max-w-7xl mx-auto mb-8">
        <div className="bg-white rounded-2xl shadow-xl p-6">
          <h1 className="text-3xl font-bold text-gray-900 mb-4 flex items-center gap-3">
            <PlayCircle className="w-10 h-10 text-blue-600" />
            Video Learning Dashboard
          </h1>
          <p className="text-gray-600 mb-6">
            Transform any YouTube DIY tutorial into an interactive learning experience
          </p>
          
          <div className="flex gap-4">
            <input
              type="text"
              placeholder="Paste YouTube URL here..."
              value={youtubeUrl}
              onChange={(e) => setYoutubeUrl(e.target.value)}
              className="flex-1 px-4 py-3 border-2 border-gray-300 rounded-lg focus:border-blue-500 focus:outline-none"
            />
            <button
              onClick={analyzeVideo}
              disabled={loading || !youtubeUrl}
              className="px-8 py-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white font-semibold rounded-lg hover:shadow-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? 'Analyzing...' : 'Analyze Video'}
            </button>
          </div>
        </div>
      </div>
      
      {/* Dashboard */}
      {dashboard && (
        <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-3 gap-6">
          
          {/* Left Column: Timeline & Progress */}
          <div className="lg:col-span-2 space-y-6">
            
            {/* Project Overview */}
            <div className="bg-white rounded-2xl shadow-lg p-6">
              <h2 className="text-2xl font-bold text-gray-900 mb-4">
                {dashboard.project_overview.title}
              </h2>
              <div className="grid grid-cols-3 gap-4">
                <div className="text-center p-4 bg-blue-50 rounded-lg">
                  <Clock className="w-6 h-6 text-blue-600 mx-auto mb-2" />
                  <p className="text-sm text-gray-600">Time</p>
                  <p className="font-semibold text-gray-900">{dashboard.project_overview.total_time}</p>
                </div>
                <div className="text-center p-4 bg-green-50 rounded-lg">
                  <DollarSign className="w-6 h-6 text-green-600 mx-auto mb-2" />
                  <p className="text-sm text-gray-600">Cost</p>
                  <p className="font-semibold text-gray-900">{dashboard.project_overview.total_cost}</p>
                </div>
                <div className="text-center p-4 bg-purple-50 rounded-lg">
                  <Wrench className="w-6 h-6 text-purple-600 mx-auto mb-2" />
                  <p className="text-sm text-gray-600">Difficulty</p>
                  <p className="font-semibold text-gray-900 capitalize">{dashboard.project_overview.difficulty}</p>
                </div>
              </div>
            </div>
            
            {/* Interactive Timeline */}
            <div className="bg-white rounded-2xl shadow-lg p-6">
              <div className="flex items-center justify-between mb-6">
                <h3 className="text-xl font-bold text-gray-900">Step-by-Step Timeline</h3>
                <span className="text-sm text-gray-500">
                  {completedSteps.size} / {dashboard.timeline.length} completed
                </span>
              </div>
              
              <div className="space-y-4">
                {dashboard.timeline.map((step, index) => (
                  <div
                    key={index}
                    className={`border-2 rounded-xl p-4 transition-all cursor-pointer ${
                      completedSteps.has(index)
                        ? 'border-green-400 bg-green-50'
                        : activeStep === index
                        ? 'border-blue-400 bg-blue-50'
                        : 'border-gray-200 hover:border-blue-300'
                    }`}
                    onClick={() => setActiveStep(index)}
                  >
                    <div className="flex items-start gap-4">
                      {/* Checkbox */}
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          toggleStepComplete(index);
                        }}
                        className={`flex-shrink-0 w-6 h-6 rounded-full border-2 flex items-center justify-center transition-all ${
                          completedSteps.has(index)
                            ? 'bg-green-500 border-green-500'
                            : 'border-gray-300 hover:border-green-400'
                        }`}
                      >
                        {completedSteps.has(index) && (
                          <CheckCircle className="w-4 h-4 text-white" />
                        )}
                      </button>
                      
                      {/* Content */}
                      <div className="flex-1">
                        <div className="flex items-center gap-3 mb-2">
                          <span className="px-3 py-1 bg-blue-100 text-blue-700 text-xs font-semibold rounded-full">
                            {step.start_time} - {step.end_time}
                          </span>
                          <h4 className="font-bold text-gray-900">{step.title}</h4>
                        </div>
                        
                        <p className="text-gray-600 text-sm mb-3">{step.description}</p>
                        
                        {/* Tools & Materials for this step */}
                        {(step.tools.length > 0 || step.materials.length > 0) && (
                          <div className="flex gap-4 text-xs">
                            {step.tools.length > 0 && (
                              <div className="flex items-center gap-1 text-gray-600">
                                <Wrench className="w-3 h-3" />
                                <span>{step.tools.join(', ')}</span>
                              </div>
                            )}
                            {step.materials.length > 0 && (
                              <div className="flex items-center gap-1 text-gray-600">
                                <span>📦 {step.materials.join(', ')}</span>
                              </div>
                            )}
                          </div>
                        )}
                        
                        {/* Safety notes */}
                        {step.safety_notes.length > 0 && (
                          <div className="mt-2 p-2 bg-yellow-50 border-l-4 border-yellow-400 rounded">
                            <div className="flex items-start gap-2">
                              <AlertTriangle className="w-4 h-4 text-yellow-600 flex-shrink-0 mt-0.5" />
                              <p className="text-xs text-yellow-800">
                                {step.safety_notes.join(' • ')}
                              </p>
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
          
          {/* Right Column: Tools, Materials, Safety */}
          <div className="space-y-6">
            
            {/* Tools Needed */}
            <div className="bg-white rounded-2xl shadow-lg p-6">
              <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2">
                <Wrench className="w-5 h-5 text-blue-600" />
                Tools Needed
              </h3>
              <ul className="space-y-2">
                {dashboard.tools_needed.map((tool, i) => (
                  <li key={i} className="flex items-center gap-2 text-sm text-gray-700">
                    <span className="w-2 h-2 bg-blue-500 rounded-full"></span>
                    {tool}
                  </li>
                ))}
              </ul>
            </div>
            
            {/* Materials List */}
            <div className="bg-white rounded-2xl shadow-lg p-6">
              <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2">
                <DollarSign className="w-5 h-5 text-green-600" />
                Materials & Cost
              </h3>
              <div className="space-y-3">
                {dashboard.materials_list.map((material, i) => (
                  <div key={i} className="flex justify-between items-center py-2 border-b border-gray-100">
                    <div>
                      <p className="font-medium text-gray-900 text-sm">{material.name}</p>
                      <p className="text-xs text-gray-500">{material.quantity}</p>
                    </div>
                    <span className="font-semibold text-green-600">{material.cost}</span>
                  </div>
                ))}
              </div>
            </div>
            
            {/* Safety Warnings */}
            <div className="bg-gradient-to-br from-yellow-50 to-orange-50 rounded-2xl shadow-lg p-6 border-2 border-yellow-300">
              <h3 className="text-lg font-bold text-gray-900 mb-4 flex items-center gap-2">
                <AlertTriangle className="w-5 h-5 text-yellow-600" />
                Safety First!
              </h3>
              <ul className="space-y-2">
                {dashboard.safety_warnings.map((warning, i) => (
                  <li key={i} className="flex items-start gap-2 text-sm text-gray-800">
                    <span className="w-2 h-2 bg-yellow-500 rounded-full mt-1.5 flex-shrink-0"></span>
                    <span>{warning}</span>
                  </li>
                ))}
              </ul>
            </div>
            
            {/* Pro Tips */}
            {dashboard.pro_tips.length > 0 && (
              <div className="bg-gradient-to-br from-purple-50 to-blue-50 rounded-2xl shadow-lg p-6 border-2 border-purple-300">
                <h3 className="text-lg font-bold text-gray-900 mb-4">💡 Pro Tips</h3>
                <ul className="space-y-2">
                  {dashboard.pro_tips.map((tip, i) => (
                    <li key={i} className="text-sm text-gray-800">
                      {tip}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
```

---

## 📊 Integration with Existing HomeView Features

### 1. Connect with Design Studio

When user transforms a room in Design Studio:
1. Fetch relevant YouTube tutorials automatically
2. Generate interactive dashboard for each tutorial
3. Show side-by-side: transformed design + video tutorial

```python
# In transformation_service.py

async def _get_tutorial_links_enhanced(
    self,
    room_type: str,
    style: str,
    materials: List[dict]
) -> List[dict]:
    """Enhanced: Return videos WITH interactive dashboard capability."""
    
    # Original YouTube search
    tutorials = await self._get_tutorial_links(room_type, style, materials)
    
    # NEW: Add dashboard generation flag
    for tutorial in tutorials:
        tutorial['dashboard_available'] = True
        tutorial['dashboard_preview_url'] = f"/video-dashboard?url={tutorial['url']}"
    
    return tutorials
```

### 2. Material Calculator Integration

Use video analysis to auto-populate material calculator:

```typescript
// In DesignStudioPage.tsx

const handleVideoAnalysis = async (videoUrl: string) => {
  const analysis = await api.analyzeVideo(videoUrl);
  
  // Auto-fill material calculator with quantities from video
  if (analysis.materials_list) {
    setMaterialQuantities(analysis.materials_list);
  }
  
  // Show estimated cost based on video analysis
  setCostEstimate(analysis.project_overview.total_cost);
};
```

### 3. Progress Tracking Across Sessions

Track user's DIY progress:
- Save completed steps to Firestore
- Show progress dashboard on homepage
- Send reminders for next steps

---

## 💰 Cost Analysis

### API Costs (Gemini 2.5)

**Free Tier**:
- 8 hours/day of YouTube video processing
- Covers ~16-24 videos per day (20-30 min each)

**Paid Tier**:
- **Gemini 2.5 Pro**: ~$3.50 per 1M tokens
- **Gemini 2.5 Flash**: ~$0.075 per 1M tokens

**Cost per Video**:
- 20-minute video @ low resolution = ~2,000 tokens = **$0.0001** (Flash)
- Full analysis + dashboard generation = ~10,000 tokens = **$0.0007** (Flash)

**Monthly Cost** (1,000 video analyses):
- **Gemini 2.5 Flash**: ~$0.70/month
- **Gemini 2.5 Pro**: ~$35/month

**Recommendation**: Use Flash for most analyses, Pro for complex multi-video comparisons.

---

## 🚀 Implementation Timeline

| Phase | Duration | Deliverables |
|-------|----------|--------------|
| **Phase 1** | Week 1-2 | `VideoAnalysisService` backend service |
| **Phase 2** | Week 2 | API endpoints for video analysis |
| **Phase 3** | Week 3-4 | Interactive dashboard frontend components |
| **Phase 4** | Week 4 | Integration with Design Studio |
| **Phase 5** | Week 5 | Testing, optimization, deployment |

---

## 🎯 Success Metrics

1. **User Engagement**: Time spent on video dashboards (target: >5 min/session)
2. **Completion Rate**: Users who complete >50% of tutorial steps (target: >40%)
3. **Material Accuracy**: Calculator accuracy vs actual project needs (target: >90%)
4. **API Cost**: Keep under $50/month for 10,000 users
5. **User Feedback**: NPS score for video features (target: >70)

---

## 🔒 Safety & Compliance

- **Content Moderation**: Filter out unsafe DIY practices
- **Disclaimers**: "Always consult a licensed professional for electrical, plumbing, structural work"
- **Building Codes**: Integrate local building code warnings
- **Liability**: Clear ToS about educational use only

---

## 📚 Resources & References

- **Gemini 2.5 Video Docs**: https://ai.google.dev/gemini-api/docs/video-understanding
- **Video-to-Learning App**: https://aistudio.google.com/apps/bundled/video-to-learning-app
- **p5.js Examples**: https://p5js.org/examples/
- **React Timeline Libraries**: react-vertical-timeline-component

---

## 🎉 Summary

This implementation plan transforms HomeView AI from a static design tool into an **interactive, AI-powered learning platform**. By leveraging Gemini 2.5's video understanding, we can:

✅ Turn YouTube tutorials into structured learning dashboards  
✅ Answer timestamp-specific questions about techniques  
✅ Generate interactive calculators and progress trackers  
✅ Compare multiple approaches to the same task  
✅ Identify safety issues and common mistakes  
✅ Create code-generated simulations and visualizations  

**Next Steps**:
1. Review this plan
2. Prioritize features (suggest starting with Phase 1: Video Analysis Service)
3. Set up Gemini 2.5 API access
4. Begin implementation!

Let me know which features excite you most and we can start building! 🚀
