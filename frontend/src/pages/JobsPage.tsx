import React from 'react';
import {
  Search,
  MapPin,
  Star,
  Shield,
  Clock,
  DollarSign,
  Plus,
  Briefcase
} from 'lucide-react';
import { AppShell } from '../components/layout/AppShell';
import { Button } from '../components/shared/Button';
import { ErrorBoundary } from '../components/shared';

const JobsPageContent: React.FC = () => {
  const contractors = [
    {
      id: 1,
      name: 'ABC Contractors',
      subtitle: 'Kitchen & Bathroom Specialists',
      location: 'Seattle, WA',
      price: '$$$',
      experience: '15 years',
      rating: 4.9,
      reviews: 234,
      verified: true
    },
    {
      id: 2,
      name: 'XYZ Remodeling',
      subtitle: 'Full Home Renovations',
      location: 'Seattle, WA',
      price: '$$',
      experience: '8 years',
      rating: 4.7,
      reviews: 156,
      verified: true
    },
    {
      id: 3,
      name: 'Smith & Sons',
      subtitle: 'General Contracting',
      location: 'Bellevue, WA',
      price: '$$$',
      experience: '20 years',
      rating: 4.8,
      reviews: 89,
      verified: false
    }
  ];

  return (
    <AppShell>
      <div className="h-full flex flex-col bg-gray-50 dark:bg-gray-900">
        {/* Header */}
        <div className="border-b border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 px-6 py-4">
          <div className="flex items-start gap-3 mb-4">
            <div className="p-2 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg">
              <Briefcase className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-gray-900 dark:text-white">Jobs & Contractors</h1>
              <p className="text-sm text-gray-600 dark:text-gray-400">Find professionals for your project</p>
            </div>
            <Button className="ml-auto flex items-center gap-2">
              <Plus className="w-4 h-4" />
              Post Job
            </Button>
          </div>

          {/* Tabs & Search */}
          <div className="flex flex-col sm:flex-row gap-4 justify-between items-center">
            <div className="flex p-1 bg-gray-100 dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
              <button className="px-4 py-2 bg-blue-600 text-white rounded-md text-sm font-medium shadow-sm transition-all">Find Contractors</button>
              <button className="px-4 py-2 text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white rounded-md text-sm font-medium transition-colors">My Jobs</button>
            </div>

            <div className="relative w-full sm:w-80">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
              <input
                type="text"
                placeholder="Search contractors by name, specialty..."
                className="w-full pl-9 pr-4 py-2 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg text-sm shadow-sm focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 text-gray-900 dark:text-white placeholder-gray-500 dark:placeholder-gray-400"
              />
            </div>
          </div>
        </div>

        {/* Main Content */}
        <div className="flex-1 overflow-y-auto">
          <div className="flex h-full">

            {/* Filters Sidebar */}
            <aside className="w-64 bg-white dark:bg-gray-800 border-r border-gray-200 dark:border-gray-700 p-6 hidden md:block overflow-y-auto">
              <h2 className="text-lg font-bold text-gray-900 dark:text-white mb-6">Filters</h2>

              <div className="space-y-6">
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Location</label>
                  <input
                    type="text"
                    placeholder="Enter zip code"
                    className="w-full px-3 py-2 bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg text-sm focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 text-gray-900 dark:text-white"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Specialty</label>
                  <div className="space-y-2">
                    {['Kitchen', 'Bathroom', 'Flooring', 'Painting', 'Electrical', 'Plumbing'].map(item => (
                      <label key={item} className="flex items-center gap-2">
                        <input type="checkbox" className="rounded border-gray-300 dark:border-gray-600 text-blue-600 focus:ring-blue-500" />
                        <span className="text-sm text-gray-600 dark:text-gray-400">{item}</span>
                      </label>
                    ))}
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Budget</label>
                  <div className="space-y-2">
                    {['$', '$$', '$$$', '$$$$', '$$$$$'].map(item => (
                      <label key={item} className="flex items-center gap-2">
                        <input type="checkbox" className="rounded border-gray-300 dark:border-gray-600 text-blue-600 focus:ring-blue-500" />
                        <span className="text-sm text-gray-600 dark:text-gray-400">{item}</span>
                      </label>
                    ))}
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Minimum Rating</label>
                  <div className="space-y-2">
                    {[4, 3, 2, 1].map(stars => (
                      <label key={stars} className="flex items-center gap-2">
                        <input type="radio" name="rating" className="border-gray-300 dark:border-gray-600 text-blue-600 focus:ring-blue-500" />
                        <span className="flex items-center gap-1 text-sm text-gray-600 dark:text-gray-400">
                          <Star className="w-3 h-3 fill-yellow-400 text-yellow-400" />
                          {stars}+
                        </span>
                      </label>
                    ))}
                  </div>
                </div>
              </div>
            </aside>

            {/* Contractor Cards */}
            <div className="flex-1 overflow-y-auto p-6">
              <div className="max-w-4xl mx-auto space-y-4">
                {contractors.map((contractor) => (
                  <div key={contractor.id} className="bg-white dark:bg-gray-800 rounded-xl border border-gray-200 dark:border-gray-700 p-6 hover:shadow-md transition-all duration-200">
                    <div className="flex justify-between items-start mb-4">
                      <div className="flex gap-4">
                        <div className="w-16 h-16 bg-gradient-to-br from-gray-100 dark:from-gray-700 to-gray-200 dark:to-gray-800 rounded-lg flex items-center justify-center text-2xl font-serif text-gray-500 dark:text-gray-400">
                          {contractor.name[0]}
                        </div>
                        <div>
                          <div className="flex items-center gap-2 mb-1">
                            <h3 className="font-bold text-lg text-gray-900 dark:text-white">{contractor.name}</h3>
                            <div className="flex items-center gap-1 text-sm font-semibold text-gray-900 dark:text-white bg-gray-50 dark:bg-gray-700 px-2 py-0.5 rounded">
                              <Star className="w-3.5 h-3.5 fill-yellow-400 text-yellow-400" />
                              {contractor.rating}
                              <span className="font-normal text-gray-400">{`(${contractor.reviews})`}</span>
                            </div>
                          </div>
                          <p className="text-gray-600 dark:text-gray-400 text-sm mb-2">{contractor.subtitle}</p>
                          <div className="flex items-center gap-4 text-sm text-gray-500 dark:text-gray-400">
                            <span className="flex items-center gap-1"><MapPin className="w-3.5 h-3.5" />{contractor.location}</span>
                            <span className="flex items-center gap-1"><DollarSign className="w-3.5 h-3.5" />{contractor.price}</span>
                            <span className="flex items-center gap-1"><Clock className="w-3.5 h-3.5" />{contractor.experience}</span>
                          </div>
                        </div>
                      </div>
                    </div>

                    <div className="flex items-center gap-3 mb-6">
                      {contractor.verified && (
                        <span className="flex items-center gap-1 text-xs font-medium text-emerald-700 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-900/20 px-2 py-1 rounded-full border border-emerald-100 dark:border-emerald-800">
                          <Shield className="w-3 h-3" /> Licensed
                        </span>
                      )}
                      <span className="flex items-center gap-1 text-xs font-medium text-blue-700 dark:text-blue-400 bg-blue-50 dark:bg-blue-900/20 px-2 py-1 rounded-full border border-blue-100 dark:border-blue-800">
                        <Shield className="w-3 h-3" /> Insured
                      </span>
                      <span className="flex items-center gap-1 text-xs font-medium text-purple-700 dark:text-purple-400 bg-purple-50 dark:bg-purple-900/20 px-2 py-1 rounded-full border border-purple-100 dark:border-purple-800">
                        <Shield className="w-3 h-3" /> Verified
                      </span>
                    </div>

                    <div className="flex gap-3">
                      <button className="flex-1 py-2.5 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700 transition-colors shadow-sm">
                        Request Quote
                      </button>
                      <button className="px-4 py-2.5 bg-white dark:bg-gray-700 border border-gray-200 dark:border-gray-600 text-gray-700 dark:text-gray-300 font-medium rounded-lg hover:bg-gray-50 dark:hover:bg-gray-600 transition-colors">
                        Message
                      </button>
                      <button className="px-4 py-2.5 bg-gray-50 dark:bg-gray-700 text-gray-600 dark:text-gray-300 font-medium rounded-lg hover:bg-gray-100 dark:hover:bg-gray-600 transition-colors">
                        View Profile
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>

          </div>
        </div>
      </div>
    </AppShell>
  );
};

// Wrap with ErrorBoundary for production error handling
export const JobsPage: React.FC = () => (
  <ErrorBoundary showDetails={import.meta.env.DEV}>
    <JobsPageContent />
  </ErrorBoundary>
);

function BriefcaseIcon(props: any) {
  return (
    <svg
      {...props}
      xmlns="http://www.w3.org/2000/svg"
      width="24"
      height="24"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="M16 20V4a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16" />
      <rect width="20" height="14" x="2" y="6" rx="2" />
    </svg>
  )
}
