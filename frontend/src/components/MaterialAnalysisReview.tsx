import React, { useState } from 'react';
import { motion } from 'framer-motion';

interface RoomAnalysis {
  room_dimensions?: {
    length_ft: number;
    width_ft: number;
    height_ft: number;
  };
  areas?: {
    floor_sqft: number;
    wall_total_sqft: number;
    ceiling_sqft: number;
  };
  confidence_score?: number;
}

interface AnalysisData {
  room_analysis: RoomAnalysis;
  project_description: string;
  room_name: string;
  num_images: number;
}

interface MaterialAnalysisReviewProps {
  analysisData: AnalysisData;
  onApprove: (editedAnalysis: AnalysisData) => void;
  onCancel: () => void;
}

export default function MaterialAnalysisReview({ 
  analysisData, 
  onApprove, 
  onCancel 
}: MaterialAnalysisReviewProps) {
  const [isEditing, setIsEditing] = useState(false);
  const [dimensions, setDimensions] = useState({
    length_ft: analysisData.room_analysis.room_dimensions?.length_ft || 0,
    width_ft: analysisData.room_analysis.room_dimensions?.width_ft || 0,
    height_ft: analysisData.room_analysis.room_dimensions?.height_ft || 0,
  });

  const confidence = analysisData.room_analysis.confidence_score || 0;
  const confidenceColor = confidence >= 0.8 ? 'text-green-600' : confidence >= 0.6 ? 'text-yellow-600' : 'text-red-600';

  const handleApprove = () => {
    const updatedAnalysis = {
      ...analysisData,
      room_analysis: {
        ...analysisData.room_analysis,
        room_dimensions: dimensions,
      }
    };
    onApprove(updatedAnalysis);
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-white rounded-lg shadow-lg p-6"
    >
      {/* Header */}
      <div className="mb-6">
        <h2 className="text-2xl font-bold text-slate-900 mb-2">
          Review Room Analysis
        </h2>
        <p className="text-slate-600">
          AI analyzed {analysisData.num_images} image{analysisData.num_images > 1 ? 's' : ''}. 
          Please review the dimensions and adjust if needed.
        </p>
      </div>

      {/* Project Description Display */}
      <div className="mb-6 p-4 bg-blue-50 rounded-lg">
        <h3 className="text-sm font-semibold text-slate-700 mb-1">Your Project</h3>
        <p className="text-slate-900">{analysisData.project_description}</p>
      </div>

      {/* Confidence Score */}
      <div className="mb-6 p-4 bg-slate-50 rounded-lg">
        <div className="flex items-center justify-between">
          <span className="text-sm font-medium text-slate-700">Analysis Confidence</span>
          <span className={`text-lg font-bold ${confidenceColor}`}>
            {(confidence * 100).toFixed(0)}%
          </span>
        </div>
        <div className="mt-2 h-2 bg-slate-200 rounded-full overflow-hidden">
          <div 
            className={`h-full ${confidence >= 0.8 ? 'bg-green-500' : confidence >= 0.6 ? 'bg-yellow-500' : 'bg-red-500'}`}
            style={{ width: `${confidence * 100}%` }}
          />
        </div>
      </div>

      {/* Room Dimensions */}
      <div className="mb-6">
        <div className="flex items-center justify-between mb-3">
          <h3 className="text-lg font-semibold text-slate-900">Room Dimensions</h3>
          <button
            onClick={() => setIsEditing(!isEditing)}
            className="text-sm text-blue-600 hover:text-blue-700"
          >
            {isEditing ? '✓ Done' : '✏️ Edit'}
          </button>
        </div>

        <div className="grid grid-cols-3 gap-4">
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">Length (ft)</label>
            <input
              type="number"
              value={dimensions.length_ft}
              onChange={(e) => setDimensions({ ...dimensions, length_ft: parseFloat(e.target.value) || 0 })}
              disabled={!isEditing}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg disabled:bg-slate-100 disabled:text-slate-600"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">Width (ft)</label>
            <input
              type="number"
              value={dimensions.width_ft}
              onChange={(e) => setDimensions({ ...dimensions, width_ft: parseFloat(e.target.value) || 0 })}
              disabled={!isEditing}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg disabled:bg-slate-100 disabled:text-slate-600"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">Height (ft)</label>
            <input
              type="number"
              value={dimensions.height_ft}
              onChange={(e) => setDimensions({ ...dimensions, height_ft: parseFloat(e.target.value) || 0 })}
              disabled={!isEditing}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg disabled:bg-slate-100 disabled:text-slate-600"
            />
          </div>
        </div>
      </div>

      {/* Calculated Areas */}
      <div className="mb-6 p-4 bg-blue-50 rounded-lg">
        <h4 className="text-sm font-semibold text-slate-900 mb-2">Calculated Areas</h4>
        <div className="grid grid-cols-2 gap-3 text-sm">
          <div>
            <span className="text-slate-600">Floor:</span>
            <span className="ml-2 font-semibold text-slate-900">
              {analysisData.room_analysis.areas?.floor_sqft?.toFixed(1) || 0} sqft
            </span>
          </div>
          <div>
            <span className="text-slate-600">Walls:</span>
            <span className="ml-2 font-semibold text-slate-900">
              {analysisData.room_analysis.areas?.wall_total_sqft?.toFixed(1) || 0} sqft
            </span>
          </div>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="flex gap-3">
        <button
          onClick={onCancel}
          className="flex-1 px-6 py-3 border-2 border-slate-300 text-slate-700 font-medium rounded-lg hover:bg-slate-50 transition-colors"
        >
          ← Start Over
        </button>
        <button
          onClick={handleApprove}
          className="flex-1 px-6 py-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white font-medium rounded-lg hover:from-blue-700 hover:to-purple-700 transition-all"
        >
          Looks Good → Calculate Materials
        </button>
      </div>
    </motion.div>
  );
}
