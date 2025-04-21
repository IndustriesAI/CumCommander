import Link from 'next/link';
import { FiGithub, FiTwitter, FiInstagram } from 'react-icons/fi';

const Footer = () => {
  const currentYear = new Date().getFullYear();
  
  return (
    <footer className="bg-white dark:bg-dark-bg border-t border-gray-200 dark:border-dark-border mt-12">
      <div className="container mx-auto px-4 py-8">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          {/* Logo and description */}
          <div className="col-span-1 md:col-span-2">
            <Link href="/" className="flex items-center mb-4">
              <span className="text-xl font-bold text-red-600">VibeStream</span>
            </Link>
            <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">
              VibeStream is your go-to platform for aggregated adult content from across the web. 
              We provide a seamless viewing experience with curated categories and trending videos.
            </p>
            <div className="flex space-x-4">
              <a 
                href="#" 
                className="text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-300"
                target="_blank"
                rel="noopener noreferrer"
                aria-label="GitHub"
              >
                <FiGithub size={20} />
              </a>
              <a 
                href="#" 
                className="text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-300"
                target="_blank"
                rel="noopener noreferrer"
                aria-label="Twitter"
              >
                <FiTwitter size={20} />
              </a>
              <a 
                href="#" 
                className="text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-300"
                target="_blank"
                rel="noopener noreferrer"
                aria-label="Instagram"
              >
                <FiInstagram size={20} />
              </a>
            </div>
          </div>
          
          {/* Quick Links */}
          <div>
            <h3 className="text-sm font-semibold text-gray-900 dark:text-white uppercase tracking-wider mb-4">
              Explore
            </h3>
            <ul className="space-y-2">
              <li>
                <Link 
                  href="/trending" 
                  className="text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-500 text-sm"
                >
                  Trending Videos
                </Link>
              </li>
              <li>
                <Link 
                  href="/newest" 
                  className="text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-500 text-sm"
                >
                  Newest Videos
                </Link>
              </li>
              <li>
                <Link 
                  href="/categories" 
                  className="text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-500 text-sm"
                >
                  Categories
                </Link>
              </li>
              <li>
                <Link 
                  href="/search" 
                  className="text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-500 text-sm"
                >
                  Search
                </Link>
              </li>
            </ul>
          </div>
          
          {/* Legal */}
          <div>
            <h3 className="text-sm font-semibold text-gray-900 dark:text-white uppercase tracking-wider mb-4">
              Legal
            </h3>
            <ul className="space-y-2">
              <li>
                <Link 
                  href="/terms" 
                  className="text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-500 text-sm"
                >
                  Terms of Service
                </Link>
              </li>
              <li>
                <Link 
                  href="/privacy" 
                  className="text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-500 text-sm"
                >
                  Privacy Policy
                </Link>
              </li>
              <li>
                <Link 
                  href="/dmca" 
                  className="text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-500 text-sm"
                >
                  DMCA
                </Link>
              </li>
              <li>
                <Link 
                  href="/2257" 
                  className="text-gray-600 dark:text-gray-400 hover:text-red-600 dark:hover:text-red-500 text-sm"
                >
                  2257 Statement
                </Link>
              </li>
            </ul>
          </div>
        </div>
        
        <div className="mt-8 pt-8 border-t border-gray-200 dark:border-dark-border">
          <p className="text-center text-sm text-gray-500 dark:text-gray-400">
            &copy; {currentYear} VibeStream. All rights reserved.
          </p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;