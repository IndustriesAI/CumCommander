import React, { useState } from 'react';
import Link from 'next/link';
import { motion } from 'framer-motion';
import { BiRightArrowAlt, BiFolder } from 'react-icons/bi';
import { fadeInScale, pulse } from '../../utils/animations';

interface CategoryCardProps {
  id: number;
  name: string;
  slug: string;
  description?: string;
  videoCount?: number;
  color?: string;
  custom?: number; // For staggered animations
}

const EnhancedCategoryCard: React.FC<CategoryCardProps> = ({
  id,
  name,
  slug,
  description,
  videoCount = 0,
  color = getRandomColor(id),
  custom = 0,
}) => {
  const [isHovered, setIsHovered] = useState(false);

  // Background pattern for the card
  const pattern = `url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23${color.replace('#', '')}' fill-opacity='0.1'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E")`;

  return (
    <motion.div
      className="relative overflow-hidden rounded-lg h-40"
      style={{
        backgroundColor: color,
        backgroundImage: pattern,
      }}
      variants={fadeInScale}
      initial="hidden"
      animate="show"
      whileHover="hover"
      whileTap="tap"
      custom={custom}
      onHoverStart={() => setIsHovered(true)}
      onHoverEnd={() => setIsHovered(false)}
      layoutId={`category-${id}`}
    >
      <Link href={`/categories/${slug}`} passHref>
        <div className="absolute inset-0 p-5 flex flex-col justify-between cursor-pointer">
          {/* Category icon */}
          <motion.div
            className="flex items-center text-white"
            initial={{ scale: 1 }}
            animate={isHovered ? { scale: 1.1 } : { scale: 1 }}
            transition={{ duration: 0.3 }}
          >
            <BiFolder className="text-3xl mr-2" />
            <h3 className="text-xl font-bold">{name}</h3>
          </motion.div>

          {/* Description with reveal animation */}
          {description && (
            <motion.p
              className="text-white text-sm opacity-80 mt-2 line-clamp-2"
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: isHovered ? 1 : 0, y: isHovered ? 0 : 10 }}
              transition={{ duration: 0.3 }}
            >
              {description}
            </motion.p>
          )}

          {/* Videos count and arrow */}
          <div className="flex justify-between items-center text-white">
            <motion.span 
              className="text-sm"
              variants={pulse}
              animate={isHovered ? "show" : "hidden"}
            >
              {videoCount} {videoCount === 1 ? 'video' : 'videos'}
            </motion.span>
            
            <motion.div
              className="bg-white bg-opacity-30 rounded-full p-2"
              initial={{ x: 0 }}
              animate={{ x: isHovered ? 5 : 0 }}
              transition={{ duration: 0.3 }}
            >
              <BiRightArrowAlt className="text-white text-xl" />
            </motion.div>
          </div>
        </div>
      </Link>

      {/* Animated gradient overlay on hover */}
      <motion.div
        className="absolute inset-0 bg-gradient-to-t from-black to-transparent"
        initial={{ opacity: 0.3 }}
        animate={{ opacity: isHovered ? 0.5 : 0.3 }}
        transition={{ duration: 0.3 }}
      />
    </motion.div>
  );
};

// Generate a visually pleasing color based on category ID
function getRandomColor(id: number): string {
  const colors = [
    '#3B82F6', // blue
    '#10B981', // green
    '#F59E0B', // amber
    '#EF4444', // red
    '#8B5CF6', // purple
    '#EC4899', // pink
    '#06B6D4', // cyan
    '#F97316', // orange
  ];
  
  return colors[id % colors.length];
}

export default EnhancedCategoryCard;