import React from 'react';
import { 
  Search, 
  MapPin, 
  Star, 
  Shield, 
  Clock, 
  DollarSign,
  Plus
} from 'lucide-react';
import { MainLayout } from '../components/layout/MainLayout';
import { Button } from '../components/shared/Button';

export const JobsPage: React.FC = () => {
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
    <MainLayout showProjectSidebar={false} showContextSidebar={false}>
      <div className="flex h-screen-minus-header">
        
        {/* Filters Sidebar */}
        <aside className="w-64 bg-white border-r border-slate-200 p-6 hidden md:block overflow-y-auto">
          <h2 className="text-lg font-bold text-slate-900 mb-6">Filters</h2>
          
          <div className="space-y-6">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">Location</label>
              <input 
                type="text" 
                placeholder="Enter zip code" 
                className="w-full px-3 py-2 bg-white border border-slate-200 rounded-lg text-sm focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">Specialty</label>
              <div className="space-y-2">
                {['Kitchen', 'Bathroom', 'Flooring', 'Painting', 'Electrical', 'Plumbing'].map(item => (
                  <label key={item} className="flex items-center gap-2">
                    <input type="checkbox" className="rounded border-slate-300 text-primary-600 focus:ring-primary-500" />
                    <span className="text-sm text-slate-600">{item}</span>
                  </label>
                ))}
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">Budget</label>
              <div className="space-y-2">
                {['$', '$$', '$$$', '$$$$', '$$$$$'].map(item => (
                  <label key={item} className="flex items-center gap-2">
                    <input type="checkbox" className="rounded border-slate-300 text-primary-600 focus:ring-primary-500" />
                    <span className="text-sm text-slate-600">{item}</span>
                  </label>
                ))}
              </div>
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-2">Minimum Rating</label>
              <div className="space-y-2">
                {[4, 3, 2, 1].map(stars => (
                  <label key={stars} className="flex items-center gap-2">
                    <input type="radio" name="rating" className="border-slate-300 text-primary-600 focus:ring-primary-500" />
                    <span className="flex items-center gap-1 text-sm text-slate-600">
                      <Star className="w-3 h-3 fill-yellow-400 text-yellow-400" />
                      {stars}+
                    </span>
                  </label>
                ))}
              </div>
            </div>
          </div>
        </aside>

        {/* Main Content */}
        <div className="flex-1 overflow-y-auto bg-slate-50 p-6">
          <div className="max-w-4xl mx-auto space-y-6">
            
            {/* Header Card */}
            <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-6 flex items-center justify-between">
              <div className="flex items-center gap-4">
                <div className="w-12 h-12 bg-teal-500 rounded-xl flex items-center justify-center text-white shadow-lg shadow-teal-500/30">
                  <BriefcaseIcon className="w-6 h-6" />
                </div>
                <div>
                  <h1 className="text-2xl font-bold text-slate-900">Jobs & Contractors</h1>
                  <p className="text-slate-500">Find professionals for your project</p>
                </div>
              </div>
              <Button className="flex items-center gap-2">
                <Plus className="w-4 h-4" />
                Post Job
              </Button>
            </div>

            {/* Tabs & Search */}
            <div className="flex flex-col sm:flex-row gap-4 justify-between items-center">
              <div className="flex p-1 bg-white rounded-lg border border-slate-200 shadow-sm">
                <button className="px-4 py-2 bg-primary-600 text-white rounded-md text-sm font-medium shadow-sm transition-all">Find Contractors</button>
                <button className="px-4 py-2 text-slate-600 hover:text-slate-900 rounded-md text-sm font-medium transition-colors">My Jobs</button>
              </div>
              
              <div className="relative w-full sm:w-80">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
                <input 
                  type="text" 
                  placeholder="Search contractors by name, specialty..." 
                  className="w-full pl-9 pr-4 py-2 bg-white border border-slate-200 rounded-lg text-sm shadow-sm focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500"
                />
              </div>
            </div>

            {/* Contractor Cards */}
            <div className="space-y-4">
              {contractors.map((contractor) => (
                <div key={contractor.id} className="bg-white rounded-xl border border-slate-200 p-6 hover:shadow-md transition-all duration-200">
                  <div className="flex justify-between items-start mb-4">
                    <div className="flex gap-4">
                      <div className="w-16 h-16 bg-gradient-to-br from-slate-100 to-slate-200 rounded-lg flex items-center justify-center text-2xl font-serif text-slate-500">
                         {contractor.name[0]}
                      </div>
                      <div>
                        <div className="flex items-center gap-2 mb-1">
                          <h3 className="font-bold text-lg text-slate-900">{contractor.name}</h3>
                          <div className="flex items-center gap-1 text-sm font-semibold text-slate-900 bg-slate-50 px-2 py-0.5 rounded">
                             <Star className="w-3.5 h-3.5 fill-yellow-400 text-yellow-400" />
                             {contractor.rating}
                             <span className="font-normal text-slate-400">({contractor.reviews})</span>
                          </div>
                        </div>
                        <p className="text-slate-600 text-sm mb-2">{contractor.subtitle}</p>
                        <div className="flex items-center gap-4 text-sm text-slate-500">
                          <span className="flex items-center gap-1"><MapPin className="w-3.5 h-3.5" />{contractor.location}</span>
                          <span className="flex items-center gap-1"><DollarSign className="w-3.5 h-3.5" />{contractor.price}</span>
                          <span className="flex items-center gap-1"><Clock className="w-3.5 h-3.5" />{contractor.experience}</span>
                        </div>
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center gap-3 mb-6">
                     {contractor.verified && (
                       <span className="flex items-center gap-1 text-xs font-medium text-emerald-700 bg-emerald-50 px-2 py-1 rounded-full border border-emerald-100">
                         <Shield className="w-3 h-3" /> Licensed
                       </span>
                     )}
                     <span className="flex items-center gap-1 text-xs font-medium text-blue-700 bg-blue-50 px-2 py-1 rounded-full border border-blue-100">
                       <Shield className="w-3 h-3" /> Insured
                     </span>
                     <span className="flex items-center gap-1 text-xs font-medium text-purple-700 bg-purple-50 px-2 py-1 rounded-full border border-purple-100">
                       <Shield className="w-3 h-3" /> Verified
                     </span>
                  </div>

                  <div className="flex gap-3">
                    <button className="flex-1 py-2.5 bg-primary-600 text-white font-medium rounded-lg hover:bg-primary-700 transition-colors shadow-sm">
                      Request Quote
                    </button>
                    <button className="px-4 py-2.5 bg-white border border-slate-200 text-slate-700 font-medium rounded-lg hover:bg-slate-50 transition-colors">
                      Message
                    </button>
                    <button className="px-4 py-2.5 bg-slate-50 text-slate-600 font-medium rounded-lg hover:bg-slate-100 transition-colors">
                      View Profile
                    </button>
                  </div>
                </div>
              ))}
            </div>

          </div>
        </div>
      </div>
    </MainLayout>
  );
};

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
