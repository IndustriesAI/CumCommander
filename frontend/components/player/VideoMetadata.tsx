import React, { useState } from 'react';
import Link from 'next/link';
import { motion } from 'framer-motion';
import { FaThumbsUp, FaEye, FaCalendarAlt, FaTag } from 'react-icons/fa';
import { Video, Category } from '../../services/api';
import { formatViews, formatDate, getCategoryName } from '../../utils/videoUtils';

interface VideoMetadataProps {
  video: Video;
  categories: Category[];
  onLike?: () => void;
}

const VideoMetadata: React.FC<VideoMetadataProps> = ({ video, categories, onLike }) => {
  const [liked, setLiked] = useState(false);
  const [likeCount, setLikeCount] = useState(video.likes);
  
  const handleLike = () => {
    if (!liked) {
      setLiked(true);
      setLikeCount(prev => prev + 1);
      if (onLike) onLike();
    }
  };
  
  const categoryName = getCategoryName(video.category_id, categories);
  
  return (
    <motion.div 
      className="bg-gray-800 rounded-lg p-6 mb-8"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: 0.2 }}
    >
      <motion.h1 
        className="text-2xl md:text-3xl font-bold mb-4"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 0.4, delay: 0.3 }}
      >
        {video.title}
      </motion.h1>
      
      <div className="flex flex-wrap justify-between items-center mb-6">
        <motion.div 
          className="flex items-center space-x-6 text-gray-400 mb-2 md:mb-0"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.4, delay: 0.4 }}
        >
          <div className="flex items-center">
            <FaEye className="mr-2" />
            <span>{formatViews(video.views)}</span>
          </div>
          
          <div className="flex items-center">
            <FaCalendarAlt className="mr-2" />
            <span>{formatDate(video.created_at)}</span>
          </div>
          
          {categoryName && (
            <Link href={`/categories/${categories.find(c => c.id === video.category_id)?.slug || '#'}`} legacyBehavior>
              <a className="flex items-center hover:text-blue-400 transition-colors">
                <FaTag className="mr-2" />
                <span>{categoryName}</span>
              </a>
            </Link>
          )}
        </motion.div>
        
        <motion.button
          className={`flex items-center space-x-2 px-4 py-2 rounded-lg transition-colors ${
            liked ? 'bg-blue-600 text-white' : 'bg-gray-700 hover:bg-gray-600 text-white'
          }`}
          onClick={handleLike}
          disabled={liked}
          whileHover={!liked ? { scale: 1.05 } : {}}
          whileTap={!liked ? { scale: 0.95 } : {}}
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.4, delay: 0.5 }}
        >
          <FaThumbsUp />
          <span>{liked ? 'Liked' : 'Like'}</span>
          <span className="bg-gray-800 px-2 py-1 rounded-md ml-2">
            {likeCount}
          </span>
        </motion.button>
      </div>
      
      {video.seo_description && (
        <motion.div 
          className="text-gray-300 border-t border-gray-700 pt-4"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.4, delay: 0.6 }}
        >
          <p>{video.seo_description}</p>
        </motion.div>
      )}
      
      {video.tags && video.tags.length > 0 && (
        <motion.div 
          className="mt-4 pt-4 border-t border-gray-700"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.4, delay: 0.7 }}
        >
          <div className="flex flex-wrap gap-2">
            {video.tags.map((tag, index) => (
              <Link key={index} href={`/search?q=${encodeURIComponent(tag)}`} legacyBehavior>
                <a className="px-3 py-1 bg-gray-700 hover:bg-gray-600 rounded-full text-sm transition-colors">
                  {tag}
                </a>
              </Link>
            ))}
          </div>
        </motion.div>
      )}
    </motion.div>
  );
};

export default VideoMetadata;