# Video Analysis Integration - Connecting Features

## 🔗 How Video Analysis Enhances Existing Features

This document shows how to integrate Gemini 2.5 video understanding with HomeView AI's current features.

---

## 1. Design Studio + Video Tutorials

### Current Flow
```
User uploads room photo
  ↓
Transforms to new style
  ↓
Shows YouTube search links
```

### Enhanced Flow
```
User uploads room photo
  ↓
Transforms to new style
  ↓
Shows analyzed YouTube tutorials with:
  • Interactive timeline
  • Material quantities matching their room
  • Step-by-step checklist
  • Cost breakdown
  • Safety warnings
```

### Implementation

**Update `transformation_service.py`**:

```python
async def _get_tutorial_links_enhanced(
    self,
    room_type: str,
    style: str,
    materials: List[dict],
    room_dimensions: Optional[Dict[str, float]] = None
) -> List[dict]:
    """Enhanced YouTube tutorials with video analysis."""
    
    # Step 1: Get YouTube videos (existing)
    tutorials = await self._get_tutorial_links(room_type, style, materials)
    
    # Step 2: Analyze videos with Gemini 2.5
    from services.video_analysis_service import VideoAnalysisService
    video_service = VideoAnalysisService()
    
    for tutorial in tutorials:
        try:
            # Quick analysis using Flash (cheaper)
            analysis = await video_service.analyze_diy_video(
                youtube_url=tutorial['url'],
                use_flash=True
            )
            
            # Enrich tutorial data
            tutorial['analysis'] = {
                'timeline': analysis.get('timeline', []),
                'tools': analysis.get('tools', []),
                'difficulty': analysis.get('difficulty', 'unknown'),
                'time_estimate': analysis.get('time_estimate', ''),
                'cost_estimate': analysis.get('cost_estimate', ''),
                'safety_warnings': analysis.get('safety_warnings', [])
            }
            
            # Personalize material quantities
            if room_dimensions and analysis.get('materials'):
                tutorial['personalized_materials'] = self._adjust_materials_for_room(
                    materials=analysis['materials'],
                    room_dimensions=room_dimensions
                )
            
        except Exception as e:
            logger.warning(f"Could not analyze video {tutorial['url']}: {e}")
            tutorial['analysis'] = None
    
    return tutorials
```

**Update Frontend `DesignStudioPage.tsx`**:

```typescript
// In the YouTube videos section

{costAnalysis?.tutorial_videos?.map((video, i) => (
  <div key={i} className="bg-white rounded-xl border-2 border-gray-200 overflow-hidden">
    
    {/* Existing thumbnail + play button */}
    <div className="relative aspect-video">
      <img src={getYouTubeThumbnail(video)} ... />
    </div>
    
    {/* NEW: Video Analysis Data */}
    {video.analysis && (
      <div className="p-4 space-y-3">
        
        {/* Quick Stats */}
        <div className="flex gap-3 text-xs text-gray-600">
          <span className="flex items-center gap-1">
            <Clock className="w-3 h-3" />
            {video.analysis.time_estimate}
          </span>
          <span className="flex items-center gap-1">
            <DollarSign className="w-3 h-3" />
            {video.analysis.cost_estimate}
          </span>
          <span className={`px-2 py-0.5 rounded-full ${
            video.analysis.difficulty === 'beginner' ? 'bg-green-100 text-green-700' :
            video.analysis.difficulty === 'intermediate' ? 'bg-yellow-100 text-yellow-700' :
            'bg-red-100 text-red-700'
          }`}>
            {video.analysis.difficulty}
          </span>
        </div>
        
        {/* Mini Timeline (first 3 steps) */}
        <div className="space-y-1">
          <h4 className="text-xs font-semibold text-gray-700">Key Steps:</h4>
          {video.analysis.timeline.slice(0, 3).map((step, j) => (
            <div key={j} className="text-xs text-gray-600 flex items-start gap-2">
              <span className="font-mono text-blue-600">{step.start}</span>
              <span>{step.title}</span>
            </div>
          ))}
          {video.analysis.timeline.length > 3 && (
            <button className="text-xs text-blue-600 hover:underline">
              Show all {video.analysis.timeline.length} steps →
            </button>
          )}
        </div>
        
        {/* Safety Warning Preview */}
        {video.analysis.safety_warnings.length > 0 && (
          <div className="p-2 bg-yellow-50 rounded border-l-2 border-yellow-400">
            <div className="flex items-start gap-1">
              <AlertTriangle className="w-3 h-3 text-yellow-600 mt-0.5" />
              <p className="text-xs text-yellow-800">
                {video.analysis.safety_warnings[0]}
              </p>
            </div>
          </div>
        )}
        
        {/* Action Button */}
        <button
          onClick={() => openVideoDashboard(video)}
          className="w-full py-2 bg-gradient-to-r from-blue-600 to-purple-600 text-white text-sm font-semibold rounded-lg hover:shadow-md transition-all"
        >
          Open Interactive Dashboard →
        </button>
      </div>
    )}
  </div>
))}
```

