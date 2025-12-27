# API Keys Setup Guide

This guide will help you set up API keys to enable **YouTube video thumbnails** and **product images** in the Design Studio.

---

## Quick Overview

✅ **YouTube API** - Shows real video thumbnails instead of search links  
✅ **Google Custom Search API** - Shows product images from Home Depot, Lowe's, Amazon

---

## 1. YouTube Data API v3

### Get Your API Key

1. **Go to Google Cloud Console**: https://console.cloud.google.com/
2. **Create or select a project**
3. **Enable YouTube Data API v3**:
   - Navigate to **APIs & Services** → **Library**
   - Search for "YouTube Data API v3"
   - Click **Enable**
4. **Create API Key**:
   - Go to **APIs & Services** → **Credentials**
   - Click **+ CREATE CREDENTIALS** → **API Key**
   - Copy the generated key

### Add to Backend

1. Open `backend/.env` (create from `.env.example` if needed)
2. Add your key:

```env
YOUTUBE_API_KEY=AIzaSyC...your-key-here
```

### What It Does

- **Before**: Shows YouTube search links with generic placeholder thumbnails
- **After**: Fetches real videos with high-quality thumbnails (720x480)
- **Searches for**:
  - Style-specific renovation videos (e.g., "modern kitchen renovation DIY")
  - Material installation guides (e.g., "how to install ceramic tile")

### Free Tier Limits

- **10,000 quota units per day** (free)
- Each search costs **100 units** = **~100 searches/day**
- More than enough for typical usage

---

## 2. Google Custom Search API (for Product Images)

### Get Your API Key

1. **Go to Google Cloud Console**: https://console.cloud.google.com/
2. **Enable Custom Search API**:
   - Navigate to **APIs & Services** → **Library**
   - Search for "Custom Search API"
   - Click **Enable**
3. **Create API Key** (same as YouTube above)

### Create Custom Search Engine

1. **Go to**: https://programmablesearchengine.google.com/
2. **Click**: New search engine
3. **Configure**:
   - **Sites to search**: Add `homedepot.com`, `lowes.com`, `amazon.com`
   - **Name**: HomeView Product Search
   - Check "Search the entire web"
   - Check "Image search"
4. **Get your CX ID**:
   - After creation, go to **Setup** → **Basics**
   - Copy the **Search engine ID** (looks like `017576662512468239146:omuauf_lfve`)

### Add to Backend

1. Open `backend/.env`
2. Add both values:

```env
GOOGLE_SEARCH_API_KEY=AIzaSyC...your-key-here
GOOGLE_SEARCH_CX=017576662512468239146:omuauf_lfve
```

### What It Does

- **Before**: Product cards show placeholder Package icons
- **After**: Shows actual product images from retailer websites
- **Searches for**: Product images matching material names (e.g., "ceramic tile" on homedepot.com)

### Free Tier Limits

- **100 searches per day** (free)
- Additional searches: **$5 per 1,000 queries**
- Typical transformation uses **3-6 searches** (one per material, 3 retailers)

---

## 3. Complete .env Example

Here's what your `backend/.env` should look like:

```env
## Environment Configuration - HomeView AI Platform

# Environment
ENVIRONMENT=local

# Google Cloud Platform
GCP_PROJECT_ID=your-gcp-project-id
GCP_REGION=us-central1

# Gemini API (required)
GEMINI_API_KEY=your-gemini-api-key

# YouTube API (optional - for real video thumbnails)
YOUTUBE_API_KEY=AIzaSyC_your_youtube_key_here

# Google Custom Search API (optional - for product images)
GOOGLE_SEARCH_API_KEY=AIzaSyC_your_search_key_here
GOOGLE_SEARCH_CX=017576662512468239146:your_cx_id_here

# Database
DATABASE_URL=sqlite:///./homerview_ai.db

# Authentication
JWT_SECRET_KEY=your-secret-key-here-change-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

---

## 4. Restart Backend

After adding API keys, restart the backend server:

### Option 1: VS Code Task
- Press `Ctrl+Shift+P`
- Select **Tasks: Run Task**
- Choose **Backend: Uvicorn**

### Option 2: Manual Restart
```powershell
cd backend
python -m uvicorn api.main:app --reload --host 127.0.0.1 --port 8000
```

### Option 3: Use start script
```powershell
.\start.ps1
```

---

## 5. Test It Out

1. **Upload a room image** in Design Studio
2. **Transform** with any style (e.g., Modern)
3. **Check the Recommendations tab**:
   - **YouTube videos** should show real thumbnails (not generic placeholders)
   - **Product cards** should show actual product images (if API configured)

---

## Troubleshooting

### YouTube thumbnails not showing

**Check**:
1. Is `YOUTUBE_API_KEY` in `.env`?
2. Did you restart the backend after adding it?
3. Check backend logs for errors:
   ```powershell
   # Look for "YouTube API error" messages
   ```

**Fallback**: If API key is missing or quota exceeded, system automatically falls back to search links.

### Product images not showing

**Check**:
1. Are both `GOOGLE_SEARCH_API_KEY` and `GOOGLE_SEARCH_CX` in `.env`?
2. Did you create the Custom Search Engine?
3. Is "Image search" enabled in your search engine settings?
4. Check backend logs for "Google Image Search error"

**Fallback**: If API unavailable, cards show Package icon placeholder.

### API quota exceeded

**YouTube**: 
- Wait 24 hours for quota reset
- Or upgrade to paid plan

**Custom Search**:
- First 100 searches/day are free
- After that: $5 per 1,000 searches
- Or wait 24 hours for quota reset

---

## Cost Estimate

### Typical Daily Usage (10 transformations)

**YouTube API**:
- Searches: ~30 (3 videos per transformation)
- Cost: **$0.00** (well within free tier of 100/day)

**Custom Search API**:
- Searches: ~60 (6 products per transformation, 3 retailers)
- Cost: **$0.00** (within free tier of 100/day)

### Monthly Usage (300 transformations)

**YouTube API**:
- Searches: ~900
- Cost: **$0.00** (within free tier of 10,000 quota units/day)

**Custom Search API**:
- Searches: ~1,800
- Cost per day: ~60 searches = free tier
- Monthly cost: **~$0.00 to $5.00** depending on exact usage

**Total**: Under **$10/month** for heavy usage

---

## Optional: Restrict API Keys

For security, restrict your API keys:

1. **Go to**: Google Cloud Console → Credentials
2. **Click**: Your API key name
3. **Application restrictions**: 
   - Set to **IP addresses**
   - Add your server IPs
4. **API restrictions**:
   - **YouTube key**: Restrict to YouTube Data API v3
   - **Search key**: Restrict to Custom Search API

---

## Need Help?

- **YouTube API Docs**: https://developers.google.com/youtube/v3/getting-started
- **Custom Search Docs**: https://developers.google.com/custom-search/v1/overview
- **HomeView Docs**: See `docs/API_REFERENCE.md`

---

**Last Updated**: December 2025
