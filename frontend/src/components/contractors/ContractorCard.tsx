import React from 'react';
import { Phone, MapPin, Star, Shield, Clock, Award } from 'lucide-react';
import type { Contractor } from '../../types';
import { Button } from '../shared/Button';

interface ContractorCardProps {
  contractor: Contractor;
}

export const ContractorCard: React.FC<ContractorCardProps> = ({ contractor }) => {
  const handleCall = () => {
    window.location.href = `tel:${contractor.phone}`;
  };

  return (
    <div className="bg-white rounded-lg p-5 shadow-soft border border-gray-200 hover:shadow-medium transition-shadow">
      <div className="flex justify-between items-start mb-3">
        <div>
          <h3 className="font-semibold text-lg text-gray-900">{contractor.name}</h3>
          <div className="flex items-center gap-1 mt-1">
            <Star className="w-4 h-4 fill-yellow-400 text-yellow-400" />
            <span className="font-medium text-gray-900">{contractor.rating.toFixed(1)}</span>
            <span className="text-sm text-gray-500">({contractor.review_count})</span>
          </div>
        </div>
        {contractor.emergency_available && (
          <div className="bg-danger-100 text-danger-700 text-xs font-semibold px-2 py-1 rounded-full flex items-center gap-1">
            <Clock className="w-3 h-3" />
            24/7
          </div>
        )}
      </div>

      <div className="space-y-2 mb-4">
        <div className="flex items-center gap-2 text-sm text-gray-600">
          <MapPin className="w-4 h-4 flex-shrink-0" />
          <span>{contractor.address} • {contractor.distance_km}km away</span>
        </div>

        {contractor.license_verified && (
          <div className="flex items-center gap-2 text-sm text-success-600">
            <Shield className="w-4 h-4 flex-shrink-0" />
            <span>Licensed & Insured</span>
          </div>
        )}

        {contractor.rank_score && (
          <div className="flex items-center gap-2 text-sm">
            <Award className="w-4 h-4 text-primary-500 flex-shrink-0" />
            <span className="text-gray-900">
              Match Score: <span className="font-semibold text-primary-600">
                {Math.round(contractor.rank_score)}%
              </span>
            </span>
          </div>
        )}
      </div>

      <div className="mb-4">
        <p className="text-xs text-gray-500 mb-1">Specialties:</p>
        <div className="flex flex-wrap gap-1">
          {contractor.specialties.map((specialty, idx) => (
            <span
              key={idx}
              className="bg-primary-50 text-primary-700 text-xs px-2 py-1 rounded-full"
            >
              {specialty}
            </span>
          ))}
        </div>
      </div>

      <div className="flex gap-2">
        <Button
          variant="primary"
          size="sm"
          className="flex-1"
          onClick={handleCall}
        >
          <Phone className="w-4 h-4 mr-1" />
          Call Now
        </Button>
        <Button
          variant="outline"
          size="sm"
          className="flex-1"
        >
          Get Quote
        </Button>
      </div>

      {contractor.grounding_citations && contractor.grounding_citations.length > 0 && (
        <div className="mt-3 pt-3 border-t border-gray-100">
          <p className="text-xs text-gray-400">
            Verified via: {contractor.grounding_citations.join(', ')}
          </p>
        </div>
      )}
    </div>
  );
};
