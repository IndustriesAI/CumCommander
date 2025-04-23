import { Category } from '../../services/api';
import CategoryCard from './CategoryCard';

interface CategoryGridProps {
  categories: Category[];
  className?: string;
  columns?: number;
  emptyMessage?: string;
}

export default function CategoryGrid({
  categories,
  className = '',
  columns = 6,
  emptyMessage = 'No categories found'
}: CategoryGridProps) {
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

  // If no categories, show empty message
  if (!categories || categories.length === 0) {
    return (
      <div className={`text-center py-12 ${className}`}>
        <p className="text-gray-400">{emptyMessage}</p>
      </div>
    );
  }

  return (
    <div className={`grid ${getGridCols()} gap-4 ${className}`}>
      {categories.map((category) => (
        <CategoryCard
          key={category.id}
          category={category}
        />
      ))}
    </div>
  );
}