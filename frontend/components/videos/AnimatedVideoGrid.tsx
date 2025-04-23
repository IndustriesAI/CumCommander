import { Video } from '../../services/api';
import VideoCard from './VideoCard';

interface VideoGridProps {
  videos: Video[];
  className?: string;
  columns?: number;
  showCategory?: boolean;
  emptyMessage?: string;
}

export default function VideoGrid({
  videos,
  className = '',
  columns = 4,
  showCategory = false,
  emptyMessage = 'No videos found'
}: VideoGridProps) {
  // Determine grid columns based on count parameter
  const getGridCols = (): string => {
    switch (columns) {
      case 1:
        return 'grid-cols-1';
      case 2:
        return 'grid-cols-1 sm:grid-cols-2';
      case 3:
        return 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3';
      case 4:
        return 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4';
      case 5:
        return 'grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5';
      case 6:
        return 'grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6';
      default:
        return 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4';
    }
  };

  // If no videos, show empty message
  if (!videos || videos.length === 0) {
    return (
      <div className={`text-center py-12 ${className}`}>
        <p className="text-gray-400">{emptyMessage}</p>
      </div>
    );
  }

  return (
    <div className={`grid ${getGridCols()} gap-4 ${className}`}>
      {videos.map((video) => (
        <VideoCard
          key={video.id}
          video={video}
          showCategory={showCategory}
        />
      ))}
    </div>
  );
}