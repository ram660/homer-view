# HomeView AI - Content Placeholder Guide
## Quick Reference for Replacing Placeholder Content

**Purpose**: This guide helps you quickly identify and replace all placeholder content marked with `[PLACEHOLDER - TO BE REPLACED]`

---

## 🖼️ Image Placeholders

### 1. Homepage Hero - Before/After Transformation
**File**: `frontend/src/pages/HomePage.tsx`  
**Line**: ~147  
**Current State**: Gray gradient box with dashed border  
**Marker**: `[PLACEHOLDER - TO BE REPLACED]`  
**What to Replace**:
- Add actual before/after slider component
- Use real kitchen/bathroom renovation photos
- Implement interactive slider (e.g., react-compare-image)
- Recommended size: 4:3 aspect ratio, 1200x900px minimum

**Example Content Needed**:
```
Before: Outdated kitchen with old cabinets
After: Modern kitchen with new countertops, backsplash, lighting
```

---

### 2. About Page - Technology Logos
**File**: `frontend/src/pages/AboutPage.tsx`  
**Line**: ~189  
**Current State**: Gray gradient box with Sparkles icon  
**Marker**: `[PLACEHOLDER - TO BE REPLACED]`  
**What to Replace**:
- Add Google Gemini logo
- Add Nano Banana logo (if available)
- Use official brand assets
- Recommended size: Square aspect ratio, 400x400px minimum

**Example Content Needed**:
```
- Google Gemini official logo (SVG preferred)
- Nano Banana logo or icon
- Proper attribution/trademark notices
```

---

## 📄 PDF & Document Placeholders (To Be Added)

### 3. Material List Export
**Location**: Dashboard → Material Calculator Results  
**Status**: ⏳ NOT YET IMPLEMENTED  
**What to Add**:
- "Download PDF" button with placeholder state
- Show "Coming Soon" badge
- Preview of what PDF will contain:
  - Material quantities
  - Product recommendations
  - Pricing breakdown
  - Retailer links

**Recommended Implementation**:
```tsx
<Button disabled className="opacity-50">
  <FileText className="w-4 h-4 mr-2" />
  Download PDF
  <Badge className="ml-2">Coming Soon</Badge>
</Button>
```

---

### 4. Cost Estimate Report
**Location**: Dashboard → Cost Estimator Results  
**Status**: ⏳ NOT YET IMPLEMENTED  
**What to Add**:
- "Export Report" button with placeholder
- Preview modal showing report structure:
  - Project summary
  - Line-item costs
  - Labor vs. materials breakdown
  - Timeline estimates
  - Sustainability metrics

---

### 5. Project Plan Document
**Location**: Dashboard → Unified Project Plan  
**Status**: ⏳ NOT YET IMPLEMENTED  
**What to Add**:
- "Download Full Plan" button
- PDF preview with:
  - Design mockups
  - Material lists
  - Cost estimates
  - Installation steps
  - Safety considerations

---

## 🏗️ 3D Model & Floor Plan Placeholders (To Be Added)

### 6. 3D Room Visualization
**Location**: Dashboard → Design Studio  
**Status**: ⏳ NOT YET IMPLEMENTED  
**What to Add**:
- 3D viewer component placeholder
- "3D View Coming Soon" message
- Wireframe or sketch preview
- Link to 2D design view as alternative

**Recommended Placeholder**:
```tsx
<div className="aspect-video bg-slate-100 rounded-lg border-4 border-dashed border-slate-300 flex items-center justify-center">
  <div className="text-center p-8">
    <Cube className="w-16 h-16 text-slate-400 mx-auto mb-4" />
    <p className="text-lg font-bold text-slate-600">[PLACEHOLDER - TO BE REPLACED]</p>
    <p className="text-slate-500">3D Room Visualization</p>
    <p className="text-sm text-slate-400 mt-2">Coming in Q2 2026</p>
  </div>
</div>
```

---

### 7. Floor Plan Generator
**Location**: Dashboard → Space Filler Workflow  
**Status**: ⏳ NOT YET IMPLEMENTED  
**What to Add**:
- Floor plan canvas placeholder
- "Auto-generate floor plan" button (disabled)
- Manual upload option as alternative
- Example floor plan thumbnail

---

## 📸 Photo Gallery Placeholders (To Be Added)

### 8. Project Gallery - Before/After Photos
**Location**: Homepage → Testimonials/Gallery Section  
**Status**: ⏳ NOT YET IMPLEMENTED  
**What to Add**:
- Grid of 6-9 before/after photo pairs
- Each with:
  - Project type (Kitchen, Bathroom, etc.)
  - Cost saved
  - Time to complete
  - User testimonial

