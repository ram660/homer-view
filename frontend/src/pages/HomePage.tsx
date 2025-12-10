import React, { useState } from 'react';
import { Home, ArrowRight, LogOut, User as UserIcon } from 'lucide-react';
import { ImageUpload } from '../components/shared/ImageUpload';
import { Button } from '../components/shared/Button';
import { LoginModal } from '../components/auth/LoginModal';
import { useAuth } from '../contexts/AuthContext';
import type { UploadedImage } from '../types';

interface HomePageProps {
  onImageUpload: (image: UploadedImage) => void;
  onDIYClick?: () => void;
}

export const HomePage: React.FC<HomePageProps> = ({ onImageUpload, onDIYClick }) => {
  const [image, setImage] = useState<UploadedImage | null>(null);
  const [showLogin, setShowLogin] = useState(false);
  const { user, isAuthenticated, logout } = useAuth();

  const handleContinue = () => {
    if (image) {
      onImageUpload(image);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 via-white to-gray-50">
      {/* Header */}
      <div className="bg-white/80 backdrop-blur-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 py-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Home className="w-8 h-8 text-primary-500" />
              <h1 className="text-2xl font-bold text-gray-900">HomeView AI</h1>
            </div>
            
            {/* Auth UI */}
            <div className="flex items-center gap-4">
              {isAuthenticated && user ? (
                <>
                  <div className="text-sm text-right hidden sm:block">
                    <div className="font-medium text-gray-900">{user.email}</div>
                    <div className="text-gray-600">
                      ${user.remaining.toFixed(2)} / ${user.usage_limit.toFixed(2)} remaining
                    </div>
                  </div>
                  <button
                    onClick={logout}
                    className="flex items-center gap-2 px-4 py-2 text-gray-700 hover:text-gray-900 hover:bg-gray-100 rounded-lg transition-colors"
                    title="Logout"
                  >
                    <LogOut className="w-5 h-5" />
                    <span className="hidden sm:inline">Logout</span>
                  </button>
                </>
              ) : (
                <button
                  onClick={() => setShowLogin(true)}
                  className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700 text-white rounded-lg font-medium transition-all shadow-sm hover:shadow"
                >
                  <UserIcon className="w-5 h-5" />
                  Login
                </button>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-4xl mx-auto px-4 py-12 sm:px-6 lg:px-8">
        <div className="text-center mb-12">
          <h2 className="text-4xl font-bold text-gray-900 mb-4">
            AI-Powered Home Intelligence
          </h2>
          <p className="text-xl text-gray-600">
            Transform your space or analyze it in detail - your choice
          </p>
        </div>

        {/* NEW: DIY Guide Generator Button */}
        {onDIYClick && (
          <div className="mb-8">
            <button
              onClick={onDIYClick}
              className="w-full bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700 text-white font-semibold py-4 px-6 rounded-xl shadow-lg hover:shadow-xl transition-all duration-200 flex items-center justify-center gap-3 group"
            >
              <span className="text-2xl">🛠️</span>
              <div className="text-left">
                <div className="text-lg font-bold">DIY Guide Generator (NEW!)</div>
                <div className="text-sm opacity-90">Multi-image support • Real-time AI guidance • Interactive tools</div>
              </div>
              <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
            </button>
          </div>
        )}

        {!image ? (
          <ImageUpload onImageUpload={setImage} />
        ) : (
          <div className="space-y-6">
            {/* Image Preview */}
            <div className="bg-white rounded-lg shadow-soft overflow-hidden">
              <img
                src={image.preview}
                alt="Uploaded"
                className="w-full h-auto max-h-96 object-contain mx-auto"
              />
            </div>

            {/* Actions */}
            <div className="flex gap-4">
              <Button
                variant="outline"
                size="lg"
                onClick={() => setImage(null)}
                className="flex-1"
              >
                Change Image
              </Button>
              <Button
                variant="primary"
                size="lg"
                onClick={handleContinue}
                className="flex-1"
              >
                <ArrowRight className="w-5 h-5 mr-2" />
                Continue
              </Button>
            </div>
          </div>
        )}

        {/* Features */}
        <div className="mt-16 grid md:grid-cols-3 gap-8">
          <div className="text-center">
            <div className="w-12 h-12 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-3">
              <Home className="w-6 h-6 text-primary-600" />
            </div>
            <h3 className="font-semibold text-gray-900 mb-2">Damage Detection</h3>
            <p className="text-sm text-gray-600">
              AI-powered damage analysis with 95%+ accuracy
            </p>
          </div>
          <div className="text-center">
            <div className="w-12 h-12 bg-success-100 rounded-full flex items-center justify-center mx-auto mb-3">
              <Home className="w-6 h-6 text-success-600" />
            </div>
            <h3 className="font-semibold text-gray-900 mb-2">Room Transformation</h3>
            <p className="text-sm text-gray-600">
              Visualize your dream space with AI design
            </p>
          </div>
          <div className="text-center">
            <div className="w-12 h-12 bg-warning-100 rounded-full flex items-center justify-center mx-auto mb-3">
              <Home className="w-6 h-6 text-warning-600" />
            </div>
            <h3 className="font-semibold text-gray-900 mb-2">Cost Estimates</h3>
            <p className="text-sm text-gray-600">
              Get detailed pricing and contractor matches
            </p>
          </div>
        </div>
      </div>
      
      {/* Login Modal */}
      {showLogin && !isAuthenticated && (
        <LoginModal
          onClose={() => setShowLogin(false)}
          onSuccess={() => {
            setShowLogin(false);
            // Refresh page or show success message
          }}
        />
      )}
    </div>
  );
};
