# Frontend Component Architecture

## Component Tree

```
ComprehensiveAnalysisDemo
├── Upload Section
│   ├── Image Upload (drag-drop zone)
│   ├── Room Type Selector
│   ├── Project Type Selector
│   ├── Custom Prompt Textarea
│   └── Analyze Button
│
├── Loading State
│   ├── Spinner
│   ├── Progress Messages
│   └── Cache Indicator
│
├── Error State
│   ├── Error Message
│   └── Retry Button
│
└── Results Section
    ├── Success Banner
    │   ├── Session ID
    │   └── Storage Summary
    │
    └── ComprehensiveAnalysisView
        ├── Summary Section (default expanded)
        │   ├── Objects Detected Metric
        │   ├── Materials Found Metric
        │   ├── Opportunities Metric
        │   └── Hazards Metric
        │
        ├── Dimensions Section
        │   ├── Width (m and ft)
        │   ├── Length (m and ft)
        │   ├── Ceiling Height (m and ft)
        │   ├── Floor Area (m² and sq ft)
        │   ├── Room Type
        │   └── Detection Method
        │
        ├── Hazards Section (if any)
        │   └── HazardCard[] (color-coded by severity)
        │       ├── CRITICAL (red)
        │       ├── HIGH (orange)
        │       ├── MODERATE (yellow)
        │       └── LOW (blue)
        │
        ├── Colors Section
        │   └── ColorCard[] (7 dominant colors)
        │       ├── Color Swatch
        │       ├── Hex Code (copy button)
        │       ├── Percentage
        │       ├── Benjamin Moore Match
        │       └── Sherwin-Williams Match
        │
        ├── Objects Section
        │   └── ObjectCard[] (first 12 of 30-50)
        │       ├── Object Name
        │       ├── Type & Location
        │       ├── Condition Badge
        │       └── Estimated Value
        │
        ├── Materials Section
        │   └── MaterialCard[] (10-20 materials)
        │       ├── Surface & Material
        │       ├── Color & Finish
        │       ├── Paint Matches
        │       │   ├── Benjamin Moore
        │       │   └── Sherwin-Williams
        │       └── Cost per m²
        │
        ├── Opportunities Section
        │   └── OpportunityCard[] (renovation projects)
        │       ├── Category Badge
        │       ├── DIY Badge (if applicable)
        │       ├── Title & Description
        │       ├── Cost & Time
        │       └── ROI Badge
        │
        └── Storage Section
            └── StorageMetric[] (database metrics)
                ├── Objects Stored
                ├── Materials Stored
                ├── Colors Stored
                ├── Opportunities Stored
                ├── Fixtures Stored
                ├── Hazards Stored
                ├── Total Rows (highlighted)
                └── Transformation ID
```

## Data Flow

```
User Action
    ↓
[Upload Images] → handleUpload()
    ↓
useComprehensiveAnalysis.analyze(images, options)
    ↓
api.comprehensiveAnalysis(images, options)
    ↓
POST /api/v1/design/analyze/comprehensive
    ↓
Backend Processing (15-30s)
├── IntakeVisionAgent
│   ├── Extract dimensions (50+ fields)
│   └── Detect hazards (100+ categories)
├── VisualTransformationAgent
│   ├── Catalog objects (30-50)
│   ├── Catalog materials (10-20)
│   ├── Extract colors (7)
│   ├── Identify opportunities
│   └── Analyze lighting
└── AnalysisStorageService
    └── Save to database (89+ rows)
    ↓
ComprehensiveAnalysisResponse
├── session_id
├── image_count
├── dimension_analysis
├── hazard_analysis
├── condition_analysis
├── image_analysis
│   ├── object_inventory[]
│   ├── material_catalog[]
│   ├── color_palette
│   ├── renovation_opportunities[]
│   └── lighting_fixtures[]
└── storage_summary
    ↓
Frontend State Update
├── isLoading = false
├── analysis = response
└── error = null
    ↓
ComprehensiveAnalysisView Renders
└── Displays all 500+ fields
```

## State Management

