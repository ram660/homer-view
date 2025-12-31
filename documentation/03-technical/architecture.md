# Technical Architecture

**Last Updated**: December 28, 2024  
**Status**: Validation Phase - Simple Stack  
**Philosophy**: Start simple, add complexity as needed

---

## 🏗️ Current Architecture (Phase 1)

### High-Level Overview

```
┌─────────────┐
│   Browser   │
│  (React)    │
└──────┬──────┘
       │ HTTPS
       ↓
┌─────────────┐
│  FastAPI    │
│  Backend    │
└──────┬──────┘
       │
       ├─→ Gemini API (Chat & Analysis)
       ├─→ Nano Banana API (Images)
       ├─→ Google Search API (Grounding)
       └─→ SQLite/PostgreSQL (Data)
```

---

### Backend Architecture

```python
backend/
├── api/
│   ├── auth.py              # Authentication endpoints
│   ├── chat.py              # Chat endpoints
│   ├── workflows.py         # Workflow endpoints
│   └── images.py            # Image generation endpoints
│
├── services/
│   ├── gemini_service.py    # Gemini API integration
│   ├── image_service.py     # Nano Banana integration
│   ├── search_service.py    # Google Search integration
│   └── auth_service.py      # User management
│
├── models/
│   ├── user.py              # User model
│   ├── conversation.py      # Conversation model
│   └── project.py           # Project model
│
├── database/
│   └── db.py                # Database connection
│
└── config.py                # Configuration
```

---

### Frontend Architecture

```typescript
frontend/src/
├── pages/
│   ├── HomePage.tsx         # Marketing homepage
│   ├── SignUpPage.tsx       # User registration
│   ├── LoginPage.tsx        # User login
│   └── dashboard/
│       ├── ChatStudioPage.tsx
│       ├── DesignStudioPage.tsx
│       ├── WorkflowsPage.tsx
│       └── GalleryPage.tsx
│
├── components/
│   ├── ui/                  # Reusable UI components
│   │   ├── Button.tsx
│   │   ├── Card.tsx
│   │   ├── Badge.tsx
│   │   └── ...
│   └── workflows/           # Workflow-specific components
│       ├── MaterialCalculator.tsx
│       ├── CostEstimator.tsx
│       └── ...
│
├── services/
│   └── api.ts               # API client
│
└── utils/
    └── auth.ts              # Auth utilities
```

---

### Data Flow

#### 1. User Authentication

```
User enters credentials
    ↓
Frontend → POST /api/auth/login
    ↓
Backend validates credentials
    ↓
Backend generates JWT token
    ↓
Frontend stores token in localStorage
    ↓
Frontend includes token in all subsequent requests
```

---

#### 2. Chat Interaction

```
User sends message
    ↓
Frontend → POST /api/chat
    ↓
Backend → Gemini API
    ↓
Gemini processes with context
    ↓
Gemini returns response
    ↓
Backend saves to database
    ↓
Backend returns to frontend
    ↓
Frontend displays response
```

---

#### 3. Image Generation

```
User requests design visualization
    ↓
Frontend → POST /api/images/generate
    ↓
Backend → Nano Banana API
    ↓
Nano Banana generates image
    ↓
Backend saves image URL
    ↓
Backend returns to frontend
    ↓
Frontend displays image
```

---

### Database Schema

#### Users Table

```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone TEXT,
    password_hash TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### Conversations Table

```sql
CREATE TABLE conversations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

#### Messages Table

```sql
CREATE TABLE messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id INTEGER NOT NULL,
    role TEXT NOT NULL,  -- 'user' or 'assistant'
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (conversation_id) REFERENCES conversations(id)
);
```

#### Projects Table

```sql
CREATE TABLE projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    type TEXT,  -- 'kitchen', 'bathroom', etc.
    data JSON,  -- Project-specific data
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

---

### API Integration

#### Gemini 2.5 Flash

```python
import google.generativeai as genai

# Configure
genai.configure(api_key=GEMINI_API_KEY)

# Create model
model = genai.GenerativeModel('gemini-2.5-flash')

# Generate response
response = model.generate_content(
    prompt,
    generation_config={
        'temperature': 0.7,
        'top_p': 0.95,
        'max_output_tokens': 8192,
    }
)
```

#### Nano Banana

```python
import requests

# Generate image
response = requests.post(
    'https://api.nanobanana.com/generate',
    headers={'Authorization': f'Bearer {NANO_BANANA_API_KEY}'},
    json={
        'prompt': prompt,
        'style': 'photorealistic',
        'aspect_ratio': '16:9',
    }
)

image_url = response.json()['image_url']
```

#### Google Search

```python
from googleapiclient.discovery import build

# Create service
service = build('customsearch', 'v1', developerKey=GOOGLE_API_KEY)

# Search
results = service.cse().list(
    q=query,
    cx=SEARCH_ENGINE_ID,
    num=10
).execute()
```

---

### Security

#### Authentication

- JWT tokens with 24-hour expiration
- Bcrypt password hashing (12 rounds)
- HTTPS only in production
- CORS configured for frontend domain

#### Data Protection

- User passwords never stored in plain text
- API keys stored in environment variables
- Database credentials not in code
- Input validation on all endpoints

#### Rate Limiting

- 100 requests per minute per user
- 1000 requests per hour per user
- Prevents abuse and controls costs

---

### Deployment

#### Current (Simple)

```
Docker Container
├── FastAPI backend
├── SQLite database
└── Nginx reverse proxy
```

#### Environment Variables

```bash
# API Keys
GEMINI_API_KEY=...
NANO_BANANA_API_KEY=...
GOOGLE_API_KEY=...
GOOGLE_SEARCH_ENGINE_ID=...

# Database
DATABASE_URL=sqlite:///homerview_ai.db

# Auth
JWT_SECRET_KEY=...
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# CORS
FRONTEND_URL=http://localhost:5173
```

---

## 🔮 Future Architecture (Phase 4)

### GCP Microservices

```
Cloud Load Balancer
    ↓
API Gateway (Cloud Run)
    ↓
┌────────────────────────────────────┐
│  Microservices (Cloud Run)         │
├────────────────────────────────────┤
│ • Auth Service                     │
│ • AI Orchestration Service         │
│ • Floor Plan Service (SAM2)        │
│ • Design Service (Nano Banana)     │
│ • Cost Service (Gemini + Search)   │
│ • Material Service                 │
│ • Code Service (Building codes)    │
└────────────────────────────────────┘
    ↓
┌────────────────────────────────────┐
│  Data Layer                        │
├────────────────────────────────────┤
│ • Cloud SQL (PostgreSQL)           │
│ • Cloud Storage (Images)           │
│ • Firestore (Real-time)            │
│ • BigQuery (Analytics)             │
└────────────────────────────────────┘
    ↓
┌────────────────────────────────────┐
│  AI/ML Layer                       │
├────────────────────────────────────┤
│ • Vertex AI (Model hosting)        │
│ • Custom model endpoints           │
│ • Model monitoring                 │
└────────────────────────────────────┘
```

---

**Next**: See [ai-models.md](./ai-models.md) for AI model details
