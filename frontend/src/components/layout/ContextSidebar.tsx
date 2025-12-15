import React, { useState, useEffect } from 'react';
import { 
  DollarSign, 
  Calendar, 
  CheckCircle2, 
  AlertTriangle,
  TrendingUp,
  ChevronDown,
  ChevronUp
} from 'lucide-react';
import { api, type BudgetSummary } from '../../services/api';

interface ContextSidebarProps {
  projectId?: string | null;
}

export const ContextSidebar: React.FC<ContextSidebarProps> = ({ projectId }) => {
  const [budget, setBudget] = useState<BudgetSummary | null>(null);
  const [projectDetails, setProjectDetails] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [expandedSections, setExpandedSections] = useState({
    overview: true,
    budget: true,
    tasks: true,
    images: false
  });

  // Fetch budget when projectId changes
  useEffect(() => {
    if (projectId) {
      loadProjectData(projectId);
    } else {
      setBudget(null);
      setProjectDetails(null);
    }
  }, [projectId]);

  const loadProjectData = async (id: string) => {
    setLoading(true);
    try {
      const [budgetData, details] = await Promise.all([
        api.getBudget(id),
        api.getProject(id)
      ]);
      setBudget(budgetData);
      setProjectDetails(details);
    } catch (error) {
      console.error('Failed to load project data:', error);
    } finally {
      setLoading(false);
    }
  };

  const toggleSection = (section: keyof typeof expandedSections) => {
    setExpandedSections(prev => ({
      ...prev,
      [section]: !prev[section]
    }));
  };

  const budgetPercentage = budget 
    ? Math.min((budget.committed_spend_cad / budget.budget_cap_cad) * 100, 100)
    : 0;

  const budgetStatus = budgetPercentage > 90 ? 'danger' : budgetPercentage > 75 ? 'warning' : 'good';

  if (!projectId) {
    return (
      <aside className="w-80 bg-slate-50 border-l border-slate-200 p-6 flex items-center justify-center">
        <div className="text-center text-slate-500">
          <TrendingUp className="w-12 h-12 mx-auto mb-3 text-slate-300" />
          <p className="text-sm">Select a project to view details</p>
        </div>
      </aside>
    );
  }

  if (loading) {
    return (
      <aside className="w-80 bg-slate-50 border-l border-slate-200 p-6">
        <div className="animate-pulse space-y-4">
          <div className="h-6 bg-slate-200 rounded w-1/2"></div>
          <div className="h-32 bg-slate-200 rounded"></div>
          <div className="h-24 bg-slate-200 rounded"></div>
        </div>
      </aside>
    );
  }

  return (
    <aside className="w-80 bg-slate-50 border-l border-slate-200 overflow-y-auto h-screen-minus-header">
      <div className="p-6 space-y-6">
        {/* Header */}
        <div>
          <h2 className="text-lg font-bold text-slate-900">Project Details</h2>
          <p className="text-sm text-slate-500 capitalize">
            {projectDetails?.project_type?.replace('_', ' ') || 'Loading...'}
          </p>
        </div>

        {/* Overview Section */}
        <div className="bg-white rounded-xl p-4 shadow-sm border border-slate-200">
          <button
            onClick={() => toggleSection('overview')}
            className="w-full flex items-center justify-between mb-3"
          >
            <h3 className="font-semibold text-slate-900">Overview</h3>
            {expandedSections.overview ? (
              <ChevronUp className="w-4 h-4 text-slate-400" />
            ) : (
              <ChevronDown className="w-4 h-4 text-slate-400" />
            )}
          </button>

          {expandedSections.overview && (
            <div className="space-y-3">
              <div className="flex items-center gap-3 text-sm">
                <div className="w-8 h-8 rounded-lg bg-primary-100 flex items-center justify-center">
                  <Calendar className="w-4 h-4 text-primary-600" />
                </div>
                <div className="flex-1">
                  <p className="text-slate-500 text-xs">Phase</p>
                  <p className="font-medium text-slate-900">
                    {projectDetails?.current_phase || 'N/A'}
                  </p>
                </div>
              </div>

              {projectDetails?.timeline_days && (
                <div className="flex items-center gap-3 text-sm">
                  <div className="w-8 h-8 rounded-lg bg-blue-100 flex items-center justify-center">
                    <Calendar className="w-4 h-4 text-blue-600" />
                  </div>
                  <div className="flex-1">
                    <p className="text-slate-500 text-xs">Timeline</p>
                    <p className="font-medium text-slate-900">
                      {projectDetails.timeline_days} days
                    </p>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Budget Section */}
        {budget && (
          <div className="bg-white rounded-xl p-4 shadow-sm border border-slate-200">
            <button
              onClick={() => toggleSection('budget')}
              className="w-full flex items-center justify-between mb-3"
            >
              <h3 className="font-semibold text-slate-900">Budget</h3>
              {expandedSections.budget ? (
                <ChevronUp className="w-4 h-4 text-slate-400" />
              ) : (
                <ChevronDown className="w-4 h-4 text-slate-400" />
              )}
            </button>

            {expandedSections.budget && (
              <div className="space-y-4">
                {/* Budget Progress */}
                <div>
                  <div className="flex justify-between items-center mb-2">
                    <span className="text-sm text-slate-600">Total Budget</span>
                    <span className="text-lg font-bold text-slate-900">
                      ${budget.budget_cap_cad.toLocaleString()}
                    </span>
                  </div>

                  <div className="w-full bg-slate-200 rounded-full h-3 overflow-hidden">
                    <div
                      className={`h-full rounded-full transition-all ${
                        budgetStatus === 'danger' ? 'bg-red-500' :
                        budgetStatus === 'warning' ? 'bg-orange-500' :
                        'bg-green-500'
                      }`}
                      style={{ width: `${budgetPercentage}%` }}
                    />
                  </div>

                  <div className="flex justify-between items-center mt-2 text-xs">
                    <span className="text-slate-500">
                      Committed: ${budget.committed_spend_cad.toLocaleString()}
                    </span>
                    <span className={`font-medium ${
                      budgetStatus === 'danger' ? 'text-red-600' :
                      budgetStatus === 'warning' ? 'text-orange-600' :
                      'text-green-600'
                    }`}>
                      {budgetPercentage.toFixed(0)}% used
                    </span>
                  </div>
                </div>

                {/* Budget Breakdown */}
                <div className="pt-3 border-t border-slate-100 space-y-2">
                  {budget.estimated_cost_diy_cad > 0 && (
                    <div className="flex justify-between text-sm">
                      <span className="text-slate-600">Estimated DIY Cost</span>
                      <span className="font-medium text-slate-900">
                        ${budget.estimated_cost_diy_cad.toLocaleString()}
                      </span>
                    </div>
                  )}

                  <div className="flex justify-between text-sm">
                    <span className="text-slate-600">Remaining</span>
                    <span className="font-medium text-green-600">
                      ${budget.remaining_budget_cad.toLocaleString()}
                    </span>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}

        {/* Tasks Section */}
        <div className="bg-white rounded-xl p-4 shadow-sm border border-slate-200">
          <button
            onClick={() => toggleSection('tasks')}
            className="w-full flex items-center justify-between mb-3"
          >
            <h3 className="font-semibold text-slate-900">Tasks</h3>
            {expandedSections.tasks ? (
              <ChevronUp className="w-4 h-4 text-slate-400" />
            ) : (
              <ChevronDown className="w-4 h-4 text-slate-400" />
            )}
          </button>

          {expandedSections.tasks && (
            <div className="space-y-2">
              {projectDetails?.tasks?.length > 0 ? (
                projectDetails.tasks.map((task: any, idx: number) => (
                  <div key={idx} className="flex items-start gap-2 p-2 hover:bg-slate-50 rounded-lg">
                    <CheckCircle2 className={`w-4 h-4 mt-0.5 flex-shrink-0 ${
                      task.completed ? 'text-green-500' : 'text-slate-300'
                    }`} />
                    <span className={`text-sm ${
                      task.completed ? 'text-slate-500 line-through' : 'text-slate-700'
                    }`}>
                      {task.description}
                    </span>
                  </div>
                ))
              ) : (
                <p className="text-sm text-slate-500 text-center py-4">
                  No tasks yet
                </p>
              )}
            </div>
          )}
        </div>

        {/* Safety Hazards Section (if any) */}
        {projectDetails?.safety_hazards?.length > 0 && (
          <div className="bg-orange-50 rounded-xl p-4 border border-orange-200">
            <div className="flex items-center gap-2 mb-3">
              <AlertTriangle className="w-5 h-5 text-orange-600" />
              <h3 className="font-semibold text-orange-900">Safety Alerts</h3>
            </div>
            <div className="space-y-2">
              {projectDetails.safety_hazards.map((hazard: any, idx: number) => (
                <div key={idx} className="text-sm">
                  <p className="font-medium text-orange-900">{hazard.type}</p>
                  <p className="text-orange-700 text-xs">{hazard.description}</p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </aside>
  );
};