---

## 2. Material Calculator + Video Analysis

### Concept
Extract material calculations from the video and apply to user's room dimensions.

### Implementation

**Backend: Adjust materials based on room size**:

```python
def _adjust_materials_for_room(
    self,
    materials: List[Dict],
    room_dimensions: Dict[str, float]
) -> List[Dict]:
    """Scale material quantities based on user's room dimensions."""
    
    # Assume video shows a "standard" room (12' x 10')
    standard_area_sqft = 120.0
    
    # User's room area
    user_width_m = room_dimensions.get('width_m', 4.0)
    user_length_m = room_dimensions.get('length_m', 3.5)
    user_area_m2 = user_width_m * user_length_m
    user_area_sqft = user_area_m2 * 10.764  # Convert to sqft
    
    # Scale factor
    scale = user_area_sqft / standard_area_sqft
    
    adjusted = []
    for material in materials:
        quantity_str = material.get('quantity', '')
        
        # Extract number from quantity string
        import re
        numbers = re.findall(r'[\d.]+', quantity_str)
        if numbers:
            original_qty = float(numbers[0])
            scaled_qty = original_qty * scale
            
            # Round up for safety margin
            import math
            scaled_qty = math.ceil(scaled_qty * 1.1)  # +10% waste
            
            adjusted.append({
                **material,
                'original_quantity': quantity_str,
                'adjusted_quantity': f"{scaled_qty} {material.get('unit', 'units')}",
                'for_room_size': f"{user_width_m:.1f}m x {user_length_m:.1f}m",
                'calculation_note': f"Scaled from video's standard room (12'x10')"
            })
    
    return adjusted
```

**Frontend: Show personalized quantities**:

```typescript
{video.personalized_materials && (
  <div className="mt-4 p-3 bg-blue-50 rounded-lg border border-blue-200">
    <h4 className="text-sm font-semibold text-blue-900 mb-2">
      📐 For Your Room ({video.personalized_materials[0].for_room_size})
    </h4>
    <div className="space-y-2">
      {video.personalized_materials.map((material, j) => (
        <div key={j} className="text-xs">
          <div className="font-medium text-gray-900">{material.name}</div>
          <div className="flex justify-between text-gray-600">
            <span>Video: {material.original_quantity}</span>
            <span className="font-semibold text-blue-700">
              Your Room: {material.adjusted_quantity}
            </span>
          </div>
        </div>
      ))}
    </div>
    <p className="text-xs text-gray-500 mt-2">
      ✨ {video.personalized_materials[0].calculation_note}
    </p>
  </div>
)}
```

---

## 3. Progress Tracker Integration

### Concept
Track user's progress through DIY project based on video timeline.

### Database Schema

Add to `backend/models/project_progress.py`:

```python
from sqlalchemy import Column, String, Integer, Boolean, TIMESTAMP, ForeignKey, JSON
from sqlalchemy.sql import func
from database.db_config import Base

class ProjectProgress(Base):
    __tablename__ = 'project_progress'
    
    id = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey('users.id'), nullable=False)
    project_id = Column(String, ForeignKey('projects.id'), nullable=True)
    youtube_url = Column(String, nullable=False)
    
    # Video analysis data
    video_title = Column(String)
    total_steps = Column(Integer)
    completed_steps = Column(JSON, default=list)  # List of step indexes
    
    # Progress tracking
    started_at = Column(TIMESTAMP, server_default=func.now())
    last_updated = Column(TIMESTAMP, onupdate=func.now())
    completion_percentage = Column(Integer, default=0)
    
    # Notes
    user_notes = Column(JSON, default=dict)  # {step_index: "note"}
```

### API Endpoints

