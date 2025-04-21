import React, { useEffect, useRef } from 'react';
import videojs from 'video.js';
import 'video.js/dist/video-js.css';
import type Player from 'video.js/dist/types/player';
import { Video } from '../../services/api';

interface VideoPlayerProps {
  video: Video;
  onEnded?: () => void;
  autoplay?: boolean;
  showControls?: boolean;
  fluid?: boolean;
  muted?: boolean;
}

const VideoPlayer: React.FC<VideoPlayerProps> = ({
  video,
  onEnded,
  autoplay = false,
  showControls = true,
  fluid = true,
  muted = false,
}) => {
  const videoRef = useRef<HTMLDivElement>(null);
  const playerRef = useRef<Player | null>(null);

  useEffect(() => {
    // Make sure Video.js player is only initialized once
    if (!playerRef.current) {
      const videoElement = document.createElement('video-js');
      videoElement.classList.add('vjs-big-play-centered');
      videoElement.classList.add('vjs-theme-dark');
      videoRef.current?.appendChild(videoElement);

      const player = playerRef.current = videojs(videoElement, {
        controlBar: {
          playToggle: true,
          volumePanel: true,
          currentTimeDisplay: true,
          timeDivider: true,
          durationDisplay: true,
          progressControl: {
            seekBar: true
          },
          fullscreenToggle: true,
          pictureInPictureToggle: true,
        },
        poster: video.thumbnail_url,
        controls: showControls,
        autoplay: autoplay,
        fluid: fluid,
        preload: 'auto',
        responsive: true,
        muted: muted,
        playbackRates: [0.5, 1, 1.5, 2]
      }, () => {
        console.log('Player ready');

        player.on('ended', () => {
          if (onEnded) {
            onEnded();
          }
        });

        player.on('error', (error) => {
          console.error('Video player error:', error);
        });
      });
    } else {
      const player = playerRef.current;
      player.autoplay(autoplay);
      player.src(video.streamtape_url);
      player.poster(video.thumbnail_url);
    }
  }, [video, autoplay, showControls, fluid, muted, onEnded]);

  // Set up sources when video prop changes
  useEffect(() => {
    const player = playerRef.current;
    if (player && video) {
      // Setup video source and embed
      if (video.streamtape_url) {
        player.src({
          src: video.streamtape_url,
          type: 'video/mp4'
        });
        player.poster(video.thumbnail_url);
      } else if (video.embed_code) {
        // Handle embed code if needed
        console.log('Using embed code for video playback');
        // This would require a different approach, 
        // possibly using an iframe with the embed code
      }
    }
  }, [video]);

  // Dispose player on unmount
  useEffect(() => {
    return () => {
      if (playerRef.current) {
        playerRef.current.dispose();
        playerRef.current = null;
      }
    };
  }, []);

  // For embedded content
  if (video.embed_code && !video.streamtape_url) {
    return (
      <div
        className="aspect-video w-full"
        dangerouslySetInnerHTML={{ __html: video.embed_code }}
      />
    );
  }

  return (
    <div data-vjs-player className="w-full h-full">
      <div ref={videoRef} className="w-full h-full" />
    </div>
  );
};

export default VideoPlayer;