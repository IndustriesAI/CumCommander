import React, { useEffect, useRef, useState } from 'react';
import { FiExternalLink, FiVolume2, FiVolumeX } from 'react-icons/fi';

interface VideoAdProps {
  adVideoUrl: string;
  redirectUrl?: string;
  duration?: number;
  skippableAfter?: number;
  onSkip?: () => void;
  onComplete?: () => void;
  onRedirect?: () => void;
}

const VideoAd: React.FC<VideoAdProps> = ({
  adVideoUrl,
  redirectUrl,
  duration = 15,
  skippableAfter = 5,
  onSkip,
  onComplete,
  onRedirect,
}) => {
  const videoRef = useRef<HTMLVideoElement>(null);
  const [timeRemaining, setTimeRemaining] = useState(duration);
  const [canSkip, setCanSkip] = useState(false);
  const [muted, setMuted] = useState(true);
  
  // Initialize and handle video events
  useEffect(() => {
    const videoElement = videoRef.current;
    if (!videoElement) return;
    
    // Set initial state
    videoElement.muted = muted;
    
    // Start playing
    const playPromise = videoElement.play();
    
    // Handle autoplay restrictions
    if (playPromise !== undefined) {
      playPromise.catch(error => {
        console.error('Autoplay prevented:', error);
      });
    }
    
    // Time update handler
    const handleTimeUpdate = () => {
      if (!videoElement) return;
      
      const elapsed = videoElement.currentTime;
      const remaining = Math.max(0, Math.floor(duration - elapsed));
      
      setTimeRemaining(remaining);
      
      // Update skip button state
      if (!canSkip && elapsed >= skippableAfter) {
        setCanSkip(true);
      }
    };
    
    // End of video handler
    const handleEnded = () => {
      onComplete?.();
    };
    
    // Register event listeners
    videoElement.addEventListener('timeupdate', handleTimeUpdate);
    videoElement.addEventListener('ended', handleEnded);
    
    // Cleanup
    return () => {
      if (videoElement) {
        videoElement.removeEventListener('timeupdate', handleTimeUpdate);
        videoElement.removeEventListener('ended', handleEnded);
      }
    };
  }, [duration, skippableAfter, canSkip, muted, onComplete]);
  
  const toggleMute = () => {
    if (videoRef.current) {
      const newMuted = !muted;
      videoRef.current.muted = newMuted;
      setMuted(newMuted);
    }
  };
  
  const handleSkip = () => {
    onSkip?.();
  };
  
  const handleRedirect = () => {
    if (redirectUrl) {
      onRedirect?.();
      window.open(redirectUrl, '_blank');
    }
  };
  
  return (
    <div className="relative w-full h-full bg-black">
      {/* Video */}
      <video
        ref={videoRef}
        className="w-full h-full object-contain"
        src={adVideoUrl}
        playsInline
        onClick={handleRedirect}
        style={{ cursor: redirectUrl ? 'pointer' : 'default' }}
      />
      
      {/* Controls Overlay */}
      <div className="absolute bottom-0 left-0 right-0 p-3 bg-gradient-to-t from-black/80 to-transparent flex items-center justify-between">
        {/* Ad indicator and countdown */}
        <div className="flex items-center">
          <span className="text-xs font-medium text-white bg-red-600 px-1.5 py-0.5 rounded mr-2">
            AD
          </span>
          <span className="text-xs text-white">
            {timeRemaining}s
          </span>
        </div>
        
        {/* Action buttons */}
        <div className="flex items-center">
          {/* Mute toggle */}
          <button 
            onClick={toggleMute}
            className="p-1.5 text-white hover:bg-white/20 rounded-full mr-2"
            aria-label={muted ? 'Unmute' : 'Mute'}
          >
            {muted ? <FiVolumeX size={16} /> : <FiVolume2 size={16} />}
          </button>
          
          {/* Learn more button */}
          {redirectUrl && (
            <button 
              onClick={handleRedirect}
              className="flex items-center text-xs text-white bg-white/20 hover:bg-white/30 px-2 py-1 rounded mr-2"
            >
              <FiExternalLink size={12} className="mr-1" />
              <span>Learn More</span>
            </button>
          )}
          
          {/* Skip button */}
          <button 
            onClick={handleSkip}
            disabled={!canSkip}
            className={`text-xs px-2 py-1 rounded ${
              canSkip
                ? 'bg-white text-black hover:bg-gray-200'
                : 'bg-white/30 text-white/70 cursor-not-allowed'
            }`}
          >
            {canSkip ? 'Skip Ad' : `Skip in ${Math.max(0, Math.ceil(skippableAfter - (duration - timeRemaining)))}s`}
          </button>
        </div>
      </div>
    </div>
  );
};

export default VideoAd;