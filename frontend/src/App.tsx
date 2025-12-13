import React, { useState } from 'react';
import { HomePage } from './pages/HomePage';
import { PathSelectionPage, UserPath } from './pages/PathSelectionPage';
import { AnalysisPage } from './pages/AnalysisPage';
import { TransformationPage } from './pages/TransformationPage';
import { DIYGuidePage, type TransformationData } from './pages/DIYGuidePage';
import { PlumbingChatPage } from './pages/PlumbingChatPage';
import { FloatingChatButton } from './components/shared/FloatingChatButton';
import type { AnalysisResponse, UploadedImage } from './types';
import './index.css';

type PageType = 'home' | 'pathSelection' | 'analysis' | 'transformation' | 'diyGuide';

function App() {
  const [currentPage, setCurrentPage] = useState<PageType>('home');
  const [selectedPath, setSelectedPath] = useState<UserPath | null>(null);
  const [imageData, setImageData] = useState<UploadedImage | null>(null);
  const [transformationData, setTransformationData] = useState<TransformationData | null>(null);
  const [showPlumbingChat, setShowPlumbingChat] = useState(false);

  const handleImageUpload = (image: UploadedImage) => {
    setImageData(image);
    setCurrentPage('pathSelection');
  };

  const handlePathSelect = async (path: UserPath) => {
    setSelectedPath(path);
    
    if (path === 'analyze' && imageData) {
      // Trigger analysis
      setCurrentPage('analysis');
      // Analysis will be triggered by AnalysisPage
    } else if (path === 'transform' && imageData) {
      setCurrentPage('transformation');
    }
  };

  const handleAnalysisComplete = (data: AnalysisResponse) => {
    // Analysis complete - data stored in AnalysisPage state
    console.log('Analysis complete:', data.analysis_id);
  };

  const handleBackToHome = () => {
    setCurrentPage('home');
    setSelectedPath(null);
    setImageData(null);
    setTransformationData(null);
  };

  const handleBackToPathSelection = () => {
    setCurrentPage('pathSelection');
  };

  // NEW: Handle navigation from TransformationPage to DIYGuidePage
  const handleGetDIYGuide = (data: TransformationData) => {
    setTransformationData(data);
    setCurrentPage('diyGuide');
  };

  return (
    <>
      {currentPage === 'home' && (
        <HomePage 
          onImageUpload={handleImageUpload}
          onDIYClick={() => setCurrentPage('diyGuide')}
        />
      )}

      {currentPage === 'pathSelection' && imageData && (
        <PathSelectionPage
          imagePreview={imageData.preview}
          onPathSelect={handlePathSelect}
        />
      )}

      {currentPage === 'analysis' && imageData && (
        <AnalysisPage
          imageFile={imageData.file}
          imagePreview={imageData.preview}
          onBack={handleBackToHome}
          onAnalysisComplete={handleAnalysisComplete}
        />
      )}

      {currentPage === 'transformation' && imageData && (
        <TransformationPage
          originalImage={imageData.preview}
          imageFile={imageData.file}
          onBack={handleBackToPathSelection}
          onGetDIYGuide={handleGetDIYGuide}
        />
      )}

      {currentPage === 'diyGuide' && (
        <DIYGuidePage
          onBack={() => {
            setCurrentPage('home');
            setTransformationData(null);
          }}
          transformationData={transformationData || undefined}
        />
      )}

      {/* Floating Chat Button - Always accessible */}
      <FloatingChatButton onClick={() => setShowPlumbingChat(true)} />

      {/* Plumbing Chat Modal */}
      {showPlumbingChat && (
        <PlumbingChatPage onClose={() => setShowPlumbingChat(false)} />
      )}
    </>
  );
}

export default App;
