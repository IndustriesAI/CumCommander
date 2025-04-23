import Link from 'next/link';
import Head from 'next/head';
import { motion } from 'framer-motion';
import { FaHome, FaSearch } from 'react-icons/fa';

export default function Custom404() {
  return (
    <>
      <Head>
        <title>Page Not Found - VibeStream</title>
        <meta name="description" content="The page you're looking for doesn't exist." />
      </Head>
      
      <div className="min-h-screen flex items-center justify-center px-4">
        <div className="text-center">
          <motion.div
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.5 }}
          >
            <h1 className="text-6xl md:text-8xl font-bold text-blue-500 mb-8">404</h1>
            <h2 className="text-3xl md:text-4xl font-bold mb-4">Page Not Found</h2>
            <p className="text-xl text-gray-400 mb-8 max-w-md mx-auto">
              The page you're looking for doesn't exist or has been moved.
            </p>
          </motion.div>
          
          <motion.div 
            className="flex flex-col sm:flex-row gap-4 justify-center"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.2 }}
          >
            <Link href="/" legacyBehavior>
              <motion.a 
                className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg font-medium transition-colors inline-flex items-center justify-center"
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                <FaHome className="mr-2" />
                Go Home
              </motion.a>
            </Link>
            <Link href="/search" legacyBehavior>
              <motion.a 
                className="bg-gray-700 hover:bg-gray-600 text-white px-6 py-3 rounded-lg font-medium transition-colors inline-flex items-center justify-center"
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                <FaSearch className="mr-2" />
                Search Videos
              </motion.a>
            </Link>
          </motion.div>
          
          <motion.div
            className="mt-12 text-gray-500"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.5, delay: 0.4 }}
          >
            <p>Want to browse videos by category instead?</p>
            <Link href="/categories" legacyBehavior>
              <a className="text-blue-400 hover:text-blue-300 transition-colors underline">
                Browse Categories
              </a>
            </Link>
          </motion.div>
        </div>
      </div>
    </>
  );
}