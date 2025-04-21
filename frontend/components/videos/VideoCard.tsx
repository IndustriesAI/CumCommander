import { useState } from 'react';
import Link from 'next/link';
import Image from 'next/image';
import { formatDistanceToNow } from 'date-fns';
import { FiClock, FiEye } from 'react-icons/fi';

interface VideoCardProps {
  id: string;
  title: string;
  thumbnail: string;
  duration?: number;
  views: number;
  createdAt: string;
}

const VideoCard = ({ id, title, thumbnail, duration, views, createdAt }: VideoCardProps) => {
  const [isHovering, setIsHovering] = useState(false);
  
  // Convert duration from seconds to MM:SS format
  const formatDuration = (seconds?: number) => {
    if (!seconds) return 'Unknown';
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = seconds % 60;
    return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
  };
  
  // Format created date as "X time ago"
  const timeAgo = formatDistanceToNow(new Date(createdAt), { addSuffix: true });
  
  return (
    <Link 
      href={`/videos/${id}`}
      className="group"
      onMouseEnter={() => setIsHovering(true)}
      onMouseLeave={() => setIsHovering(false)}
    >
      <div className="bg-white dark:bg-dark-card rounded-lg shadow-md overflow-hidden transition-transform duration-300 group-hover:transform group-hover:scale-105">
        {/* Thumbnail */}
        <div className="relative aspect-video">
          <Image
            src={thumbnail || '/images/placeholder.jpg'}
            alt={title}
            fill
            sizes="(max-width: 768px) 100vw, (max-width: 1200px) 50vw, 33vw"
            className="object-cover"
          />
          
          {/* Duration badge */}
          {duration && (
            <div className="absolute bottom-2 right-2 bg-black bg-opacity-70 text-white text-xs py-1 px-2 rounded">
              {formatDuration(duration)}
            </div>
          )}
          
          {/* Play button overlay on hover */}
          {isHovering && (
            <div className="absolute inset-0 bg-black bg-opacity-30 flex items-center justify-center">
              <div className="w-12 h-12 rounded-full bg-red-600 flex items-center justify-center">
                <svg viewBox="0 0 24 24" fill="white" className="w-6 h-6">
                  <path d="M8 5v14l11-7z" />
                </svg>
              </div>
            </div>
          )}
        </div>
        
        {/* Video info */}
        <div className="p-3">
          <h3 className="font-medium text-gray-900 dark:text-white line-clamp-2 mb-1">
            {title}
          </h3>
          
          <div className="flex items-center text-sm text-gray-500 dark:text-gray-400 space-x-3">
            <div className="flex items-center">
              <FiEye className="mr-1" size={14} />
              <span>{views.toLocaleString()}</span>
            </div>
            <div className="flex items-center">
              <FiClock className="mr-1" size={14} />
              <span>{timeAgo}</span>
            </div>
          </div>
        </div>
      </div>
    </Link>
  );
};

export default VideoCard;