```python
@router.post("/progress/save")
async def save_progress(
    user_id: str,
    youtube_url: str,
    completed_steps: List[int],
    notes: Optional[Dict[int, str]] = None
):
    """Save user's progress on a DIY project."""
    
    from models.project_progress import ProjectProgress
    
    # Find or create progress record
    progress = session.query(ProjectProgress).filter_by(
        user_id=user_id,
        youtube_url=youtube_url
    ).first()
    
    if not progress:
        progress = ProjectProgress(
            id=str(uuid.uuid4()),
            user_id=user_id,
            youtube_url=youtube_url
        )
        session.add(progress)
    
    # Update
    progress.completed_steps = completed_steps
    progress.completion_percentage = int((len(completed_steps) / progress.total_steps) * 100)
    if notes:
        progress.user_notes.update(notes)
    
    session.commit()
    
    return {"success": True, "completion": progress.completion_percentage}


@router.get("/progress/{user_id}")
async def get_user_progress(user_id: str):
    """Get all projects in progress for user."""
    
    from models.project_progress import ProjectProgress
    
    projects = session.query(ProjectProgress).filter_by(
        user_id=user_id
    ).order_by(ProjectProgress.last_updated.desc()).all()
    
    return {
        "projects": [
            {
                "id": p.id,
                "video_title": p.video_title,
                "youtube_url": p.youtube_url,
                "completion": p.completion_percentage,
                "started_at": p.started_at.isoformat(),
                "last_updated": p.last_updated.isoformat(),
                "completed_steps": p.completed_steps
            }
            for p in projects
        ]
    }
```

### Frontend: Progress Dashboard

```typescript
// New page: ProjectProgressPage.tsx

export const ProjectProgressPage: React.FC = () => {
  const [projects, setProjects] = useState<ProjectProgress[]>([]);
  
  useEffect(() => {
    fetchUserProgress();
  }, []);
  
  const fetchUserProgress = async () => {
    const response = await fetch(`/api/v1/video/progress/${userId}`);
    const data = await response.json();
    setProjects(data.projects);
  };
  
  return (
    <div className="max-w-6xl mx-auto p-6">
      <h1 className="text-3xl font-bold mb-8">My DIY Projects</h1>
      
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
        {projects.map(project => (
          <div key={project.id} className="bg-white rounded-xl shadow-lg overflow-hidden">
            
            {/* Progress Bar */}
            <div className="h-2 bg-gray-200">
              <div
                className="h-full bg-gradient-to-r from-blue-500 to-green-500"
                style={{ width: `${project.completion}%` }}
              />
            </div>
            
            <div className="p-6">
              <h3 className="font-bold text-lg mb-2">{project.video_title}</h3>
              
              <div className="text-sm text-gray-600 space-y-1 mb-4">
                <p>Started: {new Date(project.started_at).toLocaleDateString()}</p>
                <p>Last updated: {new Date(project.last_updated).toLocaleDateString()}</p>
              </div>
              
              <div className="mb-4">
                <div className="flex justify-between text-sm mb-1">
                  <span>Progress</span>
                  <span className="font-semibold">{project.completion}%</span>
                </div>
                <div className="text-xs text-gray-500">
                  {project.completed_steps.length} of {project.total_steps} steps completed
                </div>
              </div>
              
              <button
                onClick={() => navigateTo(`/video-dashboard?url=${project.youtube_url}`)}
                className="w-full py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
              >
                Continue Project →
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
```

---

## 4. Homepage Integration

### Concept
Show recommended tutorials based on user's recent transformations.

### Implementation

**Backend: Smart Recommendations**:

```python
async def get_recommended_tutorials_for_user(user_id: str) -> List[Dict]:
    """Get personalized video recommendations based on user's activity."""
    
    # Get user's recent transformations
    recent_transformations = session.query(Transformation).filter_by(
        user_id=user_id
    ).order_by(Transformation.created_at.desc()).limit(5).all()
    
    # Extract common themes
    styles = [t.style for t in recent_transformations]
    room_types = [t.metadata.get('room_type', 'room') for t in recent_transformations]
    
    # Most common style and room type
    from collections import Counter
    most_common_style = Counter(styles).most_common(1)[0][0]
    most_common_room = Counter(room_types).most_common(1)[0][0]
    
    # Search for relevant tutorials
    from services.video_analysis_service import VideoAnalysisService
    video_service = VideoAnalysisService()
    
    # Search YouTube
    youtube_search_query = f"{most_common_style} {most_common_room} renovation DIY"
    
    # ... fetch and analyze top 3 videos ...
    
    return analyzed_videos
```

