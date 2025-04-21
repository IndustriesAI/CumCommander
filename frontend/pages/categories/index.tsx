import { useState, useEffect } from 'react';
import Layout from '../../components/layout/Layout';
import { categoriesApi, type Category } from '../../services/api';
import Link from 'next/link';

export default function Categories() {
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchCategories = async () => {
      try {
        setLoading(true);
        const data = await categoriesApi.getCategories();
        setCategories(data);
        setLoading(false);
      } catch (err) {
        console.error('Error fetching categories:', err);
        setError('Failed to load categories. Please try again later.');
        setLoading(false);
      }
    };
    
    fetchCategories();
  }, []);
  
  return (
    <Layout
      title="Categories | VibeStream"
      description="Browse videos by category on VibeStream. Find your preferred content organized by themes and niches."
    >
      <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-8">
        Video Categories
      </h1>
      
      {loading ? (
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-6">
          {[...Array(20)].map((_, i) => (
            <div key={i} className="animate-pulse bg-gray-200 dark:bg-dark-card h-24 rounded-lg"></div>
          ))}
        </div>
      ) : error ? (
        <div className="bg-red-100 dark:bg-red-900/20 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-400 p-4 rounded-lg">
          <p>{error}</p>
        </div>
      ) : categories.length === 0 ? (
        <div className="bg-gray-100 dark:bg-dark-card border border-gray-200 dark:border-dark-border p-8 rounded-lg text-center">
          <p className="text-gray-500 dark:text-gray-400">No categories found.</p>
        </div>
      ) : (
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-6">
          {categories.map((category) => (
            <Link 
              key={category.id} 
              href={`/categories/${category.slug}`}
              className="bg-white dark:bg-dark-card rounded-lg shadow-md overflow-hidden hover:shadow-lg transition-shadow"
            >
              <div className="p-6 text-center">
                <h2 className="font-medium text-lg text-gray-900 dark:text-white capitalize mb-2">
                  {category.name}
                </h2>
                {category.description && (
                  <p className="text-sm text-gray-600 dark:text-gray-400 line-clamp-2">
                    {category.description}
                  </p>
                )}
              </div>
            </Link>
          ))}
        </div>
      )}
    </Layout>
  );
}