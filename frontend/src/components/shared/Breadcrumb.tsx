/**
 * Breadcrumb Component
 * Navigation breadcrumbs for page hierarchy
 * Pattern: Similar to GitHub, Vercel breadcrumbs
 */

import React from 'react';
import { Link } from 'react-router-dom';
import { ChevronRight, Home } from 'lucide-react';

export interface BreadcrumbItem {
  label: string;
  href?: string;
  icon?: React.ReactNode;
}

export interface BreadcrumbProps {
  items: BreadcrumbItem[];
  showHome?: boolean;
  homeHref?: string;
  separator?: React.ReactNode;
  className?: string;
}

export const Breadcrumb: React.FC<BreadcrumbProps> = ({
  items,
  showHome = true,
  homeHref = '/dashboard',
  separator = <ChevronRight className="w-4 h-4 text-slate-400" />,
  className = '',
}) => {
  const allItems: BreadcrumbItem[] = showHome
    ? [{ label: 'Home', href: homeHref, icon: <Home className="w-4 h-4" /> }, ...items]
    : items;

  return (
    <nav aria-label="Breadcrumb" className={`flex items-center gap-2 ${className}`}>
      <ol className="flex items-center gap-2 flex-wrap">
        {allItems.map((item, index) => {
          const isLast = index === allItems.length - 1;

          return (
            <li key={index} className="flex items-center gap-2">
              {item.href && !isLast ? (
                <Link
                  to={item.href}
                  className="flex items-center gap-1.5 text-sm font-medium text-slate-600 hover:text-slate-900 transition-colors"
                >
                  {item.icon}
                  <span>{item.label}</span>
                </Link>
              ) : (
                <span
                  className={`flex items-center gap-1.5 text-sm font-medium ${
                    isLast ? 'text-slate-900' : 'text-slate-600'
                  }`}
                  aria-current={isLast ? 'page' : undefined}
                >
                  {item.icon}
                  <span>{item.label}</span>
                </span>
              )}

              {!isLast && <span aria-hidden="true">{separator}</span>}
            </li>
          );
        })}
      </ol>
    </nav>
  );
};

/**
 * BreadcrumbSkeleton Component
 * Loading state for breadcrumbs
 */
export const BreadcrumbSkeleton: React.FC = () => {
  return (
    <div className="flex items-center gap-2">
      <div className="h-4 w-16 bg-slate-200 rounded animate-pulse" />
      <ChevronRight className="w-4 h-4 text-slate-300" />
      <div className="h-4 w-24 bg-slate-200 rounded animate-pulse" />
      <ChevronRight className="w-4 h-4 text-slate-300" />
      <div className="h-4 w-20 bg-slate-200 rounded animate-pulse" />
    </div>
  );
};

