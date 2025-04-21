import React from 'react';
import VideoCard from './VideoCard';
import { Video } from '../../services/api';

interface VideoGridProps {
  videos: Video[];
  loading?: boolean;
  error?: string;
  emptyMessage?: string;
  featured?: boolean;
  columns?: 2 | 3 | 4 | 5;
}

const VideoGrid: React.FC<VideoGridProps> = ({
  videos,
  loading = false,
  error = undefined,
  emptyMessage = 'No videos found.',
  featured = false,
  columns = 4
}) => {
  // Loading state
  if (loading) {
    return (
      <div 
        className={`grid gap-4 md:gap-6 ${
          columns === 2 ? 'grid-cols-1 sm:grid-cols-2' : 
          columns === 3 ? 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3' : 
          columns === 5 ? 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5' : 
          'grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4'
        }`}
      >
        {Array.from({ length: 12 }).map((_, i) => (
          <div key={i} className="animate-pulse">
            <div className="aspect-video bg-gray-300 dark:bg-dark-border rounded-t-lg"></div>
            <div className="p-3 bg-gray-100 dark:bg-dark-card rounded-b-lg">
              <div className="h-4 bg-gray-300 dark:bg-dark-border rounded mb-2"></div>
              <div className="h-3 bg-gray-300 dark:bg-dark-border rounded w-3/4"></div>
            </div>
          </div>
        ))}
      </div>
    );
  }
  
  // Error state
  if (error) {
    return (
      <div className="bg-red-100 dark:bg-red-900/20 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-400 p-4 rounded-lg">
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
  
  // Featured layout (first video is larger)
  if (featured && videos.length > 0) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 md:gap-6">
        <div className="lg:col-span-2 lg:row-span-2">
          <VideoCard video={videos[0]} featured={true} />
        </div>
        
        <div 
          className={`grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-2 col-span-1 md:col-span-2 gap-4 md:gap-6`}
        >
          {videos.slice(1, 5).map((video) => (
            <VideoCard key={video.id} video={video} />
          ))}
        </div>
        
        {/* Remaining videos */}
        {videos.length > 5 && (
          <div 
            className={`grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4 md:gap-6 mt-6 col-span-full`}
          >
            {videos.slice(5).map((video) => (
              <VideoCard key={video.id} video={video} />
            ))}
          </div>
        )}
      </div>
    );
  }
  
  // Default grid layout
  return (
    <div 
      className={`grid gap-4 md:gap-6 ${
        columns === 2 ? 'grid-cols-1 sm:grid-cols-2' : 
        columns === 3 ? 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3' : 
        columns === 5 ? 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5' : 
        'grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4'
      }`}
    >
      {videos.map((video) => (
        <VideoCard key={video.id} video={video} />
      ))}
    </div>
  );
};

export default VideoGrid;