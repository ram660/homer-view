import React, { useState, useRef } from 'react';
import { Upload, X, Loader, CheckCircle, Wrench, ShoppingCart, AlertTriangle, ArrowLeft } from 'lucide-react';
import { useDIYStreaming } from '../hooks/useDIYStreaming';
import { BeforeAfterView } from '../components/shared/BeforeAfterView';

const PROJECT_TYPES = [
  { value: 'kitchen', label: '🍳 Kitchen', description: 'Countertops, backsplash, cabinets' },
  { value: 'bathroom', label: '🚿 Bathroom', description: 'Fixtures, tiling, vanity' },
  { value: 'bedroom', label: '🛏️ Bedroom', description: 'Flooring, painting, closets' },
  { value: 'livingroom', label: '🛋️ Living Room', description: 'Walls, flooring, lighting' },
  { value: 'outdoor', label: '🌳 Outdoor', description: 'Deck, patio, landscaping' },
  { value: 'electrical', label: '⚡ Electrical', description: 'Outlets, fixtures, wiring' },
  { value: 'plumbing', label: '🚰 Plumbing', description: 'Pipes, fixtures, drains' },
  { value: 'painting', label: '🎨 Painting', description: 'Walls, trim, cabinets' },
  { value: 'general', label: '🔧 General', description: 'Other home improvements' }
];

