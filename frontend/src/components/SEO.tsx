/**
 * SEO Component
 * 
 * Provides dynamic meta tags for SEO optimization
 * Includes Open Graph and Twitter Card support
 */

import React from 'react';
import { Helmet } from 'react-helmet-async';

interface SEOProps {
  title?: string;
  description?: string;
  keywords?: string;
  image?: string;
  url?: string;
  type?: 'website' | 'article';
  author?: string;
  publishedTime?: string;
  modifiedTime?: string;
}

const SEO: React.FC<SEOProps> = ({
  title = 'HomeView AI - Professional Renovation Planning Powered by AI',
  description = 'Transform your space with AI-powered renovation planning. Get professional design recommendations, accurate cost estimates, and sustainable material choices. Free beta now available.',
  keywords = 'home renovation, AI home improvement, cost estimator, material calculator, design visualization, Google Gemini, home repair, DIY planning',
  image = '/assets/homerview-cover.jpg',
  url = 'https://homerview.ai',
  type = 'website',
  author = 'HomeView Team',
  publishedTime,
  modifiedTime,
}) => {
  const fullTitle = title.includes('HomeView') ? title : `${title} | HomeView AI`;
  const fullUrl = url.startsWith('http') ? url : `https://homerview.ai${url}`;
  const fullImage = image.startsWith('http') ? image : `https://homerview.ai${image}`;

  return (
    <Helmet>
      {/* Basic Meta Tags */}
      <title>{fullTitle}</title>
      <meta name="description" content={description} />
      <meta name="keywords" content={keywords} />
      <meta name="author" content={author} />
      <link rel="canonical" href={fullUrl} />

      {/* Open Graph Meta Tags */}
      <meta property="og:type" content={type} />
      <meta property="og:title" content={fullTitle} />
      <meta property="og:description" content={description} />
      <meta property="og:image" content={fullImage} />
      <meta property="og:url" content={fullUrl} />
      <meta property="og:site_name" content="HomeView AI" />

      {/* Article-specific Open Graph tags */}
      {type === 'article' && publishedTime && (
        <meta property="article:published_time" content={publishedTime} />
      )}
      {type === 'article' && modifiedTime && (
        <meta property="article:modified_time" content={modifiedTime} />
      )}
      {type === 'article' && author && (
        <meta property="article:author" content={author} />
      )}

      {/* Twitter Card Meta Tags */}
      <meta name="twitter:card" content="summary_large_image" />
      <meta name="twitter:title" content={fullTitle} />
      <meta name="twitter:description" content={description} />
      <meta name="twitter:image" content={fullImage} />

      {/* Additional SEO Tags */}
      <meta name="robots" content="index, follow" />
      <meta name="googlebot" content="index, follow" />
      <meta name="language" content="English" />
      <meta name="revisit-after" content="7 days" />

      {/* Structured Data - Organization */}
      <script type="application/ld+json">
        {JSON.stringify({
          '@context': 'https://schema.org',
          '@type': 'Organization',
          name: 'HomeView AI',
          url: 'https://homerview.ai',
          logo: 'https://homerview.ai/logo.png',
          description: 'AI-powered home improvement and renovation planning platform',
          sameAs: [
            'https://twitter.com/homerviewai',
            'https://linkedin.com/company/homerviewai',
          ],
        })}
      </script>

      {/* Structured Data - WebSite */}
      <script type="application/ld+json">
        {JSON.stringify({
          '@context': 'https://schema.org',
          '@type': 'WebSite',
          name: 'HomeView AI',
          url: 'https://homerview.ai',
          potentialAction: {
            '@type': 'SearchAction',
            target: 'https://homerview.ai/search?q={search_term_string}',
            'query-input': 'required name=search_term_string',
          },
        })}
      </script>

      {/* Structured Data - SoftwareApplication */}
      <script type="application/ld+json">
        {JSON.stringify({
          '@context': 'https://schema.org',
          '@type': 'SoftwareApplication',
          name: 'HomeView AI',
          applicationCategory: 'DesignApplication',
          operatingSystem: 'Web',
          offers: {
            '@type': 'Offer',
            price: '0',
            priceCurrency: 'USD',
            description: 'Free during beta period',
          },
          aggregateRating: {
            '@type': 'AggregateRating',
            ratingValue: '4.9',
            ratingCount: '10000',
          },
        })}
      </script>
    </Helmet>
  );
};

export default SEO;

