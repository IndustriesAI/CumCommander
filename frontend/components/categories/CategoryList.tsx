import React from 'react';
import Link from 'next/link';
import { Category } from '../../services/api';

interface CategoryListProps {
  categories: Category[];
}

const CategoryList: React.FC<CategoryListProps> = ({ categories }) => {
  if (!categories || categories.length === 0) {
    return (
      <div className="text-center py-4">
        <p className="text-gray-400">No categories found.</p>
      </div>
    );
  }

  return (
    <div className="categories-list">
      <ul className="space-y-2">
        {categories.map((category) => (
          <li key={category.id}>
            <Link 
              href={`/categories/${category.slug}`}
              className="flex items-center justify-between text-gray-300 hover:text-blue-500 transition-colors duration-200"
            >
              <span>{category.name}</span>
              {category.video_count !== undefined && (
                <span className="bg-gray-700 text-gray-300 text-xs px-2 py-1 rounded-full">
                  {category.video_count}
                </span>
              )}
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
};

export default CategoryList;