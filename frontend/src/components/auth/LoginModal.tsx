/**
 * Login/Signup Modal
 * Simple authentication modal with tabs
 */
import React, { useState } from 'react';
import { login, signup } from '../../lib/auth';

interface LoginModalProps {
  onClose: () => void;
  onSuccess: () => void;
}

export const LoginModal: React.FC<LoginModalProps> = ({ onClose, onSuccess }) => {
  const [mode, setMode] = useState<'login' | 'signup'>('login');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      if (mode === 'signup') {
        await signup(email, password);
        // Switch to login after successful signup
        setMode('login');
        setPassword('');
        setError('Account created! Please login.');
      } else {
        await login(email, password);
        onSuccess();
        onClose();
      }
    } catch (err: any) {
      setError(err.message || 'Authentication failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      {/* Backdrop */}
      <div className="modal-backdrop" onClick={onClose} />
      
      {/* Modal */}
      <div className="auth-modal">
        <button className="modal-close" onClick={onClose}>×</button>
        
        <h2 className="modal-title">
          {mode === 'login' ? 'Welcome Back!' : 'Create Account'}
        </h2>
        
        <p className="modal-subtitle">
          {mode === 'login' 
            ? 'Login to generate your DIY guides' 
            : 'Get started with $5 free credits'}
        </p>

        {/* Tab Switcher */}
        <div className="auth-tabs">
          <button
            className={`auth-tab ${mode === 'login' ? 'active' : ''}`}
            onClick={() => {
              setMode('login');
              setError('');
            }}
          >
            Login
          </button>
          <button
            className={`auth-tab ${mode === 'signup' ? 'active' : ''}`}
            onClick={() => {
              setMode('signup');
              setError('');
            }}
          >
            Sign Up
          </button>
        </div>

        <form onSubmit={handleSubmit} className="auth-form">
          <div className="form-group">
            <label htmlFor="email">Email</label>
            <input
              type="email"
              id="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="your@email.com"
              required
              autoComplete="email"
            />
          </div>

          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              type="password"
              id="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              required
              minLength={6}
              autoComplete={mode === 'login' ? 'current-password' : 'new-password'}
            />
            {mode === 'signup' && (
              <small>Minimum 6 characters</small>
            )}
          </div>

          {error && (
            <div className={`auth-message ${error.includes('created') ? 'success' : 'error'}`}>
              {error}
            </div>
          )}

          <button
            type="submit"
            className="auth-submit"
            disabled={loading}
          >
            {loading ? 'Processing...' : mode === 'login' ? 'Login' : 'Create Account'}
          </button>
        </form>

        {mode === 'signup' && (
          <div className="auth-benefits">
            <p><strong>✨ What you get:</strong></p>
            <ul>
              <li>$5 in free credits</li>
              <li>~500 DIY guide generations</li>
              <li>AI-powered transformations</li>
              <li>Progress visualizations</li>
            </ul>
          </div>
        )}
      </div>

      <style>{`
        .modal-backdrop {
          position: fixed;
          top: 0;
          left: 0;
          right: 0;
          bottom: 0;
          background: rgba(0, 0, 0, 0.7);
          backdrop-filter: blur(4px);
          z-index: 999;
        }

        .auth-modal {
          position: fixed;
          top: 50%;
          left: 50%;
          transform: translate(-50%, -50%);
          background: white;
          border-radius: 16px;
          padding: 2rem;
          width: 90%;
          max-width: 450px;
          box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
          z-index: 1000;
          animation: slideUp 0.3s ease;
        }

        @keyframes slideUp {
          from {
            opacity: 0;
            transform: translate(-50%, -45%);
          }
          to {
            opacity: 1;
            transform: translate(-50%, -50%);
          }
        }

        .modal-close {
          position: absolute;
          top: 1rem;
          right: 1rem;
          background: none;
          border: none;
          font-size: 2rem;
          line-height: 1;
          cursor: pointer;
          color: #666;
          transition: color 0.2s;
        }

        .modal-close:hover {
          color: #000;
        }

        .modal-title {
          font-size: 1.75rem;
          margin-bottom: 0.5rem;
          color: #2d3748;
        }

        .modal-subtitle {
          color: #718096;
          margin-bottom: 1.5rem;
        }

        .auth-tabs {
          display: flex;
          gap: 0.5rem;
          margin-bottom: 1.5rem;
          background: #f7fafc;
          padding: 4px;
          border-radius: 8px;
        }

        .auth-tab {
          flex: 1;
          padding: 0.75rem;
          border: none;
          background: transparent;
          border-radius: 6px;
          cursor: pointer;
          font-weight: 500;
          transition: all 0.2s;
          color: #4a5568;
        }

        .auth-tab.active {
          background: white;
          color: #667eea;
          box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        }

        .auth-form {
          display: flex;
          flex-direction: column;
          gap: 1rem;
        }

        .form-group {
          display: flex;
          flex-direction: column;
          gap: 0.5rem;
        }

        .form-group label {
          font-weight: 500;
          color: #2d3748;
          font-size: 0.875rem;
        }

        .form-group input {
          padding: 0.75rem;
          border: 2px solid #e2e8f0;
          border-radius: 8px;
          font-size: 1rem;
          transition: border-color 0.2s;
        }

        .form-group input:focus {
          outline: none;
          border-color: #667eea;
        }

        .form-group small {
          color: #718096;
          font-size: 0.75rem;
        }

        .auth-message {
          padding: 0.75rem;
          border-radius: 6px;
          font-size: 0.875rem;
        }

        .auth-message.error {
          background: #fed7d7;
          color: #c53030;
        }

        .auth-message.success {
          background: #c6f6d5;
          color: #2f855a;
        }

        .auth-submit {
          padding: 0.875rem;
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          color: white;
          border: none;
          border-radius: 8px;
          font-size: 1rem;
          font-weight: 600;
          cursor: pointer;
          transition: transform 0.2s, box-shadow 0.2s;
        }

        .auth-submit:hover:not(:disabled) {
          transform: translateY(-2px);
          box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
        }

        .auth-submit:disabled {
          opacity: 0.6;
          cursor: not-allowed;
        }

        .auth-benefits {
          margin-top: 1.5rem;
          padding: 1rem;
          background: #f7fafc;
          border-radius: 8px;
          border-left: 4px solid #667eea;
        }

        .auth-benefits p {
          margin: 0 0 0.5rem 0;
          color: #2d3748;
        }

        .auth-benefits ul {
          margin: 0;
          padding-left: 1.5rem;
          color: #4a5568;
        }

        .auth-benefits li {
          margin-bottom: 0.25rem;
        }
      `}</style>
    </>
  );
};
