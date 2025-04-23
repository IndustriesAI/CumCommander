import { Video } from '../../services/api';
import AnimatedVideoCard from './AnimatedVideoCard';
import { motion } from 'framer-motion';

type VideoGridSize = 'small' | 'medium' | 'large';

interface AnimatedVideoGridProps {
  videos: Video[];
  columns?: number;
  size?: VideoGridSize;
  showCategory?: boolean;
  className?: string;
  emptyMessage?: string;
}

// Animation variants for the container
const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.12,
      delayChildren: 0.04
    }
  }
};

export default function AnimatedVideoGrid({
  videos,
  columns = 3,
  size = 'medium',
  showCategory = false,
  className = '',
  emptyMessage = 'No videos found'
}: AnimatedVideoGridProps) {
  // Determine grid columns based on count parameter
  const getGridCols = (): string => {
    switch (columns) {
      case 1:
        return 'grid-cols-1';
      case 2:
        return 'grid-cols-1 md:grid-cols-2';
      case 3:
        return 'grid-cols-1 md:grid-cols-2 lg:grid-cols-3';
      case 4:
        return 'grid-cols-1 sm:grid-cols-2 lg:grid-cols-4';
      case 5:
        return 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-5';
      case 6:
        return 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-6';
      default:
        return 'grid-cols-1 md:grid-cols-2 lg:grid-cols-3';
    }
  };

  // If no videos, show empty message with animation
  if (!videos || videos.length === 0) {
    return (
      <motion.div 
        className={`text-center py-12 ${className}`}
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <p className="text-gray-400">{emptyMessage}</p>
      </motion.div>
    );
  }

  return (
    <motion.div 
      className={`grid ${getGridCols()} gap-6 ${className}`}
      variants={containerVariants}
      initial="hidden"
      animate="visible"
    >
      {videos.map((video, index) => (
        <AnimatedVideoCard
          key={video.id}
          video={video}
          size={size}
          showCategory={showCategory}
          index={index}
        />
      ))}
    </motion.div>
  );
}