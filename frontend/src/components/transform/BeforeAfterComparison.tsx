/**
 * Before/After Image Comparison
 * Multiple comparison modes: slider, side-by-side, grid
 * Smooth animations and synchronized zoom/pan
 */

import { motion, AnimatePresence } from 'framer-motion';
import { useState, useRef, useEffect } from 'react';
import {
    Maximize2,
    Minimize2,
    Grid3x3,
    Split,
    SlidersHorizontal,
    Download,
    Share2,
    X
} from 'lucide-react';
import { fadeIn, scaleIn } from '../../styles/animations';

export type ComparisonMode = 'slider' | 'side-by-side' | 'grid' | 'fullscreen';

export interface BeforeAfterComparisonProps {
    beforeImage: string;
    afterImage: string;
    beforeLabel?: string;
    afterLabel?: string;
    defaultMode?: ComparisonMode;
    showControls?: boolean;
    onModeChange?: (mode: ComparisonMode) => void;
    onDownload?: (type: 'before' | 'after' | 'both') => void;
    onShare?: () => void;
}

export const BeforeAfterComparison: React.FC<BeforeAfterComparisonProps> = ({
    beforeImage,
    afterImage,
    beforeLabel = 'Before',
    afterLabel = 'After',
    defaultMode = 'slider',
    showControls = true,
    onModeChange,
    onDownload,
    onShare
}) => {
    const [mode, setMode] = useState<ComparisonMode>(defaultMode);
    const [sliderPosition, setSliderPosition] = useState(50);
    const [isDragging, setIsDragging] = useState(false);
    const [isFullscreen, setIsFullscreen] = useState(false);
    const containerRef = useRef<HTMLDivElement>(null);

    const handleModeChange = (newMode: ComparisonMode) => {
        setMode(newMode);
        onModeChange?.(newMode);
    };

    const handleSliderMove = (e: React.MouseEvent<HTMLDivElement> | React.TouchEvent<HTMLDivElement>) => {
        if (!isDragging && e.type !== 'click') return;

        const container = containerRef.current;
        if (!container) return;

        const rect = container.getBoundingClientRect();
        const x = 'touches' in e ? e.touches[0].clientX : e.clientX;
        const position = ((x - rect.left) / rect.width) * 100;
        setSliderPosition(Math.max(0, Math.min(100, position)));
    };

    const handleMouseDown = () => setIsDragging(true);
    const handleMouseUp = () => setIsDragging(false);

    useEffect(() => {
        if (isDragging) {
            document.addEventListener('mouseup', handleMouseUp);
            return () => document.removeEventListener('mouseup', handleMouseUp);
        }
    }, [isDragging]);

    return (
        <div className="relative">
            {/* Mode Controls */}
            {showControls && (
                <motion.div
                    variants={fadeIn}
                    className="mb-4 flex items-center justify-between flex-wrap gap-3"
                >
                    <div className="flex items-center gap-2 bg-white dark:bg-slate-800 rounded-lg shadow-sm p-1 border border-slate-200 dark:border-slate-700">
                        <button
                            onClick={() => handleModeChange('slider')}
                            className={`px-3 py-2 rounded-md flex items-center gap-2 text-sm font-medium transition-colors ${mode === 'slider'
                                    ? 'bg-primary-500 text-white'
                                    : 'text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-700'
                                }`}
                        >
                            <SlidersHorizontal className="w-4 h-4" />
                            Slider
                        </button>
                        <button
                            onClick={() => handleModeChange('side-by-side')}
                            className={`px-3 py-2 rounded-md flex items-center gap-2 text-sm font-medium transition-colors ${mode === 'side-by-side'
                                    ? 'bg-primary-500 text-white'
                                    : 'text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-700'
                                }`}
                        >
                            <Split className="w-4 h-4" />
                            Side by Side
                        </button>
                        <button
                            onClick={() => handleModeChange('grid')}
                            className={`px-3 py-2 rounded-md flex items-center gap-2 text-sm font-medium transition-colors ${mode === 'grid'
                                    ? 'bg-primary-500 text-white'
                                    : 'text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-700'
                                }`}
                        >
                            <Grid3x3 className="w-4 h-4" />
                            Grid
                        </button>
                    </div>

                    <div className="flex items-center gap-2">
                        <button
                            onClick={() => setIsFullscreen(!isFullscreen)}
                            className="px-3 py-2 bg-white dark:bg-slate-800 rounded-lg shadow-sm border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-700 transition-colors"
                            title="Toggle fullscreen"
                        >
                            {isFullscreen ? (
                                <Minimize2 className="w-4 h-4" />
                            ) : (
                                <Maximize2 className="w-4 h-4" />
                            )}
                        </button>
                        {onShare && (
                            <button
                                onClick={onShare}
                                className="px-3 py-2 bg-white dark:bg-slate-800 rounded-lg shadow-sm border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-700 transition-colors"
                                title="Share"
                            >
                                <Share2 className="w-4 h-4" />
                            </button>
                        )}
                        {onDownload && (
                            <button
                                onClick={() => onDownload('both')}
                                className="px-3 py-2 bg-white dark:bg-slate-800 rounded-lg shadow-sm border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-700 transition-colors"
                                title="Download"
                            >
                                <Download className="w-4 h-4" />
                            </button>
                        )}
                    </div>
                </motion.div>
            )}

            {/* Comparison View */}
            <AnimatePresence mode="wait">
                {mode === 'slider' && (
                    <SliderView
                        beforeImage={beforeImage}
                        afterImage={afterImage}
                        beforeLabel={beforeLabel}
                        afterLabel={afterLabel}
                        sliderPosition={sliderPosition}
                        onSliderMove={handleSliderMove}
                        onMouseDown={handleMouseDown}
                        containerRef={containerRef}
                        isFullscreen={isFullscreen}
                    />
                )}

                {mode === 'side-by-side' && (
                    <SideBySideView
                        beforeImage={beforeImage}
                        afterImage={afterImage}
                        beforeLabel={beforeLabel}
                        afterLabel={afterLabel}
                        isFullscreen={isFullscreen}
                    />
                )}

                {mode === 'grid' && (
                    <GridView
                        beforeImage={beforeImage}
                        afterImage={afterImage}
                        beforeLabel={beforeLabel}
                        afterLabel={afterLabel}
                        isFullscreen={isFullscreen}
                    />
                )}
            </AnimatePresence>

            {/* Fullscreen Modal */}
            <AnimatePresence>
                {isFullscreen && (
                    <motion.div
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        exit={{ opacity: 0 }}
                        className="fixed inset-0 bg-black z-50 flex items-center justify-center p-8"
                        onClick={() => setIsFullscreen(false)}
                    >
                        <button
                            onClick={() => setIsFullscreen(false)}
                            className="absolute top-4 right-4 p-2 bg-white/10 hover:bg-white/20 rounded-lg text-white transition-colors"
                        >
                            <X className="w-6 h-6" />
                        </button>
                        <div className="w-full h-full max-w-7xl" onClick={(e) => e.stopPropagation()}>
                            {mode === 'slider' && (
                                <SliderView
                                    beforeImage={beforeImage}
                                    afterImage={afterImage}
                                    beforeLabel={beforeLabel}
                                    afterLabel={afterLabel}
                                    sliderPosition={sliderPosition}
                                    onSliderMove={handleSliderMove}
                                    onMouseDown={handleMouseDown}
                                    containerRef={containerRef}
                                    isFullscreen={true}
                                />
                            )}
                            {mode === 'side-by-side' && (
                                <SideBySideView
                                    beforeImage={beforeImage}
                                    afterImage={afterImage}
                                    beforeLabel={beforeLabel}
                                    afterLabel={afterLabel}
                                    isFullscreen={true}
                                />
                            )}
                            {mode === 'grid' && (
                                <GridView
                                    beforeImage={beforeImage}
                                    afterImage={afterImage}
                                    beforeLabel={beforeLabel}
                                    afterLabel={afterLabel}
                                    isFullscreen={true}
                                />
                            )}
                        </div>
                    </motion.div>
                )}
            </AnimatePresence>
        </div>
    );
};

