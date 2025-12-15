# HomeView AI - Modern Frontend

Modern, AI-first interface for the HomeView AI platform built with React 18, TypeScript, and Tailwind CSS.

## 🎨 Features

- **🚨 Emergency Assessment** - Instant urgency triage with safety analysis
- **🔨 DIY Feasibility** - Difficulty scoring with tools, skills, and time estimates
- **💰 Cost Transparency** - Market comparison with trust scoring
- **🎨 Design Studio** - Interactive before/after transformations
- **💬 AI Chat** - Natural language interface with smart card insertions

## 🚀 Quick Start

### Prerequisites

- Node.js 18+
- npm or yarn

### Installation

```bash
# Install dependencies
npm install

# Start development server
npm run dev
```

The app will be available at `http://localhost:5173`

## 🏗️ Tech Stack

- **React 18** - UI framework
- **TypeScript** - Type safety
- **Vite** - Build tool & dev server
- **Tailwind CSS** - Styling with custom design system
- **Framer Motion** - Smooth animations
- **Lucide React** - Beautiful icons

## 🎨 Design System

### Colors

- **Primary**: Blue gradient (`#3b82f6` → `#2563eb`)
- **Urgency Levels**:
  - Immediate: Red gradient 🔴
  - 24 Hours: Orange gradient 🟠
  - This Week: Yellow gradient 🟡
  - Planning: Green gradient 🟢

### Components

- Glassmorphism cards with backdrop blur
- Premium gradient buttons
- Smooth slide-up and fade-in animations
- Interactive sliders and visualizations

## 📁 Project Structure

```
src/
├── components/
│   ├── cards/
│   │   ├── UrgencyTriageCard.tsx      # Emergency assessment
│   │   ├── DIYFeasibilityCard.tsx     # DIY analysis
│   │   ├── CostTransparencyCard.tsx   # Cost breakdown
│   │   └── DesignStudioCard.tsx       # Design transformations
│   ├── ChatInterface.tsx              # Main chat UI
│   └── Sidebar.tsx                    # Navigation
├── App.tsx                            # Main app component
└── index.css                          # Global styles + Tailwind
```

## 🧪 Demo Features

Try these quick actions in the chat:

- **Emergency**: "My outlet is sparking"
- **DIY**: "Can I install a ceiling fan myself?"
- **Cost**: "I got a quote for $3,500. Is this fair?"
- **Design**: "Show me modern kitchen designs"

## 🔗 API Integration

To connect to the backend API:

1. Update the API base URL in your fetch calls
2. The backend should be running on `http://localhost:8000`
3. API docs available at `http://localhost:8000/docs`

## 🎯 Build for Production

```bash
# Create production build
npm run build

# Preview production build
npm run preview
```

## 📝 License

Part of the HomeView AI platform.
