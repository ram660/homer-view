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
    <div className="bg-white rounded-lg shadow-soft overflow-hidden">
      {title && (
        <div className="px-4 py-3 border-b border-gray-200">
          <h3 className="font-semibold text-gray-900">{title}</h3>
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
        <div className="absolute top-4 left-4 bg-black/60 text-white px-3 py-1 rounded-full text-sm font-medium backdrop-blur-sm">
          Before
        </div>
        <div className="absolute top-4 right-4 bg-black/60 text-white px-3 py-1 rounded-full text-sm font-medium backdrop-blur-sm">
          After
        </div>
      </div>
    </div>
  );
};