// Slider View Component
const SliderView: React.FC<{
    beforeImage: string;
    afterImage: string;
    beforeLabel: string;
    afterLabel: string;
    sliderPosition: number;
    onSliderMove: (e: any) => void;
    onMouseDown: () => void;
    containerRef: React.RefObject<HTMLDivElement>;
    isFullscreen: boolean;
}> = ({
    beforeImage,
    afterImage,
    beforeLabel,
    afterLabel,
    sliderPosition,
    onSliderMove,
    onMouseDown,
    containerRef,
    isFullscreen
}) => (
        <motion.div
            key="slider"
            variants={fadeIn}
            initial="initial"
            animate="animate"
            exit="exit"
            ref={containerRef}
            className={`relative overflow-hidden rounded-lg ${isFullscreen ? 'h-full' : 'aspect-video'} bg-slate-100 dark:bg-slate-800 cursor-col-resize`}
            onMouseMove={onSliderMove}
            onTouchMove={onSliderMove}
            onClick={onSliderMove}
        >
            {/* Before Image (right side) */}
            <img
                src={beforeImage}
                alt={beforeLabel}
                className="absolute inset-0 w-full h-full object-cover"
            />

            {/* After Image (left side - clipped) */}
            <div
                className="absolute inset-0 overflow-hidden"
                style={{ clipPath: `inset(0 ${100 - sliderPosition}% 0 0)` }}
            >
                <img
                    src={afterImage}
                    alt={afterLabel}
                    className="absolute inset-0 w-full h-full object-cover"
                />
            </div>

            {/* Slider Handle */}
            <div
                className="absolute top-0 bottom-0 w-1 bg-white shadow-lg cursor-col-resize"
                style={{ left: `${sliderPosition}%` }}
                onMouseDown={onMouseDown}
            >
                <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-10 h-10 bg-white rounded-full shadow-lg flex items-center justify-center">
                    <div className="flex gap-1">
                        <div className="w-0.5 h-4 bg-slate-400" />
                        <div className="w-0.5 h-4 bg-slate-400" />
                    </div>
                </div>
            </div>

            {/* Labels */}
            <div className="absolute top-4 left-4 px-3 py-1.5 bg-black/50 backdrop-blur-sm rounded-lg text-white text-sm font-medium">
                {afterLabel}
            </div>
            <div className="absolute top-4 right-4 px-3 py-1.5 bg-black/50 backdrop-blur-sm rounded-lg text-white text-sm font-medium">
                {beforeLabel}
            </div>
        </motion.div>
    );