export default function DIYGuidePage() {
  const [selectedImages, setSelectedImages] = useState<File[]>([]);
  const [imagePreviews, setImagePreviews] = useState<string[]>([]);
  const [description, setDescription] = useState('');
  const [projectType, setProjectType] = useState('general');
  const fileInputRef = useRef<HTMLInputElement>(null);

  const {
    guide,
    isStreaming,
    isComplete,
    progress,
    currentMessage,
    error,
    startStreaming,
    cancelStreaming
  } = useDIYStreaming({
    onComplete: (completedGuide) => {
      console.log('Guide complete:', completedGuide);
    },
    onError: (err) => {
      console.error('Guide error:', err);
    }
  });

  const handleImageSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      const newFiles = Array.from(e.target.files);
      setSelectedImages(prev => [...prev, ...newFiles]);
      
      // Create previews
      newFiles.forEach(file => {
        const reader = new FileReader();
        reader.onloadend = () => {
          setImagePreviews(prev => [...prev, reader.result as string]);
        };
        reader.readAsDataURL(file);
      });
    }
  };

  const removeImage = (index: number) => {
    setSelectedImages(prev => prev.filter((_, i) => i !== index));
    setImagePreviews(prev => prev.filter((_, i) => i !== index));
  };

  const handleGenerate = () => {
    if (selectedImages.length > 0 && description) {
      startStreaming(selectedImages, description, projectType);
    }
  };

  const getDifficultyColor = (level: number) => {
    if (level <= 3) return 'bg-green-500';
    if (level <= 6) return 'bg-yellow-500';
    return 'bg-red-500';
  };

  const getDifficultyLabel = (level: number) => {
    if (level <= 3) return 'Easy';
    if (level <= 6) return 'Medium';
    return 'Hard';
  };

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="h-16 glass-card m-4 flex items-center justify-between px-6">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-gradient-primary rounded-lg flex items-center justify-center font-bold text-white">
            🛠️
          </div>
          <h1 className="text-xl font-bold">DIY Guide Generator</h1>
        </div>
        <button className="text-sm text-gray-400 hover:text-white transition-colors">
          <ArrowLeft size={20} />
        </button>
      </header>

      <div className="flex-1 p-6 max-w-6xl mx-auto w-full">
        {!guide ? (
          /* Input Section */
          <div className="space-y-6">
            {/* Project Type Selector */}
            <div className="glass-card p-6">
              <h2 className="text-lg font-semibold mb-4">Project Type</h2>
              <div className="grid grid-cols-3 gap-3">
                {PROJECT_TYPES.map((type) => (
                  <button
                    key={type.value}
                    onClick={() => setProjectType(type.value)}
                    className={`glass-card p-4 rounded-xl text-left transition-all ${
                      projectType === type.value
                        ? 'ring-2 ring-primary-500 bg-primary-500/20'
                        : 'hover:bg-white/10'
                    }`}
                  >
                    <div className="font-semibold mb-1">{type.label}</div>
                    <div className="text-xs text-gray-400">{type.description}</div>
                  </button>
                ))}
              </div>
            </div>

            {/* Image Upload */}
            <div className="glass-card p-6">
              <h2 className="text-lg font-semibold mb-4">Upload Photos</h2>
              
              <input
                ref={fileInputRef}
                type="file"
                accept="image/*"
                multiple
                onChange={handleImageSelect}
                className="hidden"
              />

              {selectedImages.length === 0 ? (
                <button
                  onClick={() => fileInputRef.current?.click()}
                  className="w-full border-2 border-dashed border-white/20 rounded-xl p-12 hover:border-primary-500 hover:bg-white/5 transition-all group"
                >
                  <Upload className="w-12 h-12 mx-auto mb-4 text-gray-400 group-hover:text-primary-400 transition-colors" />
                  <p className="text-lg font-semibold text-gray-300 group-hover:text-white">
                    Click to upload images
                  </p>
                  <p className="text-sm text-gray-500 mt-2">
                    Upload multiple photos from different angles for best results
                  </p>
                </button>
              ) : (
                <div>
                  <div className="grid grid-cols-4 gap-4 mb-4">
                    {imagePreviews.map((preview, i) => (
                      <div key={i} className="relative group">
                        <img
                          src={preview}
                          alt={`Upload ${i + 1}`}
                          className="w-full h-32 object-cover rounded-lg"
                        />
                        <button
                          onClick={() => removeImage(i)}
                          className="absolute -top-2 -right-2 bg-red-500 rounded-full p-1 opacity-0 group-hover:opacity-100 transition-opacity"
                        >
                          <X size={16} />
                        </button>
                      </div>
                    ))}
                  </div>
                  <button
                    onClick={() => fileInputRef.current?.click()}
                    className="text-sm text-primary-400 hover:text-primary-300 transition-colors"
                  >
                    + Add more images
                  </button>
                </div>
              )}
            </div>

            {/* Description */}
            <div className="glass-card p-6">
              <h2 className="text-lg font-semibold mb-4">Project Description</h2>
              <textarea
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Describe what you want to build or fix... (e.g., 'Install a new kitchen backsplash with subway tiles' or 'Fix a leaky faucet in the bathroom')"
                className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3 min-h-32 focus:outline-none focus:border-primary-500 transition-colors placeholder:text-gray-500 resize-none"
              />
            </div>

            {/* Generate Button */}
            <button
              onClick={handleGenerate}
              disabled={selectedImages.length === 0 || !description || isStreaming}
              className="w-full btn-primary py-4 text-lg disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {isStreaming ? (
                <span className="flex items-center justify-center gap-3">
                  <Loader className="animate-spin" size={24} />
                  Generating Guide... {progress}%
                </span>
              ) : (
                '🚀 Generate DIY Guide'
              )}
            </button>

            {isStreaming && (
              <div className="glass-card p-6">
                <div className="flex items-center justify-between mb-3">
                  <span className="text-sm font-semibold">{currentMessage}</span>
                  <button
                    onClick={cancelStreaming}
                    className="text-sm text-red-400 hover:text-red-300 transition-colors"
                  >
                    Cancel
                  </button>
                </div>
                <div className="h-2 bg-white/10 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-gradient-primary transition-all duration-300"
                    style={{ width: `${progress}%` }}
                  />
                </div>
              </div>
            )}

            {error && (
              <div className="glass-card p-4 border border-red-500/50 bg-red-500/10">
                <p className="text-red-400 text-sm">{error}</p>
              </div>
            )}
          </div>
        ) : (
          /* Guide Display */
          <div className="space-y-6">
            {/* Header */}
            <div className="glass-card p-6">
              <div className="flex items-start justify-between mb-4">
                <div className="flex-1">
                  <h1 className="text-3xl font-bold mb-2">{guide.title}</h1>
                  <p className="text-gray-400">{guide.summary}</p>
                </div>
                {isComplete && (
                  <div className="flex items-center gap-2 text-green-400">
                    <CheckCircle size={24} />
                    <span className="font-semibold">Complete</span>
                  </div>
                )}
              </div>

              {/* Stats */}
              <div className="grid grid-cols-4 gap-4 mt-6">
                <div className="bg-white/5 rounded-lg p-4">
                  <div className="text-sm text-gray-400 mb-1">Difficulty</div>
                  <div className="flex items-center gap-2">
                    <div className={`w-2 h-2 rounded-full ${getDifficultyColor(guide.difficulty_level)}`} />
                    <span className="font-semibold">{getDifficultyLabel(guide.difficulty_level)}</span>
                  </div>
                </div>
                <div className="bg-white/5 rounded-lg p-4">
                  <div className="text-sm text-gray-400 mb-1">Time</div>
                  <div className="font-semibold">{Math.round(guide.total_time_minutes / 60)}h {guide.total_time_minutes % 60}m</div>
                </div>
                <div className="bg-white/5 rounded-lg p-4">
                  <div className="text-sm text-gray-400 mb-1">DIY Cost</div>
                  <div className="font-semibold text-green-400">${guide.estimated_cost_diy}</div>
                </div>
                <div className="bg-white/5 rounded-lg p-4">
                  <div className="text-sm text-gray-400 mb-1">Pro Cost</div>
                  <div className="font-semibold text-gray-400">${guide.estimated_cost_professional}</div>
                </div>
              </div>

              {/* Savings */}
              <div className="mt-4 bg-green-500/20 border border-green-500/30 rounded-lg p-4">
                <div className="text-green-400 font-bold text-xl">
                  Save ${guide.estimated_cost_professional - guide.estimated_cost_diy} by doing it yourself!
                </div>
              </div>
            </div>

            {/* Before/After if available */}
            {guide.transformation_before_image && guide.transformation_after_image && (
              <BeforeAfterView
                beforeImage={guide.transformation_before_image}
                afterImage={guide.transformation_after_image}
                title="Transformation Preview"
              />
            )}

            {/* Safety Overview */}
            {guide.safety_overview && guide.safety_overview.length > 0 && (
              <div className="glass-card p-6">
                <div className="flex items-center gap-3 mb-4">
                  <AlertTriangle className="text-red-400" size={24} />
                  <h2 className="text-xl font-semibold">Safety First</h2>
                </div>
                <ul className="space-y-2">
                  {guide.safety_overview.map((item, i) => (
                    <li key={i} className="flex items-start gap-3">
                      <span className="text-red-400">•</span>
                      <span className="text-gray-300">{item}</span>
                    </li>
                  ))}
                </ul>
                
                {guide.required_ppe && guide.required_ppe.length > 0 && (
                  <div className="mt-4 pt-4 border-t border-white/10">
                    <div className="font-semibold mb-2">Required Safety Equipment:</div>
                    <div className="flex flex-wrap gap-2">
                      {guide.required_ppe.map((ppe, i) => (
                        <span key={i} className="bg-red-500/20 border border-red-500/30 px-3 py-1 rounded-full text-sm">
                          {ppe}
                        </span>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Tools */}
            {guide.tools && guide.tools.length > 0 && (
              <div className="glass-card p-6">
                <div className="flex items-center gap-3 mb-4">
                  <Wrench className="text-blue-400" size={24} />
                  <h2 className="text-xl font-semibold">Tools Needed</h2>
                </div>
                <div className="grid grid-cols-2 gap-3">
                  {guide.tools.map((tool, i) => (
                    <div key={i} className="bg-white/5 rounded-lg p-3 flex items-center justify-between">
                      <span className="font-medium">{tool.name}</span>
                      {tool.cost && (
                        <span className="text-sm text-gray-400">${tool.cost}</span>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Materials */}
            {guide.materials && guide.materials.length > 0 && (
              <div className="glass-card p-6">
                <div className="flex items-center gap-3 mb-4">
                  <ShoppingCart className="text-green-400" size={24} />
                  <h2 className="text-xl font-semibold">Materials</h2>
                </div>
                <div className="space-y-3">
                  {guide.materials.map((material, i) => (
                    <div key={i} className="bg-white/5 rounded-lg p-4 flex items-center justify-between">
                      <div>
                        <div className="font-medium">{material.name}</div>
                        {material.quantity && (
                          <div className="text-sm text-gray-400">Quantity: {material.quantity}</div>
                        )}
                      </div>
                      <div className="flex items-center gap-3">
                        {material.cost && (
                          <span className="text-lg font-bold">${material.cost}</span>
                        )}
                        {material.purchase_link && (
                          <a
                            href={material.purchase_link}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="bg-primary-600 hover:bg-primary-700 px-4 py-2 rounded-lg text-sm transition-colors"
                          >
                            Buy Now
                          </a>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Steps */}
            {guide.steps && guide.steps.length > 0 && (
              <div className="glass-card p-6">
                <h2 className="text-xl font-semibold mb-6">Step-by-Step Instructions</h2>
                <div className="space-y-6">
                  {guide.steps.map((step, i) => (
                    <div key={i} className="relative pl-12">
                      <div className="absolute left-0 top-0 w-8 h-8 bg-primary-600 rounded-full flex items-center justify-center font-bold">
                        {step.step_number}
                      </div>
                      <div className="bg-white/5 rounded-lg p-6">
                        <h3 className="text-lg font-semibold mb-3">{step.title}</h3>
                        <p className="text-gray-300 mb-4">{step.description}</p>
                        
                        {step.image_url && (
                          <img
                            src={step.image_url}
                            alt={step.title}
                            className="rounded-lg mb-4 w-full max-h-64 object-cover"
                          />
                        )}

                        <div className="grid grid-cols-2 gap-4 text-sm">
                          <div>
                            <span className="text-gray-400">Time: </span>
                            <span className="font-medium">{step.estimated_time}</span>
                          </div>
                          <div>
                            <span className="text-gray-400">Difficulty: </span>
                            <span className={`font-medium ${
                              step.difficulty === 'easy' ? 'text-green-400' :
                              step.difficulty === 'medium' ? 'text-yellow-400' :
                              'text-red-400'
                            }`}>
                              {step.difficulty}
                            </span>
                          </div>
                        </div>

                        {step.safety_notes && step.safety_notes.length > 0 && (
                          <div className="mt-4 pt-4 border-t border-white/10">
                            <div className="flex items-center gap-2 text-red-400 font-semibold mb-2">
                              <AlertTriangle size={16} />
                              Safety Notes:
                            </div>
                            <ul className="space-y-1">
                              {step.safety_notes.map((note, j) => (
                                <li key={j} className="text-sm text-gray-400">• {note}</li>
                              ))}
                            </ul>
                          </div>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* When to Call a Pro */}
            {guide.when_to_call_professional && guide.when_to_call_professional.length > 0 && (
              <div className="glass-card p-6 border border-yellow-500/30 bg-yellow-500/10">
                <h2 className="text-xl font-semibold mb-4 text-yellow-400">When to Call a Professional</h2>
                <ul className="space-y-2">
                  {guide.when_to_call_professional.map((item, i) => (
                    <li key={i} className="flex items-start gap-3">
                      <span className="text-yellow-400">⚠️</span>
                      <span className="text-gray-300">{item}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Actions */}
            <div className="flex gap-4">
              <button
                onClick={() => {
                  setSelectedImages([]);
                  setImagePreviews([]);
                  setDescription('');
                  // guide will be cleared by the state
                }}
                className="flex-1 bg-white/10 hover:bg-white/20 text-white font-semibold py-3 px-6 rounded-xl transition-colors"
              >
                Start New Project
              </button>
              <button className="flex-1 btn-primary py-3 px-6">
                💾 Save Guide
              </button>
              <button className="flex-1 btn-primary py-3 px-6">
                📤 Share
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
