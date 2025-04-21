import { useEffect, useRef, useState } from 'react';
import videojs from 'video.js';
import 'video.js/dist/video-js.css';
import type Player from 'video.js/dist/types/player';
import InterstitialAd from '../ads/InterstitialAd';
import VideoAd from '../ads/VideoAd';

interface VideoPlayerProps {
  embedUrl: string;
  poster?: string;
  autoplay?: boolean;
  showAds?: boolean;
}

const VideoPlayer = ({ embedUrl, poster, autoplay = false, showAds = true }: VideoPlayerProps) => {
  const videoRef = useRef<HTMLDivElement>(null);
  const playerRef = useRef<Player | null>(null);
  const [showInterstitial, setShowInterstitial] = useState(false);
  const [showVideoAd, setShowVideoAd] = useState(showAds);
  
  useEffect(() => {
    // Create a video element if not already created
    if (!videoRef.current) return;
    
    // Clean up any existing player
    if (playerRef.current) {
      playerRef.current.dispose();
      playerRef.current = null;
    }
    
    // Create a placeholder video element
    const videoElement = document.createElement('video-js');
    videoElement.classList.add('vjs-big-play-centered');
    videoRef.current.appendChild(videoElement);
    
    // Initialize the Video.js player
    const player = videojs(videoElement, {
      controls: true,
      fluid: true,
      responsive: true,
      autoplay: autoplay,
      poster: poster,
      preload: 'auto',
      playbackRates: [0.5, 1, 1.5, 2],
      sources: [
        {
          src: embedUrl,
          type: 'video/mp4'
        }
      ]
    });
    
    // Set up event handlers
    player.on('play', () => {
      // Sometimes show an interstitial ad when starting playback
      if (showAds && Math.random() < 0.3) {
        player.pause();
        setShowInterstitial(true);
        
        // Close interstitial after 5 seconds
        setTimeout(() => {
          setShowInterstitial(false);
          player.play();
        }, 5000);
      }
    });
    
    // Show video ad at random points during playback
    player.on('timeupdate', () => {
      const currentTime = player.currentTime();
      // Show ad at ~30% through the video, only once
      if (showAds && currentTime > player.duration() * 0.3 && currentTime < player.duration() * 0.31 && Math.random() < 0.5) {
        player.pause();
        setShowVideoAd(true);
      }
    });
    
    playerRef.current = player;
    
    // Clean up on unmount
    return () => {
      if (playerRef.current) {
        playerRef.current.dispose();
        playerRef.current = null;
      }
    };
  }, [embedUrl, poster, autoplay, showAds]);
  
  const handleInterstitialClose = () => {
    setShowInterstitial(false);
    if (playerRef.current) {
      playerRef.current.play();
    }
  };
  
  const handleVideoAdClose = () => {
    setShowVideoAd(false);
    if (playerRef.current) {
      playerRef.current.play();
    }
  };
  
  return (
    <div className="relative">
      <div ref={videoRef} className="video-player" />
      
      {/* Interstitial Ad */}
      {showInterstitial && (
        <InterstitialAd onClose={handleInterstitialClose} />
      )}
      
      {/* Video Ad */}
      {showVideoAd && (
        <VideoAd onClose={handleVideoAdClose} />
      )}
    </div>
  );
};

export default VideoPlayer;