import React, { useState, useEffect, useRef } from 'react';
import { FiX } from 'react-icons/fi';

interface VideoAdProps {
  onClose: () => void;
  duration?: number; // Duration in seconds
  videoSrc?: string;
  link?: string;
  skippable?: boolean;
  skipDelay?: number; // Time in seconds before ad can be skipped
}

const VideoAd: React.FC<VideoAdProps> = ({
  onClose,
  duration = 15,
  videoSrc = '/videos/sample-ad.mp4',
  link = 'https://example.com/ad-link',
  skippable = true,
  skipDelay = 5
}) => {
  const [timeLeft, setTimeLeft] = useState(duration);
  const [canSkip, setCanSkip] = useState(!skippable ? false : skipDelay === 0);
  const [skippableIn, setSkippableIn] = useState(skipDelay);
  const videoRef = useRef<HTMLVideoElement>(null);
  const timerRef = useRef<NodeJS.Timeout | null>(null);
  const skipTimerRef = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    // Initialize video
    if (videoRef.current) {
      videoRef.current.volume = 0.5;
      videoRef.current.play().catch(err => console.error("Could not autoplay ad:", err));
    }
    
    // Start countdown for total ad duration
    timerRef.current = setInterval(() => {
      setTimeLeft((prev) => {
        if (prev <= 1) {
          clearInterval(timerRef.current!);
          onClose();
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    
    // Start countdown for skip delay if skippable
    if (skippable && skipDelay > 0) {
      skipTimerRef.current = setInterval(() => {
        setSkippableIn((prev) => {
          if (prev <= 1) {
            setCanSkip(true);
            clearInterval(skipTimerRef.current!);
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
    }
    
    // Clean up timers
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
      if (skipTimerRef.current) clearInterval(skipTimerRef.current);
    };
  }, [onClose, skippable, skipDelay]);
  
  const handleAdClick = () => {
    // Track ad click
    console.log('Video ad clicked');
    // Open ad link in new tab
    window.open(link, '_blank');
  };
  
  const handleSkip = () => {
    if (canSkip) {
      onClose();
    }
  };
  
  return (
    <div className="relative">
      {/* Video Ad */}
      <video 
        ref={videoRef}
        className="w-full"
        onClick={handleAdClick}
        controls={false}
        playsInline
        muted={false}
      >
        <source src={videoSrc} type="video/mp4" />
        Your browser does not support the video tag.
      </video>
      
      {/* Skip Button */}
      {skippable && (
        <button
          onClick={handleSkip}
          disabled={!canSkip}
          className={`absolute bottom-4 right-4 bg-black/60 text-white rounded-md px-3 py-1.5 flex items-center transition ${
            canSkip 
              ? 'hover:bg-red-600' 
              : 'opacity-70 cursor-not-allowed'
          }`}
        >
          {canSkip ? (
            <>
              <span className="mr-1 font-medium">Skip Ad</span>
              <FiX size={16} />
            </>
          ) : (
            <span className="font-medium">Skip in {skippableIn}s</span>
          )}
        </button>
      )}
      
      {/* Ad Timer */}
      <div className="absolute top-4 right-4 bg-black/60 text-white text-xs px-2 py-1 rounded">
        Ad {timeLeft}s
      </div>
      
      {/* Attribution */}
      <div className="absolute top-4 left-4 bg-black/60 text-white text-xs px-2 py-1 rounded">
        Advertisement
      </div>
      
      {/* Progress Bar */}
      <div className="absolute bottom-0 left-0 right-0 h-1 bg-black/30">
        <div 
          className="h-full bg-red-600" 
          style={{ width: `${(1 - timeLeft / duration) * 100}%` }}
        ></div>
      </div>
    </div>
  );
};

export default VideoAd;