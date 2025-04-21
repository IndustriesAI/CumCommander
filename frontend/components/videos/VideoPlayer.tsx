import React, { useEffect, useRef, useState } from 'react';
import videojs from 'video.js';
import 'video.js/dist/video-js.css';
import VideoAd from '../ads/VideoAd';

// Add custom properties to the VideoJS Player type
declare module 'video.js' {
  interface Player {
    customEventHandlers?: {
      lastAdTime?: number;
      [key: string]: any;
    };
  }
}

interface VideoPlayerProps {
  src: string;
  poster?: string;
  title: string;
  videoId: number | string;
  onEnded?: () => void;
  adFrequency?: number; // Seconds between ads
}

const VideoPlayer: React.FC<VideoPlayerProps> = ({
  src,
  poster,
  title,
  videoId,
  onEnded,
  adFrequency = 0 // 0 means no ads
}) => {
  const videoRef = useRef<HTMLDivElement>(null);
  const playerRef = useRef<videojs.Player | null>(null);
  const [showAd, setShowAd] = useState(false);
  const [adTimer, setAdTimer] = useState<NodeJS.Timeout | null>(null);
  
  // Initialize video.js player
  useEffect(() => {
    // Make sure Video.js player is only initialized once
    if (!videoRef.current) return;
    
    // Initialize player
    const videoElement = document.createElement('video-js');
    videoElement.classList.add('vjs-big-play-centered');
    videoRef.current.appendChild(videoElement);
    
    const player = videojs(videoElement, {
      controls: true,
      fluid: true,
      aspectRatio: '16:9',
      autoplay: false,
      preload: 'auto',
      playbackRates: [0.5, 1, 1.5, 2],
      sources: [{
        src: src,
        type: 'video/mp4'
      }],
      poster: poster
    }, () => {
      console.log('Player is ready');
    });
    
    // Save player reference
    playerRef.current = player;
    
    // Add custom event handlers for ad scheduling
    if (player && !player.customEventHandlers) {
      player.customEventHandlers = {};
      
      // Handle time updates for ad scheduling
      player.on('timeupdate', () => {
        if (adFrequency && adFrequency > 0) {
          const currentTime = Math.floor(player.currentTime());
          
          if (currentTime > 0 && currentTime % adFrequency === 0) {
            // Only trigger ad once at this time point
            if (!player.customEventHandlers?.lastAdTime || 
                player.customEventHandlers.lastAdTime !== currentTime) {
              if (player.customEventHandlers) {
                player.customEventHandlers.lastAdTime = currentTime;
              }
              handleShowAd();
            }
          }
        }
      });
      
      // Handle end of video
      player.on('ended', () => {
        if (onEnded) onEnded();
      });
    }
    
    // Clean up on unmount
    return () => {
      if (playerRef.current) {
        playerRef.current.off('timeupdate');
        playerRef.current.off('ended');
        playerRef.current.off('pause');
        playerRef.current.off('play');
        
        playerRef.current.off('error');
        
        playerRef.current.dispose();
        playerRef.current = null;
      }
    };
  }, [videoRef]);
  
  // Update video source when src changes
  useEffect(() => {
    if (playerRef.current && src) {
      playerRef.current.src([{
        src: src,
        type: 'video/mp4'
      }]);
    }
  }, [src]);
  
  // Update poster when it changes
  useEffect(() => {
    if (playerRef.current && poster) {
      playerRef.current.poster(poster);
    }
  }, [poster]);
  
  // Handle showing video ad
  const handleShowAd = () => {
    if (playerRef.current) {
      playerRef.current.pause();
      setShowAd(true);
      
      // Auto-close ad after 15 seconds if user doesn't close it
      const timer = setTimeout(() => {
        handleCloseAd();
      }, 15000);
      
      setAdTimer(timer);
    }
  };
  
  // Handle closing video ad
  const handleCloseAd = () => {
    setShowAd(false);
    
    if (adTimer) {
      clearTimeout(adTimer);
      setAdTimer(null);
    }
    
    if (playerRef.current) {
      playerRef.current.play();
    }
  };
  
  return (
    <div className="relative">
      <div data-vjs-player>
        <div ref={videoRef} className="w-full" />
      </div>
      
      {showAd && (
        <VideoAd 
          onClose={handleCloseAd}
          videoId={videoId}
        />
      )}
    </div>
  );
};

export default VideoPlayer;