**Example Structure**:
```tsx
<div className="grid md:grid-cols-3 gap-6">
  {[1, 2, 3, 4, 5, 6].map((i) => (
    <div key={i} className="bg-slate-100 rounded-lg border-4 border-dashed border-slate-300 aspect-[4/3] flex items-center justify-center">
      <div className="text-center">
        <Camera className="w-12 h-12 text-slate-400 mx-auto mb-2" />
        <p className="text-sm font-bold text-slate-600">[PLACEHOLDER {i}]</p>
        <p className="text-xs text-slate-500">Before/After Photo</p>
      </div>
    </div>
  ))}
</div>
```

---

### 9. Workflow Screenshots
**Location**: Features Page → Workflow Cards  
**Status**: ⏳ NOT YET IMPLEMENTED  
**What to Add**:
- Screenshot of each workflow in action
- Annotated with key features
- Hover effect to show full-size preview

---

## 🎥 Video Placeholders (To Be Added)

### 10. Demo Video - Homepage
**Location**: Homepage → Hero Section  
**Status**: ⏳ NOT YET IMPLEMENTED  
**What to Add**:
- "Watch Demo" button currently shows placeholder
- Replace with actual YouTube embed or video player
- 2-3 minute product demo showing:
  - Upload photo
  - AI analysis
  - Design transformation
  - Material list generation
  - Cost estimate

**Recommended Video Content**:
- Intro (0:00-0:15): Problem statement
- Demo (0:15-2:00): Live workflow walkthrough
- Results (2:00-2:30): Show final outputs
- CTA (2:30-3:00): Sign up for beta

---

### 11. Workflow Tutorial Videos
**Location**: Features Page → Each Workflow Card  
**Status**: ⏳ NOT YET IMPLEMENTED  
**What to Add**:
- 30-60 second tutorial for each workflow
- Embedded YouTube videos
- Thumbnail with play button overlay

---

## 🔍 How to Find Placeholders

### Search Method 1: Text Search
Search all files for: `[PLACEHOLDER - TO BE REPLACED]`

### Search Method 2: Visual Indicators
Look for elements with:
- `border-4 border-dashed border-slate-400` (dashed borders)
- Gray gradient backgrounds
- Icon placeholders (Camera, Palette, Sparkles, etc.)

### Search Method 3: Component Props
Look for disabled buttons or "Coming Soon" badges

---

## ✅ Replacement Checklist

### Phase 1: Critical (Week 1-2)
- [ ] Homepage hero before/after image
- [ ] About page technology logos
- [ ] Homepage demo video

### Phase 2: Important (Week 3-4)
- [ ] Project gallery photos (6-9 examples)
- [ ] Workflow screenshots (8 workflows)
- [ ] Material list PDF export

### Phase 3: Nice-to-Have (Week 5-8)
- [ ] 3D room visualization
- [ ] Floor plan generator
- [ ] Cost estimate PDF reports
- [ ] Tutorial videos for each workflow

---

## 📋 Asset Requirements

### Images
- **Format**: WebP with JPEG fallback
- **Size**: Optimized for web (< 500KB each)
- **Resolution**: 2x for retina displays
- **Alt text**: Required for accessibility

### Videos
- **Platform**: YouTube (embedded)
- **Length**: 30 seconds - 3 minutes
- **Quality**: 1080p minimum
- **Captions**: Required for accessibility

### PDFs
- **Size**: < 5MB per document
- **Format**: PDF/A for archival
- **Branding**: Include HomeView logo and colors
- **Accessibility**: Tagged PDF with proper structure

---

## 🚀 Quick Start: Replacing Your First Placeholder

1. **Choose a placeholder** from the checklist above
2. **Prepare your content** (image, video, or component)
3. **Locate the file** using the file path provided
4. **Find the placeholder** using the line number or search for `[PLACEHOLDER - TO BE REPLACED]`
5. **Replace the placeholder** with your actual content
6. **Test the page** to ensure it looks correct
7. **Check accessibility** (alt text, captions, etc.)
8. **Mark as complete** in the checklist

---

## 💡 Tips for Best Results

1. **Use high-quality images**: Real project photos perform better than stock images
2. **Keep videos short**: 30-90 seconds is ideal for engagement
3. **Optimize for performance**: Compress images and use lazy loading
4. **Test on mobile**: Ensure placeholders and replacements work on all devices
5. **Maintain consistency**: Use the same style/tone across all content

---

**Need Help?**
- Refer to `DOCUMENTATION_UPDATE_SUMMARY.md` for context
- Check the design system in `frontend/src/index.css` for styling
- Review existing components for patterns and best practices

---

**Last Updated**: December 28, 2024  
**Version**: 1.0