```typescript
// Hook State
const {
  analyze: (images, options) => Promise<void>,
  analysis: ComprehensiveAnalysisResponse | null,
  isLoading: boolean,
  error: string | null,
  reset: () => void
} = useComprehensiveAnalysis();

// Component State
const [selectedImages, setSelectedImages] = useState<File[]>([]);
const [roomType, setRoomType] = useState('kitchen');
const [projectType, setProjectType] = useState('renovation');
const [userPrompt, setUserPrompt] = useState('');
const [expandedSections, setExpandedSections] = useState<Set<string>>(new Set(['summary']));
const [copiedColor, setCopiedColor] = useState<string | null>(null);
```

## Props Interface

```typescript
// Main Component
interface ComprehensiveAnalysisViewProps {
  analysis: ComprehensiveAnalysisResponse;
}

// Sub-Components
interface HazardCardProps {
  hazard: HazardItem;
}

interface ColorCardProps {
  color: ColorPaletteItem;
  onCopy: (text: string, id: string) => Promise<void>;
  isCopied: boolean;
}

interface ObjectCardProps {
  object: ObjectInventoryItem;
}

interface MaterialCardProps {
  material: MaterialCatalogItem;
}

interface OpportunityCardProps {
  opportunity: RenovationOpportunity;
}
```

## Styling System

```typescript
// TailwindCSS Classes Used

// Layout
- grid, grid-cols-1, grid-cols-2, md:grid-cols-3, lg:grid-cols-4
- flex, items-center, justify-between, gap-2, gap-3, gap-4
- space-y-3, space-y-4

// Backgrounds
- bg-white, bg-gray-50, bg-gray-100
- bg-red-50, bg-orange-50, bg-yellow-50, bg-blue-50, bg-green-50

// Borders
- border, border-2, border-gray-200, border-gray-300
- border-red-300, border-orange-300, border-yellow-300, border-blue-300
- rounded, rounded-lg, rounded-full

// Text
- text-xs, text-sm, text-lg, text-2xl
- text-gray-500, text-gray-600, text-gray-700, text-gray-900
- font-medium, font-semibold, font-bold

// Colors (Severity Badges)
- CRITICAL: bg-red-100 text-red-800 border-red-300
- HIGH: bg-orange-100 text-orange-800 border-orange-300
- MODERATE: bg-yellow-100 text-yellow-800 border-yellow-300
- LOW: bg-blue-100 text-blue-700 border-blue-300

// Interactive
- hover:bg-gray-50, hover:bg-gray-200
- transition-colors
- cursor-pointer
```

## Icon Usage

```typescript
// lucide-react Icons

import {
  Home,           // Dimensions section
  AlertTriangle,  // Hazards section & metrics
  Package,        // Objects section & metrics
  Palette,        // Colors section & metrics
  Lightbulb,      // Opportunities section & metrics
  DollarSign,     // Cost estimates
  Clock,          // Time estimates
  Wrench,         // Materials section
  Database,       // Storage section
  ChevronDown,    // Collapsed section
  ChevronUp,      // Expanded section
  ExternalLink,   // External links
  Copy,           // Copy button
  CheckCircle2,   // Copy success
  Upload,         // Upload button
  Loader,         // Loading spinner
  AlertCircle,    // Error message
  Camera,         // Upload zone
  TrendingUp      // Analyze button
} from 'lucide-react';
```

## Interaction Patterns

```typescript
// 1. Section Toggle (Accordion)
const [expandedSections, setExpandedSections] = useState<Set<string>>(new Set(['summary']));

const toggleSection = (section: string) => {
  const newExpanded = new Set(expandedSections);
  if (newExpanded.has(section)) {
    newExpanded.delete(section);
  } else {
    newExpanded.add(section);
  }
  setExpandedSections(newExpanded);
};

// 2. Copy to Clipboard
const [copiedColor, setCopiedColor] = useState<string | null>(null);

const copyToClipboard = async (text: string, id: string) => {
  await navigator.clipboard.writeText(text);
  setCopiedColor(id);
  setTimeout(() => setCopiedColor(null), 2000);
};

// 3. File Upload
const handleImageSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
  if (e.target.files) {
    setSelectedImages(Array.from(e.target.files));
  }
};

// 4. Analysis Trigger
const handleAnalyze = async () => {
  if (selectedImages.length === 0) return;
  
  await analyze(selectedImages, {
    room_type: roomType,
    project_type: projectType,
    user_prompt: userPrompt || undefined
  });
};
```

