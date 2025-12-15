import React from 'react';
import { DollarSign, TrendingUp, Clock } from 'lucide-react';
import { useAuth } from '../contexts/AuthContext';

interface UsageTrackerProps {
  className?: string;
}

export const UsageTracker: React.FC<UsageTrackerProps> = ({ className = '' }) => {
  const { user } = useAuth();

  if (!user) {
    return null;
  }

  const usagePercent = ((user.usage_limit - user.remaining) / user.usage_limit) * 100;
  const isLowBalance = user.remaining < 1.0;

  return (
    <div className={`bg-white rounded-xl shadow-md p-6 ${className}`}>
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold text-gray-900">Usage Tracker</h3>
        <DollarSign className="w-5 h-5 text-primary-600" />
      </div>

      {/* Balance Display */}
      <div className="mb-4">
        <div className="flex items-baseline justify-between mb-2">
          <span className="text-2xl font-bold text-gray-900">
            ${user.remaining.toFixed(2)}
          </span>
          <span className="text-sm text-gray-600">
            of ${user.usage_limit.toFixed(2)}
          </span>
        </div>
        
        {/* Progress Bar */}
        <div className="w-full h-3 bg-gray-200 rounded-full overflow-hidden">
          <div
            className={`h-full transition-all duration-300 ${
              isLowBalance ? 'bg-red-500' : 'bg-gradient-to-r from-primary-500 to-primary-600'
            }`}
            style={{ width: `${Math.min(usagePercent, 100)}%` }}
          />
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 gap-4">
        <div className="bg-gray-50 rounded-lg p-3">
          <div className="flex items-center gap-2 mb-1">
            <TrendingUp className="w-4 h-4 text-gray-600" />
            <span className="text-xs text-gray-600">Used</span>
          </div>
          <div className="font-semibold text-gray-900">
            ${(user.usage_limit - user.remaining).toFixed(2)}
          </div>
        </div>
        
        <div className="bg-gray-50 rounded-lg p-3">
          <div className="flex items-center gap-2 mb-1">
            <Clock className="w-4 h-4 text-gray-600" />
            <span className="text-xs text-gray-600">Remaining</span>
          </div>
          <div className={`font-semibold ${isLowBalance ? 'text-red-600' : 'text-green-600'}`}>
            ${user.remaining.toFixed(2)}
          </div>
        </div>
      </div>

      {/* Low Balance Warning */}
      {isLowBalance && (
        <div className="mt-4 bg-red-50 border border-red-200 rounded-lg p-3">
          <p className="text-sm text-red-800">
            ⚠️ Low balance! Consider adding more credits to continue using all features.
          </p>
        </div>
      )}
    </div>
  );
};
