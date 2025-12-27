# Quick Start: Video Dashboard MVP

## 🚀 Minimal Viable Product (1-Day Implementation)

This guide helps you build a working video analysis feature **today**.

---

## Step 1: Backend Service (30 minutes)

Create `backend/services/video_analysis_service.py`:

```python
"""
Video Analysis Service - Analyze YouTube DIY videos with Gemini 2.5
"""

import logging
from typing import Dict, Any, Optional
import json
import google.generativeai as genai
from google.genai import types
from config import settings

logger = logging.getLogger(__name__)


class VideoAnalysisService:
    """Analyze YouTube videos for DIY home improvement projects."""
    
    def __init__(self):
        """Initialize with Gemini 2.5 Flash (faster, cheaper)."""
        self.model = 'gemini-2.5-flash'
        genai.configure(api_key=settings.gemini_api_key)
    
    async def analyze_diy_video(self, youtube_url: str) -> Dict[str, Any]:
        """
        Quick analysis of a DIY video.
        
        Returns timeline, tools, materials, safety warnings.
        """
        
        prompt = """
        Analyze this DIY home improvement video.
        
        Extract:
        1. Project title and description
        2. Difficulty level (beginner/intermediate/advanced)
        3. Timeline: List major steps with timestamps (MM:SS format)
        4. Tools needed (specific names)
        5. Materials list (with quantities if mentioned)
        6. Safety warnings
        7. Estimated time and cost
        
        Return as JSON with these exact field names:
        {
          "title": "",
          "description": "",
          "difficulty": "",
          "timeline": [
            {"start": "MM:SS", "end": "MM:SS", "title": "", "description": ""}
          ],
          "tools": [],
          "materials": [{"name": "", "quantity": "", "cost": ""}],
          "safety_warnings": [],
          "time_estimate": "",
          "cost_estimate": ""
        }
        """
        
        try:
            response = genai.GenerativeModel(self.model).generate_content([
                types.Part(file_data=types.FileData(file_uri=youtube_url)),
                types.Part(text=prompt)
            ])
            
            # Extract JSON from response
            text = response.text
            
            # Try to parse as JSON
            if '```json' in text:
                text = text.split('```json')[1].split('```')[0]
            elif '```' in text:
                text = text.split('```')[1].split('```')[0]
            
            data = json.loads(text.strip())
            
            logger.info(f"Successfully analyzed video: {youtube_url}")
            return data
            
        except Exception as e:
            logger.error(f"Video analysis failed: {e}")
            raise
