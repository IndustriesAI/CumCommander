import React from 'react';
import Link from 'next/link';
import Image from 'next/image';
import { FiClock, FiEye, FiHeart } from 'react-icons/fi';
import { Video } from '../../services/api';

interface VideoCardProps {
  video: Video;
  featured?: boolean;
}

// Format seconds to MM:SS or HH:MM:SS
const formatDuration = (seconds: number): string => {
  if (!seconds) return '00:00';
  
  const hours = Math.floor(seconds / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);
  const secs = seconds % 60;
  
  if (hours > 0) {
    return `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  }
  
  return `${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
};

// Format view count to K, M format
const formatViews = (count: number): string => {
  if (count >= 1000000) {
    return `${(count / 1000000).toFixed(1)}M`;
  }
  if (count >= 1000) {
    return `${(count / 1000).toFixed(1)}K`;
  }
  return count.toString();
};

const VideoCard: React.FC<VideoCardProps> = ({ video, featured = false }) => {
  const slug = video.seo_title ? 
    video.seo_title.toLowerCase().replace(/[^\w\s-]/g, '').replace(/\s+/g, '-') : 
    video.title.toLowerCase().replace(/[^\w\s-]/g, '').replace(/\s+/g, '-');
  
  return (
    <Link 
      href={`/videos/${video.id}/${slug}`}
      className={`block bg-white dark:bg-dark-card rounded-lg shadow-sm overflow-hidden hover:shadow-md transition-shadow group ${
        featured ? 'col-span-2 row-span-2 md:flex md:flex-col' : ''
      }`}
    >
      <div className="relative aspect-video overflow-hidden bg-gray-200 dark:bg-dark-border">
        {/* Thumbnail */}
        <Image
          src={video.thumbnail_url || '/images/placeholder-thumbnail.jpg'}
          alt={video.title}
          className="object-cover w-full h-full group-hover:scale-105 transition-transform duration-300"
          width={featured ? 640 : 320}
          height={featured ? 360 : 180}
        />
        
        {/* Duration badge */}
        <div className="absolute bottom-2 right-2 bg-black/70 text-white text-xs px-2 py-1 rounded-md font-medium flex items-center">
          <FiClock className="mr-1" size={12} />
          <span>{formatDuration(video.duration)}</span>
        </div>
        
        {/* Featured badge */}
        {video.is_featured && (
          <div className="absolute top-2 left-2 bg-red-600 text-white text-xs px-2 py-1 rounded-md font-medium">
            Featured
          </div>
        )}
        
        {/* Trending badge */}
        {video.is_trending && !video.is_featured && (
          <div className="absolute top-2 left-2 bg-orange-500 text-white text-xs px-2 py-1 rounded-md font-medium">
            Trending
          </div>
        )}
      </div>
      
      <div className="p-3">
        <h3 className="font-medium text-gray-900 dark:text-white mb-1 line-clamp-2 group-hover:text-red-600 dark:group-hover:text-red-400 transition-colors">
          {video.title}
        </h3>
        
        <div className="flex items-center text-xs text-gray-500 dark:text-gray-400 space-x-3">
          <div className="flex items-center">
            <FiEye className="mr-1" size={14} />
            <span>{formatViews(video.views)} views</span>
          </div>
          
          <div className="flex items-center">
            <FiHeart className="mr-1" size={14} />
            <span>{formatViews(video.likes)}</span>
          </div>
          
          {video.category && (
            <Link
              href={`/categories/${video.category.slug}`}
              className="text-red-600 dark:text-red-400 hover:underline capitalize"
              onClick={(e) => e.stopPropagation()}
            >
              {video.category.name}
            </Link>
          )}
        </div>
      </div>
    </Link>
  );
};

export default VideoCard;