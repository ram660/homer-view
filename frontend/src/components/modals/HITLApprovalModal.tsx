import React, { useState } from 'react';
import { X, Check, FileSignature, AlertCircle } from 'lucide-react';

export interface PurchaseOrder {
  order_id: string;
  items: {
    name: string;
    quantity: number;
    price_cad: number;
    vendor: string;
  }[];
  total_cad: number;
  vendor_breakdown: {
    vendor: string;
    total: number;
  }[];
}

interface HITLApprovalModalProps {
  isOpen: boolean;
  purchaseOrder: PurchaseOrder;
  onApprove: (signature: string, notes?: string) => void;
  onReject: (reason?: string) => void;
  onClose: () => void;
}

export const HITLApprovalModal: React.FC<HITLApprovalModalProps> = ({
  isOpen,
  purchaseOrder,
  onApprove,
  onReject,
  onClose,
}) => {
  const [signature, setSignature] = useState('');
  const [notes, setNotes] = useState('');
  const [rejectReason, setRejectReason] = useState('');
  const [showRejectForm, setShowRejectForm] = useState(false);

  if (!isOpen) return null;

  const handleApprove = () => {
    if (!signature.trim()) {
      alert('Please enter your signature');
      return;
    }
    onApprove(signature, notes || undefined);
  };

  const handleReject = () => {
    onReject(rejectReason || undefined);
  };

  return (
    <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center p-4 z-50">
      <div className="bg-white rounded-xl shadow-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="sticky top-0 bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-amber-100 rounded-full flex items-center justify-center">
              <AlertCircle className="w-6 h-6 text-amber-600" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-gray-900">Purchase Approval Required</h2>
              <p className="text-sm text-gray-600">Review and approve this purchase order</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
          >
            <X className="w-5 h-5 text-gray-500" />
          </button>
        </div>

        {/* Content */}
        <div className="p-6 space-y-6">
          {/* Order ID */}
          <div className="bg-gray-50 rounded-lg p-4">
            <div className="text-sm text-gray-600 mb-1">Order ID</div>
            <div className="font-mono text-sm font-medium text-gray-900">{purchaseOrder.order_id}</div>
          </div>

          {/* Items */}
          <div>
            <h3 className="font-semibold text-gray-900 mb-3">Order Items</h3>
            <div className="space-y-2">
              {purchaseOrder.items.map((item, index) => (
                <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                  <div className="flex-1">
                    <div className="font-medium text-gray-900">{item.name}</div>
                    <div className="text-sm text-gray-600">
                      Qty: {item.quantity} × ${item.price_cad.toFixed(2)} CAD
                    </div>
                    <div className="text-xs text-gray-500">Vendor: {item.vendor}</div>
                  </div>
                  <div className="text-right">
                    <div className="font-semibold text-gray-900">
                      ${(item.quantity * item.price_cad).toFixed(2)}
                    </div>
                    <div className="text-xs text-gray-500">CAD</div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Vendor Breakdown */}
          {purchaseOrder.vendor_breakdown && purchaseOrder.vendor_breakdown.length > 1 && (
            <div>
              <h3 className="font-semibold text-gray-900 mb-3">Vendor Breakdown</h3>
              <div className="space-y-2">
                {purchaseOrder.vendor_breakdown.map((vendor, index) => (
                  <div key={index} className="flex items-center justify-between p-3 bg-blue-50 rounded-lg">
                    <div className="font-medium text-gray-900">{vendor.vendor}</div>
                    <div className="font-semibold text-blue-600">${vendor.total.toFixed(2)} CAD</div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Total */}
          <div className="border-t border-gray-200 pt-4">
            <div className="flex items-center justify-between">
              <div className="text-lg font-semibold text-gray-900">Total Amount</div>
              <div className="text-2xl font-bold text-gray-900">
                ${purchaseOrder.total_cad.toFixed(2)} <span className="text-base text-gray-600">CAD</span>
              </div>
            </div>
          </div>

          {!showRejectForm ? (
            <>
              {/* Signature Input */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Signature (required) *
                </label>
                <div className="relative">
                  <FileSignature className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                  <input
                    type="text"
                    value={signature}
                    onChange={(e) => setSignature(e.target.value)}
                    placeholder="Type your full name"
                    className="w-full pl-10 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                  />
                </div>
              </div>

              {/* Notes (Optional) */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Notes (optional)
                </label>
                <textarea
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  placeholder="Add any notes or special instructions..."
                  rows={3}
                  className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent resize-none"
                />
              </div>
            </>
          ) : (
            /* Reject Form */
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Reason for rejection (optional)
              </label>
              <textarea
                value={rejectReason}
                onChange={(e) => setRejectReason(e.target.value)}
                placeholder="Explain why you're rejecting this purchase..."
                rows={4}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-red-500 focus:border-transparent resize-none"
              />
            </div>
          )}
        </div>

        {/* Actions */}
        <div className="sticky bottom-0 bg-gray-50 border-t border-gray-200 px-6 py-4 flex items-center justify-between gap-3">
          {!showRejectForm ? (
            <>
              <button
                onClick={() => setShowRejectForm(true)}
                className="px-6 py-3 border border-gray-300 text-gray-700 font-medium rounded-lg hover:bg-gray-100 transition-colors"
              >
                Reject
              </button>
              <button
                onClick={handleApprove}
                className="px-8 py-3 bg-gradient-to-r from-green-500 to-emerald-600 hover:from-green-600 hover:to-emerald-700 text-white font-semibold rounded-lg transition-all shadow-md hover:shadow-lg flex items-center gap-2"
              >
                <Check className="w-5 h-5" />
                Approve Purchase
              </button>
            </>
          ) : (
            <>
              <button
                onClick={() => setShowRejectForm(false)}
                className="px-6 py-3 border border-gray-300 text-gray-700 font-medium rounded-lg hover:bg-gray-100 transition-colors"
              >
                Cancel
              </button>
              <button
                onClick={handleReject}
                className="px-8 py-3 bg-red-600 hover:bg-red-700 text-white font-semibold rounded-lg transition-all shadow-md hover:shadow-lg flex items-center gap-2"
              >
                <X className="w-5 h-5" />
                Confirm Rejection
              </button>
            </>
          )}
        </div>
      </div>
    </div>
  );
};
