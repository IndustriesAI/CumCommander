import React from 'react';
import Link from 'next/link';
import { FiHome, FiTrendingUp, FiClock, FiGrid, FiInfo, FiShield } from 'react-icons/fi';

const Footer: React.FC = () => {
  const currentYear = new Date().getFullYear();
  
  return (
    <footer className="bg-white dark:bg-dark-card border-t border-gray-200 dark:border-dark-border">
      <div className="container mx-auto px-4 py-8">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {/* Navigation */}
          <div>
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
              Quick Links
            </h3>
            <ul className="space-y-2">
              <li>
                <Link 
                  href="/"
                  className="flex items-center text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-400"
                >
                  <FiHome className="mr-2" size={16} />
                  <span>Home</span>
                </Link>
              </li>
              <li>
                <Link 
                  href="/trending"
                  className="flex items-center text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-400"
                >
                  <FiTrendingUp className="mr-2" size={16} />
                  <span>Trending Videos</span>
                </Link>
              </li>
              <li>
                <Link 
                  href="/newest"
                  className="flex items-center text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-400"
                >
                  <FiClock className="mr-2" size={16} />
                  <span>Newest Videos</span>
                </Link>
              </li>
              <li>
                <Link 
                  href="/categories"
                  className="flex items-center text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-400"
                >
                  <FiGrid className="mr-2" size={16} />
                  <span>Categories</span>
                </Link>
              </li>
            </ul>
          </div>
          
          {/* Legal */}
          <div>
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
              Legal
            </h3>
            <ul className="space-y-2">
              <li>
                <Link 
                  href="/terms"
                  className="flex items-center text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-400"
                >
                  <FiInfo className="mr-2" size={16} />
                  <span>Terms of Service</span>
                </Link>
              </li>
              <li>
                <Link 
                  href="/privacy"
                  className="flex items-center text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-400"
                >
                  <FiShield className="mr-2" size={16} />
                  <span>Privacy Policy</span>
                </Link>
              </li>
              <li>
                <Link 
                  href="/dmca"
                  className="flex items-center text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-400"
                >
                  <FiInfo className="mr-2" size={16} />
                  <span>DMCA / Content Removal</span>
                </Link>
              </li>
              <li>
                <Link 
                  href="/2257"
                  className="flex items-center text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-400"
                >
                  <FiShield className="mr-2" size={16} />
                  <span>2257 Statement</span>
                </Link>
              </li>
            </ul>
          </div>
          
          {/* About */}
          <div>
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
              About VibeStream
            </h3>
            <p className="text-gray-600 dark:text-gray-400 mb-4">
              VibeStream aggregates adult content from multiple sources to provide you with the best viewing experience.
              All models appearing on this website are 18 years or older.
            </p>
            <p className="text-sm text-gray-500 dark:text-gray-500">
              VibeStream does not produce, host or upload any of the videos displayed on this website. Videos are sourced from third-party websites.
            </p>
          </div>
        </div>
        
        <div className="border-t border-gray-200 dark:border-dark-border mt-8 pt-8 text-center text-gray-500 dark:text-gray-400">
          <p>
            &copy; {currentYear} VibeStream - All Rights Reserved
          </p>
          <p className="mt-2 text-sm">
            This website is intended for adults only. You must be at least 18 years old to access this content.
          </p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;