import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import videojs from 'video.js';
import 'video.js/dist/video-js.css';
import type Player from 'video.js/dist/types/player';
import { BiPlay, BiPause, BiVolumeFull, BiVolumeMute, BiFullscreen, BiX } from 'react-icons/bi';
import { slideInBottom } from '../../utils/animations';

interface VideoPlayerProps {
  src: string;
  poster?: string;
  title?: string;
  onClose?: () => void;
  autoplay?: boolean;
  isEmbedded?: boolean;
}

const EnhancedVideoPlayer: React.FC<VideoPlayerProps> = ({
  src,
  poster,
  title,
  onClose,
  autoplay = false,
  isEmbedded = false,
}) => {
  const videoRef = useRef<HTMLDivElement>(null);
  const playerRef = useRef<Player | null>(null);
  const [controlsVisible, setControlsVisible] = useState(true);
  const [isPlaying, setIsPlaying] = useState(autoplay);
  const [isMuted, setIsMuted] = useState(false);
  const controlsTimerRef = useRef<ReturnType<typeof setTimeout>>();

  // Handle StreamTape embedded source
  const isStreamTape = src && (src.includes('streamtape.com') || src.includes('iframe'));

  useEffect(() => {
    // If it's a StreamTape embed, we don't need to initialize video.js
    if (isStreamTape || isEmbedded) {
      return;
    }

    // Initialize video.js player
    if (videoRef.current && !playerRef.current) {
      const videoElement = document.createElement('video-js');
      videoElement.classList.add('vjs-big-play-centered');
      videoRef.current.appendChild(videoElement);

      const player = playerRef.current = videojs(videoElement, {
        autoplay,
        controls: false, // We'll use our custom controls
        fluid: true,
        responsive: true,
        playsinline: true,
        preload: 'auto',
        poster,
        sources: [{ src, type: 'video/mp4' }]
      });

      player.on('play', () => setIsPlaying(true));
      player.on('pause', () => setIsPlaying(false));
      player.on('volumechange', () => {
        const isMuted = player.muted() || false;
        setIsMuted(isMuted);
      });

      // Hide/show controls based on mouse movement
      const playerContainer = videoRef.current;
      
      const showControls = () => {
        setControlsVisible(true);
        clearTimeout(controlsTimerRef.current);
        if (isPlaying) {
          controlsTimerRef.current = setTimeout(() => {
            setControlsVisible(false);
          }, 3000);
        }
      };

      playerContainer.addEventListener('mousemove', showControls);
      playerContainer.addEventListener('mouseenter', showControls);
      playerContainer.addEventListener('mouseleave', () => {
        if (isPlaying) {
          setControlsVisible(false);
        }
      });

      return () => {
        player.dispose();
        playerRef.current = null;
        playerContainer.removeEventListener('mousemove', showControls);
        playerContainer.removeEventListener('mouseenter', showControls);
      };
    }
  }, [src, poster, autoplay, isPlaying, isStreamTape, isEmbedded]);

  const handlePlayPause = () => {
    const player = playerRef.current;
    if (!player) return;
    
    if (player.paused()) {
      player.play();
    } else {
      player.pause();
    }
  };

  const handleMute = () => {
    const player = playerRef.current;
    if (!player) return;
    
    player.muted(!player.muted());
  };

  const handleFullscreen = () => {
    const player = playerRef.current;
    if (!player) return;
    
    if (player.isFullscreen()) {
      player.exitFullscreen();
    } else {
      player.requestFullscreen();
    }
  };

  if (isStreamTape || isEmbedded) {
    // Render iframe for StreamTape or embedded content
    return (
      <div className="relative w-full pt-[56.25%] bg-black">
        <div 
          className="absolute top-0 left-0 w-full h-full"
          dangerouslySetInnerHTML={{ __html: src }}
        />
        {title && (
          <motion.div
            className="absolute top-0 left-0 right-0 bg-gradient-to-b from-black to-transparent p-4"
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3 }}
          >
            <h2 className="text-white text-lg font-bold">{title}</h2>
          </motion.div>
        )}
        {onClose && (
          <motion.button
            className="absolute top-2 right-2 bg-gray-800 bg-opacity-70 text-white p-2 rounded-full"
            onClick={onClose}
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.95 }}
          >
            <BiX size={24} />
          </motion.button>
        )}
      </div>
    );
  }

  return (
    <div 
      ref={videoRef} 
      className="relative w-full bg-black overflow-hidden rounded-lg"
      style={{ aspectRatio: '16/9' }}
    >
      {/* Custom controls overlay */}
      <AnimatePresence>
        {controlsVisible && (
          <motion.div 
            className="absolute inset-0 flex flex-col justify-between z-10 pointer-events-none"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.2 }}
          >
            {/* Top bar with title and close button */}
            <motion.div 
              className="p-4 bg-gradient-to-b from-black to-transparent flex justify-between items-center"
              variants={slideInBottom}
              initial="hidden"
              animate="show"
            >
              {title && <h2 className="text-white text-lg font-bold">{title}</h2>}
              {onClose && (
                <motion.button
                  className="bg-gray-800 bg-opacity-70 text-white p-2 rounded-full pointer-events-auto"
                  onClick={onClose}
                  whileHover={{ scale: 1.1 }}
                  whileTap={{ scale: 0.95 }}
                >
                  <BiX size={24} />
                </motion.button>
              )}
            </motion.div>

            {/* Center play/pause button */}
            <motion.div 
              className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 pointer-events-auto"
              initial={{ scale: 0, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0, opacity: 0 }}
              transition={{ type: 'spring', stiffness: 300, damping: 20 }}
            >
              <motion.button
                className="bg-red-600 rounded-full w-16 h-16 flex items-center justify-center text-white"
                onClick={handlePlayPause}
                whileHover={{ scale: 1.1 }}
                whileTap={{ scale: 0.95 }}
              >
                {isPlaying ? <BiPause size={30} /> : <BiPlay size={30} />}
              </motion.button>
            </motion.div>

            {/* Bottom controls bar */}
            <motion.div 
              className="p-4 bg-gradient-to-t from-black to-transparent flex justify-between items-center"
              variants={slideInBottom}
              initial="hidden"
              animate="show"
            >
              <motion.button
                className="text-white p-2 pointer-events-auto"
                onClick={handlePlayPause}
                whileHover={{ scale: 1.1 }}
                whileTap={{ scale: 0.95 }}
              >
                {isPlaying ? <BiPause size={24} /> : <BiPlay size={24} />}
              </motion.button>

              <motion.button
                className="text-white p-2 pointer-events-auto"
                onClick={handleMute}
                whileHover={{ scale: 1.1 }}
                whileTap={{ scale: 0.95 }}
              >
                {isMuted ? <BiVolumeMute size={24} /> : <BiVolumeFull size={24} />}
              </motion.button>

              <motion.button
                className="text-white p-2 pointer-events-auto"
                onClick={handleFullscreen}
                whileHover={{ scale: 1.1 }}
                whileTap={{ scale: 0.95 }}
              >
                <BiFullscreen size={24} />
              </motion.button>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Video.js will insert player here */}
    </div>
  );
};

export default EnhancedVideoPlayer;