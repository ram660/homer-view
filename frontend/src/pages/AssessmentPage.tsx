import React, { useState } from 'react';
import { ArrowLeft, Upload, AlertTriangle, CheckCircle2, AlertCircle } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import ADKService, { type ADKStreamEvent } from '../services/adkAPI';
import { HITLApprovalModal, type PurchaseOrder } from '../components/modals/HITLApprovalModal';

interface AssessmentPageProps {}

interface DamageDetection {
  severity: 'low' | 'medium' | 'high' | 'critical';
  type: string;
  location: string;
  description: string;
  estimated_cost: number;
  diy_feasible: boolean;
  safety_concern: boolean;
}

interface AssessmentResult {
  session_id: string;
  damages: DamageDetection[];
  overall_severity: string;
  total_estimated_cost: number;
  requires_professional: boolean;
  safety_warnings: string[];
  recommendations: string[];
}

export const AssessmentPage: React.FC<AssessmentPageProps> = () => {
  const navigate = useNavigate();
  const [images, setImages] = useState<File[]>([]);
  const [description, setDescription] = useState('');
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [progress, setProgress] = useState(0);
  const [currentPhase, setCurrentPhase] = useState('');
  const [assessmentResult, setAssessmentResult] = useState<AssessmentResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  
  // HITL state
  const [showHITLModal, setShowHITLModal] = useState(false);
  const [pendingPurchaseOrder, setPendingPurchaseOrder] = useState<PurchaseOrder | null>(null);
  const [sessionId, setSessionId] = useState<string | null>(null);

  const handleImageUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      const fileList = Array.from(e.target.files);
      setImages(prev => [...prev, ...fileList].slice(0, 5)); // Max 5 images
    }
  };

  const removeImage = (index: number) => {
    setImages(prev => prev.filter((_, i) => i !== index));
  };

  const handleAnalyze = () => {
    if (images.length === 0) {
      alert('Please upload at least one image');
      return;
    }

    setIsAnalyzing(true);
    setError(null);
    setAssessmentResult(null);
    setProgress(0);

    // Start ADK streaming
    const cleanup = ADKService.startGuide(
      'anonymous_user',  // TODO: Use actual user ID
      'damage_assessment',
      description || 'Analyze this image for damage and safety issues',
      images,
      {
        onEvent: (event: ADKStreamEvent) => {
          console.log('ADK Event:', event);

          if (event.type === 'session_created' && event.session_id) {
            setSessionId(event.session_id);
          }

          if (event.type === 'phase_start' && event.phase) {
            setCurrentPhase(event.phase);
          }

          if (event.type === 'phase_complete' && event.data) {
           // Parse damage assessment results
            if (event.phase === 'INTAKE') {
              // Extract damage data from intake phase
              const damages: DamageDetection[] = event.data.safety_hazards || [];
              if (damages.length > 0) {
                setAssessmentResult({
                  session_id: sessionId || '',
                  damages,
                  overall_severity: event.data.overall_severity || 'unknown',
                  total_estimated_cost: event.data.total_cost || 0,
                  requires_professional: damages.some((d: DamageDetection) => !d.diy_feasible),
                  safety_warnings: damages.filter((d: DamageDetection) => d.safety_concern).map((d: DamageDetection) => d.description),
                  recommendations: event.data.recommendations || []
                });
              }
            }
          }

          if (event.type === 'hitl_required') {
            // Show H ITL approval modal
            setPendingPurchaseOrder({
              order_id: event.order_id || '',
              items: event.data?.items || [],
              total_cad: event.total_cad || 0,
              vendor_breakdown: event.data?.vendor_breakdown || []
            });
            setShowHITLModal(true);
          }

          if (event.type === 'message' && event.message) {
            setCurrentPhase(event.message);
          }

          // Update progress
          if (event.data?.progress !== undefined) {
            setProgress(event.data.progress);
          }
        },
        onError: (err) => {
          setError(err.message);
          setIsAnalyzing(false);
        },
        onComplete: () => {
          setIsAnalyzing(false);
          setProgress(100);
        }
      }
    );

    // Cleanup function would be called on unmount
    return cleanup;
  };

  const handleHITLApprove = async (signature: string, notes?: string) => {
    if (!sessionId || !pendingPurchaseOrder) return;

    try {
      await ADKService.confirmHITL(sessionId, 'approve', pendingPurchaseOrder.order_id, signature);
      setShowHITLModal(false);
      setPendingPurchaseOrder(null);
    } catch (err) {
      alert('Failed to approve purchase: ' + (err as Error).message);
    }
  };

  const handleHITLReject = async (reason?: string) => {
    if (!sessionId || !pendingPurchaseOrder) return;

    try {
      await ADKService.confirmHITL(sessionId, 'reject', pendingPurchaseOrder.order_id);
      setShowHITLModal(false);
      setPendingPurchaseOrder(null);
    } catch (err) {
      alert('Failed to reject purchase: ' + (err as Error).message);
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return 'text-red-600 bg-red-50 border-red-200';
      case 'high': return 'text-orange-600 bg-orange-50 border-orange-200';
      case 'medium': return 'text-yellow-600 bg-yellow-50 border-yellow-200';
      case 'low': return 'text-blue-600 bg-blue-50 border-blue-200';
      default: return 'text-gray-600 bg-gray-50 border-gray-200';
    }
  };

  const getSeverityIcon = (severity: string) => {
    switch (severity) {
      case 'critical':
      case 'high':
        return <AlertCircle className="w-6 h-6" />;
      case 'medium':
        return <AlertTriangle className="w-6 h-6" />;
      case 'low':
        return <CheckCircle2 className="w-6 h-6" />;
      default:
        return <AlertCircle className="w-6 h-6" />;
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 via-white to-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="max-w-6xl mx-auto flex items-center gap-4">
          <button
            onClick={() => navigate('/')}
            className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
          >
            <ArrowLeft className="w-5 h-5 text-gray-600" />
          </button>
          <div>
            <h1 className="text-2xl font-bold text-gray-900">🔍 Damage Assessment</h1>
            <p className="text-sm text-gray-600">AI-powered detection and analysis of home damage</p>
          </div>
        </div>
      </div>

      <div className="max-w-6xl mx-auto px-6 py-8">
        <div className="grid md:grid-cols-2 gap-8">
          {/* Left: Upload Section */}
          <div className="space-y-6">
            {/* Image Upload */}
            <div className="bg-white rounded-xl shadow-md p-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Upload Images</h2>
              <label className="block border-2 border-dashed border-gray-300 rounded-lg p-8 text-center cursor-pointer hover:border-primary-500 hover:bg-primary-50 transition-colors">
                <Upload className="w-12 h-12 text-gray-400 mx-auto mb-3" />
                <div className="text-sm text-gray-600 mb-2">
                  Click to upload or drag and drop
                </div>
                <div className="text-xs text-gray-500">
                  Up to 5 images (JPG, PNG, WebP)
                </div>
                <input
                  type="file"
                  accept="image/*"
                  multiple
                  onChange={handleImageUpload}
                  className="hidden"
                  disabled={isAnalyzing}
                />
              </label>

              {/* Image Previews */}
              {images.length > 0 && (
                <div className="mt-4 grid grid-cols-3 gap-2">
                  {images.map((image, index) => (
                    <div key={index} className="relative group">
                      <img
                        src={URL.createObjectURL(image)}
                        alt={`Upload ${index + 1}`}
                        className="w-full h-24 object-cover rounded-lg"
                      />
                      <button
                        onClick={() => removeImage(index)}
                        className="absolute top-1 right-1 bg-red-500 text-white rounded-full p-1 opacity-0 group-hover:opacity-100 transition-opacity"
                      >
                        ×
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Description */}
            <div className="bg-white rounded-xl shadow-md p-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Describe the Issue (Optional)</h2>
              <textarea
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="e.g., Water stains on ceiling, crack in wall, mold growth in bathroom..."
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent resize-none"
                rows={4}
                disabled={isAnalyzing}
              />
            </div>

            {/* Analyze Button */}
            <button
              onClick={handleAnalyze}
              disabled={images.length === 0 || isAnalyzing}
              className="w-full py-4 bg-gradient-to-r from-red-500 to-orange-600 hover:from-red-600 hover:to-orange-700 disabled:from-gray-300 disabled:to-gray-400 text-white font-semibold rounded-xl shadow-lg hover:shadow-xl disabled:shadow-none transition-all flex items-center justify-center gap-2"
            >
              {isAnalyzing ? (
                <>
                  <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                  Analyzing... {Math.round(progress)}%
                </>
              ) : (
                <>
                  <AlertTriangle className="w-5 h-5" />
                  Analyze for Damage
                </>
              )}
            </button>

            {isAnalyzing && currentPhase && (
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <div className="text-sm font-medium text-blue-900">
                  {currentPhase}
                </div>
                <div className="mt-2 w-full bg-blue-200 rounded-full h-2">
                  <div
                    className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                    style={{ width: `${progress}%` }}
                  />
                </div>
              </div>
            )}
          </div>

          {/* Right: Results Section */}
          <div className="space-y-6">
            {error && (
              <div className="bg-red-50 border border-red-200 rounded-xl p-6">
                <h3 className="text-lg font-semibold text-red-900 mb-2">Error</h3>
                <p className="text-red-700">{error}</p>
              </div>
            )}

            {assessmentResult && (
              <>
                {/* Overall Summary */}
                <div className="bg-white rounded-xl shadow-md p-6">
                  <h2 className="text-lg font-semibold text-gray-900 mb-4">Assessment Summary</h2>
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <span className="text-gray-600">Overall Severity</span>
                      <span className={`px-3 py-1 rounded-full text-sm font-medium ${getSeverityColor(assessmentResult.overall_severity)}`}>
                        {assessmentResult.overall_severity.toUpperCase()}
                      </span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-gray-600">Estimated Cost</span>
                      <span className="font-semibold text-gray-900">
                        ${assessmentResult.total_estimated_cost.toFixed(2)} CAD
                      </span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span className="text-gray-600">Professional Required</span>
                      <span className={`font-medium ${assessmentResult.requires_professional ? 'text-orange-600' : 'text-green-600'}`}>
                        {assessmentResult.requires_professional ? 'Yes' : 'No - DIY Possible'}
                      </span>
                    </div>
                  </div>
                </div>

                {/* Safety Warnings */}
                {assessmentResult.safety_warnings.length > 0 && (
                  <div className="bg-red-50 border-2 border-red-200 rounded-xl p-6">
                    <h3 className="text-lg font-semibold text-red-900 mb-3 flex items-center gap-2">
                      <AlertCircle className="w-5 h-5" />
                      Safety Warnings
                    </h3>
                    <ul className="space-y-2">
                      {assessmentResult.safety_warnings.map((warning, index) => (
                        <li key={index} className="text-red-800 flex gap-2">
                          <span>•</span>
                          <span>{warning}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* Detected Damages */}
                <div className="bg-white rounded-xl shadow-md p-6">
                  <h2 className="text-lg font-semibold text-gray-900 mb-4">Detected Issues ({assessmentResult.damages.length})</h2>
                  <div className="space-y-3">
                    {assessmentResult.damages.map((damage, index) => (
                      <div
                        key={index}
                        className={`border-2 rounded-lg p-4 ${getSeverityColor(damage.severity)}`}
                      >
                        <div className="flex items-start gap-3">
                          {getSeverityIcon(damage.severity)}
                          <div className="flex-1">
                            <div className="font-semibold text-gray-900 mb-1">{damage.type}</div>
                            <div className="text-sm text-gray-700 mb-2">{damage.description}</div>
                            <div className="flex items-center gap-4 text-xs">
                              <span className="text-gray-600">📍 {damage.location}</span>
                              <span className="text-gray-600">💰 ${damage.estimated_cost} CAD</span>
                              {damage.diy_feasible && (
                                <span className="text-green-600 font-medium">✓ DIY Possible</span>
                              )}
                            </div>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Recommendations */}
                {assessmentResult.recommendations.length > 0 && (
                  <div className="bg-blue-50 border border-blue-200 rounded-xl p-6">
                    <h3 className="text-lg font-semibold text-blue-900 mb-3">Recommendations</h3>
                    <ul className="space-y-2">
                      {assessmentResult.recommendations.map((rec, index) => (
                        <li key={index} className="text-blue-800 flex gap-2">
                          <span>✓</span>
                          <span>{rec}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </>
            )}

            {!isAnalyzing && !assessmentResult && !error && (
              <div className="bg-white rounded-xl shadow-md p-12 text-center">
                <div className="text-6xl mb-4">🔍</div>
                <h3 className="text-xl font-semibold text-gray-900 mb-2">No Assessment Yet</h3>
                <p className="text-gray-600">
                  Upload images and click "Analyze for Damage" to get started
                </p>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* HITL Approval Modal */}
      {showHITLModal && pendingPurchaseOrder && (
        <HITLApprovalModal
          isOpen={showHITLModal}
          purchaseOrder={pendingPurchaseOrder}
          onApprove={handleHITLApprove}
          onReject={handleHITLReject}
          onClose={() => setShowHITLModal(false)}
        />
      )}
    </div>
  );
};
