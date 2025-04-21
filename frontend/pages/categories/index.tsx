import React from 'react';
import { GetServerSideProps } from 'next';
import Layout from '../../components/layout/Layout';
import CategoryList from '../../components/categories/CategoryList';
import { Category, categoriesApi } from '../../services/api';

interface CategoriesPageProps {
  categories: Category[];
  error?: string;
}

export const getServerSideProps: GetServerSideProps<CategoriesPageProps> = async () => {
  try {
    const categories = await categoriesApi.getCategories();
    
    return {
      props: {
        categories,
      },
    };
  } catch (error) {
    console.error('Error fetching categories:', error);
    return {
      props: {
        categories: [],
        error: 'Failed to load categories. Please try again later.',
      },
    };
  }
};

const CategoriesPage: React.FC<CategoriesPageProps> = ({ categories, error }) => {
  return (
    <Layout 
      title="Browse Categories - VibeStream" 
      description="Browse all video categories on VibeStream"
      categories={categories}
    >
      <div className="container mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="text-2xl md:text-3xl font-bold text-gray-900 dark:text-white mb-4">
            Browse Categories
          </h1>
          <p className="text-gray-600 dark:text-gray-400">
            Explore our collection of videos by category. Click on a category to view related videos.
          </p>
        </div>
        
        <CategoryList 
          categories={categories}
          isLoading={false}
          error={error}
          columns={4}
        />
      </div>
    </Layout>
  );
};

export default CategoriesPage;