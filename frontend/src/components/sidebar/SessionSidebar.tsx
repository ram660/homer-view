import React, { useState, useEffect } from 'react';
import { X, Plus, Clock, CheckCircle2, AlertCircle, Trash2 } from 'lucide-react';
import ADKService, { type SessionState } from '../../services/adkAPI';

interface SessionSidebarProps {
  isOpen: boolean;
  onClose: () => void;
  userId: string;
  onSessionSelect?: (sessionId: string) => void;
}

export const SessionSidebar: React.FC<SessionSidebarProps> = ({
  isOpen,
  onClose,
  userId,
  onSessionSelect
}) => {
  const [sessions, setSessions] = useState<SessionState[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (isOpen && userId) {
      loadSessions();
    }
  }, [isOpen, userId]);

  const loadSessions = async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await ADKService.listUserSessions(userId, 20);
      setSessions(result.sessions || []);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setLoading(false);
    }
  };

  const handleDeleteSession = async (sessionId: string, e: React.MouseEvent) => {
    e.stopPropagation();
    
    if (!confirm('Delete this session? This cannot be undone.')) {
      return;
    }

    try {
      await ADKService.deleteSession(sessionId);
      setSessions(prev => prev.filter(s => s.session_id !== sessionId));
    } catch (err) {
      alert('Failed to delete session: ' + (err as Error).message);
    }
  };

  const getPhaseColor = (phase: string) => {
    switch (phase.toUpperCase()) {
      case 'INTAKE': return 'bg-blue-100 text-blue-800';
      case 'COMPLIANCE': return 'bg-yellow-100 text-yellow-800';
      case 'DESIGN': return 'bg-purple-100 text-purple-800';
      case 'SOURCING': return 'bg-green-100 text-green-800';
      case 'EXECUTION': return 'bg-orange-100 text-orange-800';
      case 'COMPLETED': return 'bg-green-100 text-green-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  const getPhaseIcon = (phase: string) => {
    if (phase.toUpperCase() === 'COMPLETED') {
      return <CheckCircle2 className="w-4 h-4" />;
    }
    if (phase.toUpperCase() === 'ERROR') {
      return <AlertCircle className="w-4 h-4" />;
    }
    return <Clock className="w-4 h-4" />;
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffHours < 24) return `${diffHours}h ago`;
    if (diffDays < 7) return `${diffDays}d ago`;
    return date.toLocaleDateString();
  };

  if (!isOpen) return null;

  return (
    <>
      {/* Backdrop */}
      <div
        className="fixed inset-0 bg-black/30 backdrop-blur-sm z-40 transition-opacity"
        onClick={onClose}
      />

      {/* Sidebar */}
      <div className="fixed right-0 top-0 h-full w-96 bg-white shadow-2xl z-50 flex flex-col animate-slide-in-right">
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-gray-200">
          <div>
            <h2 className="text-xl font-bold text-gray-900">Your Sessions</h2>
            <p className="text-sm text-gray-600">{sessions.length} active projects</p>
          </div>
          <button
            onClick={onClose}
            className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
          >
            <X className="w-5 h-5 text-gray-500" />
          </button>
        </div>

        {/* New Session Button */}
        <div className="px-6 py-4 border-b border-gray-200">
          <button
            onClick={() => {
              onClose();
              window.location.href = '/';
            }}
            className="w-full flex items-center justify-center gap-2 px-4 py-3 bg-gradient-to-r from-primary-500 to-primary-600 hover:from-primary-600 hover:to-primary-700 text-white font-semibold rounded-lg shadow-md hover:shadow-lg transition-all"
          >
            <Plus className="w-5 h-5" />
            New Project
          </button>
        </div>

        {/* Sessions List */}
        <div className="flex-1 overflow-y-auto px-6 py-4">
          {loading && (
            <div className="flex items-center justify-center py-12">
              <div className="w-8 h-8 border-4 border-primary-200 border-t-primary-600 rounded-full animate-spin" />
            </div>
          )}

          {error && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-4">
              <p className="text-sm text-red-800">{error}</p>
              <button
                onClick={loadSessions}
                className="mt-2 text-sm text-red-600 hover:text-red-700 font-medium"
              >
                Try Again
              </button>
            </div>
          )}

          {!loading && !error && sessions.length === 0 && (
            <div className="text-center py-12">
              <div className="text-4xl mb-3">📋</div>
              <p className="text-gray-600 mb-2">No sessions yet</p>
              <p className="text-sm text-gray-500">Start a new project to see it here</p>
            </div>
          )}

          {!loading && sessions.length > 0 && (
            <div className="space-y-3">
              {sessions.map((session) => (
                <div
                  key={session.session_id}
                  onClick={() => {
                    if (onSessionSelect) {
                      onSessionSelect(session.session_id);
                    }
                    onClose();
                  }}
                  className="group bg-gray-50 hover:bg-gray-100 border border-gray-200 rounded-lg p-4 cursor-pointer transition-all hover:shadow-md"
                >
                  {/* Session Header */}
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex-1 min-w-0">
                      <div className="font-semibold text-gray-900 truncate">
                        {session.project_type.charAt(0).toUpperCase() + session.project_type.slice(1)} Project
                      </div>
                      <div className="text-xs text-gray-500 mt-1">
                        {formatDate(session.updated_at)}
                      </div>
                    </div>
                    <button
                      onClick={(e) => handleDeleteSession(session.session_id, e)}
                      className="opacity-0 group-hover:opacity-100 p-1 hover:bg-red-100 rounded transition-all"
                      title="Delete session"
                    >
                      <Trash2 className="w-4 h-4 text-red-600" />
                    </button>
                  </div>

                  {/* Phase Badge */}
                  <div className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium ${getPhaseColor(session.current_phase)}`}>
                    {getPhaseIcon(session.current_phase)}
                    <span>{session.current_phase}</span>
                  </div>

                  {/* User Prompt Preview */}
                  {session.user_prompt && (
                    <div className="mt-3 text-sm text-gray-700 line-clamp-2">
                      "{session.user_prompt}"
                    </div>
                  )}

                  {/* Quick Stats */}
                  <div className="mt-3 flex items-center gap-4 text-xs text-gray-500">
                    {session.bill_of_materials && session.bill_of_materials.length > 0 && (
                      <span>📦 {session.bill_of_materials.length} materials</span>
                    )}
                    {session.design_artifacts && session.design_artifacts.length > 0 && (
                      <span>🎨 {session.design_artifacts.length} designs</span>
                    )}
                    {session.purchase_orders && session.purchase_orders.length > 0 && (
                      <span>🛒 {session.purchase_orders.length} orders</span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="px-6 py-4 border-t border-gray-200 bg-gray-50">
          <div className="flex items-center justify-between text-sm">
            <span className="text-gray-600">Session Storage</span>
            <span className="font-medium text-gray-900">Firestore</span>
          </div>
        </div>
      </div>

      <style>{`
        @keyframes slide-in-right {
          from {
            transform: translateX(100%);
          }
          to {
            transform: translateX(0);
          }
        }
        
        .animate-slide-in-right {
          animation: slide-in-right 0.3s ease-out;
        }

        .line-clamp-2 {
          display: -webkit-box;
          -webkit-line-clamp: 2;
          -webkit-box-orient: vertical;
          overflow: hidden;
        }
      `}</style>
    </>
  );
};
