/**
 * Shared Product Links Component
 * Add this to materials sections in all layout files
 */

// Function to render product purchase links for a material
const renderProductLinks = (materialName: string) => (
  <div className="product-links" style={{
    display: 'flex',
    gap: '0.5rem',
    marginTop: '0.75rem',
    flexWrap: 'wrap'
  }}>
    <a
      href={`https://www.homedepot.ca/search?q=${encodeURIComponent(materialName)}`}
      target="_blank"
      rel="noopener noreferrer"
      className="product-link"
      style={{
        background: '#f96302',
        color: 'white',
        padding: '0.375rem 0.75rem',
        borderRadius: '6px',
        fontSize: '0.8125rem',
        fontWeight: '600',
        textDecoration: 'none',
        transition: 'all 0.2s',
        display: 'inline-flex',
        alignItems: 'center',
        gap: '0.25rem'
      }}
    >
      🏠 Home Depot
    </a>
    <a
      href={`https://www.lowes.ca/search?searchTerm=${encodeURIComponent(materialName)}`}
      target="_blank"
      rel="noopener noreferrer"
      className="product-link"
      style={{
        background: '#004990',
        color: 'white',
        padding: '0.375rem 0.75rem',
        borderRadius: '6px',
        fontSize: '0.8125rem',
        fontWeight: '600',
        textDecoration: 'none',
        transition: 'all 0.2s',
        display: 'inline-flex',
        alignItems: 'center',
        gap: '0.25rem'
      }}
    >
      🔨 Lowes
    </a>
    <a
      href={`https://www.amazon.ca/s?k=${encodeURIComponent(materialName)}`}
      target="_blank"
      rel="noopener noreferrer"
      className="product-link"
      style={{
        background: '#ff9900',
        color: '#232f3e',
        padding: '0.375rem 0.75rem',
        borderRadius: '6px',
        fontSize: '0.8125rem',
        fontWeight: '600',
        textDecoration: 'none',
        transition: 'all 0.2s',
        display: 'inline-flex',
        alignItems: 'center',
        gap: '0.25rem'
      }}
    >
      📦 Amazon
    </a>
  </div>
);

// YouTube Section Component (copy this into layouts that don't have it)
const YouTubeSection = ({ references }: { references: any[] }) => {
  const youtubeVideos = references?.filter((ref: any) => 
    ref.type === 'youtube_video' || ref.url?.includes('youtube.com') || ref.url?.includes('youtu.be')
  ) || [];

  if (youtubeVideos.length === 0) return null;

  return (
    <div className="youtube-section" style={{ marginTop: '3rem', padding: '2rem', background: '#f7fafc', borderRadius: '12px' }}>
      <h2 className="section-title">🎬 Video Tutorials</h2>
      <p className="section-subtitle" style={{ marginBottom: '1.5rem', color: '#64748b' }}>
        Watch these helpful tutorials for additional guidance
      </p>
      <div className="video-grid" style={{ 
        display: 'grid', 
        gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', 
        gap: '1.5rem' 
      }}>
        {youtubeVideos.slice(0, 6).map((video: any, idx: number) => (
          <a
            key={idx}
            href={video.url}
            target="_blank"
            rel="noopener noreferrer"
            className="youtube-card"
            style={{
              background: 'white',
              borderRadius: '12px',
              overflow: 'hidden',
              boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
              transition: 'transform 0.2s',
              textDecoration: 'none',
              color: 'inherit'
            }}
          >
            {video.thumbnail && (
              <div style={{ position: 'relative' }}>
                <img 
                  src={video.thumbnail} 
                  alt={video.title}
                  style={{ width: '100%', height: 'auto', display: 'block' }}
                />
                <div style={{
                  position: 'absolute',
                  top: '50%',
                  left: '50%',
                  transform: 'translate(-50%, -50%)',
                  background: 'rgba(255,0,0,0.9)',
                  borderRadius: '50%',
                  width: '48px',
                  height: '48px',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  color: 'white',
                  fontSize: '24px'
                }}>
                  ▶
                </div>
              </div>
            )}
            <div style={{ padding: '1rem' }}>
              <h4 style={{ fontSize: '0.9375rem', fontWeight: '600', marginBottom: '0.5rem' }}>
                {video.title}
              </h4>
              {video.channel && (
                <p style={{ fontSize: '0.8125rem', color: '#64748b' }}>
                  {video.channel}
                </p>
              )}
            </div>
          </a>
        ))}
      </div>
    </div>
  );
};
