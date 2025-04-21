import React from 'react';
import Link from 'next/link';
import Layout from '../components/layout/Layout';
import { FiHome, FiSearch } from 'react-icons/fi';

export default function Custom404() {
  return (
    <Layout title="Page Not Found | VibeStream">
      <div className="flex flex-col items-center justify-center py-16 px-4">
        <div className="text-center">
          <h1 className="text-6xl font-bold text-red-600 dark:text-red-500 mb-4">404</h1>
          <h2 className="text-3xl font-semibold text-gray-900 dark:text-white mb-6">Page Not Found</h2>
          <p className="text-lg text-gray-600 dark:text-gray-400 mb-8 max-w-lg mx-auto">
            The page you are looking for might have been removed, had its name changed, 
            or is temporarily unavailable.
          </p>
          
          <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
            <Link 
              href="/"
              className="flex items-center px-6 py-3 bg-red-600 hover:bg-red-700 text-white rounded-md transition-colors"
            >
              <FiHome className="mr-2" />
              <span>Back to Home</span>
            </Link>
            
            <Link 
              href="/categories"
              className="flex items-center px-6 py-3 bg-gray-200 dark:bg-dark-card hover:bg-gray-300 dark:hover:bg-dark-border text-gray-800 dark:text-gray-200 rounded-md transition-colors"
            >
              <FiSearch className="mr-2" />
              <span>Browse Categories</span>
            </Link>
          </div>
        </div>
        
        <div className="mt-12 p-6 bg-gray-100 dark:bg-dark-card rounded-lg max-w-xl mx-auto">
          <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-3">
            Popular Videos
          </h3>
          <ul className="space-y-3">
            <li>
              <Link 
                href="/trending"
                className="text-red-600 dark:text-red-400 hover:underline"
              >
                Trending Videos
              </Link>
            </li>
            <li>
              <Link 
                href="/newest"
                className="text-red-600 dark:text-red-400 hover:underline"
              >
                Newest Uploads
              </Link>
            </li>
            <li>
              <Link 
                href="/featured"
                className="text-red-600 dark:text-red-400 hover:underline"
              >
                Featured Content
              </Link>
            </li>
          </ul>
        </div>
      </div>
    </Layout>
  );
}