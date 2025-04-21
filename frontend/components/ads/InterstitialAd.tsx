import React, { useState, useEffect, useRef } from 'react';
import { FiX } from 'react-icons/fi';

interface InterstitialAdProps {
  onClose: () => void;
  duration?: number; // Duration in seconds
  link?: string;
  imageSrc?: string;
}

const InterstitialAd: React.FC<InterstitialAdProps> = ({
  onClose,
  duration = 5,
  link = 'https://example.com/ad-link',
  imageSrc = '/images/ad-placeholder.jpg'
}) => {
  const [timeLeft, setTimeLeft] = useState(duration);
  const [canSkip, setCanSkip] = useState(false);
  const timerRef = useRef<NodeJS.Timeout | null>(null);
  
  useEffect(() => {
    // Start countdown
    timerRef.current = setInterval(() => {
      setTimeLeft((prev) => {
        if (prev <= 1) {
          // Allow skipping when timer reaches 0
          setCanSkip(true);
          clearInterval(timerRef.current!);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    
    // Clean up timer
    return () => {
      if (timerRef.current) {
        clearInterval(timerRef.current);
      }
    };
  }, []);
  
  const handleAdClick = () => {
    // Track ad click
    console.log('Ad clicked');
    // Open ad link in new tab
    window.open(link, '_blank');
  };
  
  const handleSkip = () => {
    if (canSkip) {
      onClose();
    }
  };
  
  return (
    <div className="fixed inset-0 bg-black/80 z-50 flex items-center justify-center p-4">
      <div className="relative bg-white dark:bg-dark-card rounded-lg shadow-lg max-w-2xl w-full overflow-hidden">
        {/* Ad Content */}
        <div 
          className="cursor-pointer" 
          onClick={handleAdClick}
          role="button"
          aria-label="Advertisement"
        >
          <img 
            src={imageSrc} 
            alt="Advertisement" 
            className="w-full aspect-video object-cover"
          />
          
          <div className="p-4">
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-1">
              Special Offer
            </h3>
            <p className="text-gray-600 dark:text-gray-300">
              Click to learn more about our sponsor's exclusive deals.
            </p>
          </div>
        </div>
        
        {/* Skip Button */}
        <button
          onClick={handleSkip}
          disabled={!canSkip}
          className={`absolute top-4 right-4 bg-black/50 text-white rounded-full p-2 flex items-center transition ${
            canSkip 
              ? 'hover:bg-red-600' 
              : 'opacity-60 cursor-not-allowed'
          }`}
        >
          <FiX size={20} />
          {!canSkip && (
            <span className="ml-1 text-sm font-medium">{timeLeft}s</span>
          )}
        </button>
        
        {/* Attribution */}
        <div className="absolute top-2 left-2 bg-black/50 text-white text-xs px-2 py-1 rounded">
          Ad
        </div>
      </div>
    </div>
  );
};

export default InterstitialAd;