// Side by Side View Component
const SideBySideView: React.FC<{
    beforeImage: string;
    afterImage: string;
    beforeLabel: string;
    afterLabel: string;
    isFullscreen: boolean;
}> = ({ beforeImage, afterImage, beforeLabel, afterLabel, isFullscreen }) => (
    <motion.div
        key="side-by-side"
        variants={fadeIn}
        initial="initial"
        animate="animate"
        exit="exit"
        className={`grid grid-cols-2 gap-4 ${isFullscreen ? 'h-full' : ''}`}
    >
        <div className="relative group">
            <img
                src={beforeImage}
                alt={beforeLabel}
                className={`w-full ${isFullscreen ? 'h-full' : 'aspect-video'} object-cover rounded-lg`}
            />
            <div className="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent opacity-0 group-hover:opacity-100 transition-opacity rounded-lg" />
            <div className="absolute bottom-4 left-4 px-3 py-1.5 bg-black/70 backdrop-blur-sm rounded-lg text-white text-sm font-medium">
                {beforeLabel}
            </div>
        </div>
        <div className="relative group">
            <img
                src={afterImage}
                alt={afterLabel}
                className={`w-full ${isFullscreen ? 'h-full' : 'aspect-video'} object-cover rounded-lg`}
            />
            <div className="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent opacity-0 group-hover:opacity-100 transition-opacity rounded-lg" />
            <div className="absolute bottom-4 left-4 px-3 py-1.5 bg-black/70 backdrop-blur-sm rounded-lg text-white text-sm font-medium">
                {afterLabel}
            </div>
        </div>
    </motion.div>
);

// Grid View Component (2x2 showing both images twice for comparison)
const GridView: React.FC<{
    beforeImage: string;
    afterImage: string;
    beforeLabel: string;
    afterLabel: string;
    isFullscreen: boolean;
}> = ({ beforeImage, afterImage, beforeLabel, afterLabel, isFullscreen }) => (
    <motion.div
        key="grid"
        variants={fadeIn}
        initial="initial"
        animate="animate"
        exit="exit"
        className={`grid grid-cols-2 gap-4 ${isFullscreen ? 'h-full' : ''}`}
    >
        {[beforeImage, afterImage, beforeImage, afterImage].map((img, index) => {
            const isAfter = index % 2 === 1;
            const label = isAfter ? afterLabel : beforeLabel;

            return (
                <motion.div
                    key={index}
                    variants={scaleIn}
                    className="relative group"
                >
                    <img
                        src={img}
                        alt={label}
                        className={`w-full ${isFullscreen ? 'h-full' : 'aspect-video'} object-cover rounded-lg`}
                    />
                    <div className="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent opacity-0 group-hover:opacity-100 transition-opacity rounded-lg" />
                    <div className="absolute bottom-3 left-3 px-2.5 py-1 bg-black/70 backdrop-blur-sm rounded-md text-white text-xs font-medium">
                        {label}
                    </div>
                </motion.div>
            );
        })}
    </motion.div>
);
