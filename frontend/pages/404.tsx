import Link from 'next/link';
import Layout from '../components/layout/Layout';
import { FiHome, FiVideo, FiSearch } from 'react-icons/fi';

export default function NotFound() {
  return (
    <Layout
      title="Page Not Found | VibeStream"
      description="The page you are looking for does not exist or has been removed."
    >
      <div className="flex flex-col items-center justify-center py-16">
        <div className="text-center">
          <h1 className="text-6xl font-bold text-red-600 mb-4">404</h1>
          <h2 className="text-2xl font-semibold text-gray-900 dark:text-white mb-6">
            Page Not Found
          </h2>
          <p className="text-gray-600 dark:text-gray-400 max-w-md mx-auto mb-8">
            The page you are looking for might have been removed, had its name changed,
            or is temporarily unavailable.
          </p>
          
          <div className="flex flex-col sm:flex-row items-center justify-center space-y-4 sm:space-y-0 sm:space-x-4">
            <Link
              href="/"
              className="flex items-center space-x-2 bg-red-600 hover:bg-red-700 text-white px-6 py-3 rounded-md font-medium w-full sm:w-auto justify-center"
            >
              <FiHome size={18} />
              <span>Back to Home</span>
            </Link>
            <Link
              href="/trending"
              className="flex items-center space-x-2 bg-gray-200 dark:bg-dark-card hover:bg-gray-300 dark:hover:bg-dark-border text-gray-800 dark:text-gray-200 px-6 py-3 rounded-md font-medium w-full sm:w-auto justify-center"
            >
              <FiVideo size={18} />
              <span>Trending Videos</span>
            </Link>
            <Link
              href="/search"
              className="flex items-center space-x-2 border border-gray-300 dark:border-dark-border hover:bg-gray-100 dark:hover:bg-dark-card text-gray-800 dark:text-gray-200 px-6 py-3 rounded-md font-medium w-full sm:w-auto justify-center"
            >
              <FiSearch size={18} />
              <span>Search</span>
            </Link>
          </div>
        </div>
      </div>
    </Layout>
  );
}