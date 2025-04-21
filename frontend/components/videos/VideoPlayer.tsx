import { useEffect, useRef, useState } from 'react';
import videojs from 'video.js';
import 'video.js/dist/video-js.css';
import type Player from 'video.js/dist/types/player';
import { VideoDetail } from '../../services/api';

interface VideoPlayerProps {
  video: VideoDetail;
  onEnded?: () => void;
  autoplay?: boolean;
  className?: string;
}

export default function VideoPlayer({ 
  video, 
  onEnded, 
  autoplay = false,
  className = ''
}: VideoPlayerProps) {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const playerRef = useRef<Player | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Make sure Video.js player is only initialized once
    if (!playerRef.current) {
      // The Video.js player needs to be _inside_ the component
      // because it automatically hooks up event listeners.
      const videoElement = videoRef.current;
      
      if (!videoElement) return;

      playerRef.current = videojs(videoElement, {
        controls: true,
        fluid: true,
        preload: 'auto',
        autoplay: autoplay,
        playbackRates: [0.5, 1, 1.5, 2],
        responsive: true,
        sources: [
          {
            src: video.streamtape_url || 'https://example.com/fallback-video.mp4',
            type: 'video/mp4',
          }
        ],
        poster: video.thumbnail_url
      }, () => {
        setIsLoading(false);
        console.log('Player is ready');
        
        // You can handle player events here
        playerRef.current?.on('ended', () => {
          console.log('Video ended');
          if (onEnded) onEnded();
        });
      });
    } else {
      // If player is already initialized, update the source
      playerRef.current.src([
        {
          src: video.streamtape_url || 'https://example.com/fallback-video.mp4',
          type: 'video/mp4',
        }
      ]);
      playerRef.current.poster(video.thumbnail_url);
    }
  }, [video, onEnded, autoplay]);

  // Dispose the Video.js player when the component unmounts
  useEffect(() => {
    const player = playerRef.current;
    
    return () => {
      if (player) {
        player.dispose();
        playerRef.current = null;
      }
    };
  }, []);

  const handleError = (error: any) => {
    console.error('Video playback error:', error);
    setError('Error loading video. Please try again later.');
    setIsLoading(false);
  };

  // If there's an embed code available, use that instead of video.js
  if (video.embed_code) {
    return (
      <div 
        className={`embed-container ${className}`}
        dangerouslySetInnerHTML={{ __html: video.embed_code }}
      />
    );
  }

  // If we're using StreamTape and have a streamtape_id but no URL yet
  if (video.source_platform === 'streamtape' && video.streamtape_id && !video.streamtape_url) {
    return (
      <div className={`bg-gray-800 aspect-video flex items-center justify-center ${className}`}>
        <div className="text-center p-4">
          <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-white mx-auto mb-4"></div>
          <p>Processing video... Please check back later.</p>
        </div>
      </div>
    );
  }

  // Normal video.js player
  return (
    <div className={`video-container ${className}`}>
      {error && (
        <div className="bg-red-800 text-white p-3 mb-2 rounded">
          {error}
        </div>
      )}
      
      {isLoading && (
        <div className="absolute inset-0 flex items-center justify-center z-10 bg-black bg-opacity-70">
          <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-white"></div>
        </div>
      )}
      
      <div data-vjs-player>
        <video
          ref={videoRef}
          className="video-js vjs-big-play-centered vjs-theme-city"
          playsInline
          onError={handleError}
        ></video>
      </div>
    </div>
  );
}