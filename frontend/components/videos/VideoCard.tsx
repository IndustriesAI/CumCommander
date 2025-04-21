import React from 'react';
import Image from 'next/image';
import Link from 'next/link';
import { FaPlay, FaClock, FaEye } from 'react-icons/fa';
import { Video } from '../../services/api';

interface VideoCardProps {
  video: Video;
  size?: 'small' | 'medium' | 'large';
  showCategory?: boolean;
}

const formatDuration = (seconds: number): string => {
  const minutes = Math.floor(seconds / 60);
  const remainingSeconds = Math.floor(seconds % 60);
  return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
};

const formatViews = (views: number): string => {
  if (views >= 1000000) {
    return `${(views / 1000000).toFixed(1)}M`;
  }
  if (views >= 1000) {
    return `${(views / 1000).toFixed(1)}k`;
  }
  return views.toString();
};

const VideoCard: React.FC<VideoCardProps> = ({
  video,
  size = 'medium',
  showCategory = true,
}) => {
  const sizeClasses = {
    small: 'w-full sm:w-1/2 md:w-1/3 lg:w-1/4 xl:w-1/6',
    medium: 'w-full sm:w-1/2 md:w-1/3 lg:w-1/4',
    large: 'w-full sm:w-1/2 md:w-1/2 lg:w-1/3',
  };

  return (
    <div className={`p-2 ${sizeClasses[size]}`}>
      <Link href={`/videos/${video.id}`} className="group block">
        <div className="relative overflow-hidden rounded-lg aspect-video bg-gray-800">
          {/* Thumbnail */}
          <Image
            src={video.thumbnail_url || '/images/placeholder.jpg'}
            alt={video.title}
            fill
            className="object-cover transform transition-transform duration-300 group-hover:scale-105"
          />

          {/* Overlay */}
          <div className="absolute inset-0 bg-black bg-opacity-20 transition-opacity duration-300 group-hover:bg-opacity-30 flex items-center justify-center">
            <div className="w-12 h-12 rounded-full bg-blue-600 bg-opacity-80 flex items-center justify-center transform scale-0 group-hover:scale-100 transition-transform duration-300">
              <FaPlay className="text-white" />
            </div>
          </div>

          {/* Duration badge */}
          <div className="absolute bottom-2 right-2 bg-black bg-opacity-80 text-white px-2 py-1 text-xs rounded">
            {formatDuration(video.duration)}
          </div>

          {/* Tags - Show only if it's a featured card (large) */}
          {size === 'large' && video.tags && video.tags.length > 0 && (
            <div className="absolute bottom-2 left-2 flex flex-wrap gap-1">
              {video.tags.slice(0, 2).map((tag, index) => (
                <span
                  key={index}
                  className="bg-black bg-opacity-70 text-gray-200 px-2 py-1 text-xs rounded"
                >
                  {tag}
                </span>
              ))}
            </div>
          )}
        </div>

        {/* Video Info */}
        <div className="mt-2">
          <h3 className="text-sm md:text-base font-medium text-white line-clamp-2 group-hover:text-blue-400 transition-colors">
            {video.title}
          </h3>

          <div className="flex items-center justify-between mt-1 text-xs text-gray-400">
            <div className="flex items-center">
              <FaEye className="text-gray-500 mr-1" />
              <span>{formatViews(video.views)}</span>
            </div>

            {showCategory && video.category && (
              <Link
                href={`/categories/${video.category.slug}`}
                className="text-blue-500 hover:text-blue-400"
                onClick={(e) => e.stopPropagation()}
              >
                {video.category.name}
              </Link>
            )}
          </div>
        </div>
      </Link>
    </div>
  );
};

export default VideoCard;