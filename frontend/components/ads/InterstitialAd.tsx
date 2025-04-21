import React, { useEffect, useState } from 'react';
import { FiX } from 'react-icons/fi';

interface InterstitialAdProps {
  linkUrl: string;
  imageUrl: string;
  duration?: number; // Duration in seconds before auto-closing
  onClose: () => void;
}

const InterstitialAd: React.FC<InterstitialAdProps> = ({
  linkUrl,
  imageUrl,
  duration = 10,
  onClose,
}) => {
  const [countdown, setCountdown] = useState(duration);
  
  // Handle countdown for auto-closing
  useEffect(() => {
    if (countdown <= 0) {
      onClose();
      return;
    }
    
    const timer = setTimeout(() => {
      setCountdown(countdown - 1);
    }, 1000);
    
    return () => clearTimeout(timer);
  }, [countdown, onClose]);
  
  return (
    <div className="fixed inset-0 bg-black bg-opacity-80 z-50 flex items-center justify-center p-4">
      <div className="relative max-w-2xl w-full bg-white dark:bg-gray-800 rounded-lg shadow-xl overflow-hidden">
        {/* Close button */}
        <button
          onClick={onClose}
          className="absolute top-2 right-2 bg-black bg-opacity-50 text-white rounded-full p-1 z-10 transition-colors hover:bg-opacity-70"
          aria-label="Close advertisement"
        >
          <FiX size={20} />
        </button>
        
        {/* Countdown indicator */}
        <div className="absolute top-2 left-2 bg-black bg-opacity-50 text-white text-sm rounded-full px-2 py-1 z-10">
          {countdown}s
        </div>
        
        {/* Ad content */}
        <a 
          href={linkUrl} 
          target="_blank" 
          rel="noopener noreferrer"
          className="block"
        >
          <div className="relative pt-[56.25%]"> {/* 16:9 aspect ratio */}
            <img 
              src={imageUrl} 
              alt="Advertisement" 
              className="absolute inset-0 w-full h-full object-cover"
            />
          </div>
          
          <div className="p-4 text-center">
            <p className="text-gray-600 dark:text-gray-300 text-sm">
              Advertisement - Click to learn more
            </p>
          </div>
        </a>
      </div>
    </div>
  );
};

export default InterstitialAd;