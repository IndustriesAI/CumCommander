import React, { useEffect, useRef, useState } from 'react';
import { motion } from 'framer-motion';
import videojs from 'video.js';
import 'video.js/dist/video-js.css';
import { Video } from '../../services/api';
import { getVideoEmbed, isPlayable } from '../../utils/videoUtils';

interface VideoPlayerProps {
  video: Video;
  onEnded?: () => void;
  className?: string;
}

const VideoPlayer: React.FC<VideoPlayerProps> = ({ video, onEnded, className = '' }) => {
  const videoRef = useRef(null);
  const playerRef = useRef<any>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    // Handle external embeds (iframe-based content)
    if (video.embed_code || video.streamtape_url || (video.source_platform === 'youtube' && video.source_id)) {
      setIsLoading(false);
      return;
    }

    // For video.js player
    if (videoRef.current) {
      const videoElement = videoRef.current;
      
      if (!playerRef.current) {
        const videoJsOptions = {
          autoplay: false,
          controls: true,
          responsive: true,
          fluid: true,
          sources: [{
            src: video.source_url,
            type: 'video/mp4'
          }]
        };

        playerRef.current = videojs(videoElement, videoJsOptions, function onPlayerReady() {
          setIsLoading(false);
          
          if (onEnded) {
            this.on('ended', onEnded);
          }
        });
      } else {
        // Update player source if video changes
        playerRef.current.src([{
          src: video.source_url,
          type: 'video/mp4'
        }]);
        setIsLoading(false);
      }
    }

    // Cleanup function
    return () => {
      if (playerRef.current && !playerRef.current.isDisposed()) {
        playerRef.current.dispose();
        playerRef.current = null;
      }
    };
  }, [video, onEnded]);

  // Show error message if video cannot be played
  useEffect(() => {
    if (!isPlayable(video)) {
      setError('This video is currently unavailable. Please try again later.');
    } else {
      setError('');
    }
  }, [video]);

  // Render loading state
  if (isLoading) {
    return (
      <div className={`relative w-full aspect-video bg-gray-900 flex items-center justify-center ${className}`}>
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="flex flex-col items-center"
        >
          <div className="w-12 h-12 border-4 border-blue-500 border-t-transparent rounded-full animate-spin"></div>
          <p className="mt-4 text-gray-300">Loading video...</p>
        </motion.div>
      </div>
    );
  }

  // Render error message
  if (error) {
    return (
      <div className={`relative w-full aspect-video bg-gray-900 flex items-center justify-center ${className}`}>
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center px-4"
        >
          <div className="text-red-500 text-5xl mb-4">
            <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor" className="w-16 h-16 mx-auto">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
          <p className="text-lg">{error}</p>
        </motion.div>
      </div>
    );
  }

  // Render iframe content for external embeds (StreamTape, YouTube, etc.)
  if (video.embed_code || video.streamtape_url || (video.source_platform === 'youtube' && video.source_id)) {
    return (
      <div className={`relative w-full aspect-video ${className}`}>
        <div
          className="w-full h-full"
          dangerouslySetInnerHTML={{ __html: getVideoEmbed(video) }}
        />
      </div>
    );
  }

  // Render video.js player for direct video sources
  return (
    <div className={`relative w-full aspect-video ${className}`}>
      <div data-vjs-player>
        <video ref={videoRef} className="video-js vjs-big-play-centered vjs-theme-fantasy" />
      </div>
    </div>
  );
};

export default VideoPlayer;