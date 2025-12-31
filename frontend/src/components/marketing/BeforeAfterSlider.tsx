/**
 * Before/After Slider Component
 * Interactive comparison slider for showing transformations
 */

import React, { useState, useRef } from 'react';
import { motion } from 'framer-motion';
import { MoveHorizontal } from 'lucide-react';

interface BeforeAfterSliderProps {
  beforeLabel?: string;
  afterLabel?: string;
  beforeContent: React.ReactNode;
  afterContent: React.ReactNode;
  initialPosition?: number; // 0-100
}

export const BeforeAfterSlider: React.FC<BeforeAfterSliderProps> = ({
  beforeLabel = 'Before',
  afterLabel = 'After',
  beforeContent,
  afterContent,
  initialPosition = 50
}) => {
  const [sliderPosition, setSliderPosition] = useState(initialPosition);
  const [isDragging, setIsDragging] = useState(false);
  const containerRef = useRef<HTMLDivElement>(null);

  const handleMove = (clientX: number) => {
    if (!containerRef.current) return;
    
    const rect = containerRef.current.getBoundingClientRect();
    const x = clientX - rect.left;
    const percentage = Math.max(0, Math.min(100, (x / rect.width) * 100));
    setSliderPosition(percentage);
  };

  const handleMouseDown = () => setIsDragging(true);
  const handleMouseUp = () => setIsDragging(false);

  const handleMouseMove = (e: React.MouseEvent) => {
    if (isDragging) handleMove(e.clientX);
  };

  const handleTouchMove = (e: React.TouchEvent) => {
    if (e.touches.length > 0) {
      handleMove(e.touches[0].clientX);
    }
  };

  return (
    <div
      ref={containerRef}
      className="relative w-full h-full overflow-hidden rounded-2xl cursor-ew-resize select-none"
      onMouseMove={handleMouseMove}
      onMouseUp={handleMouseUp}
      onMouseLeave={handleMouseUp}
      onTouchMove={handleTouchMove}
      onTouchEnd={handleMouseUp}
    >
      {/* Before Content (Full Width) */}
      <div className="absolute inset-0">
        {beforeContent}
        <div className="absolute top-4 left-4 bg-slate-900/80 backdrop-blur-sm text-white px-3 py-1 rounded-full text-sm font-semibold">
          {beforeLabel}
        </div>
      </div>

      {/* After Content (Clipped by slider) */}
      <div
        className="absolute inset-0"
        style={{
          clipPath: `inset(0 ${100 - sliderPosition}% 0 0)`
        }}
      >
        {afterContent}
        <div className="absolute top-4 right-4 bg-primary-600/90 backdrop-blur-sm text-white px-3 py-1 rounded-full text-sm font-semibold">
          {afterLabel}
        </div>
      </div>

      {/* Slider Handle */}
      <div
        className="absolute top-0 bottom-0 w-1 bg-white shadow-lg"
        style={{ left: `${sliderPosition}%` }}
      >
        <motion.div
          className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-12 h-12 bg-white rounded-full shadow-xl flex items-center justify-center cursor-grab active:cursor-grabbing"
          onMouseDown={handleMouseDown}
          onTouchStart={() => setIsDragging(true)}
          whileHover={{ scale: 1.1 }}
          whileTap={{ scale: 0.95 }}
        >
          <MoveHorizontal className="w-6 h-6 text-primary-600" />
        </motion.div>
      </div>

      {/* Instruction Hint (fades after first interaction) */}
      {sliderPosition === initialPosition && !isDragging && (
        <motion.div
          initial={{ opacity: 1 }}
          animate={{ opacity: [1, 0.5, 1] }}
          transition={{ duration: 2, repeat: Infinity }}
          className="absolute bottom-4 left-1/2 -translate-x-1/2 bg-slate-900/80 backdrop-blur-sm text-white px-4 py-2 rounded-full text-sm font-medium pointer-events-none"
        >
          ← Drag to compare →
        </motion.div>
      )}
    </div>
  );
};

// Example Usage Component
export const BeforeAfterExample: React.FC = () => {
  return (
    <div className="w-full h-[400px]">
      <BeforeAfterSlider
        beforeLabel="Before HomeView"
        afterLabel="With HomeView AI"
        beforeContent={
          <div className="w-full h-full bg-gradient-to-br from-slate-100 to-slate-200 flex items-center justify-center p-8">
            <div className="text-center max-w-md">
              <div className="text-6xl mb-4">😰</div>
              <h3 className="text-2xl font-bold text-slate-900 mb-4">The Storm</h3>
              <ul className="space-y-2 text-left text-slate-700">
                <li className="flex items-start gap-2">
                  <span className="text-red-500 mt-1">❌</span>
                  <span>5+ YouTube videos</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-red-500 mt-1">❌</span>
                  <span>Reddit forums</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-red-500 mt-1">❌</span>
                  <span>Conflicting advice</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-red-500 mt-1">❌</span>
                  <span>5-10 hours wasted</span>
                </li>
              </ul>
              <div className="mt-4 pt-4 border-t border-slate-300">
                <p className="text-sm text-slate-700 font-semibold">Confidence: 6.2/10 → 2/10</p>
              </div>
            </div>
          </div>
        }
        afterContent={
          <div className="w-full h-full bg-gradient-to-br from-success-100 to-success-200 flex items-center justify-center p-8">
            <div className="text-center max-w-md">
              <div className="text-6xl mb-4">✨</div>
              <h3 className="text-2xl font-bold text-slate-900 mb-4">AI Clarity</h3>
              <ul className="space-y-2 text-left text-slate-700">
                <li className="flex items-start gap-2">
                  <span className="text-success-600 mt-1">✅</span>
                  <span>Instant diagnosis</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-success-600 mt-1">✅</span>
                  <span>Single trusted answer</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-success-600 mt-1">✅</span>
                  <span>Step-by-step guide</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-success-600 mt-1">✅</span>
                  <span>5 minutes to clarity</span>
                </li>
              </ul>
              <div className="mt-4 pt-4 border-t border-success-300">
                <p className="text-sm text-success-700 font-semibold">Confidence: 2/10 → 9/10</p>
              </div>
            </div>
          </div>
        }
      />
    </div>
  );
};

export default BeforeAfterSlider;

