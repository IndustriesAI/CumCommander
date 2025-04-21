import React from 'react';
import Link from 'next/link';
import { FiGithub, FiTwitter, FiInstagram, FiMail } from 'react-icons/fi';

const Footer: React.FC = () => {
  const currentYear = new Date().getFullYear();
  
  return (
    <footer className="bg-white dark:bg-dark-card border-t border-gray-200 dark:border-dark-border">
      <div className="container mx-auto px-4 py-8">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          {/* Logo and Description */}
          <div className="col-span-1 md:col-span-1">
            <Link href="/" className="inline-block">
              <span className="text-xl font-bold text-red-600 dark:text-red-500">VibeStream</span>
            </Link>
            <p className="mt-2 text-sm text-gray-600 dark:text-gray-400">
              Discover and enjoy premium video content from around the world.
            </p>
            <div className="mt-4 flex space-x-4">
              <a 
                href="#" 
                className="text-gray-500 hover:text-red-600 dark:text-gray-400 dark:hover:text-red-400"
                aria-label="GitHub"
              >
                <FiGithub size={20} />
              </a>
              <a 
                href="#" 
                className="text-gray-500 hover:text-red-600 dark:text-gray-400 dark:hover:text-red-400"
                aria-label="Twitter"
              >
                <FiTwitter size={20} />
              </a>
              <a 
                href="#" 
                className="text-gray-500 hover:text-red-600 dark:text-gray-400 dark:hover:text-red-400"
                aria-label="Instagram"
              >
                <FiInstagram size={20} />
              </a>
              <a 
                href="mailto:info@vibestream.com" 
                className="text-gray-500 hover:text-red-600 dark:text-gray-400 dark:hover:text-red-400"
                aria-label="Email"
              >
                <FiMail size={20} />
              </a>
            </div>
          </div>
          
          {/* Navigation Links */}
          <div>
            <h3 className="text-sm font-semibold text-gray-900 dark:text-white uppercase tracking-wider mb-4">
              Navigation
            </h3>
            <ul className="space-y-2">
              <li>
                <Link 
                  href="/"
                  className="text-gray-600 hover:text-red-600 dark:text-gray-400 dark:hover:text-red-400"
                >
                  Home
                </Link>
              </li>
              <li>
                <Link 
                  href="/trending"
                  className="text-gray-600 hover:text-red-600 dark:text-gray-400 dark:hover:text-red-400"
                >
                  Trending
                </Link>
              </li>
              <li>
                <Link 
                  href="/newest"
                  className="text-gray-600 hover:text-red-600 dark:text-gray-400 dark:hover:text-red-400"
                >
                  Newest
                </Link>
              </li>
              <li>
                <Link 
                  href="/categories"
                  className="text-gray-600 hover:text-red-600 dark:text-gray-400 dark:hover:text-red-400"
                >
                  Categories
                </Link>
              </li>
            </ul>
          </div>
          
          {/* Support Links */}
          <div>
            <h3 className="text-sm font-semibold text-gray-900 dark:text-white uppercase tracking-wider mb-4">
              Support
            </h3>
            <ul className="space-y-2">
              <li>
                <Link 
                  href="/help"
                  className="text-gray-600 hover:text-red-600 dark:text-gray-400 dark:hover:text-red-400"
                >
                  Help Center
                </Link>
              </li>
              <li>
                <Link 
                  href="/contact"
                  className="text-gray-600 hover:text-red-600 dark:text-gray-400 dark:hover:text-red-400"
                >
                  Contact Us
                </Link>
              </li>
              <li>
                <Link 
                  href="/dmca"
                  className="text-gray-600 hover:text-red-600 dark:text-gray-400 dark:hover:text-red-400"
                >
                  DMCA
                </Link>
              </li>
              <li>
                <Link 
                  href="/report"
                  className="text-gray-600 hover:text-red-600 dark:text-gray-400 dark:hover:text-red-400"
                >
                  Report Content
                </Link>
              </li>
            </ul>
          </div>
          
          {/* Legal Links */}
          <div>
            <h3 className="text-sm font-semibold text-gray-900 dark:text-white uppercase tracking-wider mb-4">
              Legal
            </h3>
            <ul className="space-y-2">
              <li>
                <Link 
                  href="/terms"
                  className="text-gray-600 hover:text-red-600 dark:text-gray-400 dark:hover:text-red-400"
                >
                  Terms of Service
                </Link>
              </li>
              <li>
                <Link 
                  href="/privacy"
                  className="text-gray-600 hover:text-red-600 dark:text-gray-400 dark:hover:text-red-400"
                >
                  Privacy Policy
                </Link>
              </li>
              <li>
                <Link 
                  href="/cookies"
                  className="text-gray-600 hover:text-red-600 dark:text-gray-400 dark:hover:text-red-400"
                >
                  Cookie Policy
                </Link>
              </li>
              <li>
                <Link 
                  href="/compliance"
                  className="text-gray-600 hover:text-red-600 dark:text-gray-400 dark:hover:text-red-400"
                >
                  Compliance
                </Link>
              </li>
            </ul>
          </div>
        </div>
        
        {/* Bottom Bar */}
        <div className="mt-8 pt-6 border-t border-gray-200 dark:border-dark-border flex flex-col md:flex-row justify-between items-center">
          <p className="text-sm text-gray-500 dark:text-gray-400">
            &copy; {currentYear} VibeStream. All rights reserved.
          </p>
          <p className="mt-2 md:mt-0 text-xs text-gray-500 dark:text-gray-400">
            All models appearing on this website are 18 years or older.
            <br />
            <Link 
              href="/2257" 
              className="hover:underline hover:text-red-600 dark:hover:text-red-400"
            >
              18 U.S.C. 2257 Record-Keeping Requirements Compliance Statement
            </Link>
          </p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;