# 🚀 Next Steps - Authentication Testing & Integration

**Date**: December 29, 2024  
**Status**: Ready for Testing

---

## ✅ What's Complete

### Backend
- ✅ Auth router registered in `backend/api/main.py`
- ✅ JWT authentication with bcrypt password hashing
- ✅ User model with profile fields (name, email, phone)
- ✅ $5 free credits for new users
- ✅ Endpoints: `/api/auth/signup`, `/api/auth/login`, `/api/auth/me`

### Frontend
- ✅ ProtectedRoute component created
- ✅ All dashboard routes wrapped with authentication
- ✅ Login page with redirect to original page
- ✅ Signup page with auto-login after registration

---

## 🧪 Step 1: Test Backend Authentication

### Start Backend Server
```bash
cd backend
python -m uvicorn api.main:app --reload --port 8000
```

### Verify Server is Running
Open browser: http://localhost:8000/api/docs

You should see:
- ✅ Swagger UI with all API endpoints
- ✅ `/api/auth/signup` endpoint
- ✅ `/api/auth/login` endpoint
- ✅ `/api/auth/me` endpoint

### Run Automated Tests
```bash
# Install requests if needed
pip install requests

# Run test script
python test_auth.py
```

Expected output:
```
🧪 Testing Signup...
Status: 200
✅ Signup successful!

🧪 Testing Login...
Status: 200
✅ Login successful!

🧪 Testing Get User Info...
Status: 200
✅ Get user info successful!
```

---

## 🎨 Step 2: Test Frontend Authentication

### Start Frontend Server
```bash
cd frontend
npm run dev
```

### Test Signup Flow
1. Visit: http://localhost:3000/signup
2. Fill in form:
   - Full Name: "Test User"
   - Email: "test2@example.com"
   - Phone: "555-5678"
   - Password: "test123"
   - Confirm Password: "test123"
3. Click "Create Account"
4. ✅ Should auto-login and redirect to `/dashboard/chat`

### Test Login Flow
1. Visit: http://localhost:3000/login
2. Enter credentials:
   - Email: "test2@example.com"
   - Password: "test123"
3. Click "Sign In"
4. ✅ Should redirect to `/dashboard/chat`

### Test Protected Routes
1. Open browser in **incognito/private mode**
2. Visit: http://localhost:3000/dashboard/gallery
3. ✅ Should redirect to `/login`
4. After login, ✅ should return to `/dashboard/gallery`

### Test Logout
1. In dashboard, look for logout button (may need to add to UI)
2. Click logout
3. ✅ Should clear localStorage
4. Visiting `/dashboard/*` ✅ should redirect to `/login`

---

## 🔧 Step 3: Add Logout Button to Dashboard

Currently, there's no visible logout button. Let's add one!

### Option A: Add to Navigation Bar
Find the main navigation component and add:
```tsx
import { useAuth } from '../contexts/AuthContext';

const Navigation = () => {
  const { user, logout } = useAuth();
  
  return (
    <nav>
      {/* existing nav items */}
      <button onClick={logout}>
        Logout ({user?.email})
      </button>
    </nav>
  );
};
```

### Option B: Add User Menu Dropdown
Create a user menu in the top-right corner with:
- User email
- Account settings
- Logout button

---

## 📊 Step 4: Add User Profile Display

Show user info in the dashboard:

```tsx
import { useAuth } from '../contexts/AuthContext';

const Dashboard = () => {
  const { user } = useAuth();
  
  return (
    <div>
      <h1>Welcome, {user?.full_name}!</h1>
      <p>Credits: ${user?.usage_limit - user?.total_spent}</p>
    </div>
  );
};
```

---

## 🔐 Step 5: Protect API Calls

Update API calls to include auth token:

```typescript
// In your API utility file
export async function apiCall(endpoint: string, options: RequestInit = {}) {
  const token = localStorage.getItem('token');
  
  const headers = {
    'Content-Type': 'application/json',
    ...(token && { 'Authorization': `Bearer ${token}` }),
    ...options.headers
  };
  
  const response = await fetch(`${API_URL}${endpoint}`, {
    ...options,
    headers
  });
  
  if (response.status === 401) {
    // Token expired or invalid
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    window.location.href = '/login';
  }
  
  return response;
}
```

---

## 📝 Step 6: Update Backend Protected Endpoints

Add authentication to endpoints that need it:

```python
from api.auth_router import get_current_user
from models.user import User

@router.post("/api/v1/chat")
async def chat(
    message: str,
    current_user: User = Depends(get_current_user)  # ← Add this
):
    # Now you have access to current_user
    # Track usage, check limits, etc.
    pass
```

---

## 🎯 Priority Next Steps

### High Priority (Do Now)
1. ✅ Test backend authentication endpoints
2. ✅ Test frontend signup/login flows
3. ✅ Test protected routes redirect
4. ⏳ Add logout button to dashboard UI
5. ⏳ Add user profile display

### Medium Priority (This Week)
6. ⏳ Protect API endpoints with authentication
7. ⏳ Add usage tracking (deduct credits on API calls)
8. ⏳ Add error handling for expired tokens
9. ⏳ Add "Remember Me" checkbox
10. ⏳ Add password strength indicator

### Low Priority (Later)
11. ⏳ Email verification
12. ⏳ Password reset flow
13. ⏳ Social login (Google, Facebook)
14. ⏳ Two-factor authentication
15. ⏳ Account settings page

---

## 🐛 Troubleshooting

### Backend won't start
```bash
# Check Python version
python --version  # Should be 3.11+

# Install dependencies
cd backend
pip install -r requirements.txt

# Check for errors
python -m uvicorn api.main:app --reload --port 8000
```

### Frontend won't connect to backend
- Check CORS settings in `backend/api/main.py`
- Verify `VITE_API_URL` in `frontend/.env`
- Check browser console for errors

### Authentication not working
- Clear localStorage: `localStorage.clear()`
- Check token in browser DevTools → Application → Local Storage
- Verify JWT_SECRET_KEY in backend `.env`

---

## ✅ Success Criteria

You'll know authentication is working when:
- ✅ Users can sign up and auto-login
- ✅ Users can login with email/password
- ✅ Protected routes redirect to login
- ✅ After login, users return to original page
- ✅ Logout clears session and redirects to login
- ✅ API calls include auth token
- ✅ Backend validates tokens on protected endpoints

---

**Ready to test!** Start with Step 1 and work through each step.