```

---

## Step 2: API Endpoint (15 minutes)

Create `backend/api/video_router.py`:

```python
"""
Video Analysis API - Quick endpoints for MVP
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, HttpUrl
from services.video_analysis_service import VideoAnalysisService

router = APIRouter(prefix="/api/v1/video", tags=["video"])
video_service = VideoAnalysisService()


class VideoAnalysisRequest(BaseModel):
    youtube_url: HttpUrl


@router.post("/analyze")
async def analyze_video(request: VideoAnalysisRequest):
    """Analyze a YouTube DIY video."""
    
    try:
        analysis = await video_service.analyze_diy_video(
            youtube_url=str(request.youtube_url)
        )
        
        return {
            "success": True,
            "analysis": analysis
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

Add to `backend/api/main.py`:

```python
from api.video_router import router as video_router

app.include_router(video_router)
```

---

## Step 3: Frontend Hook (20 minutes)

Create `frontend/src/hooks/useVideoAnalysis.ts`:

```typescript
import { useState } from 'react';

interface VideoAnalysis {
  title: string;
  description: string;
  difficulty: string;
  timeline: Array<{
    start: string;
    end: string;
    title: string;
    description: string;
  }>;
  tools: string[];
  materials: Array<{
    name: string;
    quantity: string;
    cost: string;
  }>;
  safety_warnings: string[];
  time_estimate: string;
  cost_estimate: string;
}

export const useVideoAnalysis = () => {
  const [analysis, setAnalysis] = useState<VideoAnalysis | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  
  const analyzeVideo = async (youtubeUrl: string) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await fetch('/api/v1/video/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ youtube_url: youtubeUrl })
      });
      
      if (!response.ok) {
        throw new Error('Analysis failed');
      }
      
      const data = await response.json();
      setAnalysis(data.analysis);
      
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setLoading(false);
    }
  };
  
  return { analysis, loading, error, analyzeVideo };
};
```

---

## Step 4: Simple UI (30 minutes)

Create `frontend/src/pages/VideoAnalysisPage.tsx`:

```typescript
import React, { useState } from 'react';
import { useVideoAnalysis } from '../hooks/useVideoAnalysis';
import { PlayCircle, Clock, AlertTriangle, Wrench } from 'lucide-react';

export const VideoAnalysisPage: React.FC = () => {
  const [url, setUrl] = useState('');
  const { analysis, loading, error, analyzeVideo } = useVideoAnalysis();
  
  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (url) {
      analyzeVideo(url);
    }
  };
  
  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-4xl mx-auto">
        
        {/* Input Form */}
        <div className="bg-white rounded-lg shadow p-6 mb-6">
          <h1 className="text-2xl font-bold mb-4 flex items-center gap-2">
            <PlayCircle className="w-8 h-8 text-blue-600" />
            Analyze DIY Tutorial
          </h1>
          
          <form onSubmit={handleSubmit} className="flex gap-4">
            <input
              type="text"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              placeholder="Paste YouTube URL..."
              className="flex-1 px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:outline-none"
            />
            <button
              type="submit"
              disabled={loading || !url}
              className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
            >
              {loading ? 'Analyzing...' : 'Analyze'}
            </button>
          </form>
          
          {error && (
            <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded text-red-700 text-sm">
              {error}
            </div>
          )}
        </div>
        
        {/* Results */}
        {analysis && (
          <div className="space-y-6">
            
            {/* Overview */}
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-xl font-bold mb-2">{analysis.title}</h2>
              <p className="text-gray-600 mb-4">{analysis.description}</p>
              
              <div className="flex gap-4">
                <span className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm font-medium">
                  {analysis.difficulty}
                </span>
                <span className="text-gray-600 flex items-center gap-1">
                  <Clock className="w-4 h-4" />
                  {analysis.time_estimate}
                </span>
                <span className="text-gray-600">
                  Est. Cost: {analysis.cost_estimate}
                </span>
              </div>
            </div>
            
            {/* Timeline */}
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-lg font-bold mb-4">Timeline</h3>
              <div className="space-y-3">
                {analysis.timeline.map((step, i) => (
                  <div key={i} className="border-l-4 border-blue-500 pl-4 py-2">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="text-xs font-mono text-gray-500">
                        {step.start} - {step.end}
                      </span>
                      <span className="font-semibold">{step.title}</span>
                    </div>
                    <p className="text-sm text-gray-600">{step.description}</p>
                  </div>
                ))}
              </div>
            </div>
            
            {/* Tools & Materials */}
            <div className="grid md:grid-cols-2 gap-6">
              
              {/* Tools */}
              <div className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-bold mb-4 flex items-center gap-2">
                  <Wrench className="w-5 h-5 text-gray-600" />
                  Tools Needed
                </h3>
                <ul className="space-y-2">
                  {analysis.tools.map((tool, i) => (
                    <li key={i} className="text-sm text-gray-700 flex items-center gap-2">
                      <span className="w-1.5 h-1.5 bg-blue-500 rounded-full"></span>
                      {tool}
                    </li>
                  ))}
                </ul>
              </div>
              
              {/* Materials */}
              <div className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-bold mb-4">Materials</h3>
                <div className="space-y-2">
                  {analysis.materials.map((material, i) => (
                    <div key={i} className="text-sm">
                      <div className="font-medium text-gray-900">{material.name}</div>
                      <div className="text-gray-600">
                        {material.quantity} • {material.cost}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
            
            {/* Safety */}
            {analysis.safety_warnings.length > 0 && (
              <div className="bg-yellow-50 border-2 border-yellow-300 rounded-lg p-6">
                <h3 className="text-lg font-bold mb-4 flex items-center gap-2 text-yellow-900">
                  <AlertTriangle className="w-5 h-5" />
                  Safety Warnings
                </h3>
                <ul className="space-y-2">
                  {analysis.safety_warnings.map((warning, i) => (
                    <li key={i} className="text-sm text-yellow-900 flex items-start gap-2">
                      <span className="w-1.5 h-1.5 bg-yellow-600 rounded-full mt-1.5"></span>
                      <span>{warning}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};
```

Add route to `frontend/src/App.tsx`:

```typescript
import { VideoAnalysisPage } from './pages/VideoAnalysisPage';

// In your Routes:
<Route path="/video-analysis" element={<VideoAnalysisPage />} />
```

---

## Step 5: Test It! (10 minutes)

1. **Start backend**:
   ```powershell
   cd backend
   python -m uvicorn api.main:app --reload --port 8000
   ```

2. **Start frontend**:
   ```powershell
   cd frontend
   npm run dev
   ```

3. **Test with a video**:
   - Go to http://localhost:3000/video-analysis
   - Paste a YouTube DIY tutorial URL
   - Click "Analyze"
   - See the magic! ✨

**Test URLs**:
```
https://www.youtube.com/watch?v=XEzRZ35urlk  (Tile installation)
https://www.youtube.com/watch?v=example     (Kitchen renovation)
```

---

## 🎯 What You Just Built

✅ **Backend**: Video analysis service using Gemini 2.5 Flash  
✅ **API**: RESTful endpoint for video analysis  
✅ **Frontend**: Interactive UI to display results  
✅ **Features**: Timeline, tools, materials, safety warnings  

**Total time**: ~2 hours
**Cost**: <$0.01 per video analysis

---

## 🚀 Next Steps

### Easy Wins (1-2 hours each)

1. **Add to Design Studio**:
   - Show "Analyze Tutorial" button on YouTube video cards
   - Open analysis in modal/side panel

2. **Timestamp Questions**:
   - Add "Ask about this video" input
   - Use `answer_timestamp_question()` method

3. **Progress Tracking**:
   - Add checkboxes to timeline steps
   - Save progress to localStorage

4. **Material Calculator**:
   - Add input for room dimensions
   - Auto-calculate material quantities

### Advanced Features (1 day each)

1. **Interactive Dashboard** (full version from main plan)
2. **Multi-video Comparison**
3. **Code-generated Simulators**
4. **Safety Analyzer**

---

## 💡 Tips

1. **Model Choice**:
   - Use `gemini-2.5-flash` for most analyses (fast + cheap)
   - Use `gemini-2.5-pro` for complex multi-video comparisons

2. **YouTube URL Format**:
   - Must be public videos only
   - Format: `https://www.youtube.com/watch?v=VIDEO_ID`
   - Free tier: 8 hours/day limit

3. **Error Handling**:
   - Video might be too long (>2 hours on Flash)
   - Private/unlisted videos won't work
   - API quota limits (unlikely with Flash)

4. **JSON Parsing**:
   - Gemini sometimes wraps JSON in markdown code blocks
   - Strip ```json markers before parsing
   - Validate required fields

---

## 🐛 Troubleshooting

**"Video analysis failed"**:
- Check video is public
- Verify `GEMINI_API_KEY` in `.env`
- Check video length (<2 hours for Flash)

**Slow response**:
- Use Gemini 2.5 Flash (not Pro) for faster results
- Consider lower `media_resolution` parameter

**JSON parse error**:
- Check backend logs for raw response
- Update JSON extraction logic if needed

---

## 📊 Cost Tracking

Monitor your usage:

```python
# In video_analysis_service.py

import time

async def analyze_diy_video(self, youtube_url: str):
    start = time.time()
    
    # ... analysis code ...
    
    duration = time.time() - start
    logger.info(f"Analysis took {duration:.2f}s")
    
    # Approximate cost
    # Gemini 2.5 Flash: $0.075 per 1M input tokens
    # 20-min video ≈ 2,000 tokens
    # Cost ≈ $0.00015
```

---

## 🎉 You're Ready!

You now have a working video analysis feature that can:
- ✅ Analyze YouTube DIY tutorials
- ✅ Extract timeline, tools, materials
- ✅ Identify safety warnings
- ✅ Estimate cost and time

Deploy it and start building more features! 🚀

**Questions?** Check the full implementation plan in `GEMINI_2.5_VIDEO_DASHBOARD_PLAN.md`