## Responsive Design

```css
/* Mobile First Approach */

/* Small screens (mobile) */
grid-cols-1

/* Medium screens (tablet) */
md:grid-cols-2
md:grid-cols-3

/* Large screens (desktop) */
lg:grid-cols-3
lg:grid-cols-4

/* Example: Metrics Grid */
<div className="grid grid-cols-2 md:grid-cols-4 gap-4">
  {/* 2 columns on mobile, 4 on tablet+ */}
</div>

/* Example: Objects Grid */
<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
  {/* 1 column on mobile, 2 on tablet, 3 on desktop */}
</div>
```

## Performance Optimizations

```typescript
// 1. Memoize expensive renders
const ObjectList = React.memo(({ objects }: { objects: ObjectInventoryItem[] }) => {
  return (
    <>
      {objects.map(obj => <ObjectCard key={obj.name} object={obj} />)}
    </>
  );
});

// 2. Limit initial display (show first 12)
{analysis.image_analysis.object_inventory.slice(0, 12).map((obj, idx) => (
  <ObjectCard key={idx} object={obj} />
))}

// 3. Lazy load sections (accordion)
{expandedSections.has('objects') && (
  <div>
    {/* Only render when expanded */}
  </div>
)}

// 4. Debounce search/filter
const debouncedSearch = useMemo(
  () => debounce((value: string) => setSearchTerm(value), 300),
  []
);
```

## Accessibility

```typescript
// Semantic HTML
<button>  // Interactive elements
<section> // Content sections
<article> // Self-contained content

// ARIA Labels
<button aria-label="Copy hex code">
  <Copy />
</button>

<input 
  type="file" 
  aria-label="Upload room images"
  accept="image/*"
/>

// Keyboard Navigation
<button onClick={toggleSection} onKeyDown={(e) => {
  if (e.key === 'Enter' || e.key === ' ') {
    toggleSection();
  }
}}>

// Focus States
className="focus:ring-2 focus:ring-blue-500"
```

## Error Handling

```typescript
// API Error
try {
  const result = await api.comprehensiveAnalysis(images, options);
  setAnalysis(result);
} catch (err) {
  const errorMessage = err instanceof Error ? err.message : 'Analysis failed';
  setError(errorMessage);
}

// Display Error
{error && (
  <div className="p-4 bg-red-50 rounded-lg border border-red-200">
    <div className="flex items-start gap-3">
      <AlertCircle className="w-5 h-5 text-red-600" />
      <div>
        <div className="font-medium text-red-900">Analysis Failed</div>
        <div className="text-sm text-red-700">{error}</div>
        <button onClick={() => analyze(selectedImages)}>Retry</button>
      </div>
    </div>
  </div>
)}
```

## Loading States

```typescript
// Loading Indicator
{isLoading && (
  <div className="p-4 bg-blue-50 rounded-lg border border-blue-200">
    <div className="flex items-start gap-3">
      <Loader className="w-5 h-5 text-blue-600 animate-spin" />
      <div>
        <div className="font-medium text-blue-900">Processing your images...</div>
        <div className="text-sm text-blue-700">
          <div>✓ Extracting dimensions using reference objects</div>
          <div>✓ Detecting safety hazards (100+ categories)</div>
          <div>✓ Cataloging objects and materials</div>
          <div>✓ Analyzing color palette with paint matches</div>
          <div>✓ Identifying renovation opportunities</div>
          <div className="mt-2 text-xs">
            Using context caching for 97% cost reduction
          </div>
        </div>
      </div>
    </div>
  </div>
)}

// Disable button while loading
<button
  disabled={isLoading || selectedImages.length === 0}
  className={selectedImages.length === 0 || isLoading
    ? 'bg-gray-400 cursor-not-allowed'
    : 'bg-blue-600 hover:bg-blue-700'
  }
>
  {isLoading ? 'Analyzing...' : 'Analyze Room'}
</button>
```

---

**Last Updated**: December 13, 2025  
**Version**: 2.0 (Frontend Integration Complete)
