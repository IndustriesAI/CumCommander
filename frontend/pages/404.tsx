import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/router';
import Link from 'next/link';
import Layout from '../components/layout/Layout';
import { Category, categoriesApi } from '../services/api';
import { FiArrowLeft, FiHome } from 'react-icons/fi';

const NotFoundPage: React.FC = () => {
  const router = useRouter();
  const [categories, setCategories] = useState<Category[]>([]);
  
  // Fetch categories for the header
  useEffect(() => {
    const fetchCategories = async () => {
      try {
        const data = await categoriesApi.getCategories();
        setCategories(data);
      } catch (error) {
        console.error('Error fetching categories:', error);
      }
    };
    
    fetchCategories();
  }, []);
  
  return (
    <Layout 
      title="Page Not Found - VibeStream"
      description="The page you are looking for does not exist."
      categories={categories}
    >
      <div className="container mx-auto px-4 py-16 text-center">
        <div className="max-w-lg mx-auto">
          <h1 className="text-6xl font-bold text-red-600 dark:text-red-500 mb-6">404</h1>
          
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-6">
            Page Not Found
          </h2>
          
          <p className="text-gray-600 dark:text-gray-400 mb-8">
            The page you are looking for might have been removed, had its name changed,
            or is temporarily unavailable.
          </p>
          
          <div className="flex flex-col sm:flex-row items-center justify-center space-y-4 sm:space-y-0 sm:space-x-4">
            <button
              onClick={() => router.back()}
              className="btn btn-outline flex items-center justify-center w-full sm:w-auto"
            >
              <FiArrowLeft className="mr-2" />
              <span>Go Back</span>
            </button>
            
            <Link href="/" className="btn btn-primary flex items-center justify-center w-full sm:w-auto">
              <FiHome className="mr-2" />
              <span>Go to Homepage</span>
            </Link>
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default NotFoundPage;