# HomeView AI Website Wireframes & Design Specifications
## Modern, Professional, Trust-Building Website Design

**Prepared**: December 28, 2024  
**Design System**: Modern, Clean, Canadian-Focused  
**Target Audience**: DIY Homeowners, Real Estate Buyers, Contractors  
**Brand Colors**: Professional Blue + Green (sustainability) + White/Gray

---

## Design Principles

### 1. **Trust & Credibility**
- Professional design (not startup-y)
- Google ADK partnership prominently displayed
- Real user testimonials with photos
- Source citations visible
- Canadian flag/maple leaf subtle branding

### 2. **Clarity & Simplicity**
- Clear value proposition above the fold
- Simple navigation (max 6 main items)
- Visual hierarchy (headlines → subheadlines → CTAs)
- White space for breathing room

### 3. **Visual Impact**
- Before/after transformations (hero section)
- Interactive demos (hover states, animations)
- High-quality images (real rooms, not stock photos)
- Video backgrounds (subtle, not distracting)

### 4. **Conversion-Focused**
- Clear CTAs on every section
- Sticky header with "Start Free Beta" button
- Exit-intent popup (offer value, not spam)
- Social proof throughout

---

## Homepage Wireframe

### **Section 1: Hero** (Above the Fold)

```
┌─────────────────────────────────────────────────────────────────┐
│ [Logo: HomeView]    Features  Pricing  About  Blog  [Start Beta]│
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  [Full-width Before/After Slider - Kitchen Transformation]      │
│                                                                  │
│  ┌────────────────────────────────────────────────────────┐    │
│  │                                                         │    │
│  │  Professional Renovation Planning                       │    │
│  │  Powered by Google AI                                   │    │
│  │                                                         │    │
│  │  Accurate. Affordable. Actionable. Built for Canada.   │    │
│  │                                                         │    │
│  │  [Start Free Beta →]  [Watch Demo ▶]                   │    │
│  │                                                         │    │
│  │  ✓ Powered by Google ADK  ✓ 10,000+ Beta Users         │    │
│  │  ✓ 97% AI Cost Reduction  ✓ Canadian-Built             │    │
│  └────────────────────────────────────────────────────────┘    │
│                                                                  │
│                        [Scroll Down ↓]                          │
└─────────────────────────────────────────────────────────────────┘
```