**Frontend: Homepage Widget**:

```typescript
// In HomePage.tsx

<div className="bg-white rounded-2xl shadow-xl p-6">
  <h2 className="text-2xl font-bold mb-4">🎬 Recommended for You</h2>
  <p className="text-gray-600 mb-6">
    Based on your recent {mostCommonStyle} {mostCommonRoom} projects
  </p>
  
  <div className="grid md:grid-cols-3 gap-4">
    {recommendedVideos.map(video => (
      <div key={video.url} className="border rounded-lg overflow-hidden hover:shadow-lg transition-shadow">
        <img src={video.thumbnail} className="w-full aspect-video object-cover" />
        <div className="p-3">
          <h4 className="font-semibold text-sm mb-2">{video.title}</h4>
          <div className="flex gap-2 text-xs text-gray-600">
            <span>{video.analysis.difficulty}</span>
            <span>•</span>
            <span>{video.analysis.time_estimate}</span>
          </div>
          <button className="mt-3 w-full py-2 bg-blue-50 text-blue-700 rounded hover:bg-blue-100 text-sm font-medium">
            View Tutorial
          </button>
        </div>
      </div>
    ))}
  </div>
</div>
```

---

## 5. Cost Comparison: Video vs Our Estimate

### Concept
Compare our AI-generated cost estimate with what the video tutorial shows.

### Implementation

```typescript
{costAnalysis && video.analysis?.cost_estimate && (
  <div className="mt-4 p-4 bg-purple-50 rounded-lg border border-purple-200">
    <h4 className="font-semibold text-purple-900 mb-3">💰 Cost Comparison</h4>
    
    <div className="grid grid-cols-2 gap-4 text-sm">
      <div>
        <p className="text-gray-600 mb-1">Video Tutorial Estimate</p>
        <p className="text-2xl font-bold text-purple-700">
          {video.analysis.cost_estimate}
        </p>
      </div>
      <div>
        <p className="text-gray-600 mb-1">Your Room Estimate</p>
        <p className="text-2xl font-bold text-blue-700">
          ${costAnalysis.total_cost_cad.toLocaleString()}
        </p>
      </div>
    </div>
    
    {calculateDifference(video.analysis.cost_estimate, costAnalysis.total_cost_cad) && (
      <div className="mt-3 p-2 bg-white rounded border border-purple-200">
        <p className="text-xs text-gray-600">
          💡 Your room is larger/smaller than the video's example. 
          We've adjusted material quantities and costs to match your space.
        </p>
      </div>
    )}
  </div>
)}
```

---

## 6. Safety Checker Integration

### Concept
Cross-reference detected hazards with video safety warnings.

### Implementation

**In transformation results**:

```python
# After analyzing user's room image
hazards_detected = comprehensive_analysis.hazards  # From IntakeVisionAgent

# After analyzing tutorial video
video_safety_warnings = video_analysis.get('safety_warnings', [])

# Cross-reference
warnings_to_highlight = []
for hazard in hazards_detected:
    # Check if video mentions this hazard
    hazard_type = hazard.get('type', '').lower()
    for video_warning in video_safety_warnings:
        if hazard_type in video_warning.lower():
            warnings_to_highlight.append({
                "hazard": hazard,
                "video_warning": video_warning,
                "severity": "high",
                "message": f"⚠️ Your room has {hazard_type}! Video warns: {video_warning}"
            })

return {
    "transformation": transformed_image,
    "safety_alerts": warnings_to_highlight
}
```

---

## 🎯 Summary of Integration Points

| Feature | Integration | User Benefit |
|---------|-------------|--------------|
| **Design Studio** | Show analyzed tutorials with timeline | See step-by-step guide for their transformation |
| **Material Calculator** | Auto-adjust quantities for user's room | Personalized shopping list |
| **Progress Tracker** | Save/resume project progress | Track DIY journey |
| **Homepage** | Smart tutorial recommendations | Discover relevant content |
| **Cost Estimate** | Compare video vs AI estimate | Validate pricing accuracy |
| **Safety Checker** | Cross-reference hazards | Highlight critical warnings |

All these integrations leverage Gemini 2.5's video understanding to create a **seamless, intelligent DIY planning experience**! 🚀
