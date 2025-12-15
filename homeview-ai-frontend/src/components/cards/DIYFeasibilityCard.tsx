import { Hammer, Zap, Wrench, Clock, AlertCircle } from 'lucide-react'

export default function DIYFeasibilityCard() {
  const difficultyScore = 8
  const maxScore = 10
  
  return (
    <div className="glass-card p-6 max-w-2xl animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-xl font-bold flex items-center gap-2">
          <Hammer className="text-primary-400" size={24} />
          DIY FEASIBILITY
        </h3>
      </div>
      
      {/* Difficulty Score */}
      <div className="mb-6">
        <div className="flex items-center justify-between mb-2">
          <p className="text-sm text-gray-400">Difficulty</p>
          <p className="text-lg font-bold">{difficultyScore}/{maxScore}</p>
        </div>
        
        {/* Progress Bar */}
        <div className="flex gap-1">
          {[...Array(maxScore)].map((_, i) => (
            <div 
              key={i}
              className={`h-2 flex-1 rounded-full ${
                i < difficultyScore 
                  ? i < 4 ? 'bg-yellow-500' : i < 7 ? 'bg-orange-500' : 'bg-red-500'
                  : 'bg-white/10'
              }`}
            />
          ))}
        </div>
        <p className="text-xs text-gray-400 mt-1">Advanced - Consider hiring a pro</p>
      </div>
      
      {/* Recommendation */}
      <div className="bg-orange-500/20 border border-orange-500/30 rounded-xl p-4 mb-6">
        <p className="font-semibold mb-1">Recommendation: Hire Pro</p>
        <p className="text-sm text-gray-300">
          This project requires advanced electrical knowledge and licensing. For safety and code compliance, we recommend hiring a licensed professional.
        </p>
      </div>
      
      {/* Skills Required */}
      <div className="mb-6">
        <p className="text-sm font-semibold mb-3">Skills Needed:</p>
        <div className="space-y-2">
          <div className="flex items-center justify-between bg-white/5 rounded-lg p-3">
            <div className="flex items-center gap-2">
              <Zap size={18} className="text-yellow-400" />
              <span className="text-sm">Electrical</span>
            </div>
            <span className="text-xs px-3 py-1 bg-red-500/30 rounded-full">Advanced</span>
          </div>
          <div className="flex items-center justify-between bg-white/5 rounded-lg p-3">
            <div className="flex items-center gap-2">
              <Wrench size={18} className="text-blue-400" />
              <span className="text-sm">HVAC</span>
            </div>
            <span className="text-xs px-3 py-1 bg-orange-500/30 rounded-full">Intermediate</span>
          </div>
          <div className="flex items-center justify-between bg-white/5 rounded-lg p-3">
            <div className="flex items-center gap-2">
              <Hammer size={18} className="text-green-400" />
              <span className="text-sm">Carpentry</span>
            </div>
            <span className="text-xs px-3 py-1 bg-green-500/30 rounded-full">Basic</span>
          </div>
        </div>
      </div>
      
      {/* Tools */}
      <div className="mb-6">
        <p className="text-sm font-semibold mb-3">Tools Required:</p>
        <div className="space-y-2">
          <div className="flex items-center justify-between bg-white/5 rounded-lg p-3">
            <span className="text-sm">Multimeter</span>
            <div className="flex gap-2">
              <button className="text-xs px-3 py-1 bg-primary-600 rounded-lg hover:bg-primary-500">
                Buy $60
              </button>
              <button className="text-xs px-3 py-1 bg-white/10 rounded-lg hover:bg-white/20">
                Rent $10/day
              </button>
            </div>
          </div>
          <div className="flex items-center justify-between bg-white/5 rounded-lg p-3">
            <span className="text-sm">Wire stripper</span>
            <button className="text-xs px-3 py-1 bg-primary-600 rounded-lg hover:bg-primary-500">
              Buy $25
            </button>
          </div>
        </div>
      </div>
      
      {/* Time Estimate */}
      <div className="bg-white/5 rounded-xl p-4 mb-6">
        <div className="flex items-center gap-2 mb-3">
          <Clock size={18} className="text-primary-400" />
          <p className="text-sm font-semibold">Time Estimate:</p>
        </div>
        <div className="grid grid-cols-3 gap-3 text-sm">
          <div>
            <p className="text-gray-400 text-xs mb-1">Beginner</p>
            <p className="font-semibold">20-30 hrs</p>
          </div>
          <div>
            <p className="text-gray-400 text-xs mb-1">Intermediate</p>
            <p className="font-semibold">12-16 hrs</p>
          </div>
          <div>
            <p className="text-gray-400 text-xs mb-1">Expert</p>
            <p className="font-semibold">6-8 hrs</p>
          </div>
        </div>
      </div>
      
      {/* Risk Factors */}
      <div className="mb-6">
        <div className="flex items-center gap-2 mb-3">
          <AlertCircle size={18} className="text-red-400" />
          <p className="text-sm font-semibold">Risk Factors:</p>
        </div>
        <ul className="space-y-1 text-sm text-gray-300">
          <li className="flex gap-2">
            <span>⚠️</span>
            <span>Electrical work requires permit and inspection</span>
          </li>
          <li className="flex gap-2">
            <span>⚠️</span>
            <span>Incorrect wiring = fire hazard</span>
          </li>
          <li className="flex gap-2">
            <span>⚠️</span>
            <span>Must follow NEC electrical code</span>
          </li>
        </ul>
      </div>
      
      {/* Actions */}
      <div className="flex gap-3">
        <button className="flex-1 bg-white/10 hover:bg-white/20 text-white font-semibold py-3 rounded-xl transition-colors">
          📚 Learn More: Tutorials
        </button>
        <button className="flex-1 btn-primary">
          🔧 Find Pro
        </button>
      </div>
    </div>
  )
}
