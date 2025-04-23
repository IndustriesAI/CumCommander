import { motion } from 'framer-motion';
import { Video } from '../../services/api';
import AnimatedVideoCard from './AnimatedVideoCard';

interface AnimatedVideoGridProps {
  videos: Video[];
  className?: string;
  columns?: number;
  showCategory?: boolean;
  emptyMessage?: string;
}

// Container animation variants
const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.06,
      delayChildren: 0.1
    }
  }
};

export default function AnimatedVideoGrid({
  videos,
  className = '',
  columns = 4,
  showCategory = false,
  emptyMessage = 'No videos found'
}: AnimatedVideoGridProps) {
  // Determine grid columns based on count parameter
  const getGridCols = (): string => {
    switch (columns) {
      case 1:
        return 'grid-cols-1';
      case 2:
        return 'grid-cols-1 sm:grid-cols-2';
      case 3:
        return 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3';
      case 4:
        return 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4';
      case 5:
        return 'grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5';
      case 6:
        return 'grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6';
      default:
        return 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4';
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
      className={`grid ${getGridCols()} gap-4 ${className}`}
      variants={containerVariants}
      initial="hidden"
      animate="visible"
    >
      {videos.map((video, index) => (
        <AnimatedVideoCard
          key={video.id}
          video={video}
          showCategory={showCategory}
          index={index}
        />
      ))}
    </motion.div>
  );
}