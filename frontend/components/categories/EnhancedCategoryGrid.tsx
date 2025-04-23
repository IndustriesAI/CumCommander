import React from 'react';
import { motion } from 'framer-motion';
import EnhancedCategoryCard from './EnhancedCategoryCard';
import { staggerContainer } from '../../utils/animations';

interface Category {
  id: number;
  name: string;
  slug: string;
  description?: string;
  is_active: boolean;
  video_count?: number;
}

interface CategoryGridProps {
  categories: Category[];
  loading?: boolean;
  title?: string;
  className?: string;
}

const EnhancedCategoryGrid: React.FC<CategoryGridProps> = ({
  categories,
  loading = false,
  title,
  className = '',
}) => {
  // Filter only active categories
  const activeCategories = categories.filter(cat => cat.is_active);

  // Grid item breakpoints for responsive layout
  const gridClassName = `grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6 ${className}`;

  if (loading) {
    // Return shimmer loading effect
    return (
      <div className="space-y-4">
        {title && <h2 className="text-2xl font-bold mb-4">{title}</h2>}
        <div className={gridClassName}>
          {Array(8)
            .fill(0)
            .map((_, index) => (
              <div
                key={index}
                className="rounded-lg h-40 bg-gradient-to-r from-gray-800 to-gray-700 animate-pulse"
              />
            ))}
        </div>
      </div>
    );
  }

  if (activeCategories.length === 0) {
    return (
      <div className="space-y-4">
        {title && <h2 className="text-2xl font-bold mb-4">{title}</h2>}
        <motion.div 
          className="p-8 text-center text-gray-400 bg-gray-800 bg-opacity-30 rounded-lg"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.5 }}
        >
          No categories found
        </motion.div>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {title && (
        <motion.h2 
          className="text-2xl font-bold mb-4"
          initial={{ y: -20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ duration: 0.5, ease: "easeOut" }}
        >
          {title}
        </motion.h2>
      )}

      <motion.div
        className={gridClassName}
        variants={staggerContainer}
        initial="hidden"
        animate="show"
        viewport={{ once: true, amount: 0.1 }}
      >
        {activeCategories.map((category, index) => (
          <EnhancedCategoryCard
            key={category.id}
            id={category.id}
            name={category.name}
            slug={category.slug}
            description={category.description}
            videoCount={category.video_count || 0}
            custom={index} // For staggered animation
          />
        ))}
      </motion.div>
    </div>
  );
};

export default EnhancedCategoryGrid;