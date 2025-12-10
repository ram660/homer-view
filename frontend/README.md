# HomeView AI - Frontend

Modern React + TypeScript frontend for AI-powered home damage analysis and design transformations.

## Features

✨ **AI-Powered Analysis**

- Upload home images for instant damage detection
- Gemini AI analyzes 20+ types of damage
- Interactive severity gauges and visualizations
- Comprehensive recommendations and cost estimates

🏠 **Design Transformations**

- Before/after slider comparisons
- AI-generated room transformations
- Multiple design variations
- Style customization (Modern, Traditional, Minimalist, etc.)

🛠️ **Contractor Discovery**

- Postal code-based search
- Ratings and verified licenses
- Emergency availability indicators
- Match scores based on damage type

🛒 **Product Recommendations**

- Curated product suggestions
- Ratings and reviews
- Direct links to purchase
- Explains why each product is recommended

## Tech Stack

- **React 18** - UI framework
- **TypeScript** - Type safety
- **Vite** - Build tool and dev server
- **TailwindCSS** - Styling
- **Axios** - API communication
- **Lucide React** - Icons
- **React Compare Slider** - Before/after views

## Getting Started

### Prerequisites

- Node.js 18+
- npm or yarn

### Installation

```bash
cd frontend
npm install
```

### Development

```bash
npm run dev
```

Visit `http://localhost:3000`

### Build for Production

```bash
npm run build
```

## Project Structure

```
src/
├── components/
│   ├── analysis/          # Damage analysis components
│   ├── transformation/    # Design transformation components
│   ├── contractors/       # Contractor discovery components
│   ├── products/          # Product recommendation components
│   └── shared/            # Reusable UI components
├── pages/                 # Main page components
├── services/              # API service layer
├── types/                 # TypeScript definitions
└── utils/                 # Utility functions
```

## API Integration

The frontend connects to the backend API at `http://localhost:8000` by default. Configure via `VITE_API_URL` environment variable.

### Endpoints Used

- `POST /api/v1/analyze` - Damage analysis
- `POST /api/v1/design/transform` - Room transformation
- `POST /api/v1/design/variations` - Design variations

## Environment Variables

Create `.env` file:

```env
VITE_API_URL=http://localhost:8000
```

## Components

### Analysis Dashboard

- `DamageCard` - Individual damage display
- `SeverityGauge` - Visual severity indicator
- `RecommendationList` - Actions and recommendations

### Transformation Studio

- `BeforeAfterView` - Interactive slider comparison
- `VariationsGallery` - Design variation thumbnails
- `TransformationControls` - Style and prompt inputs

### Contractors & Products

- `ContractorCard` - Contractor information
- `ProductCard` - Product recommendations

## Customization

### Colors

Edit `tailwind.config.js` to customize the color scheme:

```js
colors: {
  primary: { /* your colors */ },
  success: { /* your colors */ },
  // ...
}
```

### Styles

Modify styles in `src/index.css` or component files.

## License

MIT
