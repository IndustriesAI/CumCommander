import React, { useEffect, useState } from 'react';
import { FiX, FiExternalLink } from 'react-icons/fi';

interface VideoAdProps {
  duration?: number; // Duration in seconds before ad can be skipped
  imageUrl?: string; // Optional image to show instead of placeholder
  linkUrl?: string; // Optional link to redirect
  videoId: string | number; // Video context for tracking
  onClose: () => void;
}

const VideoAd: React.FC<VideoAdProps> = ({
  duration = 5,
  imageUrl = '/ads/video-ad-placeholder.jpg',
  linkUrl = '#',
  videoId,
  onClose,
}) => {
  const [countdown, setCountdown] = useState(duration);
  const [isHovered, setIsHovered] = useState(false);
  
  // Handle countdown for skip button
  useEffect(() => {
    if (countdown <= 0) return;
    
    const timer = setTimeout(() => {
      setCountdown(countdown - 1);
    }, 1000);
    
    return () => clearTimeout(timer);
  }, [countdown]);
  
  const handleClick = () => {
    // In a real implementation, this would log the click for conversion tracking
    console.log(`Ad clicked for video ${videoId}`);
    
    // This would normally open in a new tab, but we'll just close the ad for this demo
    onClose();
  };
  
  return (
    <div className="absolute inset-0 bg-black z-20 flex items-center justify-center">
      <div className="relative w-full h-full max-w-full max-h-full">
        {/* Ad content */}
        <div
          className="w-full h-full flex items-center justify-center bg-gray-900 cursor-pointer"
          onClick={handleClick}
          onMouseEnter={() => setIsHovered(true)}
          onMouseLeave={() => setIsHovered(false)}
        >
          <img 
            src={imageUrl} 
            alt="Advertisement" 
            className="max-w-full max-h-full object-contain"
          />
          
          {isHovered && (
            <div className="absolute inset-0 flex items-center justify-center bg-black bg-opacity-50 transition-opacity">
              <div className="flex items-center text-white">
                <FiExternalLink size={24} className="mr-2" />
                <span>Visit Sponsor</span>
              </div>
            </div>
          )}
        </div>
        
        {/* Skip button (only enabled after countdown) */}
        <button
          onClick={onClose}
          disabled={countdown > 0}
          className={`absolute bottom-4 right-4 flex items-center px-3 py-1.5 rounded
                      ${countdown > 0 
                         ? 'bg-gray-700 text-gray-400 cursor-not-allowed'
                         : 'bg-blue-600 text-white hover:bg-blue-700'
                      } transition-colors`}
        >
          {countdown > 0 ? (
            <span>Skip ad in {countdown}s</span>
          ) : (
            <>
              <span>Skip Ad</span>
              <FiX className="ml-1" />
            </>
          )}
        </button>
        
        {/* Ad indicator */}
        <div className="absolute top-4 left-4 bg-gray-800 bg-opacity-70 text-white text-xs font-semibold px-2 py-1 rounded">
          AD
        </div>
      </div>
    </div>
  );
};

export default VideoAd;