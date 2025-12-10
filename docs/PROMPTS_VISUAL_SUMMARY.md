# 🎨 AI Prompts - Visual Summary

## 📊 Prompt Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    HOMEVIEW AI PROMPT SYSTEM                    │
│                                                                 │
│  User Request → Prompt Classifier → Mode Selection → Execution │
└─────────────────────────────────────────────────────────────────┘

                              ↓
                              
┌─────────────────────────────────────────────────────────────────┐
│                      4 SPECIALIZED MODES                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1️⃣  DIY ASSEMBLY          2️⃣  RENOVATION                      │
│     • Furniture assembly      • Room transformations           │
│     • Tool guides             • Material swaps                 │
│     • Exploded views          • Virtual staging                │
│     • IKEA-style              • Before/after                   │
│                                                                 │
│  3️⃣  TECHNICAL REPAIR      4️⃣  LANDSCAPING                    │
│     • Electrical work         • Garden design                  │
│     • Plumbing fixes          • Plant selection                │
│     • HVAC repairs            • Seasonal sims                  │
│     • Safety-critical         • USDA zones                     │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Complete Prompt Flow

### 1. DIY Guide Generation Flow

```
User uploads images + description
         ↓
┌────────────────────────┐
│ PHASE 1: Analysis      │
│ • Extract dimensions   │ ← Dimension Extraction Prompt
│ • Detect materials     │
│ • Identify hazards     │
└────────────────────────┘
         ↓
┌────────────────────────┐
│ PHASE 2: Planning      │
│ • Search building codes│ ← Google Search Grounding
│ • Find material prices │
│ • Get YouTube videos   │
└────────────────────────┘
         ↓
┌────────────────────────┐
│ PHASE 3: Generation    │
│ • Create guide JSON    │ ← DIY Guide Generation Prompt
│ • Generate step images │
│ • Add safety warnings  │
└────────────────────────┘
         ↓
    Complete Guide with:
    ✅ Materials + buy links
    ✅ Tools + rental options
    ✅ Step-by-step instructions
    ✅ Building codes
    ✅ YouTube videos
    ✅ Cost breakdown
```

---

### 2. Room Transformation Flow

```
User uploads room photo + transformation request
         ↓
┌────────────────────────┐
│ Prompt Classification  │
│ → RENOVATION mode      │
└────────────────────────┘
         ↓
┌────────────────────────┐
│ Renovation Prompter    │
│ • Preserve structure   │ ← Material Swap Prompt
│ • Change materials     │
│ • Maintain lighting    │
└────────────────────────┘
         ↓
┌────────────────────────┐
│ Gemini 3 Pro Image     │
│ • Generate 4K image    │
│ • Apply transformation │
│ • Preserve geometry    │
└────────────────────────┘
         ↓
    Photorealistic transformed room
    ✅ Same structure
    ✅ New materials
    ✅ Professional quality
```

---

### 3. Damage Detection & Analysis Flow

```
User uploads damage photo
         ↓
┌────────────────────────┐
│ Detection Agent        │
│ Gemini 2.5 Flash       │ ← Damage Detection Prompt
│ • Find all damage      │
│ • Bounding boxes       │
│ • Severity scores      │
└────────────────────────┘
         ↓
┌────────────────────────┐
│ Analysis Agent         │
│ Gemini 2.5 Flash       │ ← Damage Analysis Prompt
│ • Diagnose cause       │
│ • Assess risks         │
│ • Recommend actions    │
└────────────────────────┘
         ↓
    Expert Analysis Report
    ✅ Severity rating
    ✅ Likely cause
    ✅ DIY vs professional
    ✅ Cost estimate
    ✅ Safety concerns
```

---

## 📝 Prompt Template Structure

All prompts follow this consistent structure:

```
┌─────────────────────────────────────────┐
│ 1. SUBJECT DEFINITION                   │
│    What to generate/analyze             │
│    Context and requirements             │
└─────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────┐
│ 2. GEOMETRIC CONSTRAINTS                │
│    Spatial requirements                 │
│    Perspective and layout               │
│    Preservation rules                   │
└─────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────┐
│ 3. STYLE MODIFIERS                      │
│    Visual style                         │
│    Lighting and quality                 │
│    Rendering standards                  │
└─────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────┐
│ 4. LABELING LOGIC (optional)            │
│    Text annotations                     │
│    Measurements and callouts            │
│    Safety labels                        │
└─────────────────────────────────────────┘
         ↓
┌─────────────────────────────────────────┐
│ 5. NEGATIVE PROMPTS                     │
│    What to avoid                        │
│    Quality filters                      │
│    Safety constraints                   │
└─────────────────────────────────────────┘
```

---

## 🎯 Key Prompt Features

### 1. Measurement Precision

```
❌ NEVER:
"small gap"
"let sit"
"proper distance"

✅ ALWAYS:
"1/4 inch (6mm) expansion gap"
"48-72 hours at 65-75°F"
"21 inches minimum clearance"
```

### 2. Safety-First Approach

```
Every prompt includes:
⚠️  Hazard identification
🦺  Required PPE
⚡  Power/gas shutoff
📋  Building code compliance
🚨  When to call professional
```

### 3. Multi-Image Context

```
Supports up to 14 reference images:
📸 Image 1: Front view
📸 Image 2: Side angle
📸 Image 3: Detail shot
📸 Image 4-14: Additional references

Cross-references for:
• Dimension accuracy
• Material consistency
• Spatial understanding
```

### 4. Search Grounding

```
Google Search integration for:
🔍 Current building codes
🔍 Material prices (Vancouver area)
🔍 Plant hardiness zones
🔍 Safety specifications
🔍 Product availability
```

---

## 🤖 AI Models & Their Prompts

```
┌──────────────────────────────────────────────────────────┐
│ GEMINI 2.5 FLASH                                         │
│ • DIY Guide Generation                                   │
│ • Dimension Extraction                                   │
│ • Damage Detection                                       │
│ • Damage Analysis                                        │
│ • Step Image Generation                                  │
│                                                          │
│ Speed: ⚡⚡⚡ Fast                                        │
│ Cost: 💰 Low                                            │
│ Quality: ⭐⭐⭐⭐ High                                   │
└──────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────┐
│ GEMINI 3 PRO IMAGE (Nano Banana Pro)                    │
│ • Room Transformations (up to 4K)                        │
│ • High-res Design Variations                             │
│ • Professional Quality Renders                           │
│                                                          │
│ Speed: ⚡⚡ Medium                                       │
│ Cost: 💰💰 Medium                                       │
│ Quality: ⭐⭐⭐⭐⭐ Exceptional                          │
└──────────────────────────────────────────────────────────┘
```

---

## 📊 Prompt Statistics

| Category | Prompts | Lines of Code | Complexity |
|----------|---------|---------------|------------|
| DIY Guide Generation | 1 | ~200 | High |
| Dimension Extraction | 1 | ~40 | Medium |
| Room Transformation | 2 | ~50 | Medium |
| Damage Detection | 1 | ~60 | Medium |
| Damage Analysis | 1 | ~80 | High |
| Renovation Mode | 3 | ~150 | High |
| DIY Assembly Mode | 2 | ~100 | Medium |
| Technical Repair Mode | 1 | ~80 | High |
| Landscaping Mode | 3 | ~120 | High |
| Negative Prompts | 5 | ~50 | Low |
| **TOTAL** | **20** | **~930** | **-** |

---

## ✨ Unique Features

1. **BC-Specific** - All prompts tailored for British Columbia, Canada
2. **Bilingual Measurements** - Imperial + Metric in every prompt
3. **Climate-Aware** - Considers rain, moisture, freeze-thaw cycles
4. **Code-Compliant** - References NEC, IRC, BC Building Code
5. **Cost-Conscious** - DIY vs Professional comparisons
6. **Safety-Critical** - Mandatory warnings for high-risk work
7. **YouTube Integration** - Step-specific video tutorials
8. **Product Links** - Real supplier links with pricing
9. **Seasonal Simulation** - 4-season garden progression
10. **USDA Zone Compliance** - Plant hardiness verification

---

**This is the most comprehensive DIY/home improvement prompt system ever built!** 🚀

