import React, { useState, useEffect } from 'react';
import { 
  MoreHorizontal, 
  FolderOpen, 
  Archive, 
  Search,
  Plus
} from 'lucide-react';
import { api, type Project } from '../../services/api';

interface ProjectSidebarProps {
  selectedProjectId?: string | null;
  onProjectSelect?: (projectId: string) => void;
}

export const ProjectSidebar: React.FC<ProjectSidebarProps> = ({ 
  selectedProjectId: externalSelectedId,
  onProjectSelect
}) => {
  const [activeTab, setActiveTab] = useState<'active' | 'archived'>('active');
  const [searchQuery, setSearchQuery] = useState('');
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedProjectId, setSelectedProjectId] = useState<string | null>(externalSelectedId || null);

  // Fetch projects on mount
  useEffect(() => {
    loadProjects();
  }, [activeTab]);

  const loadProjects = async () => {
    setLoading(true);
    try {
      // TODO: Replace with real user ID from auth context
      const userId = 'demo_user_123';
      const fetchedProjects = await api.listProjects(userId, activeTab === 'active');
      setProjects(fetchedProjects);
      
      // Auto-select first project
      if (fetchedProjects.length > 0 && !selectedProjectId) {
        const firstProjectId = fetchedProjects[0].project_id;
        setSelectedProjectId(firstProjectId);
        if (onProjectSelect) onProjectSelect(firstProjectId);
      }
    } catch (error) {
      console.error('Failed to load projects:', error);
      setProjects([]);
    } finally {
      setLoading(false);
    }
  };

  const handleSelectProject = (projectId: string) => {
    setSelectedProjectId(projectId);
    if (onProjectSelect) onProjectSelect(projectId);
  };

  const filteredProjects = projects.filter(proj =>
    proj.project_type.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const getPhaseColor = (phase: string) => {
    const colors: Record<string, string> = {
      'INTAKE': 'bg-blue-100 text-blue-700',
      'COMPLIANCE': 'bg-purple-100 text-purple-700',
      'DESIGN': 'bg-pink-100 text-pink-700',
      'SOURCING': 'bg-orange-100 text-orange-700',
      'EXECUTION': 'bg-green-100 text-green-700',
      'COMPLETED': 'bg-slate-100 text-slate-700'
    };
    return colors[phase] || 'bg-slate-100 text-slate-700';
  };

  const formatCurrency = (amount: number | null) => {
    if (!amount) return '$0';
    return `$${amount.toLocaleString()}`;
  };

  if (loading) {
    return (
      <aside className="w-64 bg-white border-r border-slate-200 p-4">
        <div className="animate-pulse space-y-4">
          <div className="h-8 bg-slate-200 rounded"></div>
          <div className="h-32 bg-slate-200 rounded"></div>
          <div className="h-32 bg-slate-200 rounded"></div>
        </div>
      </aside>
    );
  }

  return (
    <aside className="w-64 bg-white border-r border-slate-200 flex flex-col h-screen-minus-header">
      {/* Header */}
      <div className="p-4 border-b border-slate-200">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-bold text-slate-900">Projects</h2>
          <button className="p-1.5 hover:bg-slate-100 rounded-lg transition-colors">
            <Plus className="w-5 h-5 text-slate-600" />
          </button>
        </div>

        {/* Search */}
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
          <input
            type="text"
            placeholder="Search projects..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-9 pr-3 py-2 bg-slate-50 border border-slate-200 rounded-lg text-sm focus:ring-2 focus:ring-primary-500/20 focus:border-primary-500 transition-all"
          />
        </div>
      </div>

      {/* Tabs */}
      <div className="flex p-1 mx-4 mt-4 bg-slate-100 rounded-lg">
        <button
          onClick={() => setActiveTab('active')}
          className={`flex-1 flex items-center justify-center gap-2 px-3 py-2 rounded-md text-sm font-medium transition-all ${
            activeTab === 'active'
              ? 'bg-white text-slate-900 shadow-sm'
              : 'text-slate-600 hover:text-slate-900'
          }`}
        >
          <FolderOpen className="w-4 h-4" />
          Active
        </button>
        <button
          onClick={() => setActiveTab('archived')}
          className={`flex-1 flex items-center justify-center gap-2 px-3 py-2 rounded-md text-sm font-medium transition-all ${
            activeTab === 'archived'
              ? 'bg-white text-slate-900 shadow-sm'
              : 'text-slate-600 hover:text-slate-900'
          }`}
        >
          <Archive className="w-4 h-4" />
          Archived
        </button>
      </div>

      {/* Projects List */}
      <div className="flex-1 overflow-y-auto p-4 space-y-2">
        {filteredProjects.length === 0 ? (
          <div className="text-center py-8 text-slate-500 text-sm">
            {searchQuery ? 'No projects found' : 'No projects yet'}
          </div>
        ) : (
          filteredProjects.map((project) => (
            <button
              key={project.project_id}
              onClick={() => handleSelectProject(project.project_id)}
              className={`w-full text-left p-3 rounded-lg transition-all ${
                selectedProjectId === project.project_id
                  ? 'bg-primary-50 border-primary-200 border shadow-sm'
                  : 'bg-white border border-slate-200 hover:border-slate-300 hover:shadow-sm'
              }`}
            >
              <div className="flex items-start justify-between mb-2">
                <h3 className="font-semibold text-sm text-slate-900 capitalize">
                  {project.project_type.replace('_', ' ')}
                </h3>
                <button className="p-0.5 hover:bg-slate-100 rounded">
                  <MoreHorizontal className="w-4 h-4 text-slate-400" />
                </button>
              </div>

              <div className="flex items-center gap-2 mb-2">
                <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${getPhaseColor(project.current_phase)}`}>
                  {project.current_phase}
                </span>
              </div>

              <div className="text-xs text-slate-500 space-y-1">
                {project.budget_cap_cad && (
                  <div className="flex justify-between">
                    <span>Budget:</span>
                    <span className="font-medium">{formatCurrency(project.budget_cap_cad)}</span>
                  </div>
                )}
                {project.committed_spend_cad > 0 && (
                  <div className="flex justify-between">
                    <span>Spent:</span>
                    <span className="font-medium text-orange-600">{formatCurrency(project.committed_spend_cad)}</span>
                  </div>
                )}
              </div>
            </button>
          ))
        )}
      </div>
    </aside>
  );
};
