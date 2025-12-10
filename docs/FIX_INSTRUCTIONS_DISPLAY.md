# 🔧 Fix: Instructions Display Issue

## Problem
User reported: "I am missing the instructions part, I just see YouTube videos in there, but we want to show images, instructions, and YouTube videos"

## Root Cause
The DIY Guide sections were **collapsed by default**. Only the "Overview" section was auto-expanded, so users had to manually click to expand:
- 📋 Step-by-Step Instructions (collapsed)
- 📦 Materials (collapsed)
- 🔧 Tools (collapsed)
- 🎬 YouTube Videos (collapsed)

Users were seeing the section headers but not the content inside.

## Solution
Auto-expand the most important sections by default so users can see:
1. ✅ **Step-by-Step Instructions** with images
2. ✅ **Materials** with product links
3. ✅ **Tools** with rental options
4. ✅ **YouTube Videos** with thumbnails

## Changes Made

### File: `frontend/src/components/diy/DIYGuideDisplay.tsx`

**Before** (line 53):
```typescript
const [expandedSections, setExpandedSections] = useState<Set<string>>(new Set(['overview']));
```

**After** (line 53):
```typescript
const [expandedSections, setExpandedSections] = useState<Set<string>>(new Set(['overview', 'steps', 'materials', 'tools', 'youtube']));
```

## What Users Will See Now

### ✅ Auto-Expanded Sections

1. **📖 Overview** (was already expanded)
   - Project summary
   - Difficulty level
   - Total time
   - Cost breakdown

2. **📋 Step-by-Step Instructions** (NOW auto-expanded)
   - Step number and title
   - Estimated time and difficulty
   - **AI-generated step images** 🖼️
   - **Detailed instructions** (numbered list)
   - Visual checkpoints
   - Building code requirements
   - Pro tips
   - Safety warnings

3. **📦 Materials** (NOW auto-expanded)
   - Material name and quantity
   - Purpose and estimated cost
   - **Product links** to 4 retailers (NEW!)
     - 🏠 Home Depot Canada
     - 🔨 Lowes Canada
     - 📦 Amazon Canada
     - 🛠️ Rona

4. **🔧 Tools** (NOW auto-expanded)
   - Tool name and purpose
   - Rental options (if applicable)
   - Estimated cost

5. **🎬 Video Tutorials** (NOW auto-expanded)
   - **YouTube thumbnail cards** (NEW!)
   - Play button overlay
   - Video duration
   - Channel name with trusted badge
   - View count

### 📚 Still Collapsible (User Can Expand)

- Safety Precautions
- References & Sources
- Building Codes
- Cost Breakdown
- Timeline

## Visual Layout

```
┌─────────────────────────────────────────────┐
│ 📖 Overview                              ▼  │ ← Auto-expanded
├─────────────────────────────────────────────┤
│ Project summary, difficulty, time, cost     │
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│ 📋 Step-by-Step Instructions (8 steps)   ▼  │ ← Auto-expanded
├─────────────────────────────────────────────┤
│ 1. Prepare the Surface                      │
│    Time: 30min | Difficulty: easy           │
│    [AI-Generated Image]                     │
│    1. Clear the area...                     │
│    2. Clean the surface...                  │
│    3. Sand rough spots...                   │
│    ✅ Success Check: Surface should be...   │
│    💡 Pro Tips: Use 120-grit sandpaper...   │
│                                             │
│ 2. Apply Primer                             │
│    Time: 45min | Difficulty: medium         │
│    [AI-Generated Image]                     │
│    1. Stir primer thoroughly...             │
│    ...                                      │
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│ 📦 Materials (12 items)                  ▼  │ ← Auto-expanded
├─────────────────────────────────────────────┤
│ • Paint (White)                             │
│   Quantity: 2 gallons                       │
│   Cost: $75.00                              │
│   Buy from:                                 │
│   [🏠 Home Depot] [🔨 Lowes]               │
│   [📦 Amazon] [🛠️ Rona]                    │
│                                             │
│ • Primer                                    │
│   Quantity: 1 gallon                        │
│   Cost: $35.00                              │
│   Buy from:                                 │
│   [🏠 Home Depot] [🔨 Lowes]               │
│   ...                                       │
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│ 🔧 Tools (8 items)                       ▼  │ ← Auto-expanded
├─────────────────────────────────────────────┤
│ • Paint Roller                              │
│   Purpose: Apply paint evenly               │
│   Cost: $15.00                              │
│                                             │
│ • Drill                                     │
│   Purpose: Make holes for screws            │
│   💰 Rental: $25/day at Home Depot          │
│   ...                                       │
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│ 🎬 Video Tutorials (3)                   ▼  │ ← Auto-expanded
├─────────────────────────────────────────────┤
│ ┌──────────┐ ┌──────────┐ ┌──────────┐     │
│ │[Thumb 1] │ │[Thumb 2] │ │[Thumb 3] │     │
│ │   ▶️     │ │   ▶️     │ │   ▶️     │     │
│ │  [12:45] │ │  [08:30] │ │  [15:20] │     │
│ ├──────────┤ ├──────────┤ ├──────────┤     │
│ │How to... │ │Cabinet...│ │Flooring..│     │
│ │RenoVision│ │This Old..│ │DIY Creat.│     │
│ │✓ Trusted │ │✓ Trusted │ │92K views │     │
│ │245K views│ │189K views│ │          │     │
│ └──────────┘ └──────────┘ └──────────┘     │
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│ ⚠️ Safety Precautions                    ▶  │ ← Collapsed (click to expand)
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│ 📚 References & Sources                  ▶  │ ← Collapsed (click to expand)
└─────────────────────────────────────────────┘
```

## Testing

### Before Fix
```
User sees:
- ✅ Overview (expanded)
- ❌ Steps (collapsed - user doesn't see instructions!)
- ❌ Materials (collapsed)
- ❌ Tools (collapsed)
- ❌ YouTube (collapsed)
```

### After Fix
```
User sees:
- ✅ Overview (expanded)
- ✅ Steps (expanded - instructions visible!)
- ✅ Materials (expanded - product links visible!)
- ✅ Tools (expanded)
- ✅ YouTube (expanded - thumbnails visible!)
```

## How to Test

1. **Start the application**:
   ```bash
   .\start_local.ps1
   ```

2. **Generate a DIY guide**:
   - Go to http://localhost:5173
   - Upload a room image
   - Enter transformation prompt
   - Click "Get DIY Guide"

3. **Verify you see**:
   - ✅ Step-by-step instructions with images
   - ✅ Materials with product links
   - ✅ Tools with rental options
   - ✅ YouTube thumbnails with play icons

## Status

✅ **Fixed!** All important sections now auto-expand so users can see:
- Instructions with AI-generated images
- Materials with product links
- Tools with rental options
- YouTube videos with thumbnails

Users can still collapse sections they don't need by clicking the section header.

---

**File Modified**: `frontend/src/components/diy/DIYGuideDisplay.tsx` (1 line changed)

