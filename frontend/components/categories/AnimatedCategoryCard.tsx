import Link from 'next/link';
import { motion } from 'framer-motion';
import { Category } from '../../services/api';

interface AnimatedCategoryCardProps {
  category: Category;
  index?: number;
  className?: string;
}

// Animation variants
const cardVariants = {
  hidden: { opacity: 0, scale: 0.9, y: 20 },
  visible: (index: number) => ({
    opacity: 1,
    scale: 1,
    y: 0,
    transition: {
      duration: 0.4,
      delay: index * 0.1,
      ease: "easeOut"
    }
  }),
  hover: {
    scale: 1.05,
    backgroundColor: "rgba(55, 65, 81, 1)", // bg-gray-700
    transition: {
      duration: 0.2,
      ease: "easeInOut"
    }
  }
};

export default function AnimatedCategoryCard({
  category,
  index = 0,
  className = ''
}: AnimatedCategoryCardProps) {
  return (
    <Link href={`/categories/${category.slug}`} legacyBehavior>
      <motion.a 
        className={`bg-gray-800 hover:bg-gray-700 rounded-lg p-4 text-center block ${className}`}
        variants={cardVariants}
        custom={index}
        initial="hidden"
        animate="visible"
        whileHover="hover"
        whileTap={{ scale: 0.97 }}
      >
        <h3 className="font-medium mb-1">{category.name}</h3>
        <p className="text-sm text-gray-400 line-clamp-1">
          {category.description || 'Explore videos'}
        </p>
      </motion.a>
    </Link>
  );
}