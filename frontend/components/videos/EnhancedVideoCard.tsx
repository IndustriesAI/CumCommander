import React, { useState } from 'react';
import Link from 'next/link';
import Image from 'next/image';
import { motion } from 'framer-motion';
import { BiPlay, BiTimeFive, BiTrendingUp, BiHeart } from 'react-icons/bi';
import { format } from 'date-fns';
import { fadeInScale, slideInBottom } from '../../utils/animations';
import { formatDuration } from '../../utils/videoUtils';

interface VideoCardProps {
  id: number;
  title: string;
  thumbnail_url: string;
  duration: number;
  views: number;
  likes: number;
  created_at: string;
  is_trending: boolean;
  is_featured: boolean;
  category_name?: string;
  custom?: number; // For staggered animations
}

const EnhancedVideoCard: React.FC<VideoCardProps> = ({
  id,
  title,
  thumbnail_url,
  duration,
  views,
  likes,
  created_at,
  is_trending,
  is_featured,
  category_name,
  custom = 0,
}) => {
  const [isHovered, setIsHovered] = useState(false);
  const formattedDate = new Date(created_at).toLocaleDateString();

  return (
    <motion.div
      className="video-card relative rounded-lg overflow-hidden shadow-lg bg-gray-800 h-full flex flex-col"
      variants={fadeInScale}
      initial="hidden"
      animate="show"
      whileHover="hover"
      whileTap="tap"
      custom={custom}
      onHoverStart={() => setIsHovered(true)}
      onHoverEnd={() => setIsHovered(false)}
      layout
    >
      <Link href={`/videos/${id}`} passHref>
        <div className="relative w-full pt-[56.25%] cursor-pointer overflow-hidden">
          {/* Thumbnail */}
          <Image
            src={thumbnail_url || '/placeholder-thumbnail.jpg'}
            alt={title}
            fill
            style={{ objectFit: 'cover' }}
            sizes="(max-width: 768px) 100vw, (max-width: 1200px) 50vw, 33vw"
            priority={is_featured}
            className="transition-transform duration-500 ease-in-out"
          />

          {/* Play button overlay that appears on hover */}
          <motion.div
            className="absolute inset-0 flex items-center justify-center bg-black bg-opacity-40"
            initial={{ opacity: 0 }}
            animate={{ opacity: isHovered ? 1 : 0 }}
            transition={{ duration: 0.3 }}
          >
            <motion.div
              className="bg-red-600 rounded-full w-12 h-12 flex items-center justify-center"
              initial={{ scale: 0 }}
              animate={{ scale: isHovered ? 1 : 0 }}
              transition={{ type: 'spring', stiffness: 300, damping: 20 }}
            >
              <BiPlay className="text-white text-3xl" />
            </motion.div>
          </motion.div>

          {/* Duration badge */}
          <div className="absolute bottom-2 right-2 bg-black bg-opacity-80 text-white text-xs px-2 py-1 rounded">
            <BiTimeFive className="inline mr-1" />
            {formatDuration(duration)}
          </div>

          {/* Trending badge */}
          {is_trending && (
            <motion.div
              className="absolute top-2 left-2 bg-red-600 text-white text-xs px-2 py-1 rounded-full flex items-center"
              initial={{ x: -20, opacity: 0 }}
              animate={{ x: 0, opacity: 1 }}
              transition={{ delay: 0.2 }}
            >
              <BiTrendingUp className="mr-1" />
              Trending
            </motion.div>
          )}

          {/* Featured badge */}
          {is_featured && (
            <motion.div
              className="absolute top-2 right-2 bg-purple-600 text-white text-xs px-2 py-1 rounded-full"
              initial={{ x: 20, opacity: 0 }}
              animate={{ x: 0, opacity: 1 }}
              transition={{ delay: 0.2 }}
            >
              Featured
            </motion.div>
          )}
        </div>
      </Link>

      {/* Content */}
      <div className="p-3 flex-1 flex flex-col">
        <Link href={`/videos/${id}`} passHref>
          <h3 className="font-bold text-white hover:text-blue-400 transition-colors cursor-pointer line-clamp-2 mb-2">
            {title}
          </h3>
        </Link>

        {/* Video metadata - animated to slide in from bottom on hover */}
        <motion.div 
          className="mt-auto text-gray-400 text-sm"
          variants={slideInBottom}
          initial="hidden"
          animate={isHovered ? "show" : "hidden"}
        >
          {category_name && (
            <Link href={`/categories/${category_name.toLowerCase()}`} passHref>
              <span className="text-blue-400 hover:underline cursor-pointer">
                {category_name}
              </span>
            </Link>
          )}

          <div className="flex justify-between items-center mt-2">
            <div className="flex items-center">
              <BiHeart className="text-red-500 mr-1" />
              <span>{likes.toLocaleString()}</span>
            </div>
            <div>
              {views.toLocaleString()} views
            </div>
            <div className="text-xs">
              {formattedDate}
            </div>
          </div>
        </motion.div>
      </div>
    </motion.div>
  );
};

export default EnhancedVideoCard;