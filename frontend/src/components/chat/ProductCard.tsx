import React from 'react';
import { motion } from 'framer-motion';
import { ProductData } from '../../services/api';

interface ProductCardProps {
  product: ProductData;
  index?: number;
}

export const ProductCard: React.FC<ProductCardProps> = ({ product, index = 0 }) => {
  const hasPrice = product.price && product.price.amount > 0;
  const hasRating = product.rating && product.rating > 0;
  const inStock = product.in_stock !== false; // Default to true if not specified

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.1 }}
      className="bg-white rounded-lg border border-gray-200 overflow-hidden hover:shadow-lg transition-shadow"
    >
      {/* Product Image */}
      {product.product_images && product.product_images.length > 0 && (
        <div className="relative h-48 bg-gray-100">
          <img
            src={product.product_images[0]}
            alt={product.name}
            className="w-full h-full object-contain p-4"
            onError={(e) => {
              // Fallback to placeholder if image fails to load
              e.currentTarget.src = `https://via.placeholder.com/400x300?text=${encodeURIComponent(product.name)}`;
            }}
          />
          {!inStock && (
            <div className="absolute top-2 right-2 bg-red-500 text-white text-xs font-bold px-2 py-1 rounded">
              Out of Stock
            </div>
          )}
          {inStock && product.shipping_cost === 0 && (
            <div className="absolute top-2 right-2 bg-green-500 text-white text-xs font-bold px-2 py-1 rounded">
              Free Shipping
            </div>
          )}
        </div>
      )}

      {/* Product Details */}
      <div className="p-4 space-y-3">
        {/* Brand */}
        {product.brand && (
          <div className="text-xs text-gray-500 uppercase tracking-wide font-semibold">
            {product.brand}
          </div>
        )}

        {/* Product Name */}
        <h3 className="text-lg font-semibold text-gray-900 line-clamp-2">
          {product.name}
        </h3>

        {/* Rating */}
        {hasRating && (
          <div className="flex items-center gap-2">
            <div className="flex items-center">
              {[...Array(5)].map((_, i) => (
                <svg
                  key={i}
                  className={`w-4 h-4 ${
                    i < Math.floor(product.rating!)
                      ? 'text-yellow-400'
                      : 'text-gray-300'
                  }`}
                  fill="currentColor"
                  viewBox="0 0 20 20"
                >
                  <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                </svg>
              ))}
            </div>
            <span className="text-sm text-gray-600">
              {product.rating?.toFixed(1)} ({product.review_count?.toLocaleString() || 0} reviews)
            </span>
          </div>
        )}

        {/* Price */}
        {hasPrice && (
          <div className="flex items-baseline gap-2">
            <span className="text-2xl font-bold text-gray-900">
              ${product.price!.amount.toFixed(2)}
            </span>
            <span className="text-sm text-gray-500">
              {product.price!.currency}
            </span>
          </div>
        )}

        {/* Material & Dimensions */}
        <div className="flex flex-wrap gap-2 text-xs">
          {product.material && (
            <span className="bg-gray-100 text-gray-700 px-2 py-1 rounded">
              {product.material}
            </span>
          )}
          {product.dimensions && (
            <span className="bg-gray-100 text-gray-700 px-2 py-1 rounded">
              {product.dimensions.width_in}"W × {product.dimensions.depth_in}"D × {product.dimensions.height_in}"H
            </span>
          )}
        </div>

        {/* Color Options */}
        {product.color_options && product.color_options.length > 0 && (
          <div className="flex items-center gap-2">
            <span className="text-xs text-gray-600">Colors:</span>
            <div className="flex gap-1">
              {product.color_options.slice(0, 5).map((color, i) => (
                <div
                  key={i}
                  className="w-6 h-6 rounded-full border border-gray-300"
                  style={{ backgroundColor: color.toLowerCase() }}
                  title={color}
                />
              ))}
              {product.color_options.length > 5 && (
                <span className="text-xs text-gray-500">+{product.color_options.length - 5}</span>
              )}
            </div>
          </div>
        )}

        {/* Shipping & Delivery */}
        {product.estimated_delivery_days && (
          <div className="text-sm text-gray-600">
            🚚 Delivery in {product.estimated_delivery_days} days
          </div>
        )}

        {/* Action Button */}
        <a
          href={product.url}
          target="_blank"
          rel="noopener noreferrer"
          className="block w-full bg-purple-600 hover:bg-purple-700 text-white text-center font-medium py-2 px-4 rounded-lg transition-colors"
        >
          View Product
        </a>
      </div>
    </motion.div>
  );
};

