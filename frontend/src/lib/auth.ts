/**
 * Authentication Library
 * Simple JWT-based auth with localStorage
 */

const API_URL = (import.meta as any).env?.VITE_API_URL || 'http://localhost:8000';

export interface User {
  email: string;
  total_spent: number;
  usage_limit: number;
  remaining: number;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

/**
 * Sign up a new user
 */
export async function signup(
  email: string,
  password: string,
  fullName: string,
  phoneNumber?: string
): Promise<{ message: string }> {
  const response = await fetch(`${API_URL}/api/auth/signup`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      email,
      password,
      full_name: fullName,
      phone_number: phoneNumber
    })
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Signup failed');
  }

  return response.json();
}

/**
 * Login and receive JWT token
 */
export async function login(email: string, password: string): Promise<AuthResponse> {
  const response = await fetch(`${API_URL}/api/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password })
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail || 'Login failed');
  }

  const data: AuthResponse = await response.json();

  // Store token and user in localStorage
  localStorage.setItem('token', data.access_token);
  localStorage.setItem('user', JSON.stringify(data.user));

  return data;
}

/**
 * Logout (clear local storage)
 */
export function logout(): void {
  localStorage.removeItem('token');
  localStorage.removeItem('user');
}

/**
 * Get current token
 */
export function getToken(): string | null {
  return localStorage.getItem('token');
}

/**
 * Get current user from localStorage
 */
export function getUser(): User | null {
  const userStr = localStorage.getItem('user');
  if (!userStr) return null;

  try {
    return JSON.parse(userStr);
  } catch {
    return null;
  }
}

/**
 * Check if user is authenticated
 */
export function isAuthenticated(): boolean {
  return !!getToken();
}

/**
 * Fetch current user info from server (refresh user data)
 */
export async function fetchCurrentUser(): Promise<User> {
  const token = getToken();
  if (!token) {
    throw new Error('Not authenticated');
  }

  const response = await fetch(`${API_URL}/api/auth/me`, {
    headers: {
      'Authorization': `Bearer ${token}`
    }
  });

  if (!response.ok) {
    if (response.status === 401) {
      logout(); // Token expired
      throw new Error('Session expired. Please login again.');
    }
    throw new Error('Failed to fetch user info');
  }

  const user: User = await response.json();

  // Update localStorage
  localStorage.setItem('user', JSON.stringify(user));

  return user;
}

/**
 * Authenticated fetch - adds Authorization header
 */
export async function authFetch(url: string, options: RequestInit = {}): Promise<Response> {
  const token = getToken();

  if (!token) {
    throw new Error('Not authenticated');
  }

  return fetch(url, {
    ...options,
    headers: {
      ...options.headers,
      'Authorization': `Bearer ${token}`
    }
  });
}
