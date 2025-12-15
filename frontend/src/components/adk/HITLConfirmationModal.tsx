/**
 * HITL Confirmation Modal
 * 
 * Human-in-the-Loop component for approving sensitive actions like purchases.
 * Triggered when SourcingAgent creates purchase orders > $100.
 * 
 * Based on Google ADK safety-plugins pattern.
 */

import React, { useState } from 'react';
import { X, AlertTriangle, Check, CreditCard } from 'lucide-react';

interface MaterialItem {
  name: string;
  quantity: string;
  unit_price: string;
  total: string;
}

interface HITLConfirmationData {
  order_id: string;
  vendor: string;
  items: MaterialItem[];
  subtotal: string;
  tax: string;
  shipping: string;
  total: string;
  delivery: string;
}

interface HITLConfirmationModalProps {
  isOpen: boolean;
  data: HITLConfirmationData | null;
  sessionId: string;
  onApprove: (orderId: string, signature: string) => Promise<void>;
  onReject: (orderId: string) => Promise<void>;
  onClose: () => void;
}

export const HITLConfirmationModal: React.FC<HITLConfirmationModalProps> = ({
  isOpen,
  data,
  sessionId,
  onApprove,
  onReject,
  onClose,
}) => {
  const [signature, setSignature] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (!isOpen || !data) return null;

  const handleApprove = async () => {
    if (!signature.trim()) {
      setError('Please enter your digital signature');
      return;
    }

    setIsProcessing(true);
    setError(null);

    try {
      await onApprove(data.order_id, signature);
      setSignature('');
      onClose();
    } catch (err) {
      setError('Failed to approve purchase. Please try again.');
      console.error('Approval error:', err);
    } finally {
      setIsProcessing(false);
    }
  };

  const handleReject = async () => {
    setIsProcessing(true);
    setError(null);

    try {
      await onReject(data.order_id);
      onClose();
    } catch (err) {
      setError('Failed to reject purchase. Please try again.');
      console.error('Rejection error:', err);
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm">
      <div className="relative w-full max-w-2xl max-h-[90vh] overflow-y-auto rounded-xl bg-white shadow-2xl">
        {/* Header */}
        <div className="sticky top-0 z-10 bg-gradient-to-r from-yellow-500 to-orange-500 px-6 py-4 text-white">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <AlertTriangle className="h-6 w-6" />
              <h2 className="text-xl font-bold">Purchase Approval Required</h2>
            </div>
            <button
              onClick={onClose}
              className="rounded-lg p-1 hover:bg-white/20 transition-colors"
              disabled={isProcessing}
            >
              <X className="h-6 w-6" />
            </button>
          </div>
        </div>

        {/* Content */}
        <div className="p-6 space-y-6">
          {/* Warning Message */}
          <div className="rounded-lg bg-yellow-50 border border-yellow-200 p-4">
            <p className="text-sm text-yellow-800">
              <strong>Action Required:</strong> This purchase exceeds the $100 automatic approval threshold.
              Please review the details below and provide your digital signature to proceed.
            </p>
          </div>

          {/* Vendor & Order Info */}
          <div className="flex items-center justify-between border-b pb-4">
            <div>
              <p className="text-sm text-gray-500">Vendor</p>
              <p className="text-lg font-semibold text-gray-900">{data.vendor}</p>
            </div>
            <div className="text-right">
              <p className="text-sm text-gray-500">Order ID</p>
              <p className="text-sm font-mono text-gray-700">{data.order_id}</p>
            </div>
          </div>

          {/* Items List */}
          <div>
            <h3 className="text-sm font-semibold text-gray-700 mb-3">Order Items</h3>
            <div className="space-y-2 max-h-64 overflow-y-auto">
              {data.items.map((item, index) => (
                <div
                  key={index}
                  className="flex items-center justify-between p-3 rounded-lg bg-gray-50 hover:bg-gray-100 transition-colors"
                >
                  <div className="flex-1">
                    <pclassName="font-medium text-gray-900">{item.name}</p>
                    <p className="text-sm text-gray-500">
                      {item.quantity} @ {item.unit_price}
                    </p>
                  </div>
                  <p className="font-semibold text-gray-900">{item.total}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Cost Breakdown */}
          <div className="space-y-2 border-t pt-4">
            <div className="flex justify-between text-sm">
              <span className="text-gray-600">Subtotal</span>
              <span className="font-medium text-gray-900">{data.subtotal}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-gray-600">Tax (12% HST)</span>
              <span className="font-medium text-gray-900">{data.tax}</span>
            </div>
            <div className="flex justify-between text-sm">
              <span className="text-gray-600">Shipping</span>
              <span className="font-medium text-gray-900">{data.shipping}</span>
            </div>
            <div className="flex justify-between text-lg font-bold border-t pt-2">
              <span className="text-gray-900">Total</span>
              <span className="text-green-600">{data.total}</span>
            </div>
            <p className="text-xs text-gray-500 text-right">
              Estimated delivery: {data.delivery}
            </p>
          </div>

          {/* Digital Signature */}
          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-2">
              Digital Signature *
            </label>
            <input
              type="text"
              value={signature}
              onChange={(e) => setSignature(e.target.value)}
              placeholder="Enter your full name to approve"
              className="w-full px-4 py-3 rounded-lg border border-gray-300 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all"
              disabled={isProcessing}
            />
            <p className="text-xs text-gray-500 mt-1">
              By signing, you authorize this purchase and agree to the total amount.
            </p>
          </div>

          {/* Error Message */}
          {error && (
            <div className="rounded-lg bg-red-50 border border-red-200 p-3">
              <p className="text-sm text-red-800">{error}</p>
            </div>
          )}

          {/* Action Buttons */}
          <div className="flex gap-3">
            <button
              onClick={handleReject}
              disabled={isProcessing}
              className="flex-1 px-6 py-3 rounded-lg border-2 border-gray-300 text-gray-700 font-semibold hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed transition-all"
            >
              Reject Purchase
            </button>
            <button
              onClick={handleApprove}
              disabled={isProcessing || !signature.trim()}
              className="flex-1 px-6 py-3 rounded-lg bg-gradient-to-r from-green-500 to-emerald-500 text-white font-semibold hover:shadow-lg disabled:opacity-50 disabled:cursor-not-allowed transition-all flex items-center justify-center gap-2"
            >
              {isProcessing ? (
                <>
                  <div className="h-5 w-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                  Processing...
                </>
              ) : (
                <>
                  <Check className="h-5 w-5" />
                  Approve & Purchase
                </>
              )}
            </button>
          </div>

          {/* Session Info */}
          <div className="text-xs text-gray-400 text-center pt-2 border-t">
            Session ID: {sessionId} | ADK HITL Confirmation
          </div>
        </div>
      </div>
    </div>
  );
};

export default HITLConfirmationModal;
