/**
 * Mode Detection Utility
 * Detects the DIY guide mode (assembly, renovation, repair, landscaping) from guide content
 */

import { DIYGuide } from '../hooks/useDIYStreaming';

export type GuideMode = 'assembly' | 'renovation' | 'repair' | 'landscaping' | 'generic';

export interface ModeDetectionResult {
  mode: GuideMode;
  confidence: number;
  reason: string;
}

/**
 * Detect the mode of a DIY guide based on its content
 */
export function detectGuideMode(guide: DIYGuide, projectType?: string): ModeDetectionResult {
  // Handle undefined or null guide
  if (!guide) {
    return {
      mode: 'generic',
      confidence: 0.5,
      reason: 'No guide data available, using generic layout'
    };
  }

  const scores = {
    assembly: 0,
    renovation: 0,
    repair: 0,
    landscaping: 0,
    generic: 0
  };

  // Safely get title and summary with fallbacks
  const title = (guide.title || '').toLowerCase();
  const summary = (guide.summary || '').toLowerCase();
  const combinedText = `${title} ${summary}`;

  // Check project type first (if provided)
  if (projectType) {
    const type = projectType.toLowerCase();
    
    // Direct mode mapping
    if (type === 'assembly' || type === 'furniture') {
      scores.assembly += 0.5;
    } else if (type === 'kitchen' || type === 'bathroom' || type === 'basement') {
      scores.renovation += 0.5;
    } else if (type === 'repair' || type === 'maintenance') {
      scores.repair += 0.5;
    } else if (type === 'exterior' || type === 'garden' || type === 'landscaping') {
      scores.landscaping += 0.5;
    }
  }

  // Assembly keywords
  const assemblyKeywords = [
    'assemble', 'install kit', 'build', 'put together', 'mount', 'attach',
    'screw', 'bolt', 'parts', 'hardware', 'instructions', 'ikea', 'furniture'
  ];
  assemblyKeywords.forEach(keyword => {
    if (combinedText.includes(keyword)) scores.assembly += 0.1;
  });

  // Renovation keywords
  const renovationKeywords = [
    'remodel', 'transform', 'renovation', 'upgrade', 'replace flooring',
    'new countertop', 'backsplash', 'paint cabinets', 'refinish', 'update',
    'modernize', 'redesign', 'makeover'
  ];
  renovationKeywords.forEach(keyword => {
    if (combinedText.includes(keyword)) scores.renovation += 0.1;
  });

  // Repair keywords
  const repairKeywords = [
    'repair', 'fix', 'troubleshoot', 'diagnose', 'replace broken',
    'leaking', 'not working', 'electrical', 'plumbing', 'hvac',
    'wiring', 'circuit', 'faucet', 'drain', 'outlet'
  ];
  repairKeywords.forEach(keyword => {
    if (combinedText.includes(keyword)) scores.repair += 0.1;
  });

  // Landscaping keywords
  const landscapingKeywords = [
    'garden', 'landscape', 'plant', 'lawn', 'outdoor', 'yard',
    'tree', 'shrub', 'flower', 'mulch', 'soil', 'irrigation',
    'patio', 'deck', 'fence', 'pergola'
  ];
  landscapingKeywords.forEach(keyword => {
    if (combinedText.includes(keyword)) scores.landscaping += 0.1;
  });

  // Check for mode-specific metadata
  if (guide.generation_metadata?.prompt_mode) {
    const backendMode = guide.generation_metadata.prompt_mode;
    if (backendMode === 'diy_assembly') scores.assembly += 0.8;
    else if (backendMode === 'renovation') scores.renovation += 0.8;
    else if (backendMode === 'technical_repair') scores.repair += 0.8;
    else if (backendMode === 'landscaping') scores.landscaping += 0.8;
  }

  // Find the highest scoring mode
  const entries = Object.entries(scores) as [GuideMode, number][];
  const sorted = entries.sort((a, b) => b[1] - a[1]);
  const [bestMode, bestScore] = sorted[0];

  // If score is too low, default to generic
  if (bestScore < 0.3) {
    return {
      mode: 'generic',
      confidence: 0.5,
      reason: 'No strong mode indicators found, using generic layout'
    };
  }

  // Generate reason
  const reason = generateReason(bestMode, bestScore, combinedText);

  return {
    mode: bestMode,
    confidence: Math.min(bestScore, 1.0),
    reason
  };
}

function generateReason(mode: GuideMode, score: number, text: string): string {
  const reasons: Record<GuideMode, string> = {
    assembly: 'Detected assembly/installation project with parts and hardware',
    renovation: 'Detected renovation/remodel project with room transformation',
    repair: 'Detected repair/maintenance project with troubleshooting',
    landscaping: 'Detected landscaping/outdoor project with plants or yard work',
    generic: 'General home improvement project'
  };

  return reasons[mode] || reasons.generic;
}

/**
 * Get mode-specific icon
 */
export function getModeIcon(mode: GuideMode): string {
  const icons: Record<GuideMode, string> = {
    assembly: '🔧',
    renovation: '🏠',
    repair: '🔨',
    landscaping: '🌳',
    generic: '🛠️'
  };
  return icons[mode] || icons.generic;
}

/**
 * Get mode-specific color theme
 */
export function getModeColor(mode: GuideMode): string {
  const colors: Record<GuideMode, string> = {
    assembly: '#4299e1', // Blue
    renovation: '#48bb78', // Green
    repair: '#ed8936', // Orange
    landscaping: '#38b2ac', // Teal
    generic: '#718096' // Gray
  };
  return colors[mode] || colors.generic;
}

