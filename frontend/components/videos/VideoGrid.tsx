import React from 'react';
import VideoCard from './VideoCard';
import { Video } from '../../services/api';
import { FiAlertTriangle } from 'react-icons/fi';

interface VideoGridProps {
  videos: Video[];
  loading?: boolean;
  error?: string;
  emptyMessage?: string;
  featured?: boolean;
  columns?: 2 | 3 | 4 | 5 | 6;
}

const VideoGrid: React.FC<VideoGridProps> = ({
  videos,
  loading = false,
  error,
  emptyMessage = 'No videos available.',
  featured = false,
  columns = 3
}) => {
  const getGridClasses = () => {
    const baseClasses = 'grid gap-4 sm:gap-6';
    const columnClasses = {
      2: 'grid-cols-1 sm:grid-cols-2',
      3: 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3',
      4: 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4',
      5: 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5',
      6: 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-6'
    };
    
    return `${baseClasses} ${columnClasses[columns]}`;
  };
  
  // Loading skeletons
  if (loading) {
    return (
      <div className={getGridClasses()}>
        {Array.from({ length: featured ? 1 : columns * 2 }).map((_, index) => (
          <div key={index} className={`${featured && index === 0 ? 'sm:col-span-2 md:col-span-3' : ''} animate-pulse`}>
            <div className="aspect-video bg-gray-300 dark:bg-dark-border rounded-lg mb-2"></div>
            <div className="h-4 bg-gray-300 dark:bg-dark-border rounded w-3/4 mb-2"></div>
            <div className="h-3 bg-gray-300 dark:bg-dark-border rounded w-1/2"></div>
          </div>
        ))}
      </div>
    );
  }
  
  // Error state
  if (error) {
    return (
      <div className="bg-red-100 dark:bg-red-900/20 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-400 p-6 rounded-lg mb-6">
        <div className="flex items-center mb-2">
          <FiAlertTriangle className="mr-2" size={20} />
          <h3 className="text-lg font-semibold">Error Loading Videos</h3>
        </div>
        <p>{error}</p>
      </div>
    );
  }
  
  // Empty state
  if (videos.length === 0) {
    return (
      <div className="bg-gray-100 dark:bg-dark-card border border-gray-200 dark:border-dark-border p-8 rounded-lg text-center">
        <p className="text-gray-500 dark:text-gray-400">{emptyMessage}</p>
      </div>
    );
  }
  
  // Featured layout
  if (featured) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 sm:gap-6">
        {/* Hero featured video */}
        <div className="md:col-span-2">
          <VideoCard video={videos[0]} featured={true} />
        </div>
        
        {/* Side featured videos */}
        <div className="grid grid-cols-1 gap-4 sm:gap-6">
          {videos.slice(1, 3).map((video) => (
            <VideoCard key={video.id} video={video} />
          ))}
        </div>
        
        {/* Bottom row */}
        {videos.length > 3 && (
          <div className="md:col-span-3 grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4 sm:gap-6 mt-4 sm:mt-6">
            {videos.slice(3).map((video) => (
              <VideoCard key={video.id} video={video} />
            ))}
          </div>
        )}
      </div>
    );
  }
  
  // Regular grid layout
  return (
    <div className={getGridClasses()}>
      {videos.map((video) => (
        <VideoCard key={video.id} video={video} />
      ))}
    </div>
  );
};

export default VideoGrid;