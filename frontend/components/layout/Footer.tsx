import React from 'react';
import Link from 'next/link';
import { FiYoutube, FiTwitter, FiInstagram, FiGithub } from 'react-icons/fi';

const Footer: React.FC = () => {
  const currentYear = new Date().getFullYear();
  
  return (
    <footer className="bg-white dark:bg-gray-800 border-t border-gray-200 dark:border-gray-700 mt-8">
      <div className="container mx-auto px-4 py-8">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          {/* About */}
          <div>
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
              About VibeStream
            </h3>
            <p className="text-gray-600 dark:text-gray-400 mb-4">
              VibeStream is a video content aggregation platform that brings you 
              the best videos from around the web in one convenient location.
            </p>
            <div className="flex space-x-4">
              <a 
                href="https://twitter.com" 
                target="_blank" 
                rel="noopener noreferrer" 
                className="text-gray-500 hover:text-blue-500 dark:text-gray-400 dark:hover:text-blue-400"
                aria-label="Twitter"
              >
                <FiTwitter size={20} />
              </a>
              <a 
                href="https://instagram.com" 
                target="_blank"
                rel="noopener noreferrer"
                className="text-gray-500 hover:text-pink-500 dark:text-gray-400 dark:hover:text-pink-400"
                aria-label="Instagram"
              >
                <FiInstagram size={20} />
              </a>
              <a 
                href="https://youtube.com" 
                target="_blank"
                rel="noopener noreferrer"
                className="text-gray-500 hover:text-red-500 dark:text-gray-400 dark:hover:text-red-400"
                aria-label="YouTube"
              >
                <FiYoutube size={20} />
              </a>
              <a 
                href="https://github.com" 
                target="_blank"
                rel="noopener noreferrer"
                className="text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-white"
                aria-label="GitHub"
              >
                <FiGithub size={20} />
              </a>
            </div>
          </div>
          
          {/* Quick Links */}
          <div>
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
              Quick Links
            </h3>
            <ul className="space-y-2">
              <li>
                <Link 
                  href="/"
                  className="text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-500"
                >
                  Home
                </Link>
              </li>
              <li>
                <Link 
                  href="/trending"
                  className="text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-500"
                >
                  Trending
                </Link>
              </li>
              <li>
                <Link 
                  href="/newest"
                  className="text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-500"
                >
                  Newest
                </Link>
              </li>
              <li>
                <Link 
                  href="/categories"
                  className="text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-500"
                >
                  Categories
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
                  href="/privacy"
                  className="text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-500"
                >
                  Privacy Policy
                </Link>
              </li>
              <li>
                <Link 
                  href="/terms"
                  className="text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-500"
                >
                  Terms of Service
                </Link>
              </li>
              <li>
                <Link 
                  href="/dmca"
                  className="text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-500"
                >
                  DMCA
                </Link>
              </li>
              <li>
                <Link 
                  href="/contact"
                  className="text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-500"
                >
                  Contact Us
                </Link>
              </li>
            </ul>
          </div>
          
          {/* Newsletter */}
          <div>
            <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
              Stay Updated
            </h3>
            <p className="text-gray-600 dark:text-gray-400 mb-4">
              Subscribe to our newsletter to receive updates on new videos and features.
            </p>
            <form className="flex">
              <input
                type="email"
                placeholder="Your email"
                className="flex-grow px-4 py-2 rounded-l-md border-y border-l dark:bg-gray-700 dark:border-gray-600 focus:outline-none focus:ring-2 focus:ring-red-500 dark:text-white"
                required
              />
              <button
                type="submit"
                className="px-4 py-2 bg-red-600 text-white rounded-r-md hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-red-500 focus:ring-offset-2"
              >
                Subscribe
              </button>
            </form>
          </div>
        </div>
        
        {/* Bottom Bar */}
        <div className="border-t border-gray-200 dark:border-gray-700 mt-8 pt-8 text-center">
          <p className="text-gray-600 dark:text-gray-400">
            &copy; {currentYear} VibeStream. All rights reserved.
          </p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;