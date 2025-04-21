import { useEffect, useState, useRef } from 'react';
import { FiX } from 'react-icons/fi';

interface VideoAdProps {
  onClose: () => void;
  duration?: number;
}

const VideoAd = ({ onClose, duration = 15 }: VideoAdProps) => {
  const [timeLeft, setTimeLeft] = useState(duration);
  const [canSkip, setCanSkip] = useState(false);
  const videoRef = useRef<HTMLVideoElement>(null);
  
  useEffect(() => {
    // Allow skipping after 5 seconds
    const skipTimer = setTimeout(() => {
      setCanSkip(true);
    }, 5000);
    
    // Auto-close after duration
    if (timeLeft <= 0) {
      onClose();
      return;
    }
    
    const timer = setTimeout(() => {
      setTimeLeft(timeLeft - 1);
    }, 1000);
    
    return () => {
      clearTimeout(timer);
      clearTimeout(skipTimer);
    };
  }, [timeLeft, onClose]);
  
  return (
    <div className="absolute inset-0 bg-black z-10 flex items-center justify-center">
      {/* Sample video ad */}
      <video 
        ref={videoRef}
        className="w-full h-full"
        autoPlay
        muted
        playsInline
        onEnded={onClose}
        src="/static/ads/sample-ad.mp4" // This would be a real ad video URL
        poster="/static/ads/ad-poster.jpg" // This would be a real ad poster
      />
      
      <div className="absolute top-4 right-4 flex items-center space-x-2">
        <div className="bg-black bg-opacity-70 text-white text-sm px-3 py-1 rounded-full">
          Ad: {timeLeft}s
        </div>
        
        {canSkip && (
          <button 
            onClick={onClose}
            className="bg-black bg-opacity-70 text-white flex items-center space-x-1 px-3 py-1 rounded-full hover:bg-opacity-90"
          >
            <span>Skip</span>
            <FiX size={16} />
          </button>
        )}
      </div>
      
      {/* Ad attribution */}
      <div className="absolute bottom-4 left-4 bg-black bg-opacity-70 text-white text-xs px-2 py-1 rounded">
        Ad by VibeStream Partner
      </div>
    </div>
  );
};

export default VideoAd;