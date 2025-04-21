import React from 'react';
import Link from 'next/link';
import Image from 'next/image';
import { format } from 'date-fns';
import { FiPlay, FiClock, FiEye, FiThumbsUp } from 'react-icons/fi';
import { Video } from '../../services/api';

// Format video duration from seconds to HH:MM:SS
const formatDuration = (seconds: number): string => {
  const hrs = Math.floor(seconds / 3600);
  const mins = Math.floor((seconds % 3600) / 60);
  const secs = seconds % 60;
  
  if (hrs > 0) {
    return `${hrs}:${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  } else {
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  }
};

// Format view count (e.g., 1.2K, 3.5M)
const formatViews = (views: number): string => {
  if (views >= 1000000) {
    return `${(views / 1000000).toFixed(1)}M`;
  } else if (views >= 1000) {
    return `${(views / 1000).toFixed(1)}K`;
  } else {
    return views.toString();
  }
};

// Format date to relative time (e.g., 2 days ago, 3 weeks ago)
const formatRelativeTime = (dateString: string): string => {
  const date = new Date(dateString);
  const now = new Date();
  const diffInDays = Math.floor((now.getTime() - date.getTime()) / (1000 * 60 * 60 * 24));
  
  if (diffInDays === 0) {
    return 'Today';
  } else if (diffInDays === 1) {
    return 'Yesterday';
  } else if (diffInDays < 7) {
    return `${diffInDays} days ago`;
  } else if (diffInDays < 30) {
    const weeks = Math.floor(diffInDays / 7);
    return `${weeks} ${weeks === 1 ? 'week' : 'weeks'} ago`;
  } else if (diffInDays < 365) {
    const months = Math.floor(diffInDays / 30);
    return `${months} ${months === 1 ? 'month' : 'months'} ago`;
  } else {
    return format(date, 'MMM d, yyyy');
  }
};

interface VideoCardProps {
  video: Video;
  size?: 'small' | 'medium' | 'large';
  showCategory?: boolean;
  priority?: boolean;
}

const VideoCard: React.FC<VideoCardProps> = ({
  video,
  size = 'medium',
  showCategory = true,
  priority = false,
}) => {
  // Generate video URL with slug for SEO
  const videoSlug = video.title
    .toLowerCase()
    .replace(/[^\w\s-]/g, '')
    .replace(/\s+/g, '-')
    .trim();
  
  const videoUrl = `/videos/${video.id}/${videoSlug}`;
  
  const categorySizes = {
    small: 'text-xs',
    medium: 'text-sm',
    large: 'text-sm',
  };
  
  const titleSizes = {
    small: 'text-sm line-clamp-1',
    medium: 'text-base line-clamp-2',
    large: 'text-lg line-clamp-2',
  };
  
  const imageSizes = {
    small: 'h-28',
    medium: 'h-40',
    large: 'h-48',
  };
  
  return (
    <div className="hover-card">
      <Link href={videoUrl} className="block">
        <div className="rounded-md overflow-hidden relative">
          {/* Thumbnail */}
          <div className={`relative ${imageSizes[size]} aspect-video w-full bg-gray-200 dark:bg-dark-border`}>
            {video.thumbnail_url ? (
              <Image
                src={video.thumbnail_url}
                alt={video.title}
                fill
                sizes="(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 33vw"
                className="object-cover"
                priority={priority}
              />
            ) : (
              <div className="w-full h-full flex items-center justify-center bg-gray-200 dark:bg-dark-border">
                <FiPlay className="text-gray-400 dark:text-gray-600" size={32} />
              </div>
            )}
            
            {/* Duration Badge */}
            {video.duration && (
              <div className="duration-badge">
                {formatDuration(video.duration)}
              </div>
            )}
            
            {/* Play Button Overlay */}
            <div className="play-button-overlay">
              <div className="play-button">
                <FiPlay size={20} />
              </div>
            </div>
            
            {/* Featured Badge */}
            {video.is_featured && (
              <div className="absolute top-2 left-2">
                <span className="badge badge-primary">Featured</span>
              </div>
            )}
          </div>
        </div>
        
        {/* Video Info */}
        <div className="mt-2">
          <h3 className={`font-medium text-gray-900 dark:text-white ${titleSizes[size]}`}>
            {video.title}
          </h3>
          
          <div className="flex items-center mt-1 text-xs text-gray-500 dark:text-gray-400">
            {/* Views */}
            <div className="flex items-center mr-3">
              <FiEye className="mr-1" size={14} />
              <span>{formatViews(video.views || 0)} views</span>
            </div>
            
            {/* Likes */}
            <div className="flex items-center mr-3">
              <FiThumbsUp className="mr-1" size={14} />
              <span>{video.likes || 0}</span>
            </div>
            
            {/* Time */}
            <div className="flex items-center">
              <FiClock className="mr-1" size={14} />
              <span>{formatRelativeTime(video.created_at)}</span>
            </div>
          </div>
          
          {/* Category */}
          {showCategory && video.category && (
            <div className={`mt-1 ${categorySizes[size]} text-red-600 dark:text-red-400`}>
              <Link href={`/categories/${video.category.slug}`} className="hover:underline">
                {video.category.name}
              </Link>
            </div>
          )}
        </div>
      </Link>
    </div>
  );
};

export default VideoCard;