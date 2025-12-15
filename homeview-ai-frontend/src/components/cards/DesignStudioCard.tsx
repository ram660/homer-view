import { useState } from 'react'
import { Palette, ArrowLeftRight } from 'lucide-react'

export default function DesignStudioCard() {
  const [sliderPosition, setSliderPosition] = useState(50)
  const [selectedTier, setSelectedTier] = useState<'budget' | 'standard' | 'premium'>('standard')
  
  const tiers = {
    budget: {
      name: 'Budget',
      price: '$2,800',
      features: ['Laminate countertops', 'Basic cabinets', 'Vinyl flooring']
    },
    standard: {
      name: 'Standard',
      price: '$3,500',
      features: ['Quartz countertops', 'Soft-close cabinets', 'LVP flooring']
    },
    premium: {
      name: 'Premium',
      price: '$5,200',
      features: ['Marble countertops', 'Custom cabinets', 'Hardwood flooring']
    }
  }
  
  return (
    <div className="glass-card p-6 max-w-4xl animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-xl font-bold flex items-center gap-2">
          <Palette className="text-purple-400" size={24} />
          DESIGN TRANSFORMATION
        </h3>
      </div>
      
      {/* Before/After Slider */}
      <div className="relative mb-6 rounded-2xl overflow-hidden">
        <div className="aspect-video bg-gradient-to-br from-gray-800 to-gray-900 relative">
          {/* Before Image (left side) */}
          <div 
            className="absolute inset-0 flex items-center justify-center text-gray-500"
            style={{ clipPath: `inset(0 ${100 - sliderPosition}% 0 0)` }}
          >
            <div className="text-center">
              <p className="text-6xl mb-2">🏚️</p>
              <p className="text-sm font-semibold">BEFORE</p>
              <p className="text-xs text-gray-400">Old kitchen</p>
            </div>
          </div>
          
          {/* After Image (right side) */}
          <div 
            className="absolute inset-0 flex items-center justify-center text-purple-400"
            style={{ clipPath: `inset(0 0 0 ${sliderPosition}%)` }}
          >
            <div className="text-center">
              <p className="text-6xl mb-2">✨</p>
              <p className="text-sm font-semibold">AFTER</p>
              <p className="text-xs text-gray-400">Modern renovation</p>
            </div>
          </div>
          
          {/* Slider Handle */}
          <div 
            className="absolute top-0 bottom-0 w-1 bg-white cursor-ew-resize z-10"
            style={{ left: `${sliderPosition}%` }}
          >
            <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-8 h-8 bg-white rounded-full shadow-lg flex items-center justify-center">
              <ArrowLeftRight size={16} className="text-gray-800" />
            </div>
          </div>
          
          {/* Interactive Overlay */}
          <div 
            className="absolute inset-0 cursor-ew-resize"
            onMouseMove={(e) => {
              if (e.buttons === 1) {
                const rect = e.currentTarget.getBoundingClientRect()
                const x = e.clientX - rect.left
                const percent = (x / rect.width) * 100
                setSliderPosition(Math.max(0, Math.min(100, percent)))
              }
            }}
            onTouchMove={(e) => {
              const rect = e.currentTarget.getBoundingClientRect()
              const x = e.touches[0].clientX - rect.left
              const percent = (x / rect.width) * 100
              setSliderPosition(Math.max(0, Math.min(100, percent)))
            }}
          />
        </div>
      </div>
      
      {/* Design Options */}
      <div className="mb-6">
        <p className="text-sm font-semibold mb-3">Choose Your Style:</p>
        <div className="grid grid-cols-3 gap-3">
          {(Object.keys(tiers) as Array<keyof typeof tiers>).map((tier) => (
            <button
              key={tier}
              onClick={() => setSelectedTier(tier)}
              className={`glass-card p-4 rounded-xl transition-all ${
                selectedTier === tier 
                  ? 'ring-2 ring-primary-500 bg-primary-500/20' 
                  : 'hover:bg-white/10'
              }`}
            >
              <div className="text-center">
                <p className="font-semibold mb-1">{tiers[tier].name}</p>
                <p className="text-2xl font-bold mb-3">{tiers[tier].price}</p>
                <div className="space-y-1">
                  {tiers[tier].features.map((feature, i) => (
                    <p key={i} className="text-xs text-gray-400">{feature}</p>
                  ))}
                </div>
              </div>
            </button>
          ))}
        </div>
      </div>
      
      {/* Materials Breakdown */}
      <div className="mb-6">
        <p className="text-sm font-semibold mb-3">Materials for {tiers[selectedTier].name} Package:</p>
        <div className="space-y-2">
          <div className="bg-white/5 rounded-lg p-3 flex items-center justify-between">
            <div>
              <p className="text-sm font-semibold">
                {selectedTier === 'budget' ? 'Laminate' : selectedTier === 'standard' ? 'Quartz' : 'Marble'} Countertop
              </p>
              <p className="text-xs text-gray-400">45 sqft @ ${selectedTier === 'budget' ? '25' : selectedTier === 'standard' ? '40' : '80'}/sqft</p>
            </div>
            <p className="text-lg font-bold">${selectedTier === 'budget' ? '1,125' : selectedTier === 'standard' ? '1,800' : '3,600'}</p>
          </div>
          
          <div className="bg-white/5 rounded-lg p-3 flex items-center justify-between">
            <div>
              <p className="text-sm font-semibold">
                {selectedTier === 'budget' ? 'Basic' : selectedTier === 'standard' ? 'Soft-Close' : 'Custom'} Cabinets
              </p>
              <p className="text-xs text-gray-400">8 units</p>
            </div>
            <p className="text-lg font-bold">${selectedTier === 'budget' ? '800' : selectedTier === 'standard' ? '1,200' : '2,400'}</p>
          </div>
          
          <div className="bg-white/5 rounded-lg p-3 flex items-center justify-between">
            <div>
              <p className="text-sm font-semibold">
                {selectedTier === 'budget' ? 'Vinyl' : selectedTier === 'standard' ? 'LVP' : 'Hardwood'} Flooring
              </p>
              <p className="text-xs text-gray-400">120 sqft</p>
            </div>
            <p className="text-lg font-bold">${selectedTier === 'budget' ? '360' : selectedTier === 'standard' ? '500' : '900'}</p>
          </div>
        </div>
      </div>
      
      {/* Comparison */}
      {selectedTier !== 'premium' && (
        <div className="bg-blue-500/20 border border-blue-500/30 rounded-xl p-4 mb-6">
          <p className="text-sm font-semibold mb-1">
            💡 Upgrade to {selectedTier === 'budget' ? 'Standard' : 'Premium'}?
          </p>
          <p className="text-sm text-gray-300">
            For ${selectedTier === 'budget' ? '700' : '1,700'} more, you get: 
            {selectedTier === 'budget' ? ' quartz countertops + soft-close cabinets' : ' marble countertops + custom cabinets'}
          </p>
        </div>
      )}
      
      {/* Actions */}
      <div className="flex gap-3">
        <button className="flex-1 bg-white/10 hover:bg-white/20 text-white font-semibold py-3 rounded-xl transition-colors">
          💾 Save Design
        </button>
        <button className="flex-1 btn-primary">
          🔄 Generate New Option
        </button>
      </div>
    </div>
  )
}
