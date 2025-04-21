import React from 'react';
import { Video } from '../../services/api';
import VideoCard from './VideoCard';

interface VideoGridProps {
  videos: Video[];
  size?: 'small' | 'medium' | 'large';
  showCategory?: boolean;
}

const VideoGrid: React.FC<VideoGridProps> = ({
  videos,
  size = 'medium',
  showCategory = true,
}) => {
  if (!videos || videos.length === 0) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-400">No videos found.</p>
      </div>
    );
  }

  return (
    <div className="video-grid">
      <div className="flex flex-wrap -mx-2">
        {videos.map((video) => (
          <VideoCard
            key={video.id}
            video={video}
            size={size}
            showCategory={showCategory}
          />
        ))}
      </div>
    </div>
  );
};

export default VideoGrid;