import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

export interface YouTubeVideo {
  id: string;
  title: string;
  url: string;
  thumbnail: string;
  channel: string;
  description?: string;
  duration?: string;
  views?: number;
}

interface YouTubeVideoGalleryProps {
  videos: YouTubeVideo[];
  title?: string;
  maxDisplay?: number;
  showDescription?: boolean;
}

export const YouTubeVideoGallery: React.FC<YouTubeVideoGalleryProps> = ({
  videos,
  title = "📺 Related Video Tutorials",
  maxDisplay = 3,
  showDescription = false
}) => {
  const [expandedVideo, setExpandedVideo] = useState<string | null>(null);
  
  if (!videos || videos.length === 0) {
    return null;
  }

  const displayVideos = videos.slice(0, maxDisplay);

  const formatViews = (views?: number): string => {
    if (!views) return '';
    if (views >= 1000000) {
      return `${(views / 1000000).toFixed(1)}M views`;
    }
    if (views >= 1000) {
      return `${(views / 1000).toFixed(0)}K views`;
    }
    return `${views} views`;
  };

  return (
    <div className="youtube-video-gallery">
      <div className="gallery-header">
        <h3 className="gallery-title">{title}</h3>
        <span className="video-count">{videos.length} {videos.length === 1 ? 'video' : 'videos'}</span>
      </div>

      <div className="video-grid">
        {displayVideos.map((video, index) => (
          <motion.a
            key={video.id}
            href={video.url}
            target="_blank"
            rel="noopener noreferrer"
            className="video-card"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3, delay: index * 0.1 }}
            whileHover={{ scale: 1.03, y: -4 }}
            onMouseEnter={() => setExpandedVideo(video.id)}
            onMouseLeave={() => setExpandedVideo(null)}
          >
            <div className="video-thumbnail-wrapper">
              <img
                src={video.thumbnail}
                alt={video.title}
                className="video-thumbnail"
              />
              
              {/* Play Overlay */}
              <div className="play-overlay">
                <svg className="play-icon" viewBox="0 0 68 48" fill="none">
                  <path 
                    d="M66.52,7.74c-0.78-2.93-2.49-5.41-5.42-6.19C55.79,.13,34,0,34,0S12.21,.13,6.9,1.55 C3.97,2.33,2.27,4.81,1.48,7.74C0.06,13.05,0,24,0,24s0.06,10.95,1.48,16.26c0.78,2.93,2.49,5.41,5.42,6.19 C12.21,47.87,34,48,34,48s21.79-0.13,27.1-1.55c2.93-0.78,4.64-3.26,5.42-6.19C67.94,34.95,68,24,68,24S67.94,13.05,66.52,7.74z" 
                    fill="#FF0000"
                  />
                  <path d="M 45,24 27,14 27,34" fill="#FFFFFF"/>
                </svg>
              </div>

              {/* Duration Badge */}
              {video.duration && (
                <div className="duration-badge">{video.duration}</div>
              )}
            </div>

            <div className="video-info">
              <h4 className="video-title" title={video.title}>
                {video.title}
              </h4>
              
              <p className="video-channel">
                <span className="channel-icon">📺</span>
                {video.channel}
              </p>

              {video.views && (
                <p className="video-views">
                  👁️ {formatViews(video.views)}
                </p>
              )}

              {/* Expanded Description */}
              <AnimatePresence>
                {showDescription && expandedVideo === video.id && video.description && (
                  <motion.p
                    className="video-description"
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: 'auto' }}
                    exit={{ opacity: 0, height: 0 }}
                    transition={{ duration: 0.2 }}
                  >
                    {video.description.substring(0, 100)}...
                  </motion.p>
                )}
              </AnimatePresence>
            </div>

            {/* Watch Now Badge */}
            <div className="watch-badge">
              Watch Tutorial →
            </div>
          </motion.a>
        ))}
      </div>

      <style dangerouslySetInnerHTML={{__html: `
        .youtube-video-gallery {
          background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
          border-radius: 16px;
          padding: 24px;
          margin: 24px 0;
          border: 1px solid #e2e8f0;
        }

        .gallery-header {
          display: flex;
          align-items: center;
          justify-content: space-between;
          margin-bottom: 20px;
          padding-bottom: 16px;
          border-bottom: 2px solid #e2e8f0;
        }

        .gallery-title {
          font-size: 1.5rem;
          font-weight: 700;
          color: #1e293b;
          margin: 0;
          display: flex;
          align-items: center;
          gap: 8px;
        }

        .video-count {
          background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
          color: white;
          padding: 4px 12px;
          border-radius: 20px;
          font-size: 0.875rem;
          font-weight: 600;
        }

        .video-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
          gap: 20px;
        }

        .video-card {
          background: white;
          border-radius: 12px;
          overflow: hidden;
          box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
          transition: all 0.3s ease;
          text-decoration: none;
          color: inherit;
          display: flex;
          flex-direction: column;
          position: relative;
        }

        .video-card:hover {
          box-shadow: 0 8px 24px rgba(59, 130, 246, 0.2);
        }

        .video-thumbnail-wrapper {
          position: relative;
          width: 100%;
          padding-bottom: 56.25%;
          overflow: hidden;
          background: #000;
        }

        .video-thumbnail {
          position: absolute;
          top: 0;
          left: 0;
          width: 100%;
          height: 100%;
          object-fit: cover;
          transition: transform 0.3s ease;
        }

        .video-card:hover .video-thumbnail {
          transform: scale(1.05);
        }

        .play-overlay {
          position: absolute;
          top: 50%;
          left: 50%;
          transform: translate(-50%, -50%);
          opacity: 0.9;
          transition: all 0.3s ease;
          pointer-events: none;
        }

        .video-card:hover .play-overlay {
          opacity: 1;
          transform: translate(-50%, -50%) scale(1.1);
        }

        .play-icon {
          width: 68px;
          height: 48px;
          filter: drop-shadow(0 4px 8px rgba(0, 0, 0, 0.3));
        }

        .duration-badge {
          position: absolute;
          bottom: 8px;
          right: 8px;
          background: rgba(0, 0, 0, 0.8);
          color: white;
          padding: 2px 6px;
          border-radius: 4px;
          font-size: 0.75rem;
          font-weight: 600;
        }

        .video-info {
          padding: 16px;
          flex: 1;
          display: flex;
          flex-direction: column;
          gap: 8px;
        }

        .video-title {
          font-size: 1rem;
          font-weight: 600;
          color: #1e293b;
          margin: 0;
          line-height: 1.4;
          display: -webkit-box;
          -webkit-line-clamp: 2;
          -webkit-box-orient: vertical;
          overflow: hidden;
          transition: color 0.2s ease;
        }

        .video-card:hover .video-title {
          color: #3b82f6;
        }

        .video-channel {
          font-size: 0.875rem;
          color: #64748b;
          margin: 0;
          display: flex;
          align-items: center;
          gap: 6px;
        }

        .channel-icon {
          font-size: 1rem;
        }

        .video-views {
          font-size: 0.75rem;
          color: #94a3b8;
          margin: 0;
        }

        .video-description {
          font-size: 0.875rem;
          color: #64748b;
          margin: 8px 0 0 0;
          line-height: 1.5;
        }

        .watch-badge {
          position: absolute;
          bottom: 16px;
          right: 16px;
          background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
          color: white;
          padding: 6px 12px;
          border-radius: 20px;
          font-size: 0.75rem;
          font-weight: 600;
          opacity: 0;
          transform: translateY(10px);
          transition: all 0.3s ease;
        }

        .video-card:hover .watch-badge {
          opacity: 1;
          transform: translateY(0);
        }

        @media (max-width: 768px) {
          .youtube-video-gallery {
            padding: 16px;
          }

          .gallery-title {
            font-size: 1.25rem;
          }

          .video-grid {
            grid-template-columns: 1fr;
            gap: 16px;
          }
        }
      `}} />
    </div>
  );
};
