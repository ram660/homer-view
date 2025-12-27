import React, { useState, useEffect } from 'react';
import { AppShell } from '../components/layout/AppShell';
import { Search, SlidersHorizontal, Heart } from 'lucide-react';
import { api, type Design } from '../services/api';
import { ErrorBoundary } from '../components/shared';

const ExplorePageContent: React.FC = () => {
  const [designs, setDesigns] = useState<Design[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedStyle, setSelectedStyle] = useState<string>('');
  const [selectedRoom, setSelectedRoom] = useState<string>('');

  const styles = ['modern', 'rustic', 'coastal', 'industrial', 'traditional', 'scandinavian'];
  const rooms = ['kitchen', 'bathroom', 'living_room', 'bedroom', 'dining_room'];

  useEffect(() => {
    loadDesigns();
  }, [selectedStyle, selectedRoom]);

  const loadDesigns = async () => {
    setLoading(true);
    try {
      const results = await api.searchDesigns({
        query: searchQuery,
        style: selectedStyle || undefined,
        room_type: selectedRoom || undefined
      });
      setDesigns(results);
    } catch (error) {
      console.error('Failed to load designs:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = () => {
    loadDesigns();
  };

  return (
    <AppShell>
      <div className="h-full flex flex-col bg-gray-50 dark:bg-gray-900">
        {/* Header */}
        <div className="border-b border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 px-6 py-4">
          <div className="flex items-start gap-3 mb-4">
            <div className="p-2 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg">
              <SlidersHorizontal className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-gray-900 dark:text-white">Explore Designs</h1>
              <p className="text-sm text-gray-600 dark:text-gray-400">Discover inspiration for your next project</p>
            </div>
          </div>

          {/* Search Bar */}
          <div className="flex gap-3 mb-4">
            <div className="flex-1 relative">
              <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
                placeholder="Search for design ideas..."
                className="w-full pl-12 pr-4 py-3 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 bg-white dark:bg-gray-800 text-gray-900 dark:text-white placeholder-gray-500 dark:placeholder-gray-400"
              />
            </div>
            <button
              onClick={handleSearch}
              className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 font-medium"
            >
              Search
            </button>
          </div>

          {/* Filters */}
          <div className="flex gap-4">
            <div>
              <label className="text-sm text-gray-600 dark:text-gray-400 mb-2 block">Style</label>
              <select
                value={selectedStyle}
                onChange={(e) => setSelectedStyle(e.target.value)}
                className="px-4 py-2 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 bg-white dark:bg-gray-800 text-gray-900 dark:text-white"
              >
                <option value="">All Styles</option>
                {styles.map((style) => (
                  <option key={style} value={style}>
                    {style.charAt(0).toUpperCase() + style.slice(1)}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="text-sm text-gray-600 dark:text-gray-400 mb-2 block">Room Type</label>
              <select
                value={selectedRoom}
                onChange={(e) => setSelectedRoom(e.target.value)}
                className="px-4 py-2 border border-gray-200 dark:border-gray-700 rounded-lg focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 bg-white dark:bg-gray-800 text-gray-900 dark:text-white"
              >
                <option value="">All Rooms</option>
                {rooms.map((room) => (
                  <option key={room} value={room}>
                    {room.replace('_', ' ').replace(/\b\w/g, (l) => l.toUpperCase())}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </div>

        {/* Main Content */}
        <div className="flex-1 overflow-y-auto px-6 py-6">
          <div className="max-w-7xl mx-auto">
            {loading ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {[1, 2, 3, 4, 5, 6].map(i => (
                  <div key={i} className="animate-pulse">
                    <div className="bg-gray-200 dark:bg-gray-700 aspect-[4/3] rounded-lg mb-3"></div>
                    <div className="h-4 bg-gray-200 dark:bg-gray-700 rounded w-3/4 mb-2"></div>
                    <div className="h-3 bg-gray-200 dark:bg-gray-700 rounded w-1/2"></div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {designs.map((design) => (
                  <div
                    key={design.design_id}
                    className="bg-white dark:bg-gray-800 rounded-xl overflow-hidden border border-gray-200 dark:border-gray-700 hover:shadow-lg transition-all group cursor-pointer"
                  >
                    <div className="relative aspect-[4/3] bg-gray-100 dark:bg-gray-700">
                      {/* In production, would use real image URLs */}
                      <div className="absolute inset-0 bg-gradient-to-br from-blue-100 dark:from-blue-900/20 to-gray-200 dark:to-gray-700 flex items-center justify-center text-gray-400 dark:text-gray-500">
                        <SlidersHorizontal className="w-16 h-16 opacity-50" />
                      </div>
                      <button className="absolute top-3 right-3 w-10 h-10 bg-white/90 dark:bg-gray-800/90 hover:bg-white dark:hover:bg-gray-800 rounded-full flex items-center justify-center shadow-sm opacity-0 group-hover:opacity-100 transition-opacity">
                        <Heart className="w-5 h-5 text-gray-600 dark:text-gray-300" />
                      </button>
                    </div>
                    <div className="p-4">
                      <h3 className="font-semibold text-gray-900 dark:text-white mb-1">{design.title}</h3>
                      <p className="text-sm text-gray-600 dark:text-gray-400 mb-2 line-clamp-2">{design.description}</p>
                      <div className="flex items-center justify-between">
                        <div className="flex gap-2">
                          <span className="px-2 py-1 bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 text-xs rounded-full capitalize">
                            {design.style}
                          </span>
                          <span className="px-2 py-1 bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 text-xs rounded-full capitalize">
                            {design.room_type.replace('_', ' ')}
                          </span>
                        </div>
                        <div className="flex items-center gap-1 text-xs text-gray-500 dark:text-gray-400">
                          <Heart className="w-3.5 h-3.5" />
                          {design.likes_count}
                        </div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {!loading && designs.length === 0 && (
              <div className="text-center py-16">
                <SlidersHorizontal className="w-16 h-16 mx-auto mb-4 text-gray-300 dark:text-gray-600" />
                <p className="text-gray-600 dark:text-gray-400">No designs found. Try adjusting your filters.</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </AppShell>
  );
};

// Wrap with ErrorBoundary for production error handling
export const ExplorePage: React.FC = () => (
  <ErrorBoundary showDetails={import.meta.env.DEV}>
    <ExplorePageContent />
  </ErrorBoundary>
);
