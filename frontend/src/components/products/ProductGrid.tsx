import React from 'react';
import { Package } from 'lucide-react';
import type { Product } from '../../types';
import { ProductCard } from './ProductCard';

interface ProductGridProps {
  products: Product[];
  title?: string;
}

// Mock products for demonstration
const MOCK_PRODUCTS: Product[] = [
  {
    id: '1',
    name: 'Professional Mold Remover Spray - Commercial Grade',
    description: 'Powerful mold and mildew remover, safe for all surfaces',
    price: 24.99,
    rating: 4.7,
    review_count: 847,
    image_url: 'https://via.placeholder.com/300x300?text=Mold+Remover',
    purchase_url: 'https://amazon.com',
    category: 'Cleaning',
    why_recommended: 'Highly effective for the mold damage detected in your home',
  },
  {
    id: '2',
    name: 'Water Damage Repair Kit - Complete Solution',
    description: 'Everything you need to fix water damage: sealant, primer, tools',
    price: 89.99,
    rating: 4.8,
    review_count: 1243,
    image_url: 'https://via.placeholder.com/300x300?text=Repair+Kit',
    purchase_url: 'https://amazon.com',
    category: 'Repair',
    why_recommended: 'Addresses the water damage issues in your analysis',
  },
  {
    id: '3',
    name: 'Dehumidifier - 50 Pint Capacity',
    description: 'Prevents future mold growth, removes excess moisture',
    price: 199.99,
    rating: 4.6,
    review_count: 2156,
    image_url: 'https://via.placeholder.com/300x300?text=Dehumidifier',
    purchase_url: 'https://amazon.com',
    category: 'Prevention',
    why_recommended: 'Prevents moisture buildup that causes mold and water damage',
  },
  {
    id: '4',
    name: 'Wall Crack Filler & Repair Compound',
    description: 'Professional-grade compound for fixing wall cracks',
    price: 15.99,
    rating: 4.5,
    review_count: 634,
    image_url: 'https://via.placeholder.com/300x300?text=Wall+Filler',
    purchase_url: 'https://amazon.com',
    category: 'Repair',
    why_recommended: 'Perfect for repairing the wall cracks identified',
  },
];

export const ProductGrid: React.FC<ProductGridProps> = ({
  products,
  title = 'Recommended Products',
}) => {
  // Use provided products or empty array
  const displayProducts = products && products.length > 0 ? products : [];

  if (displayProducts.length === 0) {
    return (
      <div className="bg-gray-50 rounded-lg p-6 text-center border border-gray-200">
        <Package className="w-10 h-10 text-gray-400 mx-auto mb-2" />
        <p className="text-sm text-gray-600">Product recommendations coming soon</p>
        <p className="text-xs text-gray-500 mt-1">We'll show relevant products based on your damage type</p>
      </div>
    );
  }

  return (
    <div>
      <div className="flex items-center gap-2 mb-4">
        <Package className="w-5 h-5 text-primary-500" />
        <h2 className="text-xl font-semibold text-gray-900">{title}</h2>
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        {displayProducts.map((product) => (
          <ProductCard key={product.id} product={product} />
        ))}
      </div>
    </div>
  );
};
