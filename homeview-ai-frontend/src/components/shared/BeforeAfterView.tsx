import React from 'react';
import {
  ReactCompareSlider,
  ReactCompareSliderImage,
} from 'react-compare-slider';

interface BeforeAfterViewProps {
  beforeImage: string;
  afterImage: string;
  title?: string;
}

export const BeforeAfterView: React.FC<BeforeAfterViewProps> = ({
  beforeImage,
  afterImage,
  title,
}) => {
  return (
    <div className="glass-card overflow-hidden">
      {title && (
        <div className="px-6 py-4 border-b border-white/10">
          <h3 className="font-semibold text-lg">{title}</h3>
        </div>
      )}
      <div className="relative">
        <ReactCompareSlider
          itemOne={
            <ReactCompareSliderImage
              src={beforeImage}
              alt="Before"
              style={{ objectFit: 'cover' }}
            />
          }
          itemTwo={
            <ReactCompareSliderImage
              src={afterImage}
              alt="After"
              style={{ objectFit: 'cover' }}
            />
          }
          style={{
            height: '500px',
            width: '100%',
          }}
        />
        <div className="absolute top-4 left-4 bg-black/60 text-white px-4 py-2 rounded-full text-sm font-medium backdrop-blur-sm">
          BEFORE
        </div>
        <div className="absolute top-4 right-4 bg-black/60 text-white px-4 py-2 rounded-full text-sm font-medium backdrop-blur-sm">
          AFTER
        </div>
      </div>
    </div>
  );
};
