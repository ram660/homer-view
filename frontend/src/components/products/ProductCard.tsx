import React from 'react';
import { Star, ExternalLink, ShoppingCart } from 'lucide-react';
import type { Product } from '../../types';
import { Button } from '../shared/Button';

interface ProductCardProps {
  product: Product;
}

export const ProductCard: React.FC<ProductCardProps> = ({ product }) => {
  const handleViewProduct = () => {
    window.open(product.purchase_url, '_blank');
  };

  return (
    <div className="bg-white rounded-lg shadow-soft border border-gray-200 overflow-hidden hover:shadow-medium transition-shadow">
      {/* Product Image */}
      <div className="aspect-square bg-gray-100 relative overflow-hidden">
        <img
          src={product.image_url}
          alt={product.name}
          className="w-full h-full object-cover"
        />
        {product.why_recommended && (
          <div className="absolute top-2 left-2 bg-primary-500 text-white text-xs px-2 py-1 rounded-full font-medium">
            Recommended
          </div>
        )}
      </div>

      {/* Product Info */}
      <div className="p-4">
        <h3 className="font-semibold text-gray-900 mb-1 line-clamp-2">
          {product.name}
        </h3>
        
        <p className="text-sm text-gray-600 mb-3 line-clamp-2">
          {product.description}
        </p>

        {/* Rating */}
        <div className="flex items-center gap-2 mb-3">
          <div className="flex items-center gap-1">
            <Star className="w-4 h-4 fill-yellow-400 text-yellow-400" />
            <span className="text-sm font-medium text-gray-900">
              {product.rating.toFixed(1)}
            </span>
          </div>
          <span className="text-sm text-gray-500">
            ({product.review_count.toLocaleString()})
          </span>
        </div>

        {/* Price */}
        <div className="flex items-center justify-between mb-3">
          <span className="text-2xl font-bold text-gray-900">
            ${product.price.toFixed(2)}
          </span>
          <span className="text-xs text-gray-500 uppercase">{product.category}</span>
        </div>

        {/* Why Recommended */}
        {product.why_recommended && (
          <div className="mb-3 p-2 bg-blue-50 rounded-lg">
            <p className="text-xs text-blue-800">
              💡 {product.why_recommended}
            </p>
          </div>
        )}

        {/* Action Button */}
        <Button
          variant="primary"
          size="sm"
          className="w-full"
          onClick={handleViewProduct}
        >
          <ShoppingCart className="w-4 h-4 mr-1" />
          View Product
          <ExternalLink className="w-3 h-3 ml-1" />
        </Button>
      </div>
    </div>
  );
};
