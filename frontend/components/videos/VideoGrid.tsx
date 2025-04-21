import { Video } from '../../services/api';
import VideoCard from './VideoCard';

type VideoGridSize = 'small' | 'medium' | 'large';

interface VideoGridProps {
  videos: Video[];
  columns?: number;
  size?: VideoGridSize;
  showCategory?: boolean;
  className?: string;
  emptyMessage?: string;
}

export default function VideoGrid({
  videos,
  columns = 3,
  size = 'medium',
  showCategory = false,
  className = '',
  emptyMessage = 'No videos found'
}: VideoGridProps) {
  // Determine grid columns based on count parameter
  const getGridCols = (): string => {
    switch (columns) {
      case 1:
        return 'grid-cols-1';
      case 2:
        return 'grid-cols-1 md:grid-cols-2';
      case 3:
        return 'grid-cols-1 md:grid-cols-2 lg:grid-cols-3';
      case 4:
        return 'grid-cols-1 sm:grid-cols-2 lg:grid-cols-4';
      case 5:
        return 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-5';
      case 6:
        return 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-6';
      default:
        return 'grid-cols-1 md:grid-cols-2 lg:grid-cols-3';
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
    <div className={`grid ${getGridCols()} gap-6 ${className}`}>
      {videos.map((video) => (
        <VideoCard
          key={video.id}
          video={video}
          size={size}
          showCategory={showCategory}
        />
      ))}
    </div>
  );
}