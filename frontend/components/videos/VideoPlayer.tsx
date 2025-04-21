import React, { useEffect, useRef, useState } from 'react';
import videojs from 'video.js';
import type Player from 'video.js/dist/types/player';
import 'video.js/dist/video-js.css';
import { Video } from '../../services/api';
import VideoAd from '../ads/VideoAd';
import InterstitialAd from '../ads/InterstitialAd';
import { FiThumbsUp, FiEye, FiShare2 } from 'react-icons/fi';

interface VideoPlayerProps {
  video: Video;
  onLike?: (videoId: number) => Promise<void>;
  autoplay?: boolean;
  monetizationType?: 'default' | 'ads' | 'links' | 'both' | 'none';
  adFrequency?: number; // Seconds between ads
}

const VideoPlayer: React.FC<VideoPlayerProps> = ({
  video,
  onLike,
  autoplay = false,
  monetizationType = 'default',
  adFrequency = 300, // 5 minutes default
}) => {
  const videoRef = useRef<HTMLDivElement>(null);
  const playerRef = useRef<Player | null>(null);
  const [showAd, setShowAd] = useState(false);
  const [showInterstitial, setShowInterstitial] = useState(false);
  const [likeCount, setLikeCount] = useState(video.likes);
  const adTimerRef = useRef<NodeJS.Timeout | null>(null);
  const videoTimeRef = useRef<number>(0);
  
  // Initialize video player
  useEffect(() => {
    if (!videoRef.current) return;
    
    // Video.js options
    const videoJsOptions = {
      autoplay: autoplay,
      controls: true,
      responsive: true,
      fluid: true,
      sources: [{
        src: video.streamtape_url || '',
        type: 'video/mp4'
      }],
      poster: video.thumbnail_url || '',
      preload: 'auto',
      playbackRates: [0.5, 1, 1.5, 2],
      userActions: {
        hotkeys: true
      }
    };
    
    // Initialize Video.js player
    const player = videojs(videoRef.current, videoJsOptions);
    playerRef.current = player;
    
    // Save video time every 5 seconds for resume playback
    player.on('timeupdate', () => {
      videoTimeRef.current = player.currentTime();
    });
    
    // Setup ad schedule if monetization is not 'none'
    if (monetizationType !== 'none' && adFrequency > 0) {
      setupAdSchedule(player);
    }
    
    // Show interstitial ad on first play
    if (monetizationType !== 'none') {
      player.one('play', () => {
        player.pause();
        setShowInterstitial(true);
      });
    }
    
    // Clean up on unmount
    return () => {
      if (playerRef.current) {
        playerRef.current.dispose();
        playerRef.current = null;
      }
      if (adTimerRef.current) {
        clearTimeout(adTimerRef.current);
      }
    };
  }, [video.streamtape_url, video.thumbnail_url, autoplay, monetizationType, adFrequency]);
  
  // Setup scheduled ads
  const setupAdSchedule = (player: Player) => {
    player.on('play', () => {
      if (adTimerRef.current) {
        clearTimeout(adTimerRef.current);
      }
      
      // Schedule next ad
      adTimerRef.current = setTimeout(() => {
        if (player.paused()) return;
        player.pause();
        setShowAd(true);
      }, adFrequency * 1000);
    });
    
    player.on('pause', () => {
      if (adTimerRef.current) {
        clearTimeout(adTimerRef.current);
      }
    });
  };
  
  // Handle video ad closed
  const handleAdClosed = () => {
    setShowAd(false);
    if (playerRef.current) {
      playerRef.current.play();
      
      // Schedule next ad
      if (monetizationType !== 'none' && adFrequency > 0) {
        if (adTimerRef.current) {
          clearTimeout(adTimerRef.current);
        }
        adTimerRef.current = setTimeout(() => {
          if (playerRef.current?.paused()) return;
          playerRef.current?.pause();
          setShowAd(true);
        }, adFrequency * 1000);
      }
    }
  };
  
  // Handle interstitial ad closed
  const handleInterstitialClosed = () => {
    setShowInterstitial(false);
    if (playerRef.current) {
      playerRef.current.play();
    }
  };
  
  // Handle liking the video
  const handleLike = async () => {
    if (onLike) {
      await onLike(video.id);
      // Increment like count locally for immediate feedback
      setLikeCount(prev => prev + 1);
    }
  };
  
  return (
    <div className="relative rounded-lg overflow-hidden bg-black">
      {/* Video.js Player */}
      <div data-vjs-player>
        <div ref={videoRef} className="video-js vjs-big-play-centered vjs-theme-custom" />
      </div>
      
      {/* Video Ad Overlay */}
      {showAd && (
        <div className="absolute inset-0 z-20">
          <VideoAd 
            onClose={handleAdClosed}
            duration={15}
            skippable={true}
            skipDelay={5}
          />
        </div>
      )}
      
      {/* Interstitial Ad Modal */}
      {showInterstitial && (
        <InterstitialAd 
          onClose={handleInterstitialClosed}
          duration={5}
        />
      )}
      
      {/* Video Information */}
      <div className="p-4 bg-white dark:bg-dark-card">
        <h1 className="text-xl md:text-2xl font-semibold text-gray-900 dark:text-white mb-2">
          {video.title}
        </h1>
        
        <div className="flex flex-wrap justify-between items-center mb-4">
          <div className="flex items-center text-sm text-gray-600 dark:text-gray-300 space-x-4">
            <div className="flex items-center">
              <FiEye className="mr-1" />
              <span>{video.views} views</span>
            </div>
            <div>{new Date(video.created_at).toLocaleDateString()}</div>
            {video.category && (
              <div className="bg-gray-100 dark:bg-dark-border px-2 py-0.5 rounded">
                {video.category.name}
              </div>
            )}
          </div>
          
          <div className="flex space-x-3 mt-2 sm:mt-0">
            <button 
              onClick={handleLike}
              className="flex items-center px-3 py-1.5 bg-gray-100 hover:bg-gray-200 dark:bg-dark-border dark:hover:bg-dark-border-hover text-gray-800 dark:text-gray-200 rounded-full transition"
            >
              <FiThumbsUp className="mr-1.5" />
              <span>{likeCount}</span>
            </button>
            
            <button 
              onClick={() => navigator.share({ 
                title: video.title,
                text: video.title,
                url: window.location.href
              }).catch(err => console.error('Share failed', err))}
              className="flex items-center px-3 py-1.5 bg-gray-100 hover:bg-gray-200 dark:bg-dark-border dark:hover:bg-dark-border-hover text-gray-800 dark:text-gray-200 rounded-full transition"
            >
              <FiShare2 className="mr-1.5" />
              <span>Share</span>
            </button>
          </div>
        </div>
        
        {/* Tags */}
        {video.tags && video.tags.length > 0 && (
          <div className="flex flex-wrap gap-2 mb-4">
            {video.tags.map((tag, index) => (
              <span 
                key={index}
                className="px-2 py-1 text-xs bg-gray-100 dark:bg-dark-border text-gray-800 dark:text-gray-200 rounded-full"
              >
                {tag}
              </span>
            ))}
          </div>
        )}
        
        {/* Video Description */}
        {video.seo_description && (
          <div className="text-gray-700 dark:text-gray-300 mt-2">
            <p>{video.seo_description}</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default VideoPlayer;