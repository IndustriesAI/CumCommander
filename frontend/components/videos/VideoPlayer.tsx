import React, { useEffect, useRef, useState } from 'react';
import videojs from 'video.js';
import 'video.js/dist/video-js.css';
import { Video } from '../../services/api';

// Define interface for videojs player
interface VideoJsPlayer extends videojs.Player {
  customEventHandlers?: {
    [key: string]: () => void;
  };
}

interface VideoPlayerProps {
  video: Video;
  autoplay?: boolean;
  onPlay?: () => void;
  onPause?: () => void;
  onEnded?: () => void;
  onTimeUpdate?: (currentTime: number) => void;
  className?: string;
}

const VideoPlayer: React.FC<VideoPlayerProps> = ({
  video,
  autoplay = false,
  onPlay,
  onPause,
  onEnded,
  onTimeUpdate,
  className = '',
}) => {
  const videoRef = useRef<HTMLVideoElement>(null);
  const playerRef = useRef<VideoJsPlayer | null>(null);
  const [playerReady, setPlayerReady] = useState(false);

  // Initialize player
  useEffect(() => {
    if (!videoRef.current) return;

    // Create video.js player
    const player = videojs(videoRef.current, {
      autoplay,
      controls: true,
      responsive: true,
      fluid: true,
      preload: 'auto',
      playbackRates: [0.5, 1, 1.5, 2],
      controlBar: {
        children: [
          'playToggle',
          'volumePanel',
          'currentTimeDisplay',
          'timeDivider',
          'durationDisplay',
          'progressControl',
          'liveDisplay',
          'remainingTimeDisplay',
          'customControlSpacer',
          'playbackRateMenuButton',
          'fullscreenToggle',
        ],
      },
      sources: [{
        src: video.streamtape_url || '',
        type: 'video/mp4',
      }],
      poster: video.thumbnail_url,
    });

    playerRef.current = player;

    player.ready(() => {
      setPlayerReady(true);
    });

    // Register event handlers
    player.customEventHandlers = {
      onPlay: () => onPlay?.(),
      onPause: () => onPause?.(),
      onEnded: () => onEnded?.(),
      onTimeUpdate: () => {
        const currentTime = player.currentTime();
        onTimeUpdate?.(currentTime);
      },
    };

    player.on('play', player.customEventHandlers.onPlay);
    player.on('pause', player.customEventHandlers.onPause);
    player.on('ended', player.customEventHandlers.onEnded);
    
    if (onTimeUpdate) {
      player.on('timeupdate', player.customEventHandlers.onTimeUpdate);
    }

    // Add theme class to the player
    player.addClass('vjs-theme-vibestream');

    // Cleanup on unmount
    return () => {
      if (playerRef.current) {
        const player = playerRef.current;

        // Remove event listeners
        if (player.customEventHandlers) {
          player.off('play', player.customEventHandlers.onPlay);
          player.off('pause', player.customEventHandlers.onPause);
          player.off('ended', player.customEventHandlers.onEnded);
          
          if (onTimeUpdate) {
            player.off('timeupdate', player.customEventHandlers.onTimeUpdate);
          }
        }

        // Dispose player
        player.dispose();
        playerRef.current = null;
      }
    };
  }, [video.streamtape_url, video.thumbnail_url, autoplay, onPlay, onPause, onEnded, onTimeUpdate]);

  // Update video source when URL changes
  useEffect(() => {
    if (playerRef.current && playerReady && video.streamtape_url) {
      playerRef.current.src([{
        src: video.streamtape_url,
        type: 'video/mp4',
      }]);
      
      // Update poster image
      if (video.thumbnail_url) {
        playerRef.current.poster(video.thumbnail_url);
      }
    }
  }, [video.streamtape_url, video.thumbnail_url, playerReady]);

  return (
    <div className={`video-player-container ${className}`}>
      {!video.streamtape_url && !video.embed_code ? (
        <div className="aspect-video bg-gray-900 flex items-center justify-center text-white">
          <p>Video source unavailable</p>
        </div>
      ) : video.embed_code ? (
        <div 
          className="embed-container aspect-video w-full"
          dangerouslySetInnerHTML={{ __html: video.embed_code }}
        />
      ) : (
        <div data-vjs-player>
          <video
            ref={videoRef}
            className="video-js vjs-big-play-centered"
          />
        </div>
      )}
    </div>
  );
};

export default VideoPlayer;