import Link from 'next/link';
import { Video } from '../../services/api';

// Add size options for different card styles
type VideoCardSize = 'small' | 'medium' | 'large';

interface VideoCardProps {
  video: Video;
  size?: VideoCardSize;
  showCategory?: boolean;
  className?: string;
}

export default function VideoCard({
  video,
  size = 'medium',
  showCategory = false,
  className = '',
}: VideoCardProps) {
  // Format duration (seconds to MM:SS)
  const formatDuration = (seconds: number): string => {
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = seconds % 60;
    return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
  };

  // Format view count with K/M suffix
  const formatViews = (views: number): string => {
    if (views >= 1000000) {
      return `${(views / 1000000).toFixed(1)}M views`;
    } else if (views >= 1000) {
      return `${(views / 1000).toFixed(1)}K views`;
    } else {
      return `${views} views`;
    }
  };

  // Handle different card sizes
  const getCardStyles = (): { [key: string]: string } => {
    switch (size) {
      case 'small':
        return {
          card: 'max-w-[220px]',
          imageContainer: 'aspect-video',
          title: 'text-sm line-clamp-1',
          info: 'text-xs',
        };
      case 'large':
        return {
          card: 'max-w-full',
          imageContainer: 'aspect-video',
          title: 'text-xl line-clamp-2',
          info: 'text-sm',
        };
      case 'medium':
      default:
        return {
          card: 'max-w-[350px]',
          imageContainer: 'aspect-video',
          title: 'text-base line-clamp-2',
          info: 'text-sm',
        };
    }
  };

  const styles = getCardStyles();

  return (
    <Link href={`/videos/${video.id}`} legacyBehavior>
      <a className={`block ${styles.card} hover:opacity-90 transition-opacity duration-200 ${className}`}>
        <div className="bg-gray-800 rounded-lg overflow-hidden">
          {/* Thumbnail */}
          <div className={`relative ${styles.imageContainer}`}>
            <img
              src={video.thumbnail_url}
              alt={video.title}
              className="w-full h-full object-cover"
              loading="lazy"
            />
            <div className="absolute bottom-2 right-2 bg-black bg-opacity-70 px-2 py-1 text-xs rounded">
              {formatDuration(video.duration)}
            </div>
            {video.is_trending && (
              <div className="absolute top-2 left-2 bg-red-500 px-2 py-1 text-xs rounded">
                Trending
              </div>
            )}
            {video.is_featured && (
              <div className="absolute top-2 right-2 bg-blue-500 px-2 py-1 text-xs rounded">
                Featured
              </div>
            )}
          </div>
          
          {/* Video info */}
          <div className="p-3">
            <h3 className={`font-medium ${styles.title} mb-1`} title={video.title}>
              {video.title}
            </h3>
            <div className={`flex justify-between text-gray-400 ${styles.info}`}>
              <span>{formatViews(video.views)}</span>
              <span>{new Date(video.created_at).toLocaleDateString()}</span>
            </div>
          </div>
        </div>
      </a>
    </Link>
  );
}