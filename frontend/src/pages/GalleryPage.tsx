import React, { useState, useEffect } from 'react';
import { Image, Filter, Heart, Eye, Calendar, Tag } from 'lucide-react';
import { AppShell } from '../components/layout/AppShell';
import { ErrorBoundary } from '../components/shared';

interface Creation {
  id: string;
  session_id: string;
  creation_type: string;
  title: string;
  description?: string;
  original_image_url?: string;
  generated_image_url?: string;
  thumbnail_url?: string;
  project_type?: string;
  style?: string;
  estimated_cost_diy?: number;
  estimated_cost_professional?: number;
  is_favorite: boolean;
  is_public: boolean;
  view_count: number;
  tags?: string[];
  created_at: string;
}

const GalleryPageContent: React.FC = () => {
  const [creations, setCreations] = useState<Creation[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Filters
  const [filterType, setFilterType] = useState<string>('all');
  const [filterProjectType, setFilterProjectType] = useState<string>('all');
  const [showFavoritesOnly, setShowFavoritesOnly] = useState(false);
  const [selectedCreation, setSelectedCreation] = useState<Creation | null>(null);

  useEffect(() => {
    fetchCreations();
  }, [filterType, filterProjectType, showFavoritesOnly]);

  const fetchCreations = async () => {
    setLoading(true);
    setError(null);

    try {
      const params = new URLSearchParams();
      if (filterType !== 'all') params.append('creation_type', filterType);
      if (filterProjectType !== 'all') params.append('project_type', filterProjectType);
      if (showFavoritesOnly) params.append('is_favorite', 'true');
      params.append('limit', '50');
      params.append('sort_by', 'created_at');
      params.append('sort_order', 'desc');

      const response = await fetch(`/api/v1/gallery/creations?${params.toString()}`);

      if (!response.ok) {
        throw new Error('Failed to fetch creations');
      }

      const data = await response.json();
      setCreations(data.creations || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load gallery');
      console.error('Error fetching creations:', err);
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  };

  const getTypeLabel = (type: string) => {
    const labels: Record<string, string> = {
      'transformation': 'Transformation',
      'generated_image': 'AI Generated',
      'diy_guide': 'DIY Guide',
      'variation': 'Variation',
      'analysis': 'Analysis'
    };
    return labels[type] || type;
  };

  return (
    <AppShell>
      <div className="h-full flex flex-col bg-gray-50 dark:bg-gray-900">
        {/* Header */}
        <div className="border-b border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 px-6 py-4">
          <div className="flex items-start gap-3 mb-3">
            <div className="p-2 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg">
              <Image className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-gray-900 dark:text-white">Gallery</h1>
              <p className="text-sm text-gray-600 dark:text-gray-400">Browse your saved transformations and plans</p>
            </div>
          </div>

          {/* Filters */}
          <div className="flex flex-wrap gap-4 items-center">
            <div className="flex items-center gap-2">
              <Filter className="w-5 h-5 text-gray-400" />
              <span className="text-sm font-medium text-gray-700 dark:text-gray-300">Filters:</span>
            </div>

            <select
              value={filterType}
              onChange={(e) => setFilterType(e.target.value)}
              className="px-3 py-2 border border-gray-200 dark:border-gray-700 rounded-lg text-sm focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 bg-white dark:bg-gray-800 text-gray-900 dark:text-white"
            >
              <option value="all">All Types</option>
              <option value="transformation">Transformations</option>
              <option value="generated_image">AI Generated</option>
              <option value="diy_guide">DIY Guides</option>
            </select>

            <select
              value={filterProjectType}
              onChange={(e) => setFilterProjectType(e.target.value)}
              className="px-3 py-2 border border-gray-200 dark:border-gray-700 rounded-lg text-sm focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 bg-white dark:bg-gray-800 text-gray-900 dark:text-white"
            >
              <option value="all">All Projects</option>
              <option value="kitchen">Kitchen</option>
              <option value="bathroom">Bathroom</option>
              <option value="living_room">Living Room</option>
              <option value="bedroom">Bedroom</option>
              <option value="exterior">Exterior</option>
            </select>

            <button
              onClick={() => setShowFavoritesOnly(!showFavoritesOnly)}
              className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-colors border ${showFavoritesOnly
                ? 'bg-red-100 dark:bg-red-900/20 text-red-700 dark:text-red-400 border-red-200 dark:border-red-800'
                : 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 border-gray-200 dark:border-gray-700 hover:bg-gray-200 dark:hover:bg-gray-700'
                }`}
            >
              <Heart className={`w-4 h-4 ${showFavoritesOnly ? 'fill-current' : ''}`} />
              Favorites Only
            </button>

            <div className="ml-auto text-sm text-gray-500 dark:text-gray-400">
              {creations.length} {creations.length === 1 ? 'item' : 'items'}
            </div>
          </div>
        </div>

        {/* Main Content */}
        <div className="flex-1 overflow-y-auto px-6 py-6">
          <div className="max-w-7xl mx-auto">
            {loading ? (
              <div className="flex items-center justify-center h-64">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
              </div>
            ) : error ? (
              <div className="text-center py-12">
                <p className="text-red-700 dark:text-red-400">{error}</p>
                <button
                  onClick={fetchCreations}
                  className="mt-4 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
                >
                  Retry
                </button>
              </div>
            ) : creations.length === 0 ? (
              <div className="text-center py-12">
                <Image className="w-16 h-16 text-gray-300 dark:text-gray-600 mx-auto mb-4" />
                <h3 className="text-lg font-medium text-gray-900 dark:text-white mb-2">No creations yet</h3>
                <p className="text-gray-500 dark:text-gray-400">Start creating transformations to see them here!</p>
              </div>
            ) : (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
                {creations.map((creation) => (
                  <div
                    key={creation.id}
                    onClick={() => setSelectedCreation(creation)}
                    className="bg-white rounded-lg shadow-sm hover:shadow-md transition-shadow cursor-pointer overflow-hidden border border-slate-200"
                  >
                    {/* Image */}
                    <div className="aspect-square bg-slate-100 relative">
                      {creation.thumbnail_url || creation.generated_image_url ? (
                        <img
                          src={creation.thumbnail_url || creation.generated_image_url}
                          alt={creation.title}
                          className="w-full h-full object-cover"
                        />
                      ) : (
                        <div className="w-full h-full flex items-center justify-center">
                          <Image className="w-12 h-12 text-slate-300" />
                        </div>
                      )}

                      {/* Type Badge */}
                      <div className="absolute top-2 left-2">
                        <span className="px-2 py-1 bg-primary-600 text-white text-xs font-medium rounded">
                          {getTypeLabel(creation.creation_type)}
                        </span>
                      </div>

                      {/* Favorite Icon */}
                      {creation.is_favorite && (
                        <div className="absolute top-2 right-2">
                          <Heart className="w-5 h-5 text-danger-500 fill-current" />
                        </div>
                      )}
                    </div>

                    {/* Content */}
                    <div className="p-4">
                      <h3 className="font-semibold text-slate-900 mb-1 line-clamp-2">
                        {creation.title}
                      </h3>

                      {creation.description && (
                        <p className="text-sm text-slate-600 mb-3 line-clamp-2">
                          {creation.description}
                        </p>
                      )}

                      {/* Metadata */}
                      <div className="flex items-center gap-4 text-xs text-slate-500">
                        <div className="flex items-center gap-1">
                          <Calendar className="w-3 h-3" />
                          {formatDate(creation.created_at)}
                        </div>
                        <div className="flex items-center gap-1">
                          <Eye className="w-3 h-3" />
                          {creation.view_count}
                        </div>
                      </div>

                      {/* Tags */}
                      {creation.tags && creation.tags.length > 0 && (
                        <div className="flex flex-wrap gap-1 mt-3">
                          {creation.tags.slice(0, 3).map((tag, idx) => (
                            <span
                              key={idx}
                              className="px-2 py-0.5 bg-slate-100 text-slate-600 text-xs rounded"
                            >
                              {tag}
                            </span>
                          ))}
                          {creation.tags.length > 3 && (
                            <span className="px-2 py-0.5 bg-slate-100 text-slate-600 text-xs rounded">
                              +{creation.tags.length - 3}
                            </span>
                          )}
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Detail Modal */}
          {selectedCreation && (
            <div
              className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50"
              onClick={() => setSelectedCreation(null)}
            >
              <div
                className="bg-white rounded-lg max-w-4xl w-full max-h-[90vh] overflow-y-auto"
                onClick={(e) => e.stopPropagation()}
              >
                <div className="p-6">
                  <div className="flex items-start justify-between mb-4">
                    <div>
                      <h2 className="text-2xl font-bold text-slate-900">{selectedCreation.title}</h2>
                      <p className="text-sm text-slate-500 mt-1">
                        {getTypeLabel(selectedCreation.creation_type)} • {formatDate(selectedCreation.created_at)}
                      </p>
                    </div>
                    <button
                      onClick={() => setSelectedCreation(null)}
                      className="text-slate-400 hover:text-slate-600"
                    >
                      ✕
                    </button>
                  </div>

                  {/* Image */}
                  {selectedCreation.generated_image_url && (
                    <img
                      src={selectedCreation.generated_image_url}
                      alt={selectedCreation.title}
                      className="w-full rounded-lg mb-4"
                    />
                  )}

                  {/* Description */}
                  {selectedCreation.description && (
                    <div className="mb-4">
                      <h3 className="font-semibold text-slate-900 mb-2">Description</h3>
                      <p className="text-slate-700">{selectedCreation.description}</p>
                    </div>
                  )}

                  {/* Metadata Grid */}
                  <div className="grid grid-cols-2 gap-4 mb-4">
                    {selectedCreation.project_type && (
                      <div>
                        <span className="text-sm font-medium text-slate-500">Project Type</span>
                        <p className="text-slate-900 capitalize">{selectedCreation.project_type}</p>
                      </div>
                    )}
                    {selectedCreation.style && (
                      <div>
                        <span className="text-sm font-medium text-slate-500">Style</span>
                        <p className="text-slate-900 capitalize">{selectedCreation.style}</p>
                      </div>
                    )}
                    {selectedCreation.estimated_cost_diy && (
                      <div>
                        <span className="text-sm font-medium text-slate-500">Est. DIY Cost</span>
                        <p className="text-slate-900">${selectedCreation.estimated_cost_diy.toLocaleString()}</p>
                      </div>
                    )}
                    {selectedCreation.estimated_cost_professional && (
                      <div>
                        <span className="text-sm font-medium text-slate-500">Est. Professional Cost</span>
                        <p className="text-slate-900">${selectedCreation.estimated_cost_professional.toLocaleString()}</p>
                      </div>
                    )}
                  </div>

                  {/* Tags */}
                  {selectedCreation.tags && selectedCreation.tags.length > 0 && (
                    <div className="mb-4">
                      <h3 className="font-semibold text-slate-900 mb-2">Tags</h3>
                      <div className="flex flex-wrap gap-2">
                        {selectedCreation.tags.map((tag, idx) => (
                          <span
                            key={idx}
                            className="px-3 py-1 bg-primary-50 text-primary-700 text-sm rounded-full"
                          >
                            {tag}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </AppShell>
  );
};

// Wrap with ErrorBoundary for production error handling
const GalleryPage: React.FC = () => (
  <ErrorBoundary showDetails={import.meta.env.DEV}>
    <GalleryPageContent />
  </ErrorBoundary>
);

export default GalleryPage;
