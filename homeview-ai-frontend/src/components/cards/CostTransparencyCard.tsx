import { DollarSign, TrendingDown, CheckCircle, AlertTriangle } from 'lucide-react'

export default function CostTransparencyCard() {
  const trustScore = 85
  
  return (
    <div className="glass-card p-6 max-w-2xl animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-xl font-bold flex items-center gap-2">
          <DollarSign className="text-green-400" size={24} />
          COST BREAKDOWN & MARKET COMPARISON
        </h3>
      </div>
      
      {/* Your Quote */}
      <div className="mb-6">
        <p className="text-sm text-gray-400 mb-2">Your Quote</p>
        <p className="text-4xl font-bold">$3,500</p>
      </div>
      
      {/* Market Position Slider */}
      <div className="mb-6">
        <p className="text-sm text-gray-400 mb-3">Market Position</p>
        <div className="relative">
          {/* Track */}
          <div className="h-2 bg-white/10 rounded-full relative">
            {/* Gradient fill */}
            <div className="absolute inset-0 bg-gradient-to-r from-green-500 via-yellow-500 to-red-500 opacity-30 rounded-full"></div>
            
            {/* Position marker */}
            <div 
              className="absolute top-1/2 -translate-y-1/2 -translate-x-1/2 w-4 h-4 bg-primary-500 rounded-full shadow-glow"
              style={{ left: '50%' }}
            ></div>
          </div>
          
          {/* Labels */}
          <div className="flex justify-between mt-2 text-xs">
            <div>
              <p className="text-gray-400">Low</p>
              <p className="font-semibold">$2,800</p>
            </div>
            <div className="text-center">
              <p className="text-primary-400 font-bold">Mid ✓</p>
              <p className="font-semibold">$3,500</p>
            </div>
            <div className="text-right">
              <p className="text-gray-400">High</p>
              <p className="font-semibold">$5,200</p>
            </div>
          </div>
        </div>
        
        <div className="mt-3 bg-green-500/20 border border-green-500/30 rounded-lg p-3">
          <p className="text-sm font-semibold flex items-center gap-2">
            <CheckCircle size={16} className="text-green-400" />
            Fair Price - Mid-Range (Standard Quality)
          </p>
        </div>
      </div>
      
      {/* Breakdown */}
      <div className="mb-6">
        <p className="text-sm font-semibold mb-3">Detailed Breakdown:</p>
        <div className="space-y-2">
          <div className="flex items-center justify-between bg-white/5 rounded-lg p-3">
            <div>
              <p className="text-sm">Materials</p>
              <p className="text-xs text-gray-400">Quartz, cabinets, flooring</p>
            </div>
            <div className="text-right">
              <p className="font-semibold">$1,200</p>
              <p className="text-xs text-green-400 flex items-center gap-1">
                <CheckCircle size={12} />
                Fair
              </p>
            </div>
          </div>
          
          <div className="flex items-center justify-between bg-white/5 rounded-lg p-3">
            <div>
              <p className="text-sm">Labor</p>
              <p className="text-xs text-gray-400">$65/hr × 30 hrs</p>
            </div>
            <div className="text-right">
              <p className="font-semibold">$2,000</p>
              <p className="text-xs text-green-400 flex items-center gap-1">
                <CheckCircle size={12} />
                Fair
              </p>
            </div>
          </div>
          
          <div className="flex items-center justify-between bg-white/5 rounded-lg p-3">
            <div>
              <p className="text-sm">Permits & Fees</p>
              <p className="text-xs text-gray-400">Building permit, inspection</p>
            </div>
            <div className="text-right">
              <p className="font-semibold">$300</p>
              <p className="text-xs text-green-400 flex items-center gap-1">
                <CheckCircle size={12} />
                Standard
              </p>
            </div>
          </div>
        </div>
      </div>
      
      {/* Trust Score */}
      <div className="mb-6">
        <div className="flex items-center justify-between mb-2">
          <p className="text-sm font-semibold">Trust Score</p>
          <p className="text-lg font-bold">{trustScore}%</p>
        </div>
        <div className="h-2 bg-white/10 rounded-full overflow-hidden">
          <div 
            className="h-full bg-gradient-to-r from-green-500 to-green-400 rounded-full"
            style={{ width: `${trustScore}%` }}
          ></div>
        </div>
        <p className="text-xs text-gray-400 mt-1">Based on verified market data</p>
      </div>
      
      {/* Savings Opportunities */}
      <div className="mb-6">
        <div className="flex items-center gap-2 mb-3">
          <TrendingDown className="text-green-400" size={18} />
          <p className="text-sm font-semibold">Save Money:</p>
        </div>
        <div className="space-y-2">
          <div className="bg-green-500/10 border border-green-500/20 rounded-lg p-3">
            <p className="text-sm font-semibold">DIY painting instead of hiring</p>
            <p className="text-2xl font-bold text-green-400">Save $600</p>
          </div>
          <div className="bg-green-500/10 border border-green-500/20 rounded-lg p-3">
            <p className="text-sm font-semibold">Choose LVP flooring over tile</p>
            <p className="text-2xl font-bold text-green-400">Save $400</p>
          </div>
        </div>
      </div>
      
      {/* Sources */}
      <div className="pt-4 border-t border-white/10">
        <p className="text-xs text-gray-400 mb-2">Verified Sources:</p>
        <div className="flex flex-wrap gap-2 text-xs">
          <span className="flex items-center gap-1 bg-white/5 px-3 py-1 rounded-full">
            <CheckCircle size={12} className="text-green-500" />
            Home Depot A2A Network
          </span>
          <span className="flex items-center gap-1 bg-white/5 px-3 py-1 rounded-full">
            <CheckCircle size={12} className="text-green-500" />
            Lowe's Pricing Data
          </span>
          <span className="flex items-center gap-1 bg-white/5 px-3 py-1 rounded-full">
            <CheckCircle size={12} className="text-green-500" />
            BC Contractor Rates
          </span>
        </div>
      </div>
      
      {/* Action */}
      <div className="mt-6">
        <button className="w-full btn-primary">
          📄 Download Full Cost Report
        </button>
      </div>
    </div>
  )
}
