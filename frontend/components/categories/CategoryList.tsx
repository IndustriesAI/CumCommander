import React from 'react';
import Link from 'next/link';
import { FiAlertCircle, FiTag } from 'react-icons/fi';
import { Category } from '../../services/api';

interface CategoryListProps {
  categories: Category[];
  isLoading?: boolean;
  error?: string | null;
  columns?: 2 | 3 | 4;
  emptyMessage?: string;
  loadingSkeletonCount?: number;
}

const CategoryList: React.FC<CategoryListProps> = ({
  categories,
  isLoading = false,
  error = null,
  columns = 3,
  emptyMessage = 'No categories found.',
  loadingSkeletonCount = 9,
}) => {
  const columnClasses = {
    2: 'grid-cols-1 sm:grid-cols-2',
    3: 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3',
    4: 'grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4',
  };
  
  // Loading skeletons
  const renderSkeletons = () => {
    return Array(loadingSkeletonCount)
      .fill(0)
      .map((_, index) => (
        <div key={`skeleton-${index}`} className="animate-pulse">
          <div className="h-32 skeleton rounded-lg"></div>
          <div className="h-4 skeleton rounded mt-2 w-1/2 mx-auto"></div>
        </div>
      ));
  };
  
  // Error state
  if (error) {
    return (
      <div className="text-center py-10">
        <div className="flex justify-center mb-4 text-red-500">
          <FiAlertCircle size={48} />
        </div>
        <h3 className="text-lg font-medium text-gray-900 dark:text-white mb-2">Error Loading Categories</h3>
        <p className="text-gray-600 dark:text-gray-400">{error}</p>
      </div>
    );
  }
  
  // Loading state
  if (isLoading) {
    return (
      <div className={`grid ${columnClasses[columns]} gap-6`}>
        {renderSkeletons()}
      </div>
    );
  }
  
  // Empty state
  if (!categories || categories.length === 0) {
    return (
      <div className="text-center py-10">
        <p className="text-gray-600 dark:text-gray-400">{emptyMessage}</p>
      </div>
    );
  }
  
  // Random pastel background colors for categories
  const getBgColor = (index: number) => {
    const colors = [
      'bg-red-100 dark:bg-red-900 dark:bg-opacity-30 text-red-800 dark:text-red-300',
      'bg-blue-100 dark:bg-blue-900 dark:bg-opacity-30 text-blue-800 dark:text-blue-300',
      'bg-green-100 dark:bg-green-900 dark:bg-opacity-30 text-green-800 dark:text-green-300',
      'bg-purple-100 dark:bg-purple-900 dark:bg-opacity-30 text-purple-800 dark:text-purple-300',
      'bg-pink-100 dark:bg-pink-900 dark:bg-opacity-30 text-pink-800 dark:text-pink-300',
      'bg-yellow-100 dark:bg-yellow-900 dark:bg-opacity-30 text-yellow-800 dark:text-yellow-300',
      'bg-indigo-100 dark:bg-indigo-900 dark:bg-opacity-30 text-indigo-800 dark:text-indigo-300',
      'bg-teal-100 dark:bg-teal-900 dark:bg-opacity-30 text-teal-800 dark:text-teal-300',
    ];
    return colors[index % colors.length];
  };
  
  // Render categories
  return (
    <div className={`grid ${columnClasses[columns]} gap-6`}>
      {categories.map((category, index) => (
        <Link 
          key={category.id} 
          href={`/categories/${category.slug}`}
          className="block"
        >
          <div className={`${getBgColor(index)} rounded-lg h-32 flex flex-col items-center justify-center text-center p-6 transition-transform hover:scale-105 shadow-sm hover:shadow-md`}>
            <FiTag className="mb-2" size={32} />
            <h3 className="text-lg font-medium">{category.name}</h3>
          </div>
        </Link>
      ))}
    </div>
  );
};

export default CategoryList;