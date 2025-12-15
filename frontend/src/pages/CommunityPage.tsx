import React, { useState, useEffect } from 'react';
import { MainLayout } from '../components/layout/MainLayout';
import { Heart, MessageCircle, TrendingUp, Clock } from 'lucide-react';
import { api, type CommunityPost } from '../services/api';

export const CommunityPage: React.FC = () => {
  const [posts, setPosts] = useState<CommunityPost[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<'latest' | 'trending' | 'featured'>('latest');

  useEffect(() => {
    loadFeed();
  }, [filter]);

  const loadFeed = async () => {
    setLoading(true);
    try {
      const feedPosts = await api.getCommunityFeed(filter);
      setPosts(feedPosts);
    } catch (error) {
      console.error('Failed to load community feed:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <MainLayout showProjectSidebar={true} showContextSidebar={false}>
      <div className="min-h-screen-minus-header bg-slate-50">
        {/* Header */}
        <div className="bg-white border-b border-slate-200">
          <div className="max-w-4xl mx-auto px-6 py-6">
            <h1 className="text-3xl font-bold text-slate-900 mb-2">Community</h1>
            <p className="text-slate-600">See what others are building</p>

            {/* Filter Tabs */}
            <div className="mt-6 flex gap-2">
              <button
                onClick={() => setFilter('latest')}
                className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                  filter === 'latest'
                    ? 'bg-primary-600 text-white'
                    : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
                }`}
              >
                <Clock className="w-4 h-4 inline mr-2" />
                Latest
              </button>
              <button
                onClick={() => setFilter('trending')}
                className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                  filter === 'trending'
                    ? 'bg-primary-600 text-white'
                    : 'bg-slate-100 text-slate-700 hover:bg-slate-200'
                }`}
              >
                <TrendingUp className="w-4 h-4 inline mr-2" />
                Trending
              </button>
            </div>
          </div>
        </div>

        {/* Feed */}
        <div className="max-w-4xl mx-auto px-6 py-6 space-y-6">
          {loading ? (
            [1, 2, 3].map(i => (
              <div key={i} className="bg-white rounded-xl p-6 border border-slate-200 animate-pulse">
                <div className="h-6 bg-slate-200 rounded w-1/3 mb-4"></div>
                <div className="h-64 bg-slate-200 rounded mb-4"></div>
                <div className="h-4 bg-slate-200 rounded w-full mb-2"></div>
                <div className="h-4 bg-slate-200 rounded w-2/3"></div>
              </div>
            ))
          ) : (
            posts.map((post) => (
              <div key={post.post_id} className="bg-white rounded-xl border border-slate-200 overflow-hidden hover:shadow-md transition-all">
                {/* Post Header */}
                <div className="p-4 border-b border-slate-100">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-full bg-gradient-to-br from-primary-400 to-primary-600"></div>
                    <div className="flex-1">
                      <h3 className="font-semibold text-slate-900">{post.title}</h3>
                      <p className="text-sm text-slate-500">
                        {new Date(post.created_at).toLocaleDateString()}
                      </p>
                    </div>
                  </div>
                </div>

                {/* Before/After Images */}
                {(post.before_image_url || post.after_image_url) && (
                  <div className="grid grid-cols-2 gap-0.5 bg-slate-200">
                    <div className="aspect-square bg-slate-100 flex items-center justify-center">
                      <span className="text-slate-400 text-sm">Before</span>
                    </div>
                    <div className="aspect-square bg-gradient-to-br from-primary-100 to-slate-100 flex items-center justify-center">
                      <span className="text-slate-400 text-sm">After</span>
                    </div>
                  </div>
                )}

                {/* Post Content */}
                <div className="p-4">
                  <p className="text-slate-700 mb-4">{post.description}</p>

                  {/* Stats */}
                  <div className="flex gap-4 text-sm text-slate-600 mb-4">
                    {post.budget_cad && (
                      <div className="flex items-center gap-1">
                        <span className="font-medium">Budget:</span>
                        <span>${post.budget_cad.toLocaleString()}</span>
                      </div>
                    )}
                    {post.timeline_days && (
                      <div className="flex items-center gap-1">
                        <span className="font-medium">Timeline:</span>
                        <span>{post.timeline_days} days</span>
                      </div>
                    )}
                    {post.diy_percentage !== null && (
                      <div className="flex items-center gap-1">
                        <span className="font-medium">DIY:</span>
                        <span>{post.diy_percentage}%</span>
                      </div>
                    )}
                  </div>

                  {/* Actions */}
                  <div className="flex items-center gap-4 pt-3 border-t border-slate-100">
                    <button className="flex items-center gap-2 text-slate-600 hover:text-primary-600 transition-colors">
                      <Heart className="w-5 h-5" />
                      <span className="font-medium">{post.likes_count}</span>
                    </button>
                    <button className="flex items-center gap-2 text-slate-600 hover:text-primary-600 transition-colors">
                      <MessageCircle className="w-5 h-5" />
                      <span className="font-medium">Comment</span>
                    </button>
                  </div>
                </div>
              </div>
            ))
          )}

          {!loading && posts.length === 0 && (
            <div className="text-center py-16">
              <Heart className="w-16 h-16 mx-auto mb-4 text-slate-300" />
              <p className="text-slate-600">No posts yet. Be the first to share your project!</p>
            </div>
          )}
        </div>
      </div>
    </MainLayout>
  );
};
