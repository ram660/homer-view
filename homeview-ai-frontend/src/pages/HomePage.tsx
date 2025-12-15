import React, { useState, useCallback } from 'react';
import { Upload, Home, Sparkles, Wrench, DollarSign, ArrowRight } from 'lucide-react';
import DIYGuidePage from './DIYGuidePage';

type UploadedImage = {
  file: File;
  preview: string;
};

export default function HomePage() {
  const [currentView, setCurrentView] = useState<'home' | 'diy'>('home');
  const [uploadedImage, setUploadedImage] = useState<UploadedImage | null>(null);

  const handleFileChange = useCallback((event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    if (file.size > 10 * 1024 * 1024) {
      alert('File size must be less than 10MB');
      return;
    }

    const preview = URL.createObjectURL(file);
    setUploadedImage({ file, preview });
  }, []);

  const handleDrop = useCallback((event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault();
    const file = event.dataTransfer.files[0];
    if (!file) return;

    if (!file.type.startsWith('image/')) {
      alert('Please upload an image file');
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      alert('File size must be less than 10MB');
      return;
    }

    const preview = URL.createObjectURL(file);
    setUploadedImage({ file, preview });
  }, []);

  const handleDragOver = (event: React.DragEvent<HTMLDivElement>) => {
    event.preventDefault();
  };

  const handleContinue = () => {
    // TODO: Navigate to path selection or directly to features
    console.log('Continue with image:', uploadedImage);
  };

  if (currentView === 'diy') {
    return <DIYGuidePage />;
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-indigo-500/10 via-purple-500/10 to-pink-500/10">
      {/* Header */}
      <div className="bg-white/80 backdrop-blur-md border-b border-white/20">
        <div className="max-w-7xl mx-auto px-4 py-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-purple-600 rounded-xl flex items-center justify-center">
                <Home className="w-6 h-6 text-white" />
              </div>
              <h1 className="text-2xl font-bold bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent">
                HomeView AI
              </h1>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-5xl mx-auto px-4 py-16 sm:px-6 lg:px-8">
        {/* Hero Section */}
        <div className="text-center mb-16 animate-fade-in">
          <h2 className="text-5xl md:text-6xl font-bold text-gray-900 mb-6">
            AI-Powered Home
            <span className="block bg-gradient-to-r from-blue-600 to-purple-600 bg-clip-text text-transparent mt-2">
              Intelligence
            </span>
          </h2>
          <p className="text-xl md:text-2xl text-gray-600 max-w-3xl mx-auto">
            Transform your space, analyze damage, get cost estimates - all powered by Google's latest AI
          </p>
        </div>

        {/* DIY Guide CTA */}
        <button
          onClick={() => setCurrentView('diy')}
          className="w-full mb-12 bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700 text-white font-bold py-6 px-8 rounded-2xl shadow-2xl hover:shadow-3xl transition-all duration-300 transform hover:scale-105 group"
        >
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <div className="w-14 h-14 bg-white/20 rounded-xl flex items-center justify-center backdrop-blur">
                <Wrench className="w-7 h-7" />
              </div>
              <div className="text-left">
                <div className="text-2xl font-bold flex items-center gap-2">
                  DIY Guide Generator
                  <span className="text-xs bg-yellow-400 text-gray-900 px-2 py-1 rounded-full font-bold">NEW!</span>
                </div>
                <div className="text-sm opacity-90 mt-1">
                   Multi-image support • Real-time AI guidance • Step-by-step instructions
                </div>
              </div>
            </div>
            <ArrowRight className="w-6 h-6 group-hover:translate-x-2 transition-transform" />
          </div>
        </button>

        {/* Image Upload Section */}
        {!uploadedImage ? (
          <div
            className="border-3 border-dashed border-gray-300 rounded-3xl p-16 text-center hover:border-blue-500 hover:bg-blue-50/50 transition-all duration-300 cursor-pointer bg-white shadow-lg group"
            onDrop={handleDrop}
            onDragOver={handleDragOver}
            onClick={() => document.getElementById('file-upload')?.click()}
          >
            <div className="flex flex-col items-center gap-6">
              <div className="w-24 h-24 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full flex items-center justify-center group-hover:scale-110 transition-transform shadow-xl">
                <Upload className="w-12 h-12 text-white" />
              </div>
              <div>
                <p className="text-2xl font-bold text-gray-900 mb-2">Upload Home Image</p>
                <p className="text-lg text-gray-600">
                  Drag and drop or click to browse
                </p>
                <p className="text-sm text-gray-400 mt-3">
                  Max 10MB • PNG, JPG, WEBP supported
                </p>
              </div>
            </div>
            <input
              id="file-upload"
              type="file"
              accept="image/*"
              onChange={handleFileChange}
              className="hidden"
            />
          </div>
        ) : (
          <div className="space-y-6 animate-slide-up">
            {/* Image Preview */}
            <div className="bg-white rounded-3xl shadow-2xl overflow-hidden border-4 border-blue-200">
              <img
                src={uploadedImage.preview}
                alt="Uploaded"
                className="w-full h-auto max-h-[500px] object-contain mx-auto"
              />
            </div>

            {/* Actions */}
            <div className="flex gap-4">
              <button
                onClick={() => {
                  URL.revokeObjectURL(uploadedImage.preview);
                  setUploadedImage(null);
                }}
                className="flex-1 bg-white hover:bg-gray-50 text-gray-700 font-semibold py-4 px-6 rounded-xl border-2 border-gray-300 transition-all shadow-lg hover:shadow-xl"
              >
                Change Image
              </button>
              <button
                onClick={handleContinue}
                className="flex-1 bg-gradient-to-r from-blue-500 to-purple-600 hover:from-blue-600 hover:to-purple-700 text-white font-bold py-4 px-6 rounded-xl transition-all shadow-lg hover:shadow-2xl flex items-center justify-center gap-2 group"
              >
                <span>Continue</span>
                <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" />
              </button>
            </div>
          </div>
        )}

        {/* Feature Cards */}
        <div className="mt-20 grid md:grid-cols-3 gap-8">
          <div className="bg-white rounded-2xl p-8 shadow-xl hover:shadow-2xl transition-all duration-300 hover:-translate-y-2 group cursor-pointer">
            <div className="w-16 h-16 bg-gradient-to-br from-red-500 to-orange-500 rounded-2xl flex items-center justify-center mx-auto mb-4 group-hover:scale-110 transition-transform">
              <Sparkles className="w-8 h-8 text-white" />
            </div>
            <h3 className="text-xl font-bold text-gray-900 mb-3 text-center">Damage Detection</h3>
            <p className="text-gray-600 text-center">
              AI-powered analysis identifies issues with 95%+ accuracy
            </p>
          </div>

          <div className="bg-white rounded-2xl p-8 shadow-xl hover:shadow-2xl transition-all duration-300 hover:-translate-y-2 group cursor-pointer">
            <div className="w-16 h-16 bg-gradient-to-br from-green-500 to-emerald-500 rounded-2xl flex items-center justify-center mx-auto mb-4 group-hover:scale-110 transition-transform">
              <Home className="w-8 h-8 text-white" />
            </div>
            <h3 className="text-xl font-bold text-gray-900 mb-3 text-center">Room Transformation</h3>
            <p className="text-gray-600 text-center">
              Visualize your dream space with AI-powered design
            </p>
          </div>

          <div className="bg-white rounded-2xl p-8 shadow-xl hover:shadow-2xl transition-all duration-300 hover:-translate-y-2 group cursor-pointer">
            <div className="w-16 h-16 bg-gradient-to-br from-blue-500 to-indigo-500 rounded-2xl flex items-center justify-center mx-auto mb-4 group-hover:scale-110 transition-transform">
              <DollarSign className="w-8 h-8 text-white" />
            </div>
            <h3 className="text-xl font-bold text-gray-900 mb-3 text-center">Cost Estimates</h3>
            <p className="text-gray-600 text-center">
              Get detailed pricing and contractor matches instantly
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
