# HomeView AI - Unified 4-Color System

## 🎨 Color Palette

We use **ONLY 4 distinct colors** throughout the entire application to maintain visual consistency and brand identity.

### COLOR 1: Primary Orange 🔥
**Main Brand Color - Used for CTAs, highlights, and brand elements**

| Shade | Hex Code | Usage |
|-------|----------|-------|
| 50 | `#FFF4F0` | Very light backgrounds |
| 100 | `#FFE4DB` | Light backgrounds, hover states |
| 200 | `#FFC4B0` | Borders, subtle accents |
| 300 | `#FF9E7C` | Light accents |
| 400 | `#FF7A4D` | Medium accents |
| **500** | **`#F85A2E`** | **Main CTA color** ⭐ |
| **600** | **`#E04418`** | **Hover state** |
| **700** | **`#B83510`** | **Active state** |
| 800 | `#8F2A0D` | Dark accents |
| 900 | `#6B1F0A` | Darkest |

**Tailwind Class**: `primary-{shade}`

---

### COLOR 2: Dark Slate 🌑
**Text & Dark Backgrounds - Professional and readable**

| Shade | Hex Code | Usage |
|-------|----------|-------|
| 50 | `#F8FAFC` | Very light backgrounds |
| 100 | `#F1F5F9` | Light backgrounds |
| 200 | `#E2E8F0` | Borders, dividers |
| 300 | `#CBD5E1` | Medium borders |
| 400 | `#94A3B8` | Muted text |
| **500** | **`#64748B`** | **Secondary text** |
| 600 | `#475569` | Medium text |
| **700** | **`#334155`** | **Body text** |
| **800** | **`#1E293B`** | **Dark backgrounds** |
| **900** | **`#0F172A`** | **Headings, darkest** ⭐ |

**Tailwind Class**: `slate-{shade}`

---

### COLOR 3: Neutral Gray ⚪
**Subtle Elements - Backgrounds and borders**

| Shade | Hex Code | Usage |
|-------|----------|-------|
| 50 | `#F9FAFB` | Very light backgrounds |
| 100 | `#F3F4F6` | Light backgrounds |
| 200 | `#E5E7EB` | Borders |
| 300 | `#D1D5DB` | Medium borders |
| 400 | `#9CA3AF` | Muted elements |
| 500 | `#6B7280` | Medium gray |
| 600 | `#4B5563` | Dark gray |
| 700 | `#374151` | Darker gray |
| 800 | `#1F2937` | Very dark gray |
| 900 | `#111827` | Darkest gray |

**Tailwind Class**: `gray-{shade}`

---

### COLOR 4: Success Green ✅
**Positive States - Success messages, checkmarks, positive feedback**

| Shade | Hex Code | Usage |
|-------|----------|-------|
| 50 | `#ECFDF5` | Very light backgrounds |
| 100 | `#D1FAE5` | Light backgrounds |
| 200 | `#A7F3D0` | Borders |
| 300 | `#6EE7B7` | Light accents |
| 400 | `#34D399` | Medium accents |
| **500** | **`#10B981`** | **Main success color** ⭐ |
| **600** | **`#059669`** | **Hover state** |
| **700** | **`#047857`** | **Active state** |
| 800 | `#065F46` | Dark accents |
| 900 | `#064E3B` | Darkest |

**Tailwind Class**: `success-{shade}`

---

## 🌈 Gradients

### Primary Brand Gradient (Orange)
```css
background: linear-gradient(135deg,
  #F85A2E 0%,
  #FF7A4D 50%,
  #FF9E7C 100%
);
```
**Tailwind Class**: `bg-gradient-brand`  
**Use for**: CTAs, hero sections, feature highlights

---

### Dark Gradient (Slate)
```css
background: linear-gradient(135deg,
  #0F172A 0%,
  #1E293B 50%,
  #334155 100%
);
```
**Tailwind Class**: `bg-gradient-dark`  
**Use for**: Dark sections, footers, contrast areas

---

### Success Gradient (Green)
```css
background: linear-gradient(135deg,
  #10B981 0%,
  #059669 100%
);
```
**Tailwind Class**: `bg-gradient-success`  
**Use for**: Success states, positive feedback

---

## 📋 Usage Guidelines

### ✅ DO
- Use **Primary Orange** for all CTAs and important actions
- Use **Slate** for text and dark backgrounds
- Use **Gray** for subtle backgrounds and borders
- Use **Success Green** for positive states and checkmarks
- Stick to these 4 colors only

### ❌ DON'T
- Don't use blue, purple, pink, red, yellow, teal, cyan, or any other colors
- Don't create new color variations
- Don't mix colors from different palettes randomly
- Don't use colors outside this system

---

## 🎯 Common Patterns

### Buttons
- **Primary CTA**: `bg-primary-500 hover:bg-primary-600 text-white`
- **Secondary**: `border-2 border-primary-500 text-primary-600 hover:bg-primary-50`
- **Success**: `bg-success-500 hover:bg-success-600 text-white`

### Cards
- **Background**: `bg-white` or `bg-slate-50`
- **Border**: `border-slate-200` or `border-primary-200`
- **Hover**: `hover:shadow-lg hover:border-primary-300`

### Text
- **Headings**: `text-slate-900`
- **Body**: `text-slate-700`
- **Secondary**: `text-slate-500`
- **Muted**: `text-slate-400`

### Badges
- **Primary**: `bg-primary-100 text-primary-600`
- **Success**: `bg-success-100 text-success-600`
- **Neutral**: `bg-slate-100 text-slate-600`

