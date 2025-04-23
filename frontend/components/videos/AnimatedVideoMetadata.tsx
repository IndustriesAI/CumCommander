import React, { useState } from 'react';
import Link from 'next/link';
import { motion, AnimatePresence } from 'framer-motion';
import { BiLike, BiShareAlt, BiAddToQueue, BiInfoCircle, BiTag, BiCalendarAlt, BiShow, BiChevronDown, BiChevronUp } from 'react-icons/bi';
import { format } from 'date-fns';
import { slideInLeft, slideInRight, pulse, progressiveReveal } from '../../utils/animations';

interface VideoMetadataProps {
  id: number;
  title: string;
  views: number;
  likes: number;
  created_at: string;
  category?: {
    id: number;
    name: string;
    slug: string;
  };
  tags?: string[];
  description?: string;
}

const AnimatedVideoMetadata: React.FC<VideoMetadataProps> = ({
  id,
  title,
  views,
  likes,
  created_at,
  category,
  tags = [],
  description,
}) => {
  const [showDescription, setShowDescription] = useState(false);
  const formattedDate = format(new Date(created_at), 'MMM dd, yyyy');

  const handleLike = () => {
    // Logic to handle like action would go here
    console.log(`Liked video ${id}`);
  };

  const handleShare = () => {
    // Logic to handle share action would go here
    if (navigator.share) {
      navigator.share({
        title: title,
        text: 'Check out this video!',
        url: window.location.href,
      });
    } else {
      navigator.clipboard.writeText(window.location.href)
        .then(() => alert('Link copied to clipboard!'))
        .catch(err => console.error('Failed to copy link:', err));
    }
  };

  const handleSave = () => {
    // Logic to handle save action would go here
    console.log(`Saved video ${id}`);
  };

  return (
    <motion.div 
      className="bg-gray-900 rounded-lg p-4 shadow-lg"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
    >
      {/* Title */}
      <motion.h1 
        className="text-2xl font-bold mb-4 text-white"
        variants={slideInLeft}
        initial="hidden"
        animate="show"
      >
        {title}
      </motion.h1>

      {/* Stats row */}
      <motion.div 
        className="flex flex-wrap justify-between items-center mb-6 text-gray-400 text-sm"
        variants={slideInRight}
        initial="hidden"
        animate="show"
      >
        <div className="flex items-center space-x-4">
          <div className="flex items-center">
            <BiShow className="mr-1" />
            <span>{views.toLocaleString()} views</span>
          </div>
          <div className="flex items-center">
            <BiLike className="mr-1" />
            <span>{likes.toLocaleString()} likes</span>
          </div>
          <div className="flex items-center">
            <BiCalendarAlt className="mr-1" />
            <span>{formattedDate}</span>
          </div>
        </div>
      </motion.div>

      {/* Action buttons */}
      <motion.div 
        className="grid grid-cols-3 gap-2 mb-4 border-b border-t border-gray-800 py-2"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.3 }}
      >
        <motion.button 
          className="flex flex-col items-center justify-center p-3 text-gray-400 hover:text-blue-500 transition-colors"
          onClick={handleLike}
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
        >
          <BiLike className="text-2xl mb-1" />
          <span className="text-xs">Like</span>
        </motion.button>

        <motion.button 
          className="flex flex-col items-center justify-center p-3 text-gray-400 hover:text-green-500 transition-colors"
          onClick={handleShare}
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
        >
          <BiShareAlt className="text-2xl mb-1" />
          <span className="text-xs">Share</span>
        </motion.button>

        <motion.button 
          className="flex flex-col items-center justify-center p-3 text-gray-400 hover:text-purple-500 transition-colors"
          onClick={handleSave}
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
        >
          <BiAddToQueue className="text-2xl mb-1" />
          <span className="text-xs">Save</span>
        </motion.button>
      </motion.div>

      {/* Category and tags */}
      <div className="mb-4">
        {category && (
          <motion.div 
            className="mb-3"
            custom={0}
            variants={progressiveReveal}
            initial="hidden"
            animate="show"
          >
            <span className="flex items-center text-gray-400">
              <BiInfoCircle className="mr-1" /> Category:
              <Link href={`/categories/${category.slug}`} passHref>
                <motion.span 
                  className="ml-2 text-blue-500 hover:underline cursor-pointer"
                  whileHover={{ scale: 1.05 }}
                >
                  {category.name}
                </motion.span>
              </Link>
            </span>
          </motion.div>
        )}

        {tags.length > 0 && (
          <motion.div
            custom={1}
            variants={progressiveReveal}
            initial="hidden"
            animate="show"
          >
            <div className="flex items-center flex-wrap gap-2">
              <span className="text-gray-400 flex items-center">
                <BiTag className="mr-1" /> Tags:
              </span>
              {tags.map((tag, index) => (
                <motion.span
                  key={tag}
                  className="bg-gray-800 text-gray-300 px-2 py-1 rounded-full text-xs"
                  custom={index}
                  variants={pulse}
                  initial="hidden"
                  animate="show"
                  whileHover={{ scale: 1.1, backgroundColor: '#1E40AF', color: '#ffffff' }}
                >
                  {tag}
                </motion.span>
              ))}
            </div>
          </motion.div>
        )}
      </div>

      {/* Description with expand/collapse */}
      {description && (
        <motion.div 
          className="mt-4"
          custom={2}
          variants={progressiveReveal}
          initial="hidden"
          animate="show"
        >
          <motion.button
            className="flex items-center justify-between w-full text-gray-400 hover:text-white transition-colors"
            onClick={() => setShowDescription(!showDescription)}
            whileHover={{ scale: 1.01 }}
          >
            <span className="font-medium">Description</span>
            {showDescription ? <BiChevronUp /> : <BiChevronDown />}
          </motion.button>
          
          <AnimatePresence>
            {showDescription && (
              <motion.div
                className="mt-2 text-gray-300 text-sm"
                initial={{ height: 0, opacity: 0 }}
                animate={{ height: 'auto', opacity: 1 }}
                exit={{ height: 0, opacity: 0 }}
                transition={{ duration: 0.3 }}
              >
                <p className="whitespace-pre-line">{description}</p>
              </motion.div>
            )}
          </AnimatePresence>
        </motion.div>
      )}
    </motion.div>
  );
};

export default AnimatedVideoMetadata;