import Link from 'next/link';
import { FaTwitter, FaFacebook, FaInstagram, FaYoutube } from 'react-icons/fa';
import { motion } from 'framer-motion';

const Footer: React.FC = () => {
  const currentYear = new Date().getFullYear();
  
  return (
    <footer className="bg-gray-900 py-12 mt-12">
      <div className="container mx-auto px-4">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          {/* Brand */}
          <div>
            <Link href="/" legacyBehavior>
              <a className="inline-block mb-4">
                <span className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-purple-500">
                  VibeStream
                </span>
              </a>
            </Link>
            <p className="text-gray-400 mb-4">
              Discover and enjoy the best video content all in one place. VibeStream brings you trending and curated videos from around the web.
            </p>
            <div className="flex space-x-4">
              <motion.a 
                href="https://twitter.com" 
                target="_blank" 
                rel="noopener noreferrer"
                className="text-gray-400 hover:text-blue-400 transition-colors"
                whileHover={{ scale: 1.2 }}
                whileTap={{ scale: 0.9 }}
              >
                <FaTwitter size={20} />
              </motion.a>
              <motion.a 
                href="https://facebook.com" 
                target="_blank" 
                rel="noopener noreferrer"
                className="text-gray-400 hover:text-blue-400 transition-colors"
                whileHover={{ scale: 1.2 }}
                whileTap={{ scale: 0.9 }}
              >
                <FaFacebook size={20} />
              </motion.a>
              <motion.a 
                href="https://instagram.com" 
                target="_blank" 
                rel="noopener noreferrer"
                className="text-gray-400 hover:text-blue-400 transition-colors"
                whileHover={{ scale: 1.2 }}
                whileTap={{ scale: 0.9 }}
              >
                <FaInstagram size={20} />
              </motion.a>
              <motion.a 
                href="https://youtube.com" 
                target="_blank" 
                rel="noopener noreferrer"
                className="text-gray-400 hover:text-blue-400 transition-colors"
                whileHover={{ scale: 1.2 }}
                whileTap={{ scale: 0.9 }}
              >
                <FaYoutube size={20} />
              </motion.a>
            </div>
          </div>
          
          {/* Quick Links */}
          <div>
            <h3 className="text-lg font-semibold mb-4">Quick Links</h3>
            <ul className="space-y-2">
              <li>
                <Link href="/" legacyBehavior>
                  <a className="text-gray-400 hover:text-blue-400 transition-colors">Home</a>
                </Link>
              </li>
              <li>
                <Link href="/trending" legacyBehavior>
                  <a className="text-gray-400 hover:text-blue-400 transition-colors">Trending</a>
                </Link>
              </li>
              <li>
                <Link href="/categories" legacyBehavior>
                  <a className="text-gray-400 hover:text-blue-400 transition-colors">Categories</a>
                </Link>
              </li>
              <li>
                <Link href="/featured" legacyBehavior>
                  <a className="text-gray-400 hover:text-blue-400 transition-colors">Featured</a>
                </Link>
              </li>
            </ul>
          </div>
          
          {/* Categories */}
          <div>
            <h3 className="text-lg font-semibold mb-4">Categories</h3>
            <ul className="space-y-2">
              <li>
                <Link href="/categories/trending" legacyBehavior>
                  <a className="text-gray-400 hover:text-blue-400 transition-colors">Trending</a>
                </Link>
              </li>
              <li>
                <Link href="/categories/featured" legacyBehavior>
                  <a className="text-gray-400 hover:text-blue-400 transition-colors">Featured</a>
                </Link>
              </li>
              <li>
                <Link href="/categories/popular" legacyBehavior>
                  <a className="text-gray-400 hover:text-blue-400 transition-colors">Popular</a>
                </Link>
              </li>
              <li>
                <Link href="/categories/new" legacyBehavior>
                  <a className="text-gray-400 hover:text-blue-400 transition-colors">New Releases</a>
                </Link>
              </li>
            </ul>
          </div>
          
          {/* Legal */}
          <div>
            <h3 className="text-lg font-semibold mb-4">Legal</h3>
            <ul className="space-y-2">
              <li>
                <Link href="/terms" legacyBehavior>
                  <a className="text-gray-400 hover:text-blue-400 transition-colors">Terms of Service</a>
                </Link>
              </li>
              <li>
                <Link href="/privacy" legacyBehavior>
                  <a className="text-gray-400 hover:text-blue-400 transition-colors">Privacy Policy</a>
                </Link>
              </li>
              <li>
                <Link href="/cookies" legacyBehavior>
                  <a className="text-gray-400 hover:text-blue-400 transition-colors">Cookie Policy</a>
                </Link>
              </li>
              <li>
                <Link href="/dmca" legacyBehavior>
                  <a className="text-gray-400 hover:text-blue-400 transition-colors">DMCA</a>
                </Link>
              </li>
            </ul>
          </div>
        </div>
        
        <div className="border-t border-gray-800 mt-12 pt-8 text-center text-gray-400">
          <p>&copy; {currentYear} VibeStream. All rights reserved.</p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;