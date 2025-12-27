# HomeView Product Marketing Guide

**Version**: 2.0 (Google ADK-Powered)  
**Market**: Canada (Beta)  
**Last Updated**: December 24, 2025

---

## Product Overview

### What is HomeView?

HomeView is Canada's first AI-powered renovation intelligence platform that combines professional-grade design visualization, precise material calculations, and real-time cost estimation in one seamless experience.

Powered by Google's Agent Development Kit (ADK) and Gemini AI, HomeView transforms complex home improvement decisions into clear, actionable plans backed by real data, not guesswork.

**One sentence**: Professional renovation planning powered by Google AI—accurate, affordable, actionable.

---

### Core Technology Stack

#### Google Agent Development Kit (ADK)

HomeView is built entirely on Google's cutting-edge ADK platform, giving us capabilities no competitor can match:

| **ADK Feature**             | **What It Means for Users**                                 |
| --------------------------- | ----------------------------------------------------------- |
| **Multimodal Input**        | Upload photos + describe in text—AI understands both        |
| **Google Search Grounding** | Zero hallucinations—every answer verified with real sources |
| **Context Caching**         | 97% cost reduction = free/affordable for users              |
| **Code Execution**          | Perfect math for measurements, not AI "estimates"           |
| **Parallel Agents**         | 50% faster results through simultaneous processing          |
| **Agent-to-Agent (A2A)**    | Direct vendor integration (coming: Home Depot, Lowe's APIs) |
| **HITL Confirmations**      | Human approval for critical decisions (purchases >$100)     |
| **Firestore Persistence**   | Never lose your work—pick up where you left off             |

#### Gemini 2.0 Flash

- Latest Google AI model optimized for speed + accuracy
- Image generation for visualizations
- Advanced reasoning for complex planning

#### Real-Time Data Integration

- Live pricing from Canadian retailers
- Regional building codes
- Canadian product availability
- Weather-appropriate recommendations

---

## 8 Core Workflows

**Priority Order**: Based on 953 Reddit conversations analyzing real user needs.

### 1. Fix & Repair 🔧 _[75% demand - MOST REQUESTED]_

**What it does**: Diagnose issues and provide step-by-step repair instructions

**Key Features**:

- Multi-angle image analysis (upload 1-10 photos)
- Physics-based calculations (not estimates)
- 7 material types: paint, hardwood, laminate, floor tile, wall tile, drywall, wallpaper
- Waste factor included (industry standard overage)
- Visual aids: shopping list infographic, cost breakdown chart, material layout diagram

**Benefits**:

- ✓ Never over-buy or under-buy materials
- ✓ Avoid mid-project store runs
- ✓ Accurate budgeting from day one
- ✓ Professional-grade precision

**Use Cases**:

- "How much paint for my living room?"
- "Tile needed for kitchen backsplash"
- "Hardwood flooring quantity for 3 bedrooms"

**Target Users**: DIY homeowners, contractors, renovators

**Unique Feature**: Two-step workflow with customer review—AI analyzes room, you verify dimensions before final calculations (prevents costly errors)

---

### 2. Design Studio 🎨

**What it does**: AI-powered room transformations with visual before/after previews

**Key Features**:

- 6 predefined styles: Modern, Rustic, Coastal, Industrial, Traditional, Scandinavian
- Custom prompts for personalized designs
- Reference image uploads (inspiration photos)
- 4 tools: Generate (full transformation), Paint (mask-based editing), Erase (object removal), Compare (before/after slider)
- Cost estimation for design changes
- Product sourcing for featured items

**Benefits**:

- ✓ See your vision before spending a dollar
- ✓ Avoid design regret
- ✓ Communicate ideas to contractors
- ✓ Inspire confidence in decisions

**Use Cases**:

- "What would modern farmhouse look like in my kitchen?"
- "Remove this old furniture, show updated space"
- "Match this Pinterest inspiration in my living room"

**Target Users**: DIY renovators, homeowners planning updates, contractors presenting to clients

**Unique Feature**: Hybrid design system with brand gradients + neutral palette = professional results every time

---

### 3. Fix & Repair 🔧

**What it does**: Diagnose issues and provide step-by-step repair instructions

**Key Features**:

- Two modes: Diagnose (identify problem) + Validate ("is this normal?")
- Visual issue detection from photos
- Step-by-step DIY repair guides with images
- Materials and tools lists
- Safety warnings and pro recommendations
- Curated YouTube tutorial links
- Cost to DIY vs. hire pro

**Benefits**:

- ✓ Understand what's wrong (no guesswork)
- ✓ Know if you can fix it yourself
- ✓ Save money on unnecessary pro calls
- ✓ Safety first—AI warns when pro needed

**Use Cases**:

- "What's causing this wall crack?"
- "Can I fix this leaky faucet myself?"
- "Is this ceiling stain from water damage?"
- "Should I worry about this crack?"

**Target Users**: homeowners, DIY troubleshooters, real estate buyers evaluating properties

**Unique Feature**: Risk-aware tutorial matching—AI filters YouTube videos by user skill level and project risk

**Reddit Insight**: 75% of conversations (716) involve troubleshooting—highest demand workflow

---

### 2. Installation Assessment 🛠️ _[52% demand - CRITICAL]_

**What it does**: Honest DIY feasibility assessment for product installations

**Key Features**:

- Pricing from 5 retailers: Home Depot, Lowe's, Amazon, Walmart, Menards
- Real-time stock availability
- Customer ratings and review summaries
- Specification comparisons
- AI-powered recommendations
- Energy efficiency analysis
- Warranty information
- Visual comparison charts

**Benefits**:

- ✓ Find the best value, not just cheapest
- ✓ Save 10-15% through smart shopping
- ✓ Confidence in product selection
- ✓ Avoid buyer's remorse

**Use Cases**:

- "Moen vs. Delta kitchen faucet—which is better?"
- "Compare these 3 smart thermostats"
- "Find best value laminate flooring"

**Target Users**: All audiences (DIY, buyers, contractors, renovators)

**Unique Feature**: Canadian retailer pricing in CAD—no more US-centric results

---

### 5. Cost Estimator 💰

**What it does**: Accurate cost estimation for renovation projects

**Key Features**:

- Regional pricing (Vancouver, Toronto, Calgary, etc.)
- Materials + labor + permits + contingency
- DIY vs. contractor cost comparison
- Timeline estimates
- ROI projections for value-add projects
- Cost breakdown charts
- Budget-saving alternatives

**Benefits**:

- ✓ No budget surprises
- ✓ Plan financing accurately
- ✓ Negotiate with contractors confidently
- ✓ Prioritize spending wisely

**Use Cases**:

- "How much to renovate my basement?"
- "Cost to replace kitchen cabinets in Vancouver?"
- "Budget for bathroom remodel"

**Target Users**: Homeowners planning projects, real estate buyers, renovators

**Unique Feature**: Canadian regional pricing with honest contingency factors (not artificially low estimates)

---

### 6. Installation Assessment 🛠️

**What it does**: Honest DIY feasibility assessment for product installations

**Key Features**:

- Skill level required (beginner/intermediate/advanced)
- Time estimate (realistic, not optimistic)
- Tools and materials needed
- Difficulty rating (1-10 scale)
- Step-by-step installation overview
- Common pitfall warnings
- When to call a pro (honest assessment)

**Benefits**:

- ✓ Know before you start if you can finish
- ✓ Avoid abandoned projects
- ✓ Budget for pro help if needed
- ✓ Build skills systematically

**Use Cases**:

- "Can I install this faucet myself?"
- "How hard is hardwood floor installation?"
- "Do I need a plumber for this?"

**Target Users**: DIY homeowners, contractors educating clients

**Unique Feature**: Honest, not aspirational—AI doesn't just say "you can do it!" without real assessment

---

### 7. Buyer Report 📊

**What it does**: Comprehensive product research for home buyers evaluating properties

**Key Features**:

- Product overview and specifications
- Design and aesthetics analysis
- Installation and compatibility check
- Performance and efficiency ratings
- Durability and materials assessment
- Certifications and compliance
- Warranty information
- User feedback and review analysis
- Comparison with alternatives
- Final recommendation (buy/consider alternatives/avoid)

**Benefits**:

- ✓ Make informed home purchase decisions
- ✓ Understand what you're inheriting
- ✓ Negotiate based on fixture quality
- ✓ Plan replacement costs

**Use Cases**:

- "Is this faucet in the listing any good?"
- "Evaluate this water heater before buying house"
- "Should I replace these appliances immediately?"

**Target Users**: Real estate buyers, home inspectors, homeowners evaluating upgrades

**Unique Feature**: Deep product intelligence—not just specs, but long-term value analysis

---

### 8. Space Filler 🏠

**What it does**: Product recommendations to fill/furnish a space

**Key Features**:

- Upload photo of empty/sparse space
- AI suggests products by category
- Multiple options per category
- Pricing and availability
- Style consistency across recommendations
- Purchase links to retailers
- Layout suggestions

**Benefits**:

- ✓ Visualize completed space
- ✓ Ensure cohesive design
- ✓ Budget for furnishing
- ✓ Shop efficiently

**Use Cases**:

- "What furniture for this empty living room?"
- "Fill this outdoor patio space"
- "Recommend lighting for this kitchen"

**Target Users**: New homeowners, renovators, stagers

**Unique Feature**: Considers room function + user preferences + budget constraints simultaneously

---

## Feature-Benefit Matrix

| **Workflow**            | **Core Feature**           | **Customer Benefit**          | **Business Value**              |
| ----------------------- | -------------------------- | ----------------------------- | ------------------------------- |
| Material Calculator     | Physics-based calculations | No costly over/under buying   | Saves users 10-15% on materials |
| Design Studio           | AI visual transformations  | See before you spend          | Reduces design regret           |
| Fix & Repair            | Risk-aware diagnostics     | Safety + confidence           | Prevents dangerous DIY attempts |
| Product Comparison      | Multi-retailer pricing     | Best value, not just cheapest | Saves 10-15% on products        |
| Cost Estimator          | Regional Canadian pricing  | Accurate budgeting            | Prevents project abandonment    |
| Installation Assessment | Honest DIY feasibility     | Right-sized projects          | Increases completion rates      |
| Buyer Report            | Deep product intelligence  | Informed home purchases       | Avoids buyer's remorse          |
| Space Filler            | Cohesive recommendations   | Complete room design          | Increases purchase confidence   |

---

## Competitive Differentiation

### HomeView vs. Competitors

| **Dimension**             | **HomeView**            | **HomeDesign AI** | **Renovate AI**   | **Houzz**           | **Traditional**    |
| ------------------------- | ----------------------- | ----------------- | ----------------- | ------------------- | ------------------ |
| **Design Visualization**  | ✅ AI-powered           | ✅ AI-powered     | ✅ AI-powered     | ✅ Human designs    | ❌ Manual mockups  |
| **Material Calculations** | ✅ Physics-based        | ❌ Not offered    | ⚠️ Estimates only | ❌ Not offered      | ✅ Manual math     |
| **Cost Estimation**       | ✅ Regional CAD pricing | ❌ Not offered    | ⚠️ US-focused     | ❌ Not offered      | ⚠️ Spreadsheets    |
| **Product Comparison**    | ✅ Multi-retailer       | ❌ Not offered    | ❌ Not offered    | ⚠️ Marketplace only | ⚠️ Manual research |
| **DIY Assessment**        | ✅ Honest feasibility   | ❌ Not offered    | ❌ Not offered    | ❌ Not offered      | ❌ Trial and error |
| **Issue Diagnosis**       | ✅ Fix & Repair mode    | ❌ Not offered    | ❌ Not offered    | ❌ Not offered      | ⚠️ Forums/Google   |
| **Canadian Focus**        | ✅ Built for Canada     | ❌ US-centric     | ❌ US-centric     | ⚠️ Limited          | N/A                |
| **Google AI (ADK)**       | ✅ Search Grounding     | ❌ Basic AI       | ❌ Basic AI       | ❌ No AI            | N/A                |
| **Accuracy Guarantee**    | ✅ Zero hallucinations  | ⚠️ AI estimates   | ⚠️ AI estimates   | N/A                 | ✅ Manual research |
| **End-to-End Planning**   | ✅ 8 workflows          | ⚠️ Design only    | ⚠️ Limited        | ⚠️ Inspiration      | ❌ Fragmented      |

**Legend**: ✅ Strong capability | ⚠️ Partial/limited | ❌ Not available

---

## ROI & Value Metrics

### For Users

**Material Savings**: 10-15% average savings vs. store employee estimates

- Example: $1,000 paint project → save $100-150
- Reason: Precise calculations eliminate over-buying

**Product Savings**: 10-15% average savings through comparison shopping

- Example: $500 faucet → save $50-75 by finding best price
- Reason: Multi-retailer search + stock availability

**Time Savings**: 5-10 hours per project in research and planning

- Design Studio: 2 hours vs. hiring designer consultation
- Material Calculator: 1 hour vs. manual measurements
- Product Comparison: 2 hours vs. visiting multiple stores

**Confidence Value**: Priceless

- Reduce design regret
- Avoid costly mistakes
- Right-size DIY projects
- Make informed home purchases

### For Contractors

**Estimate Speed**: 70% faster material calculations

- Traditional: 2-3 hours per estimate
- HomeView: 30-45 minutes per estimate

**Client Confidence**: Visual presentations win more jobs

- Design Studio renders impress clients
- Professional cost breakdowns build trust

**Accuracy**: Reduce material waste by 15-20%

- Precise calculations = less leftover inventory
- Happy clients = referrals

---

## Success Metrics (Beta Phase)

### User Acquisition

- **Goal**: 10,000 beta users by Q2 2026
- **Channels**: Organic (SEO, social), Referral, Partnerships

### Engagement

- **Goal**: 60% user retention after 30 days
- **Workflows per user**: 3+ average
- **Session time**: 15+ minutes average

### Accuracy

- **Goal**: <5% error rate on material calculations
- **Validation**: User feedback surveys after project completion

### Satisfaction

- **Goal**: 4.5+ star rating (5-star scale)
- **NPS Score**: 50+ (promoters - detractors)

### Cost Efficiency

- **AI Cost per Session**: <$0.05 (context caching)
- **User Cost**: Free beta → freemium model

---

## Product Roadmap Highlights

### Q1 2026 (Beta Launch)

- ✅ All 8 workflows live
- ✅ Canadian retailer integrations
- ✅ Mobile-responsive web app

### Q2 2026 (Beta Expansion)

- 🚧 A2A vendor integration (Home Depot, Lowe's APIs)
- 🚧 HITL approval workflow
- 🚧 Multi-room project support

### Q3-Q4 2026 (Scale)

- 📋 3D floor plan generation
- 📋 AR preview (mobile app)
- 📋 Contractor matching marketplace

### 2027+ (Expansion)

- 📋 US market entry
- 📋 Permit application assistance
- 📋 Integration with real estate platforms (Zillow, Realtor.ca)

---

## Key Messages for Marketing

### Primary Message

**"Professional renovation planning powered by Google AI—accurate, affordable, actionable."**

### Supporting Messages

1. **"8 specialized workflows, one seamless experience"** → Comprehensive planning
2. **"Built for Canada, priced in CAD"** → Local relevance
3. **"Zero hallucinations, 100% real data"** → Trust and accuracy
4. **"Save 10-15% on every project"** → Tangible value
5. **"See before you spend"** → Risk reduction

---

## Target Use Case Examples

### Example 1: First-Time Homeowner

**Scenario**: Bought a condo, wants to paint living room and bedroom

**HomeView Journey**:

1. **Material Calculator**: Upload room photos → get exact paint quantities
2. **Product Comparison**: Compare Benjamin Moore vs. Sherwin Williams
3. **Installation Assessment**: "Can I paint myself?" → Yes, beginner-friendly
4. **Cost Estimator**: Total budget: $450 CAD (materials + brushes)

**Outcome**: Confident DIY project, no leftover paint, under budget

---

### Example 2: Real Estate Buyer

**Scenario**: Considering house with outdated kitchen, needs renovation cost estimate

**HomeView Journey**:

1. **Buyer Report**: Analyze existing appliances and fixtures → "Replace within 3 years"
2. **Design Studio**: Visualize modern kitchen redesign
3. **Cost Estimator**: Full kitchen reno: $25K-$35K CAD
4. **Fix & Repair**: Assess water damage under sink → "Needs pro repair"

**Outcome**: Negotiated $20K off asking price, planned renovation budget

---

### Example 3: Contractor

**Scenario**: Client wants bathroom remodel, needs fast, accurate estimate

**HomeView Journey**:

1. **Material Calculator**: Tile quantities for floor + walls
2. **Cost Estimator**: Labor + materials breakdown
3. **Design Studio**: 3 design options for client approval
4. **Installation Assessment**: Timeline estimate (2-3 weeks)

**Outcome**: Won job with professional presentation, accurate bid, happy client

---

**Document Owner**: Product Marketing  
**Review Cycle**: Monthly (beta phase)  
**Next Review**: January 2026
