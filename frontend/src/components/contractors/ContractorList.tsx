import React from 'react';
import { Users } from 'lucide-react';
import type { Contractor } from '../../types';
import { ContractorCard } from './ContractorCard';

interface ContractorListProps {
  contractors: Contractor[];
  postalCode?: string;
}

export const ContractorList: React.FC<ContractorListProps> = ({
  contractors,
  postalCode,
}) => {
  if (contractors.length === 0) {
    return (
      <div className="bg-white rounded-lg p-8 text-center shadow-soft border border-gray-200">
        <Users className="w-12 h-12 text-gray-400 mx-auto mb-3" />
        <p className="text-gray-600">No contractors found</p>
        <p className="text-sm text-gray-500 mt-1">
          Try a different postal code or damage type
        </p>
      </div>
    );
  }

  return (
    <div>
      <div className="flex justify-between items-center mb-4">
        <h2 className="text-xl font-semibold text-gray-900">
          Recommended Contractors
        </h2>
        {postalCode && (
          <span className="text-sm text-gray-500">Near {postalCode}</span>
        )}
      </div>
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {contractors.map((contractor, idx) => (
          <ContractorCard key={idx} contractor={contractor} />
        ))}
      </div>
    </div>
  );
};
