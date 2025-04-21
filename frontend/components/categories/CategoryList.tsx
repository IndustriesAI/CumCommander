import React from 'react';
import Link from 'next/link';
import { Category } from '../../services/api';
import { FiAlertCircle } from 'react-icons/fi';

interface CategoryListProps {
  categories: Category[];
  isLoading: boolean;
  error?: string;
  columns?: 2 | 3 | 4 | 5 | 6;
}

const CategoryList: React.FC<CategoryListProps> = ({
  categories,
  isLoading,
  error,
  columns = 4,
}) => {
  // Map column count to grid class
  const gridCols = {
    2: 'grid-cols-1 sm:grid-cols-2',
    3: 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3',
    4: 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4',
    5: 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5',
    6: 'grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6',
  };
  
  // Loading skeleton
  if (isLoading) {
    return (
      <div className={`grid ${gridCols[columns]} gap-4`}>
        {Array(12).fill(0).map((_, index) => (
          <div key={index} className="animate-pulse">
            <div className="bg-gray-300 dark:bg-gray-700 rounded-md aspect-[3/2] mb-2"></div>
            <div className="h-4 bg-gray-300 dark:bg-gray-700 rounded w-24 mx-auto"></div>
          </div>
        ))}
      </div>
    );
  }
  
  // Error state
  if (error) {
    return (
      <div className="bg-red-100 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-md p-4 text-center">
        <FiAlertCircle className="mx-auto text-red-500 dark:text-red-400 text-2xl mb-2" />
        <p className="text-red-800 dark:text-red-400">{error}</p>
      </div>
    );
  }
  
  // Empty state
  if (categories.length === 0) {
    return (
      <div className="bg-gray-100 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-md p-8 text-center">
        <p className="text-gray-600 dark:text-gray-400">No categories found.</p>
      </div>
    );
  }
  
  // Category colors for variety
  const colors = [
    'bg-red-500 dark:bg-red-600',
    'bg-blue-500 dark:bg-blue-600',
    'bg-green-500 dark:bg-green-600',
    'bg-purple-500 dark:bg-purple-600',
    'bg-pink-500 dark:bg-pink-600',
    'bg-yellow-500 dark:bg-yellow-600',
    'bg-indigo-500 dark:bg-indigo-600',
    'bg-teal-500 dark:bg-teal-600',
  ];
  
  // Categories grid
  return (
    <div className={`grid ${gridCols[columns]} gap-4 md:gap-6`}>
      {categories.map((category, index) => (
        <Link
          key={category.id}
          href={`/categories/${category.slug}`}
          className="group block"
        >
          <div className="relative overflow-hidden rounded-md aspect-[3/2] mb-2 transition-transform group-hover:scale-[1.03]">
            {/* Category background with color based on index */}
            <div className={`absolute inset-0 ${colors[index % colors.length]} flex items-center justify-center`}>
              <span className="text-white text-4xl font-bold opacity-20">
                {category.name.charAt(0).toUpperCase()}
              </span>
            </div>
            
            {/* Category name overlay */}
            <div className="absolute inset-0 flex items-center justify-center bg-black bg-opacity-30 group-hover:bg-opacity-40 transition-opacity">
              <h3 className="text-white text-lg font-medium text-center px-2">
                {category.name}
              </h3>
            </div>
          </div>
        </Link>
      ))}
    </div>
  );
};

export default CategoryList;