**Design Specs**:
- **Background**: Animated before/after slider (kitchen transformation)
- **Headline**: 48px bold, dark blue (#1a365d)
- **Subheadline**: 24px regular, gray (#4a5568)
- **CTA Buttons**: 
  - Primary: Blue gradient (#3182ce → #2c5282), 18px, rounded
  - Secondary: White outline, 18px, rounded
- **Trust Badges**: Small icons with text, 14px, light gray
- **Height**: 100vh (full viewport)

---

### **Section 2: Problem/Solution** (Value Proposition)

```
┌─────────────────────────────────────────────────────────────────┐
│                    Stop Guessing. Start Planning.                │
│                                                                  │
│  ┌──────────────┬──────────────┬──────────────┐                │
│  │ ❌ The Problem│ ✅ HomeView  │ 💰 Your Savings│               │
│  ├──────────────┼──────────────┼──────────────┤                │
│  │ Over-buy     │ Precise      │ Save 10-15%  │                │
│  │ materials    │ calculations │ on materials │                │
│  │              │              │              │                │
│  │ [Icon: Waste]│ [Icon: Calc] │ [Icon: Money]│                │
│  ├──────────────┼──────────────┼──────────────┤                │
│  │ Expensive    │ Free AI      │ Save $200+   │                │
│  │ consultations│ planning     │ per project  │                │
│  │              │              │              │                │
│  │ [Icon: $$$]  │ [Icon: AI]   │ [Icon: Save] │                │
│  ├──────────────┼──────────────┼──────────────┤                │
│  │ Design       │ See before   │ Avoid $1,000+│                │
│  │ mistakes     │ you spend    │ mistakes     │                │
│  │              │              │              │                │
│  │ [Icon: X]    │ [Icon: Eye]  │ [Icon: Check]│                │
│  └──────────────┴──────────────┴──────────────┘                │
│                                                                  │
│                   [Learn How It Works →]                        │
└─────────────────────────────────────────────────────────────────┘
```

**Design Specs**:
- **Background**: Light gray (#f7fafc)
- **Headline**: 40px bold, centered
- **Grid**: 3 columns, equal width, white cards with shadow
- **Icons**: 64px, custom illustrations (blue/red/green)
- **Text**: 16px, dark gray
- **Padding**: 80px top/bottom

---

### **Section 3: 8 Workflows Showcase** (Interactive)

```
┌─────────────────────────────────────────────────────────────────┐
│              8 AI Workflows. One Powerful Platform.              │
│                                                                  │
│  ┌──────────┬──────────┬──────────┬──────────┐                 │
│  │ 🧮       │ 🎨       │ 🔧       │ 🛒       │                 │
│  │ Material │ Design   │ Fix &    │ Product  │                 │
│  │ Calculator│ Studio  │ Repair   │ Compare  │                 │
│  │          │          │          │          │                 │
│  │ Never    │ See your │ Diagnose │ Find the │                 │
│  │ over-buy │ renovation│ issues  │ best     │                 │
│  │ again    │ before   │ before   │ value    │                 │
│  │          │ spending │ calling  │          │                 │
│  │          │          │ a pro    │          │                 │
│  │          │          │          │          │                 │
│  │ [Try Now]│ [Try Now]│ [Try Now]│ [Try Now]│                 │
│  └──────────┴──────────┴──────────┴──────────┘                 │
│                                                                  │
│  ┌──────────┬──────────┬──────────┬──────────┐                 │
│  │ 💵       │ 🔨       │ 🏠       │ 🪑       │                 │
│  │ Cost     │ Install  │ Buyer    │ Space    │                 │
│  │ Estimator│ Assess   │ Report   │ Filler   │                 │
│  │          │          │          │          │                 │
│  │ Know     │ Honest   │ Evaluate │ Transform│                 │
│  │ exactly  │ DIY      │ properties│ empty   │                 │
│  │ what it  │ feasibility│ with    │ spaces   │                 │
│  │ costs    │ ratings  │ confidence│          │                 │
│  │          │          │          │          │                 │
│  │ [Try Now]│ [Try Now]│ [Try Now]│ [Try Now]│                 │
│  └──────────┴──────────┴──────────┴──────────┘                 │
│                                                                  │
│                   [Explore All Workflows →]                     │
└─────────────────────────────────────────────────────────────────┘
```

**Design Specs**:
- **Background**: White
- **Headline**: 40px bold, centered
- **Grid**: 4x2 cards, responsive (2x4 on mobile)
- **Cards**: 
  - White background, subtle shadow
  - Hover: Lift effect (transform: translateY(-8px))
  - Icon: 48px emoji or custom SVG
  - Title: 20px bold
  - Description: 14px, 2 lines max
  - CTA: Blue text link with arrow
- **Padding**: 80px top/bottom

---

### **Section 4: Technology Showcase** (Trust Builder)

```
┌─────────────────────────────────────────────────────────────────┐
│           Powered by Google's Most Advanced AI                   │
│                                                                  │
│  ┌────────────────────────────────────────────────────────┐    │
│  │                                                         │    │
│  │  [Animated Diagram: User Photo → Gemini AI → Results]  │    │
│  │                                                         │    │
│  └────────────────────────────────────────────────────────┘    │
│                                                                  │
│  ┌──────────────┬──────────────┬──────────────┬──────────────┐ │
│  │ Google Search│ Context      │ Code         │ Multimodal   │ │
│  │ Grounding    │ Caching      │ Execution    │ AI           │ │
│  │              │              │              │              │ │
│  │ Zero         │ 97% cost     │ Perfect      │ Understands  │ │
│  │ hallucinations│ reduction   │ calculations │ images+text  │ │
│  │              │              │              │              │ │
│  │ [Learn More] │ [Learn More] │ [Learn More] │ [Learn More] │ │
│  └──────────────┴──────────────┴──────────────┴──────────────┘ │
│                                                                  │
│              [Read Technical Documentation →]                   │
└─────────────────────────────────────────────────────────────────┘
```

**Design Specs**:
- **Background**: Light blue gradient (#ebf8ff → #ffffff)
- **Diagram**: Animated SVG or Lottie animation
- **Grid**: 4 columns, white cards
- **Icons**: Google-style material design icons
- **Text**: 16px, dark gray
- **Padding**: 100px top/bottom

---

### **Section 5: Canadian Focus** (Market Differentiator)

```
┌─────────────────────────────────────────────────────────────────┐
│        Built for Canada. Priced in CAD. Sourced Locally.        │
│                                                                  │
│  ┌────────────────────────────────────────────────────────┐    │
│  │                                                         │    │
│  │  [Interactive Map of Canada with Retailer Pins]        │    │
│  │                                                         │    │
│  │  🏠 Home Depot Canada    🔨 Lowe's Canada              │    │
│  │  🍁 Canadian Tire        🏗️ RONA                       │    │
│  │  📦 Amazon.ca                                           │    │
│  │                                                         │    │
│  └────────────────────────────────────────────────────────┘    │
│                                                                  │
│  ┌──────────────┬──────────────┬──────────────┐                │
│  │ 5 Canadian   │ Regional     │ CAD Pricing  │                │
│  │ Retailers    │ Building     │ & Availability│               │
│  │ Integrated   │ Codes        │              │                │
│  │              │              │              │                │
│  │ Real pricing │ Vancouver,   │ Know exactly │                │
│  │ from stores  │ Toronto,     │ what you'll  │                │
│  │ you trust    │ Calgary      │ pay          │                │
│  └──────────────┴──────────────┴──────────────┘                │
│                                                                  │
│                [See Canadian Retailers →]                       │
└─────────────────────────────────────────────────────────────────┘
```

**Design Specs**:
- **Background**: White with subtle maple leaf watermark
- **Map**: Interactive SVG map of Canada
- **Retailer Logos**: Official logos, 80px width
- **Grid**: 3 columns, white cards with red border (Canadian flag colors)
- **Padding**: 80px top/bottom

---

### **Section 6: Social Proof** (Testimonials)

```
┌─────────────────────────────────────────────────────────────────┐
│              Trusted by Canadian Homeowners                      │
│                                                                  │
│  ┌────────────────────────────────────────────────────────┐    │
│  │ [Carousel - Auto-rotating every 5 seconds]             │    │
│  │                                                         │    │
│  │  ┌──────────────────────────────────────────────┐      │    │
│  │  │ [User Photo]                                 │      │    │
│  │  │                                              │      │    │
│  │  │ "HomeView saved me $847 on my kitchen       │      │    │
│  │  │ renovation. The material calculator was     │      │    │
│  │  │ spot-on—I didn't have to make a single      │      │    │
│  │  │ extra trip to the store."                   │      │    │
│  │  │                                              │      │    │
│  │  │ - Sarah M., Vancouver, BC                   │      │    │
│  │  │   Kitchen Renovation | Saved $847           │      │    │
│  │  │                                              │      │    │
│  │  │ [Before/After Kitchen Images]               │      │    │
│  │  └──────────────────────────────────────────────┘      │    │
│  │                                                         │    │
│  │  [◀ Previous]  [● ○ ○ ○ ○]  [Next ▶]                 │    │
│  └────────────────────────────────────────────────────────┘    │
│                                                                  │
│  ┌──────────────┬──────────────┬──────────────┐                │
│  │ 10,000+      │ 4.8/5.0      │ $2.5M+       │                │
│  │ Beta Users   │ Rating       │ Saved        │                │
│  └──────────────┴──────────────┴──────────────┘                │
│                                                                  │
│                   [Read More Stories →]                         │
└─────────────────────────────────────────────────────────────────┘
```

**Design Specs**:
- **Background**: Light gray (#f7fafc)
- **Carousel**: Auto-rotating, manual controls
- **Testimonial Card**:
  - White background, large shadow
  - User photo: 80px circle, top-left
  - Quote: 20px italic, dark gray
  - Name/Location: 16px bold
  - Before/After: Side-by-side, 300px each
- **Stats**: Large numbers (48px), labels (16px)
- **Padding**: 100px top/bottom

---

### **Section 7: Pricing** (Beta Offer)

```
┌─────────────────────────────────────────────────────────────────┐
│              Free During Beta. Affordable Forever.               │
│                                                                  │
│  ┌────────────────────────────────────────────────────────┐    │
│  │                                                         │    │
│  │              Beta Access - FREE                         │    │
│  │                                                         │    │
│  │  ✓ All 8 workflows                                     │    │
│  │  ✓ Unlimited projects                                  │    │
│  │  ✓ Canadian product search                             │    │
│  │  ✓ PDF exports                                         │    │
│  │  ✓ Priority support                                    │    │
│  │  ✓ Early access to new features                        │    │
│  │                                                         │    │
│  │           [Join Free Beta →]                           │    │
│  │                                                         │    │
│  │  Future pricing: $9.99/month CAD                       │    │
│  │  (97% cheaper than designer consultations)             │    │
│  │                                                         │    │
│  └────────────────────────────────────────────────────────┘    │
│                                                                  │
│  ┌──────────────────────────────────────────────────────┐      │
│  │ "Why is it free?"                                     │      │
│  │                                                       │      │
│  │ We use Google's context caching technology to        │      │
│  │ reduce AI costs by 97%. We're passing those          │      │
│  │ savings to you during beta. After launch, we'll      │      │
│  │ charge $9.99/month—still 97% cheaper than hiring     │      │
│  │ a designer ($200+/hour).                             │      │
│  └──────────────────────────────────────────────────────┘      │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

**Design Specs**:
- **Background**: White
- **Pricing Card**:
  - Centered, max-width 600px
  - Blue gradient border (3px)
  - Large "FREE" badge (top-right corner)
  - Checkmarks: Green (#48bb78)
  - CTA: Large blue button (56px height)
- **Explanation Box**: Light blue background, rounded corners
- **Padding**: 80px top/bottom

---

### **Section 8: Final CTA** (Conversion)

```
┌─────────────────────────────────────────────────────────────────┐
│                                                                  │
│           Ready to Plan Your Next Project?                       │
│                                                                  │
│  Join 10,000+ Canadian homeowners using AI to save time,        │
│  money, and stress on home improvement projects.                │
│                                                                  │
│           [Start Free Beta →]  [Book a Demo]                    │
│                                                                  │
│  No credit card required • 2-minute signup • Cancel anytime     │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

**Design Specs**:
- **Background**: Blue gradient (#3182ce → #2c5282)
- **Text**: White, centered
- **Headline**: 48px bold
- **Subheadline**: 20px regular
- **CTAs**: Large buttons (56px height), white + outline
- **Fine Print**: 14px, light opacity
- **Padding**: 120px top/bottom

---

### **Footer**

```
┌─────────────────────────────────────────────────────────────────┐
│  [Logo: HomeView]                                               │
│                                                                  │
│  Professional renovation planning powered by Google AI.         │
│  Built for Canada.                                              │
│                                                                  │
│  ┌──────────┬──────────┬──────────┬──────────┐                 │
│  │ Product  │ Company  │ Resources│ Legal    │                 │
│  ├──────────┼──────────┼──────────┼──────────┤                 │
│  │ Features │ About    │ Blog     │ Privacy  │                 │
│  │ Pricing  │ Team     │ Docs     │ Terms    │                 │
│  │ Workflows│ Careers  │ API      │ Cookies  │                 │
│  │ Roadmap  │ Contact  │ Support  │          │                 │
│  └──────────┴──────────┴──────────┴──────────┘                 │
│                                                                  │
│  [LinkedIn] [Twitter] [Instagram] [YouTube] [GitHub]            │
│                                                                  │
│  © 2025 HomeView AI. All rights reserved.                       │
│  Made with ❤️ in Canada                                         │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

**Design Specs**:
- **Background**: Dark gray (#2d3748)
- **Text**: Light gray (#cbd5e0)
- **Links**: Hover → white
- **Social Icons**: 32px, circular
- **Padding**: 60px top/bottom

---

## Responsive Design Breakpoints

### **Desktop** (1280px+)
- Full-width sections
- 4-column grids
- Large images (1920px width)
- Sticky header

### **Tablet** (768px - 1279px)
- 2-column grids
- Reduced padding (60px → 40px)
- Smaller images (1024px width)
- Hamburger menu

### **Mobile** (< 768px)
- Single column
- Stacked cards
- Full-width CTAs
- Reduced padding (40px → 24px)
- Smaller images (768px width)
- Bottom navigation bar

---

## Interactive Elements

### **Hover States**
- Cards: Lift effect (translateY(-8px) + shadow increase)
- Buttons: Darken 10% + scale(1.05)
- Links: Underline + color change
- Images: Zoom in 5% (overflow: hidden)

### **Animations**
- Scroll reveal: Fade in + slide up (100ms delay per element)
- Before/after slider: Smooth drag interaction
- Carousel: Auto-rotate every 5 seconds
- Loading states: Skeleton screens (not spinners)

### **Micro-interactions**
- Success messages: Green checkmark animation
- Error messages: Red shake animation
- Form validation: Real-time feedback
- Progress indicators: Step-by-step wizard

---

## Accessibility (WCAG 2.1 AA)

### **Color Contrast**
- Text on white: #1a202c (21:1 ratio)
- Text on blue: #ffffff (4.5:1 ratio)
- Links: Underline + color (not color alone)

### **Keyboard Navigation**
- Tab order: Logical flow
- Focus indicators: 3px blue outline
- Skip to content link
- Escape key closes modals

### **Screen Readers**
- Alt text for all images
- ARIA labels for icons
- Semantic HTML (header, nav, main, footer)
- Heading hierarchy (h1 → h2 → h3)

---

## Performance Optimization

### **Images**
- WebP format with JPEG fallback
- Lazy loading (below fold)
- Responsive images (srcset)
- CDN delivery (CloudFlare)

### **Code**
- Code splitting by route
- Tree shaking (remove unused code)
- Minification (CSS, JS)
- Gzip compression

### **Metrics Targets**
- Lighthouse Score: 90+ (all categories)
- First Contentful Paint: < 1.5s
- Time to Interactive: < 3.5s
- Cumulative Layout Shift: < 0.1

---

**Document Owner**: Design & Frontend Team
**Review Cycle**: Weekly (during development)
**Next Update**: After user testing
**Design Tools**: Figma, Adobe XD, Sketch
