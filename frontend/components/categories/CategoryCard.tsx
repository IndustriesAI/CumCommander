import Link from 'next/link';
import { Category } from '../../services/api';

interface CategoryCardProps {
  category: Category;
  className?: string;
}

export default function CategoryCard({
  category,
  className = ''
}: CategoryCardProps) {
  return (
    <Link href={`/categories/${category.slug}`} legacyBehavior>
      <a className={`bg-gray-800 hover:bg-gray-700 rounded-lg p-4 text-center block transition-colors ${className}`}>
        <h3 className="font-medium mb-1">{category.name}</h3>
        <p className="text-sm text-gray-400 line-clamp-1">
          {category.description || 'Explore videos'}
        </p>
      </a>
    </Link>
  );
}