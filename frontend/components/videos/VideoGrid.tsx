import React from 'react';
import VideoCard from './VideoCard';
import { Video } from '../../services/api';
import { FiAlertCircle } from 'react-icons/fi';

interface VideoGridProps {
  videos: Video[];
  isLoading: boolean;
  error?: string;
  columns?: 2 | 3 | 4 | 5;
  size?: 'small' | 'medium' | 'large';
  emptyMessage?: string;
}

const VideoGrid: React.FC<VideoGridProps> = ({
  videos,
  isLoading,
  error,
  columns = 4,
  size = 'medium',
  emptyMessage = 'No videos found.',
}) => {
  // Map column count to grid class
  const gridCols = {
    2: 'grid-cols-1 sm:grid-cols-2',
    3: 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3',
    4: 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4',
    5: 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5',
  };
  
  // Loading skeleton
  if (isLoading) {
    return (
      <div className={`grid ${gridCols[columns]} gap-4 md:gap-6`}>
        {Array(8).fill(0).map((_, index) => (
          <div key={index} className="animate-pulse">
            <div className="bg-gray-300 dark:bg-gray-700 rounded-md aspect-video mb-2"></div>
            <div className="h-4 bg-gray-300 dark:bg-gray-700 rounded w-3/4 mb-2"></div>
            <div className="h-3 bg-gray-200 dark:bg-gray-800 rounded w-1/2"></div>
          </div>
        ))}
      </div>
    );
  }
  
  // Error state
  if (error) {
    return (
      <div className="bg-red-100 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-md p-4 text-center">
        <FiAlertCircle className="mx-auto text-red-500 dark:text-red-400 text-2xl mb-2" />
        <p className="text-red-800 dark:text-red-400">{error}</p>
      </div>
    );
  }
  
  // Empty state
  if (videos.length === 0) {
    return (
      <div className="bg-gray-100 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-md p-8 text-center">
        <p className="text-gray-600 dark:text-gray-400">{emptyMessage}</p>
      </div>
    );
  }
  
  // Videos grid
  return (
    <div className={`grid ${gridCols[columns]} gap-4 md:gap-6`}>
      {videos.map((video) => (
        <VideoCard
          key={video.id}
          video={video}
          size={size}
        />
      ))}
    </div>
  );
};

export default VideoGrid;