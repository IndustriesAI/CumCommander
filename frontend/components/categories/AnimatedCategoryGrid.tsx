import { motion } from 'framer-motion';
import { Category } from '../../services/api';
import AnimatedCategoryCard from './AnimatedCategoryCard';

interface AnimatedCategoryGridProps {
  categories: Category[];
  className?: string;
  columns?: number;
  emptyMessage?: string;
}

// Container animation variants
const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.08,
      delayChildren: 0.1
    }
  }
};

export default function AnimatedCategoryGrid({
  categories,
  className = '',
  columns = 6,
  emptyMessage = 'No categories found'
}: AnimatedCategoryGridProps) {
  // Determine grid columns based on count parameter
  const getGridCols = (): string => {
    switch (columns) {
      case 2:
        return 'grid-cols-1 sm:grid-cols-2';
      case 3:
        return 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3';
      case 4:
        return 'grid-cols-2 md:grid-cols-4';
      case 6:
        return 'grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6';
      default:
        return 'grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6';
    }
  };

  // If no categories, show empty message with animation
  if (!categories || categories.length === 0) {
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
      {categories.map((category, index) => (
        <AnimatedCategoryCard
          key={category.id}
          category={category}
          index={index}
        />
      ))}
    </motion.div>
  );
}