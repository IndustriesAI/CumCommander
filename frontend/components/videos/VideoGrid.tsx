import { ReactNode } from 'react';
import VideoCard from './VideoCard';

interface Video {
  id: string;
  title: string;
  thumbnail_url: string;
  duration?: number;
  views: number;
  created_at: string;
}

interface VideoGridProps {
  videos: Video[];
  title?: string;
  loading?: boolean;
  error?: string;
  emptyMessage?: string;
  header?: ReactNode;
}

const VideoGrid = ({
  videos,
  title,
  loading = false,
  error,
  emptyMessage = 'No videos found',
  header
}: VideoGridProps) => {
  return (
    <div>
      {/* Header */}
      {(title || header) && (
        <div className="mb-6 flex flex-col sm:flex-row items-start sm:items-center justify-between">
          {title && (
            <h2 className="text-2xl font-bold text-gray-900 dark:text-white">{title}</h2>
          )}
          {header}
        </div>
      )}
      
      {/* Loading state */}
      {loading && (
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
          {[...Array(8)].map((_, i) => (
            <div key={i} className="bg-gray-200 dark:bg-dark-card animate-pulse rounded-lg overflow-hidden">
              <div className="aspect-video bg-gray-300 dark:bg-dark-border"></div>
              <div className="p-3">
                <div className="h-4 bg-gray-300 dark:bg-dark-border rounded mb-2"></div>
                <div className="h-3 bg-gray-300 dark:bg-dark-border rounded w-3/4"></div>
              </div>
            </div>
          ))}
        </div>
      )}
      
      {/* Error state */}
      {!loading && error && (
        <div className="bg-red-100 dark:bg-red-900/20 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-400 p-4 rounded-lg">
          <p>{error}</p>
        </div>
      )}
      
      {/* Empty state */}
      {!loading && !error && videos.length === 0 && (
        <div className="bg-gray-100 dark:bg-dark-card border border-gray-200 dark:border-dark-border p-8 rounded-lg text-center">
          <p className="text-gray-500 dark:text-gray-400">{emptyMessage}</p>
        </div>
      )}
      
      {/* Videos grid */}
      {!loading && !error && videos.length > 0 && (
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
          {videos.map((video) => (
            <VideoCard
              key={video.id}
              id={video.id}
              title={video.title}
              thumbnail={video.thumbnail_url || '/images/placeholder.jpg'}
              duration={video.duration}
              views={video.views || 0}
              createdAt={video.created_at}
            />
          ))}
        </div>
      )}
    </div>
  );
};

export default VideoGrid;