import React from 'react';
import { Loader2 } from 'lucide-react';

interface LoadingStateProps {
  message?: string;
  submessage?: string;
  progress?: number;
}

export const LoadingState: React.FC<LoadingStateProps> = ({
  message = 'Processing...',
  submessage,
  progress,
}) => {
  return (
    <div className="flex flex-col items-center justify-center py-16 px-4">
      <div className="relative">
        <Loader2 className="w-12 h-12 text-primary-500 animate-spin" />
      </div>
      <h3 className="mt-6 text-lg font-semibold text-gray-900">{message}</h3>
      {submessage && (
        <p className="mt-2 text-sm text-gray-500 max-w-md text-center">{submessage}</p>
      )}
      {progress !== undefined && (
        <div className="mt-4 w-64">
          <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
            <div
              className="h-full bg-primary-500 transition-all duration-300"
              style={{ width: `${progress}%` }}
            />
          </div>
          <p className="text-xs text-gray-500 mt-1 text-center">{progress}%</p>
        </div>
      )}
    </div>
  );
};

interface LoadingTipsProps {
  tips: string[];
}

export const LoadingWithTips: React.FC<LoadingTipsProps> = ({ tips }) => {
  const [currentTip, setCurrentTip] = React.useState(0);

  React.useEffect(() => {
    const interval = setInterval(() => {
      setCurrentTip((prev) => (prev + 1) % tips.length);
    }, 3000);
    return () => clearInterval(interval);
  }, [tips.length]);

  return (
    <div className="flex flex-col items-center justify-center py-16 px-4">
      <Loader2 className="w-12 h-12 text-primary-500 animate-spin" />
      <h3 className="mt-6 text-lg font-semibold text-gray-900">Analyzing Your Home</h3>
      <div className="mt-4 h-16 flex items-center">
        <p className="text-sm text-gray-600 max-w-md text-center animate-fade-in">
          💡 {tips[currentTip]}
        </p>
      </div>
    </div>
  );
};
