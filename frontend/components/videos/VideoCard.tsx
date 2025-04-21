import React from 'react';
import Link from 'next/link';
import { FiClock, FiEye } from 'react-icons/fi';
import { Video } from '../../services/api';

interface VideoCardProps {
  video: Video;
  featured?: boolean;
}

const VideoCard: React.FC<VideoCardProps> = ({ video, featured = false }) => {
  // Format view count
  const formatViews = (views: number): string => {
    if (views >= 1000000) {
      return `${(views / 1000000).toFixed(1)}M`;
    } else if (views >= 1000) {
      return `${(views / 1000).toFixed(1)}K`;
    }
    return views.toString();
  };
  
  // Format seconds to MM:SS or HH:MM:SS
  const formatDuration = (seconds: number): string => {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    
    if (hours > 0) {
      return `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    }
    
    return `${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };
  
  // Generate SEO-friendly URL
  const generateVideoUrl = () => {
    const slug = video.seo_title 
      ? video.seo_title.toLowerCase().replace(/[^\w\s-]/g, '').replace(/\s+/g, '-')
      : video.title.toLowerCase().replace(/[^\w\s-]/g, '').replace(/\s+/g, '-');
    
    return `/videos/${video.id}/${slug}`;
  };
  
  return (
    <Link 
      href={generateVideoUrl()}
      className={`group block ${featured ? 'aspect-[16/9]' : 'aspect-video'} relative overflow-hidden rounded-lg bg-gray-200 dark:bg-dark-card`}
    >
      {/* Thumbnail Container with Overlay */}
      <div className="relative w-full h-full overflow-hidden bg-gray-200 dark:bg-dark-border">
        {/* Thumbnail Image */}
        {video.thumbnail_url ? (
          <img 
            src={video.thumbnail_url} 
            alt={video.title}
            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
            loading="lazy"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center bg-gray-300 dark:bg-dark-border">
            <span className="text-gray-500 dark:text-gray-400">No Thumbnail</span>
          </div>
        )}
        
        {/* Duration Badge */}
        {video.duration > 0 && (
          <div className="absolute bottom-2 right-2 bg-black/70 text-white text-xs px-1.5 py-0.5 rounded">
            {formatDuration(video.duration)}
          </div>
        )}
        
        {/* Featured or Trending Badge */}
        {(video.is_featured || video.is_trending) && (
          <div className={`absolute top-2 left-2 ${
            video.is_featured ? 'bg-red-600' : 'bg-purple-600'
          } text-white text-xs font-medium px-2 py-0.5 rounded-full`}>
            {video.is_featured ? 'Featured' : 'Trending'}
          </div>
        )}
        
        {/* Play Button Overlay (visible on hover) */}
        <div className="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center">
          <div className="w-12 h-12 rounded-full bg-red-600/80 flex items-center justify-center">
            <svg viewBox="0 0 24 24" fill="white" className="w-6 h-6">
              <path d="M8 5v14l11-7z" />
            </svg>
          </div>
        </div>
      </div>
      
      {/* Video Details */}
      <div className={`${featured ? 'absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black to-transparent p-4 text-white' : 'p-3 bg-white dark:bg-dark-card'}`}>
        <h3 className={`${featured ? 'text-white text-shadow line-clamp-2 text-lg' : 'text-gray-900 dark:text-white line-clamp-2'} font-medium group-hover:text-red-600 dark:group-hover:text-red-400 transition-colors`}>
          {video.title}
        </h3>
        
        {/* Video Meta Info */}
        <div className={`mt-1 flex items-center space-x-3 text-xs ${featured ? 'text-gray-200' : 'text-gray-500 dark:text-gray-400'}`}>
          <div className="flex items-center">
            <FiEye className="mr-1" size={12} />
            <span>{formatViews(video.views)} views</span>
          </div>
          
          {video.category && (
            <span className="truncate">
              {video.category.name}
            </span>
          )}
        </div>
      </div>
    </Link>
  );
};

export default VideoCard;