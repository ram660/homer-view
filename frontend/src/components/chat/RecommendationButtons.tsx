import React from 'react';
import { motion } from 'framer-motion';
import type { RecommendationButton } from '../../services/api';

interface RecommendationButtonsProps {
  title?: string;
  buttons: RecommendationButton[];
  onButtonClick: (button: RecommendationButton) => void;
}

export const RecommendationButtons: React.FC<RecommendationButtonsProps> = ({
  title,
  buttons,
  onButtonClick
}) => {
  if (!buttons || buttons.length === 0) return null;

  return (
    <div className="mt-4 space-y-3">
      {title && (
        <p className="text-sm font-medium text-gray-700">{title}</p>
      )}
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {buttons.map((button, idx) => (
          <motion.button
            key={button.id}
            onClick={() => onButtonClick(button)}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: idx * 0.1 }}
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            className="flex items-start gap-3 p-4 bg-gradient-to-r from-purple-50 to-blue-50 rounded-lg border border-purple-200 hover:from-purple-100 hover:to-blue-100 hover:border-purple-300 transition-all text-left group"
          >
            <span className="text-2xl flex-shrink-0 group-hover:scale-110 transition-transform">
              {button.icon}
            </span>
            <div className="flex-1 min-w-0">
              <div className="font-medium text-gray-900 group-hover:text-purple-700 transition-colors">
                {button.label}
              </div>
              {button.description && (
                <div className="text-xs text-gray-600 mt-0.5">
                  {button.description}
                </div>
              )}
            </div>
          </motion.button>
        ))}
      </div>
    </div>
  );
};

