import React from 'react';
import { FiAlertCircle } from 'react-icons/fi';
import VideoCard from './VideoCard';
import { Video } from '../../services/api';

interface VideoGridProps {
  videos: Video[];
  isLoading?: boolean;
  error?: string | null;
  columns?: 1 | 2 | 3 | 4 | 5;
  size?: 'small' | 'medium' | 'large';
  showCategory?: boolean;
  emptyMessage?: string;
  loadingSkeletonCount?: number;
}

const VideoGrid: React.FC<VideoGridProps> = ({
  videos,
  isLoading = false,
  error = null,
  columns = 3,
  size = 'medium',
  showCategory = true,
  emptyMessage = 'No videos found.',
  loadingSkeletonCount = 9,
}) => {
  const columnClasses = {
    1: 'grid-cols-1',
    2: 'grid-cols-1 sm:grid-cols-2',
    3: 'grid-cols-1 sm:grid-cols-2 lg:grid-cols-3',
    4: 'grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4',
    5: 'grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5',
  };
  
  // Loading skeletons
  const renderSkeletons = () => {
    return Array(loadingSkeletonCount)
      .fill(0)
      .map((_, index) => (
        <div key={`skeleton-${index}`} className="animate-pulse">
          <div className="video-skeleton aspect-video rounded-md"></div>
          <div className="video-skeleton-title mt-2"></div>
          <div className="video-skeleton-info mt-1"></div>
          {showCategory && <div className="video-skeleton-info mt-1 w-1/4"></div>}
        </div>
      ));
  };
  
  // Error state
  if (error) {
    return (
      <div className="text-center py-10">
        <div className="flex justify-center mb-4 text-red-500">
          <FiAlertCircle size={48} />
        </div>
        <h3 className="text-lg font-medium text-gray-900 dark:text-white mb-2">Error Loading Videos</h3>
        <p className="text-gray-600 dark:text-gray-400">{error}</p>
      </div>
    );
  }
  
  // Loading state
  if (isLoading) {
    return (
      <div className={`grid ${columnClasses[columns]} gap-4 md:gap-6`}>
        {renderSkeletons()}
      </div>
    );
  }
  
  // Empty state
  if (!videos || videos.length === 0) {
    return (
      <div className="text-center py-10">
        <p className="text-gray-600 dark:text-gray-400">{emptyMessage}</p>
      </div>
    );
  }
  
  // Render videos
  return (
    <div className={`grid ${columnClasses[columns]} gap-4 md:gap-6`}>
      {videos.map((video, index) => (
        <VideoCard 
          key={video.id} 
          video={video} 
          size={size} 
          showCategory={showCategory}
          priority={index < 6} // Load first 6 images with priority
        />
      ))}
    </div>
  );
};

export default VideoGrid;