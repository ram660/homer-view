/**
 * StudioImportBanner - Banner showing Studio import status
 * 
 * Features:
 * - Blue banner for successful import
 * - Loading state during import
 * - Error state for failed import
 * - Dismissible (optional)
 */

import React from 'react';
import { CheckCircle, Loader2, AlertCircle, X } from 'lucide-react';

interface StudioImportBannerProps {
    isImporting: boolean;
    isImported: boolean;
    error?: string | null;
    onDismiss?: () => void;
}

export function StudioImportBanner({
    isImporting,
    isImported,
    error,
    onDismiss,
}: StudioImportBannerProps) {
    if (!isImporting && !isImported && !error) {
        return null;
    }

    // Loading state
    if (isImporting) {
        return (
            <div className="bg-blue-50 border border-blue-200 rounded-xl p-4">
                <div className="flex items-center gap-3">
                    <Loader2 className="w-5 h-5 text-blue-600 animate-spin flex-shrink-0" />
                    <div className="flex-1">
                        <div className="text-sm font-semibold text-blue-900">
                            Importing from Transform Studio...
                        </div>
                        <div className="text-sm text-blue-700 mt-1">
                            Loading your transformation data
                        </div>
                    </div>
                </div>
            </div>
        );
    }

    // Error state
    if (error) {
        return (
            <div className="bg-red-50 border border-red-200 rounded-xl p-4">
                <div className="flex items-start gap-3">
                    <AlertCircle className="w-5 h-5 text-red-600 flex-shrink-0 mt-0.5" />
                    <div className="flex-1">
                        <div className="text-sm font-semibold text-red-900">
                            Failed to import from Studio
                        </div>
                        <div className="text-sm text-red-700 mt-1">
                            {error}
                        </div>
                    </div>
                    {onDismiss && (
                        <button
                            onClick={onDismiss}
                            className="text-red-600 hover:text-red-800 transition-colors"
                        >
                            <X className="w-5 h-5" />
                        </button>
                    )}
                </div>
            </div>
        );
    }

    // Success state
    if (isImported) {
        return (
            <div className="bg-blue-50 border border-blue-200 rounded-xl p-4">
                <div className="flex items-start gap-3">
                    <CheckCircle className="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5" />
                    <div className="flex-1">
                        <div className="text-sm font-semibold text-blue-900">
                            ✨ Imported from Transform Studio
                        </div>
                        <div className="text-sm text-blue-700 mt-1">
                            Your transformation has been pre-loaded. Add more photos or refine the prompt below.
                        </div>
                    </div>
                    {onDismiss && (
                        <button
                            onClick={onDismiss}
                            className="text-blue-600 hover:text-blue-800 transition-colors"
                        >
                            <X className="w-5 h-5" />
                        </button>
                    )}
                </div>
            </div>
        );
    }

    return null;
}

