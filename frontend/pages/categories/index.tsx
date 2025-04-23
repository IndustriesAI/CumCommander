import { useState, useEffect } from 'react';
import { GetStaticProps, NextPage } from 'next';
import Head from 'next/head';
import { motion } from 'framer-motion';
import apiService, { Category } from '../../services/api';
import AnimatedCategoryGrid from '../../components/categories/AnimatedCategoryGrid';

interface CategoriesPageProps {
  categories: Category[];
}

const CategoriesPage: NextPage<CategoriesPageProps> = ({ categories }) => {
  const [mounted, setMounted] = useState(false);
  
  useEffect(() => {
    setMounted(true);
  }, []);

  return (
    <>
      <Head>
        <title>Video Categories - VibeStream</title>
        <meta name="description" content="Browse all video categories on VibeStream" />
        <meta property="og:title" content="Video Categories - VibeStream" />
        <meta property="og:description" content="Browse all video categories on VibeStream" />
        <meta property="og:type" content="website" />
      </Head>

      <main className="container mx-auto px-4 py-8">
        {/* Hero Section */}
        <motion.section
          className="mb-12"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          <div className="bg-gradient-to-r from-blue-900 to-indigo-800 rounded-lg p-8 text-center shadow-lg">
            <h1 className="text-3xl md:text-4xl font-bold mb-4">
              Browse Categories
            </h1>
            <p className="text-xl text-gray-100 max-w-2xl mx-auto">
              Discover videos in your favorite categories. From trending to classics, we've got you covered.
            </p>
          </div>
        </motion.section>

        {/* Categories Grid */}
        <section>
          {categories.length > 0 ? (
            <AnimatedCategoryGrid categories={categories} columns={4} />
          ) : (
            <div className="text-center py-20">
              <h2 className="text-2xl font-bold mb-4">No categories found</h2>
              <p className="text-gray-400 mb-8">
                Please check back later for categories.
              </p>
            </div>
          )}
        </section>
      </main>
    </>
  );
};

export const getStaticProps: GetStaticProps = async () => {
  try {
    const categories = await apiService.fetchCategories();
    
    return {
      props: {
        categories
      },
      // Revalidate every hour
      revalidate: 3600
    };
  } catch (error) {
    console.error('Error fetching categories:', error);
    
    return {
      props: {
        categories: []
      },
      revalidate: 60 // Try again sooner if there was an error
    };
  }
};

export default CategoriesPage;