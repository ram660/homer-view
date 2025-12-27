/**
 * ProgressIndicator - Reusable progress indicator component
 * 
 * Displays phase-based progress with animated transitions for all workflows.
 */

import { motion, AnimatePresence } from 'framer-motion';
import { ProgressEvent } from '../../hooks/useWebSocket';

interface ProgressIndicatorProps {
  progress: ProgressEvent[];
  className?: string;
}

// Phase display names and icons
const PHASE_INFO: Record<string, { name: string; icon: string; color: string }> = {
  project_context: { name: 'Analyzing Project', icon: '🔍', color: 'blue' },
  material_calculations: { name: 'Calculating Materials', icon: '🧮', color: 'purple' },
  shopping_list: { name: 'Creating Shopping List', icon: '🛒', color: 'green' },
  cost_estimate: { name: 'Estimating Costs', icon: '💰', color: 'yellow' },
  visual_aids: { name: 'Generating Visuals', icon: '🎨', color: 'pink' },
  product_fetching: { name: 'Fetching Product Data', icon: '📦', color: 'indigo' },
  comparison_analysis: { name: 'Comparing Products', icon: '⚖️', color: 'orange' },
  final_report: { name: 'Finalizing Report', icon: '📄', color: 'teal' },
  complete: { name: 'Complete', icon: '✅', color: 'green' },
};

const getPhaseInfo = (phase: string) => {
  return PHASE_INFO[phase] || { name: phase.replace(/_/g, ' '), icon: '⚙️', color: 'gray' };
};

const getStatusIcon = (status: string) => {
  switch (status) {
    case 'complete':
    case 'ok':
      return '✅';
    case 'in_progress':
      return '⏳';
    case 'error':
      return '❌';
    case 'fallback':
      return '⚠️';
    default:
      return '⚙️';
  }
};

const getStatusColor = (status: string) => {
  switch (status) {
    case 'complete':
    case 'ok':
      return 'text-green-600 bg-green-50';
    case 'in_progress':
      return 'text-blue-600 bg-blue-50';
    case 'error':
      return 'text-red-600 bg-red-50';
    case 'fallback':
      return 'text-yellow-600 bg-yellow-50';
    default:
      return 'text-gray-600 bg-gray-50';
  }
};

export const ProgressIndicator: React.FC<ProgressIndicatorProps> = ({
  progress,
  className = '',
}) => {
  if (progress.length === 0) {
    return null;
  }

  const latestEvent = progress[progress.length - 1];
  const phaseInfo = getPhaseInfo(latestEvent.phase);

  return (
    <div className={`space-y-3 ${className}`}>
      {/* Current Phase Display */}
      <AnimatePresence mode="wait">
        <motion.div
          key={latestEvent.phase}
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: 10 }}
          className={`p-4 rounded-lg border-2 ${getStatusColor(latestEvent.status)}`}
        >
          <div className="flex items-center gap-3">
            <div className="text-2xl">
              {latestEvent.status === 'in_progress' ? (
                <motion.span
                  animate={{ rotate: 360 }}
                  transition={{ duration: 2, repeat: Infinity, ease: 'linear' }}
                  className="inline-block"
                >
                  {phaseInfo.icon}
                </motion.span>
              ) : (
                getStatusIcon(latestEvent.status)
              )}
            </div>
            <div className="flex-1">
              <div className="font-semibold text-lg">
                {latestEvent.message || phaseInfo.name}
              </div>
              {latestEvent.progress !== undefined && (
                <div className="mt-2">
                  <div className="w-full bg-white rounded-full h-2 overflow-hidden">
                    <motion.div
                      className="h-full bg-blue-600"
                      initial={{ width: 0 }}
                      animate={{ width: `${latestEvent.progress * 100}%` }}
                      transition={{ duration: 0.5 }}
                    />
                  </div>
                  <div className="text-xs mt-1 opacity-75">
                    {Math.round(latestEvent.progress * 100)}%
                  </div>
                </div>
              )}
            </div>
          </div>
        </motion.div>
      </AnimatePresence>

      {/* Progress Timeline */}
      {progress.length > 1 && (
        <div className="space-y-2">
          <div className="text-xs font-medium text-slate-600 mb-2">Progress Timeline:</div>
          {progress.map((event, index) => {
            const info = getPhaseInfo(event.phase);
            const isLatest = index === progress.length - 1;
            
            return (
              <motion.div
                key={index}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: isLatest ? 1 : 0.6, x: 0 }}
                transition={{ delay: index * 0.1 }}
                className={`flex items-center gap-2 text-sm ${isLatest ? 'font-medium' : 'font-normal'}`}
              >
                <span className="text-lg">{getStatusIcon(event.status)}</span>
                <span className={isLatest ? 'text-slate-900' : 'text-slate-600'}>
                  {info.name}
                </span>
                {event.status === 'fallback' && (
                  <span className="text-xs text-yellow-600">(using fallback)</span>
                )}
              </motion.div>
            );
          })}
        </div>
      )}
    </div>
  );
};

export default ProgressIndicator;
