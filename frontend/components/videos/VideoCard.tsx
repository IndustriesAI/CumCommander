import React from 'react';
import Link from 'next/link';
import { Video } from '../../services/api';
import { FiClock, FiEye, FiThumbsUp } from 'react-icons/fi';

interface VideoCardProps {
  video: Video;
  size?: 'small' | 'medium' | 'large';
}

const VideoCard: React.FC<VideoCardProps> = ({
  video,
  size = 'medium',
}) => {
  // Format duration from seconds to MM:SS
  const formatDuration = (seconds: number) => {
    if (!seconds) return '';
    
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };
  
  // Format relative time
  const formatRelativeTime = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffInSeconds = Math.floor((now.getTime() - date.getTime()) / 1000);
    
    if (diffInSeconds < 60) {
      return `${diffInSeconds} seconds ago`;
    }
    
    const diffInMinutes = Math.floor(diffInSeconds / 60);
    if (diffInMinutes < 60) {
      return `${diffInMinutes} ${diffInMinutes === 1 ? 'minute' : 'minutes'} ago`;
    }
    
    const diffInHours = Math.floor(diffInMinutes / 60);
    if (diffInHours < 24) {
      return `${diffInHours} ${diffInHours === 1 ? 'hour' : 'hours'} ago`;
    }
    
    const diffInDays = Math.floor(diffInHours / 24);
    if (diffInDays < 30) {
      return `${diffInDays} ${diffInDays === 1 ? 'day' : 'days'} ago`;
    }
    
    const diffInMonths = Math.floor(diffInDays / 30);
    if (diffInMonths < 12) {
      return `${diffInMonths} ${diffInMonths === 1 ? 'month' : 'months'} ago`;
    }
    
    const diffInYears = Math.floor(diffInMonths / 12);
    return `${diffInYears} ${diffInYears === 1 ? 'year' : 'years'} ago`;
  };
  
  // Generate link URL
  const videoUrl = `/videos/${video.id}/${video.get_slug || ''}`;
  
  // Determine card size styles
  const sizeStyles = {
    small: {
      titleClass: 'text-sm font-medium line-clamp-1',
      metadataClass: 'text-xs',
      showViews: false,
    },
    medium: {
      titleClass: 'text-base font-medium line-clamp-2',
      metadataClass: 'text-xs',
      showViews: true,
    },
    large: {
      titleClass: 'text-lg font-medium line-clamp-2',
      metadataClass: 'text-sm',
      showViews: true,
    },
  };
  
  const { titleClass, metadataClass, showViews } = sizeStyles[size];
  
  return (
    <div className="group">
      <Link href={videoUrl} className="block">
        <div className="relative overflow-hidden rounded-md transition-transform group-hover:scale-[1.02]">
          {/* Thumbnail */}
          <div className="aspect-video bg-gray-200 dark:bg-gray-800 relative">
            <img
              src={video.thumbnail_url || '/placeholder-thumbnail.jpg'}
              alt={video.title}
              className="w-full h-full object-cover"
              loading="lazy"
            />
            
            {/* Duration badge */}
            {video.duration && (
              <div className="absolute bottom-2 right-2 bg-black bg-opacity-70 text-white text-xs px-1.5 py-0.5 rounded">
                {formatDuration(video.duration)}
              </div>
            )}
            
            {/* Play overlay */}
            <div className="absolute inset-0 flex items-center justify-center bg-black bg-opacity-0 group-hover:bg-opacity-30 transition-opacity opacity-0 group-hover:opacity-100">
              <div className="w-12 h-12 rounded-full flex items-center justify-center bg-red-600 bg-opacity-80">
                <svg className="w-5 h-5 text-white" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M8 5v14l11-7z" />
                </svg>
              </div>
            </div>
          </div>
          
          {/* Video info */}
          <div className="mt-2">
            <h3 className={`${titleClass} text-gray-900 dark:text-white mb-1`} title={video.title}>
              {video.title}
            </h3>
            
            <div className={`${metadataClass} text-gray-600 dark:text-gray-400 flex flex-wrap gap-x-3 gap-y-1`}>
              {/* Category */}
              {video.category && (
                <span className="inline-flex items-center">
                  {video.category.name}
                </span>
              )}
              
              {/* Views */}
              {showViews && video.views && (
                <span className="inline-flex items-center">
                  <FiEye className="mr-1" />
                  {video.views > 1000 
                    ? `${(video.views / 1000).toFixed(1)}K` 
                    : video.views}
                </span>
              )}
              
              {/* Likes */}
              {showViews && video.likes && (
                <span className="inline-flex items-center">
                  <FiThumbsUp className="mr-1" />
                  {video.likes}
                </span>
              )}
              
              {/* Timestamp */}
              <span className="inline-flex items-center">
                <FiClock className="mr-1" />
                {formatRelativeTime(video.created_at)}
              </span>
            </div>
          </div>
        </div>
      </Link>
    </div>
  );
};

export default VideoCard;