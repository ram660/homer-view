import React, { useState, useEffect } from 'react';
import { AppShell } from '../components/layout/AppShell';
import { Heart, MessageCircle, TrendingUp, Clock, Users } from 'lucide-react';
import { api, type CommunityPost } from '../services/api';
import { ErrorBoundary } from '../components/shared';

const CommunityPageContent: React.FC = () => {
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
    <AppShell>
      <div className="h-full flex flex-col bg-gray-50 dark:bg-gray-900">
        {/* Header */}
        <div className="border-b border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 px-6 py-4">
          <div className="flex items-start gap-3 mb-4">
            <div className="p-2 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg">
              <Users className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-gray-900 dark:text-white">Community</h1>
              <p className="text-sm text-gray-600 dark:text-gray-400">See what others are building</p>
            </div>
          </div>

          {/* Filters */}
          <div className="flex gap-2">
            <button
              onClick={() => setFilter('latest')}
              className={`px-4 py-2 rounded-lg font-medium transition-colors ${filter === 'latest'
                ? 'bg-blue-600 text-white'
                : 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700'
                }`}
            >
              <Clock className="w-4 h-4 inline mr-2" />
              Latest
            </button>
            <button
              onClick={() => setFilter('trending')}
              className={`px-4 py-2 rounded-lg font-medium transition-colors ${filter === 'trending'
                ? 'bg-blue-600 text-white'
                : 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-700'
                }`}
            >
              <TrendingUp className="w-4 h-4 inline mr-2" />
              Trending
            </button>
          </div>
        </div>

        {/* Main Content */}
        <div className="flex-1 overflow-y-auto px-6 py-6">
          <div className="max-w-4xl mx-auto">
            <div className="space-y-6">
              {loading ? (
                [1, 2, 3].map(i => (
                  <div key={i} className="bg-white dark:bg-gray-800 rounded-xl p-6 border border-gray-200 dark:border-gray-700 animate-pulse">
                    <div className="h-6 bg-gray-200 dark:bg-gray-700 rounded w-1/3 mb-4"></div>
                    <div className="h-64 bg-gray-200 dark:bg-gray-700 rounded mb-4"></div>
                    <div className="h-4 bg-gray-200 dark:bg-gray-700 rounded w-full mb-2"></div>
                    <div className="h-4 bg-gray-200 dark:bg-gray-700 rounded w-2/3"></div>
                  </div>
                ))
              ) : (
                posts.map((post) => (
                  <div key={post.post_id} className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 overflow-hidden hover:shadow-md transition-all">
                    {/* Post Header */}
                    <div className="p-4 border-b border-gray-100 dark:border-gray-700">
                      <div className="flex items-center gap-3">
                        <div className="w-10 h-10 rounded-full bg-gradient-to-br from-blue-400 to-blue-600"></div>
                        <div className="flex-1">
                          <h3 className="font-semibold text-gray-900 dark:text-white">{post.title}</h3>
                          <p className="text-sm text-gray-500 dark:text-gray-400">
                            {new Date(post.created_at).toLocaleDateString()}
                          </p>
                        </div>
                      </div>
                    </div>

                    {/* Before/After Images */}
                    {(post.before_image_url || post.after_image_url) && (
                      <div className="grid grid-cols-2">
                        <div className="aspect-square bg-gray-100 dark:bg-gray-700 relative overflow-hidden">
                          {post.before_image_url ? (
                            <>
                              <img
                                src={post.before_image_url}
                                alt="Before"
                                className="w-full h-full object-cover"
                                loading="lazy"
                              />
                              <div className="absolute bottom-2 left-2 px-2 py-1 rounded bg-white/80 dark:bg-gray-800/80 text-xs font-medium text-gray-700 dark:text-gray-300">
                                Before
                              </div>
                            </>
                          ) : (
                            <div className="w-full h-full flex items-center justify-center">
                              <span className="text-gray-400 dark:text-gray-500 text-sm">Before</span>
                            </div>
                          )}
                        </div>

                        <div className="aspect-square bg-gray-100 dark:bg-gray-700 relative overflow-hidden">
                          {post.after_image_url ? (
                            <>
                              <img
                                src={post.after_image_url}
                                alt="After"
                                className="w-full h-full object-cover"
                                loading="lazy"
                              />
                              <div className="absolute bottom-2 left-2 px-2 py-1 rounded bg-white/80 dark:bg-gray-800/80 text-xs font-medium text-gray-700 dark:text-gray-300">
                                After
                              </div>
                            </>
                          ) : (
                            <div className="w-full h-full flex items-center justify-center">
                              <span className="text-gray-400 dark:text-gray-500 text-sm">After</span>
                            </div>
                          )}
                        </div>
                      </div>
                    )}

                    {/* Post Content */}
                    <div className="p-4">
                      <p className="text-gray-700 dark:text-gray-300 mb-4">{post.description}</p>

                      {/* Stats */}
                      <div className="flex gap-4 text-sm text-gray-600 dark:text-gray-400 mb-4">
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
                      <div className="flex items-center gap-4 pt-3 border-t border-gray-100 dark:border-gray-700">
                        <button className="flex items-center gap-2 text-gray-600 dark:text-gray-400 hover:text-blue-600 dark:hover:text-blue-400 transition-colors">
                          <Heart className="w-5 h-5" />
                          <span className="font-medium">{post.likes_count}</span>
                        </button>
                        <button className="flex items-center gap-2 text-gray-600 dark:text-gray-400 hover:text-blue-600 dark:hover:text-blue-400 transition-colors">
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
                  <Heart className="w-16 h-16 mx-auto mb-4 text-gray-300 dark:text-gray-600" />
                  <p className="text-gray-600 dark:text-gray-400">No posts yet. Be the first to share your project!</p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
};

// Wrap with ErrorBoundary for production error handling
export const CommunityPage: React.FC = () => (
  <ErrorBoundary showDetails={import.meta.env.DEV}>
    <CommunityPageContent />
  </ErrorBoundary>
);
