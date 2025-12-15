import { AlertTriangle, Phone, CheckCircle } from 'lucide-react'

export default function UrgencyTriageCard() {
  return (
    <div className="glass-card p-6 max-w-2xl border-l-4 border-urgent-immediate animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-xl font-bold flex items-center gap-2">
          <AlertTriangle className="text-urgent-immediate" size={24} />
          EMERGENCY ASSESSMENT
        </h3>
        <span className="badge-immediate text-sm">
          🔴 IMMEDIATE
        </span>
      </div>
      
      {/* Safety Category */}
      <div className="mb-4">
        <p className="text-sm text-gray-400 mb-1">Safety Category</p>
        <p className="text-lg font-semibold">Electrical Hazard</p>
      </div>
      
      {/* Reasoning */}
      <div className="bg-white/5 rounded-xl p-4 mb-4">
        <p className="text-sm leading-relaxed">
          ⚠️ <strong>Outlet sparking indicates a serious fire risk.</strong> This is an immediate electrical hazard that requires professional attention right now.
        </p>
        <ul className="mt-3 space-y-2 text-sm">
          <li className="flex gap-2">
            <span>•</span>
            <span>STOP using this outlet immediately</span>
          </li>
          <li className="flex gap-2">
            <span>•</span>
            <span>Flip the breaker for this outlet if you can identify it</span>
          </li>
          <li className="flex gap-2">
            <span>•</span>
            <span>Call a licensed electrician NOW</span>
          </li>
        </ul>
      </div>
      
      {/* Cost Comparison */}
      <div className="grid grid-cols-2 gap-4 mb-4">
        <div className="bg-red-500/20 border border-red-500/30 rounded-lg p-4">
          <p className="text-xs text-gray-400 mb-1">Emergency Call</p>
          <p className="text-2xl font-bold">$200-350</p>
          <p className="text-xs text-gray-400 mt-1">Call now</p>
        </div>
        <div className="bg-green-500/20 border-green-500/30 rounded-lg p-4">
          <p className="text-xs text-gray-400 mb-1">If Scheduled</p>
          <p className="text-2xl font-bold">$100-150</p>
          <p className="text-xs text-gray-400 mt-1">Normal hours</p>
        </div>
      </div>
      
      {/* Red Flags */}
      <div className="mb-4">
        <p className="text-sm font-semibold mb-2">⚠️ Red Flags:</p>
        <div className="space-y-1">
          <p className="text-sm text-red-400">• Electrical sparking detected</p>
          <p className="text-sm text-red-400">• Burning smell or discoloration</p>
        </div>
      </div>
      
      {/* Actions */}
      <div className="flex gap-3">
        <button className="flex-1 bg-gradient-urgent-immediate text-white font-semibold py-3 rounded-xl hover:scale-105 transition-transform flex items-center justify-center gap-2">
          <Phone size={18} />
          Find Emergency Electrician
        </button>
        <button className="flex-1 bg-green-600 text-white font-semibold py-3 rounded-xl hover:scale-105 transition-transform flex items-center justify-center gap-2">
          <CheckCircle size={18} />
          I've Called - Mark Safe
        </button>
      </div>
      
      {/* Sources */}
      <div className="mt-4 pt-4 border-t border-white/10">
        <p className="text-xs text-gray-400 mb-2">Grounded Sources:</p>
        <div className="flex gap-3 text-xs">
          <span className="flex items-center gap-1">
            <CheckCircle size={12} className="text-green-500" />
            BC Electrical Code
          </span>
          <span className="flex items-center gap-1">
            <CheckCircle size={12} className="text-green-500" />
            Fire Safety Council
          </span>
        </div>
      </div>
    </div>
  )
}
