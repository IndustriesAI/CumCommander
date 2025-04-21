import React, { useEffect, useRef, useState } from 'react';
import videojs from 'video.js';
import type Player from 'video.js/dist/types/player';
import 'video.js/dist/video-js.css';
import { Video } from '../../services/api';

interface VideoPlayerProps {
  video: Video;
  autoplay?: boolean;
  onEnd?: () => void;
  onTimeUpdate?: (currentTime: number) => void;
}

const VideoPlayer: React.FC<VideoPlayerProps> = ({
  video,
  autoplay = false,
  onEnd,
  onTimeUpdate
}) => {
  const videoRef = useRef<HTMLDivElement | null>(null);
  const playerRef = useRef<Player | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);
  const [volume, setVolume] = useState(1);
  const [isFullscreen, setIsFullscreen] = useState(false);

  useEffect(() => {
    // Make sure Video.js player is only initialized once
    if (!playerRef.current && videoRef.current) {
      const videoElement = document.createElement('video-js');
      videoElement.classList.add('vjs-big-play-centered');
      videoRef.current.appendChild(videoElement);

      const player = videojs(videoElement, {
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
        controlBar: {
          children: [
            'playToggle',
            'progressControl',
            'currentTimeDisplay',
            'timeDivider',
            'durationDisplay',
            'volumePanel',
            'qualitySelector',
            'fullscreenToggle'
          ],
        }
      }, () => {
        console.log('Player initialized');
      });

      // Update state on player events
      player.on('play', () => setIsPlaying(true));
      player.on('pause', () => setIsPlaying(false));
      player.on('timeupdate', () => {
        const time = Math.floor(player.currentTime());
        setCurrentTime(time);
        if (onTimeUpdate) onTimeUpdate(time);
      });
      player.on('volumechange', () => setVolume(player.volume()));
      player.on('fullscreenchange', () => setIsFullscreen(player.isFullscreen()));
      player.on('loadedmetadata', () => setDuration(Math.floor(player.duration())));
      player.on('ended', () => {
        if (onEnd) onEnd();
      });

      playerRef.current = player;
    }

    // Cleanup function
    return () => {
      if (playerRef.current) {
        playerRef.current.dispose();
        playerRef.current = null;
      }
    };
  }, [video.streamtape_url, video.thumbnail_url, autoplay, onEnd, onTimeUpdate]);

  // Update player if video source changes
  useEffect(() => {
    if (playerRef.current && video.streamtape_url) {
      playerRef.current.src([{
        src: video.streamtape_url,
        type: 'video/mp4'
      }]);
      playerRef.current.poster(video.thumbnail_url || '');
    }
  }, [video.streamtape_url, video.thumbnail_url]);

  return (
    <div className="video-player-container">
      <div data-vjs-player>
        <div ref={videoRef} className="video-player" />
      </div>
      
      {/* Optional: Custom controls can be added here */}
    </div>
  );
};

export default VideoPlayer;