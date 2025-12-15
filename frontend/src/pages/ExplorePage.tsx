import React, { useState, useEffect } from 'react';
import { MainLayout } from '../components/layout/MainLayout';
import { Search, SlidersHorizontal, Heart } from 'lucide-react';
import { api, type Design } from '../services/api';

export const ExplorePage: React.FC = () => {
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
    <MainLayout showProjectSidebar={true} showContextSidebar={false}>
      <div className="min-h-screen-minus-header bg-slate-50">
        {/* Header */}
        <div className="bg-white border-b border-slate-200">
          <div className="max-w-7xl mx-auto px-6 py-6">
            <h1 className="text-3xl font-bold text-slate-900 mb-2">Explore Designs</h1>
            <p className="text-slate-600">Discover inspiration for your next project</p>

            {/* Search Bar */}
            <div className="mt-6 flex gap-3">
              <div className="flex-1 relative">
                <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-400" />
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
                  placeholder="Search for design ideas..."
                  className="w-full pl-12 pr-4 py-3 border border-slate-200 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500"
                />
              </div>
              <button
                onClick={handleSearch}
                className="px-6 py-3 bg-primary-600 text-white rounded-lg hover:bg-primary-700 font-medium"
              >
                Search
              </button>
            </div>

            {/* Filters */}
            <div className="mt-4 flex gap-4">
              <div>
                <label className="text-sm text-slate-600 mb-2 block">Style</label>
                <select
                  value={selectedStyle}
                  onChange={(e) => setSelectedStyle(e.target.value)}
                  className="px-4 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500"
                >
                  <option value="">All Styles</option>
                  {styles.map(style => (
                    <option key={style} value={style}>{style.charAt(0).toUpperCase() + style.slice(1)}</option>
                  ))}
                </select>
              </div>

              <div>
                <label className="text-sm text-slate-600 mb-2 block">Room Type</label>
                <select
                  value={selectedRoom}
                  onChange={(e) => setSelectedRoom(e.target.value)}
                  className="px-4 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500"
                >
                  <option value="">All Rooms</option>
                  {rooms.map(room => (
                    <option key={room} value={room}>{room.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}</option>
                  ))}
                </select>
              </div>
            </div>
          </div>
        </div>

        {/* Design Grid */}
        <div className="max-w-7xl mx-auto px-6 py-6">
          {loading ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {[1, 2, 3, 4, 5, 6].map(i => (
                <div key={i} className="animate-pulse">
                  <div className="bg-slate-200 aspect-[4/3] rounded-lg mb-3"></div>
                  <div className="h-4 bg-slate-200 rounded w-3/4 mb-2"></div>
                  <div className="h-3 bg-slate-200 rounded w-1/2"></div>
                </div>
              ))}
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {designs.map((design) => (
                <div
                  key={design.design_id}
                  className="bg-white rounded-xl overflow-hidden border border-slate-200 hover:shadow-lg transition-all group cursor-pointer"
                >
                  <div className="relative aspect-[4/3] bg-slate-100">
                    {/* In production, would use real image URLs */}
                    <div className="absolute inset-0 bg-gradient-to-br from-primary-100 to-slate-200 flex items-center justify-center text-slate-400">
                      <SlidersHorizontal className="w-16 h-16 opacity-50" />
                    </div>
                    <button className="absolute top-3 right-3 w-10 h-10 bg-white/90 hover:bg-white rounded-full flex items-center justify-center shadow-sm opacity-0 group-hover:opacity-100 transition-opacity">
                      <Heart className="w-5 h-5 text-slate-600" />
                    </button>
                  </div>
                  <div className="p-4">
                    <h3 className="font-semibold text-slate-900 mb-1">{design.title}</h3>
                    <p className="text-sm text-slate-600 mb-2 line-clamp-2">{design.description}</p>
                    <div className="flex items-center justify-between">
                      <div className="flex gap-2">
                        <span className="px-2 py-1 bg-slate-100 text-slate-700 text-xs rounded-full capitalize">
                          {design.style}
                        </span>
                        <span className="px-2 py-1 bg-slate-100 text-slate-700 text-xs rounded-full capitalize">
                          {design.room_type.replace('_', ' ')}
                        </span>
                      </div>
                      <div className="flex items-center gap-1 text-xs text-slate-500">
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
              <SlidersHorizontal className="w-16 h-16 mx-auto mb-4 text-slate-300" />
              <p className="text-slate-600">No designs found. Try adjusting your filters.</p>
            </div>
          )}
        </div>
      </div>
    </MainLayout>
  );
};
