import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface WorkflowInfo {
  name: string;
  description: string;
  estimatedTime: string;
  icon: string;
}

const WORKFLOW_INFO: Record<string, WorkflowInfo> = {
  cost_estimator: {
    name: 'Cost Estimator',
    description: 'Get detailed cost breakdown',
    estimatedTime: '15-20s',
    icon: '💰'
  },
  installation_assessment: {
    name: 'DIY Assessment',
    description: 'Check if you can do it yourself',
    estimatedTime: '10-15s',
    icon: '🔨'
  },
  design_ideas_compare: {
    name: 'Design Comparison',
    description: 'Compare multiple options',
    estimatedTime: '20-30s',
    icon: '⚖️'
  },
  fix_repair_diagnose: {
    name: 'Repair Diagnosis',
    description: 'Get repair instructions',
    estimatedTime: '15-25s',
    icon: '🔧'
  },
  fix_repair_validate: {
    name: 'Is This Normal?',
    description: 'Check if something is concerning',
    estimatedTime: '10-15s',
    icon: '🔍'
  },
  material_calculator: {
    name: 'Material Calculator',
    description: 'Calculate materials needed',
    estimatedTime: '15-20s',
    icon: '📐'
  }
};

export default function WorkflowRouterWorkflow() {
  const [question, setQuestion] = useState('');
  const [analyzing, setAnalyzing] = useState(false);
  const [executing, setExecuting] = useState(false);
  const [analysis, setAnalysis] = useState<any>(null);
  const [results, setResults] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  const handleAnalyze = async () => {
    if (!question.trim()) {
      setError('Please enter a question');
      return;
    }

    setAnalyzing(true);
    setError(null);
    setAnalysis(null);
    setResults(null);

    try {
      const API_URL = (import.meta as any).env?.VITE_API_URL || '';
      const response = await fetch(`${API_URL}/api/v1/workflows/analyze-question`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question }),
      });

      const data = await response.json();

      if (data.success) {
        setAnalysis(data);
      } else {
        setError(data.error || 'Failed to analyze question');
      }
    } catch (err) {
      setError(`Error: ${err instanceof Error ? err.message : 'Unknown error'}`);
    } finally {
      setAnalyzing(false);
    }
  };

  const handleExecute = async () => {
    if (!analysis) return;

    setExecuting(true);
    setError(null);

    try {
      const API_URL = (import.meta as any).env?.VITE_API_URL || '';
      const response = await fetch(`${API_URL}/api/v1/workflows/execute-multi-workflow`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          workflow_plan: analysis.execution_plan,
          shared_context: { question }
        }),
      });

      const data = await response.json();

      if (data.success) {
        setResults(data);
      } else {
        setError('Failed to execute workflows');
      }
    } catch (err) {
      setError(`Error: ${err instanceof Error ? err.message : 'Unknown error'}`);
    } finally {
      setExecuting(false);
    }
  };

  return (
    <div className="max-w-6xl mx-auto p-6">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-slate-900 mb-2">🤖 Smart Workflow Router</h1>
        <p className="text-slate-600">
          Ask compound questions and get comprehensive answers from multiple workflows
        </p>
      </div>

      {/* Input */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-6">
        <label className="block text-sm font-medium text-slate-700 mb-2">
          What would you like to know? *
        </label>
        <textarea
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="e.g., How much will a kitchen remodel cost and can I do it myself?&#10;Which flooring is better for my bathroom and how much do I need?&#10;Is this crack normal? Should I fix it now?"
          className="w-full px-4 py-3 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent resize-none"
          rows={4}
        />

        <button
          onClick={handleAnalyze}
          disabled={analyzing || !question.trim()}
          className="mt-4 w-full px-6 py-3 bg-gradient-to-r from-indigo-600 to-purple-600 text-white font-medium rounded-lg hover:from-indigo-700 hover:to-purple-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
        >
          {analyzing ? (
            <span className="flex items-center justify-center gap-2">
              <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
              </svg>
              Analyzing...
            </span>
          ) : (
            '🔍 Analyze Question'
          )}
        </button>
      </div>

      {/* Error */}
      <AnimatePresence>
        {error && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-6"
          >
            ❌ {error}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Analysis Results */}
      <AnimatePresence>
        {analysis && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 20 }}
            className="space-y-6"
          >
            {/* Detected Intents */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-2xl font-bold text-slate-900">🎯 Detected Intents</h2>
                <div className="text-sm text-slate-600">
                  Confidence: {Math.round((analysis.confidence || 0) * 100)}%
                </div>
              </div>

              <div className="flex flex-wrap gap-2 mb-4">
                {(analysis.intents || []).map((intent: string, idx: number) => (
                  <div
                    key={idx}
                    className="px-4 py-2 bg-indigo-100 text-indigo-800 rounded-full font-medium"
                  >
                    {intent.replace(/_/g, ' ').toUpperCase()}
                  </div>
                ))}
              </div>

              {analysis.reasoning && (
                <div className="text-sm text-slate-600 bg-slate-50 p-3 rounded-lg">
                  <strong>Reasoning:</strong> {analysis.reasoning}
                </div>
              )}
            </div>

            {/* Suggested Workflows */}
            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-2xl font-bold text-slate-900 mb-4">🔄 Suggested Workflows</h2>
              
              <div className="space-y-3 mb-6">
                {(analysis.suggested_workflows || []).map((workflow: string, idx: number) => {
                  const info = WORKFLOW_INFO[workflow] || {
                    name: workflow,
                    description: 'Workflow',
                    estimatedTime: '~20s',
                    icon: '⚙️'
                  };
                  
                  return (
                    <div key={idx} className="flex items-center gap-4 p-4 bg-gradient-to-r from-indigo-50 to-purple-50 rounded-lg border border-indigo-200">
                      <div className="text-3xl">{info.icon}</div>
                      <div className="flex-1">
                        <div className="font-bold text-slate-900">{info.name}</div>
                        <div className="text-sm text-slate-600">{info.description}</div>
                      </div>
                      <div className="text-sm text-slate-500">{info.estimatedTime}</div>
                    </div>
                  );
                })}
              </div>

              {analysis.execution_plan && (
                <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                  <div className="text-sm font-medium text-blue-900 mb-2">Execution Plan:</div>
                  <div className="text-sm text-blue-800">
                    {analysis.execution_plan.sequence?.length > 0 && (
                      <div>Sequential: {analysis.execution_plan.sequence.join(' → ')}</div>
                    )}
                    {analysis.execution_plan.parallel?.length > 0 && (
                      <div>Parallel: {analysis.execution_plan.parallel.join(' + ')}</div>
                    )}
                    <div className="mt-2 text-xs text-blue-600">
                      Estimated Time: {analysis.execution_plan.total_estimated_time}
                    </div>
                  </div>
                </div>
              )}

              <button
                onClick={handleExecute}
                disabled={executing}
                className="mt-6 w-full px-6 py-3 bg-gradient-to-r from-green-600 to-teal-600 text-white font-medium rounded-lg hover:from-green-700 hover:to-teal-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
              >
                {executing ? (
                  <span className="flex items-center justify-center gap-2">
                    <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                      <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                    </svg>
                    Executing Workflows...
                  </span>
                ) : (
                  '🚀 Execute All Workflows'
                )}
              </button>
            </div>

            {/* Question Breakdown */}
            {analysis.question_breakdown && Object.keys(analysis.question_breakdown).length > 0 && (
              <div className="bg-white rounded-lg shadow-md p-6">
                <h2 className="text-2xl font-bold text-slate-900 mb-4">📝 Question Breakdown</h2>
                <div className="space-y-3">
                  {Object.entries(analysis.question_breakdown).map(([workflow, subQuestion]: [string, any], idx) => (
                    <div key={idx} className="p-3 bg-slate-50 rounded-lg">
                      <div className="text-xs font-medium text-slate-500 uppercase mb-1">
                        {workflow.replace(/_/g, ' ')}
                      </div>
                      <div className="text-slate-800">{subQuestion}</div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Execution Results */}
      <AnimatePresence>
        {results && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 20 }}
            className="mt-6"
          >
            <div className="bg-gradient-to-r from-green-50 to-teal-50 border-2 border-green-300 rounded-lg p-6">
              <h2 className="text-2xl font-bold text-green-900 mb-4">✅ All Workflows Complete!</h2>
              <div className="space-y-4">
                {(results.workflows_executed || []).map((workflow: string, idx: number) => (
                  <div key={idx} className="bg-white rounded-lg p-4 shadow-sm">
                    <div className="flex items-center gap-2">
                      <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center text-white text-sm font-bold">
                        ✓
                      </div>
                      <div className="font-medium text-slate-900">{WORKFLOW_INFO[workflow]?.name || workflow}</div>
                    </div>
                  </div>
                ))}
              </div>
              
              {results.errors && Object.keys(results.errors).length > 0 && (
                <div className="mt-4 bg-red-50 border border-red-200 rounded-lg p-4">
                  <div className="font-medium text-red-900 mb-2">⚠️ Some workflows encountered errors:</div>
                  {Object.entries(results.errors).map(([workflow, error]: [string, any], idx) => (
                    <div key={idx} className="text-sm text-red-700">
                      • {workflow}: {error}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
