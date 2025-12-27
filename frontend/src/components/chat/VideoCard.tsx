import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import type { VideoAnalysis } from '../../services/api';

interface VideoCardProps {
  video: VideoAnalysis;
  index?: number;
}

export const VideoCard: React.FC<VideoCardProps> = ({ video, index = 0 }) => {
  const [showTimeline, setShowTimeline] = useState(false);
  const [showMaterials, setShowMaterials] = useState(false);

  // Extract YouTube video ID for thumbnail
  const getVideoId = (url: string): string | null => {
    const match = url.match(/(?:youtube\.com\/watch\?v=|youtu\.be\/)([a-zA-Z0-9_-]+)/);
    return match ? match[1] : null;
  };

  const videoId = getVideoId(video.url);
  const thumbnailUrl = videoId 
    ? `https://img.youtube.com/vi/${videoId}/maxresdefault.jpg`
    : undefined;

  const difficultyColors = {
    beginner: 'bg-green-100 text-green-800',
    intermediate: 'bg-yellow-100 text-yellow-800',
    advanced: 'bg-red-100 text-red-800',
  };

  const difficultyColor = difficultyColors[video.difficulty?.toLowerCase() as keyof typeof difficultyColors] || 'bg-gray-100 text-gray-800';

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.1 }}
      className="bg-white rounded-lg border border-gray-200 overflow-hidden hover:shadow-lg transition-shadow"
    >
      {/* Video Thumbnail */}
      {thumbnailUrl && (
        <div className="relative h-48 bg-gray-100">
          <img
            src={thumbnailUrl}
            alt={video.title}
            className="w-full h-full object-cover"
            onError={(e) => {
              e.currentTarget.src = `https://img.youtube.com/vi/${videoId}/hqdefault.jpg`;
            }}
          />
          <div className="absolute top-2 right-2 bg-black bg-opacity-75 text-white px-2 py-1 rounded text-sm">
            {video.time_estimate || 'Tutorial'}
          </div>
          {video.difficulty && (
            <div className={`absolute top-2 left-2 ${difficultyColor} px-2 py-1 rounded text-xs font-medium`}>
              {video.difficulty.toUpperCase()}
            </div>
          )}
        </div>
      )}

      {/* Video Details */}
      <div className="p-4 space-y-3">
        {/* Title */}
        <h3 className="font-semibold text-gray-900 line-clamp-2">
          {video.title}
        </h3>

        {/* Stats */}
        <div className="flex items-center gap-4 text-sm text-gray-600">
          <div className="flex items-center gap-1">
            <span>⏱️</span>
            <span>{video.time_estimate || 'TBD'}</span>
          </div>
          <div className="flex items-center gap-1">
            <span>💰</span>
            <span>{video.cost_estimate || 'TBD'}</span>
          </div>
          <div className="flex items-center gap-1">
            <span>🔧</span>
            <span>{video.tools?.length || 0} tools</span>
          </div>
        </div>

        {/* Safety Warnings */}
        {video.safety_warnings && video.safety_warnings.length > 0 && (
          <div className="bg-yellow-50 border border-yellow-200 rounded p-2">
            <p className="text-xs font-medium text-yellow-800 mb-1">⚠️ Safety Warnings:</p>
            <ul className="text-xs text-yellow-700 space-y-1">
              {video.safety_warnings.slice(0, 2).map((warning, idx) => (
                <li key={idx}>• {warning}</li>
              ))}
            </ul>
          </div>
        )}

        {/* Timeline Toggle */}
        <button
          onClick={() => setShowTimeline(!showTimeline)}
          className="w-full flex items-center justify-between px-3 py-2 bg-gray-50 hover:bg-gray-100 rounded transition-colors"
        >
          <span className="text-sm font-medium text-gray-700">
            📋 Timeline ({video.timeline?.length || 0} steps)
          </span>
          <span className="text-gray-500">
            {showTimeline ? '▲' : '▼'}
          </span>
        </button>

        {/* Timeline Accordion */}
        <AnimatePresence>
          {showTimeline && (
            <motion.div
              initial={{ height: 0, opacity: 0 }}
              animate={{ height: 'auto', opacity: 1 }}
              exit={{ height: 0, opacity: 0 }}
              className="overflow-hidden"
            >
              <div className="space-y-2 max-h-64 overflow-y-auto">
                {video.timeline?.slice(0, 10).map((step, idx) => (
                  <div key={idx} className="border-l-2 border-blue-500 pl-3 py-1">
                    <div className="flex items-start justify-between">
                      <p className="text-sm font-medium text-gray-900">
                        {step.sequence_number}. {step.title}
                      </p>
                      <span className="text-xs text-gray-500 whitespace-nowrap ml-2">
                        {step.start}
                      </span>
                    </div>
                    <p className="text-xs text-gray-600 mt-1">{step.description}</p>
                  </div>
                ))}
              </div>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Materials Toggle */}
        <button
          onClick={() => setShowMaterials(!showMaterials)}
          className="w-full flex items-center justify-between px-3 py-2 bg-gray-50 hover:bg-gray-100 rounded transition-colors"
        >
          <span className="text-sm font-medium text-gray-700">
            🛠️ Materials ({video.materials?.length || 0} items)
          </span>
          <span className="text-gray-500">
            {showMaterials ? '▲' : '▼'}
          </span>
        </button>

        {/* Materials Accordion */}
        <AnimatePresence>
          {showMaterials && (
            <motion.div
              initial={{ height: 0, opacity: 0 }}
              animate={{ height: 'auto', opacity: 1 }}
              exit={{ height: 0, opacity: 0 }}
              className="overflow-hidden"
            >
              <div className="space-y-1 max-h-48 overflow-y-auto">
                {video.materials?.map((material, idx) => (
                  <div key={idx} className="flex items-center justify-between text-sm py-1">
                    <span className="text-gray-700">{material.name}</span>
                    <span className="text-gray-500 text-xs">
                      {material.quantity} {material.unit}
                    </span>
                  </div>
                ))}
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </motion.div>
  );
};

