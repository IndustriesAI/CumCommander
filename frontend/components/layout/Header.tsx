import { useState, useEffect } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/router';
import { motion, AnimatePresence } from 'framer-motion';
import { FaSearch, FaUser, FaBars, FaTimes } from 'react-icons/fa';

const Header: React.FC = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [isScrolled, setIsScrolled] = useState(false);
  const router = useRouter();
  
  // Handle search submission
  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      router.push(`/search?q=${encodeURIComponent(searchQuery.trim())}`);
      setSearchQuery('');
      setMobileMenuOpen(false);
    }
  };
  
  // Handle scroll events for header styling
  useEffect(() => {
    const handleScroll = () => {
      setIsScrolled(window.scrollY > 10);
    };
    
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);
  
  return (
    <header 
      className={`sticky top-0 z-50 w-full ${
        isScrolled 
          ? 'bg-gray-900 shadow-lg' 
          : 'bg-gradient-to-b from-gray-900 to-transparent'
      } transition-all duration-300`}
    >
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link href="/" legacyBehavior>
            <motion.a
              className="flex items-center"
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              <span className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-purple-500">
                VibeStream
              </span>
            </motion.a>
          </Link>
          
          {/* Desktop Navigation */}
          <nav className="hidden md:flex items-center space-x-6">
            <Link href="/" legacyBehavior>
              <a className={`hover:text-blue-400 transition-colors ${
                router.pathname === '/' ? 'text-blue-400' : ''
              }`}>
                Home
              </a>
            </Link>
            <Link href="/trending" legacyBehavior>
              <a className={`hover:text-blue-400 transition-colors ${
                router.pathname === '/trending' ? 'text-blue-400' : ''
              }`}>
                Trending
              </a>
            </Link>
            <Link href="/categories" legacyBehavior>
              <a className={`hover:text-blue-400 transition-colors ${
                router.pathname === '/categories' ? 'text-blue-400' : ''
              }`}>
                Categories
              </a>
            </Link>
          </nav>
          
          {/* Desktop Search & User */}
          <div className="hidden md:flex items-center space-x-4">
            <form onSubmit={handleSearch} className="relative">
              <input
                type="text"
                placeholder="Search videos..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="bg-gray-800 rounded-full py-2 pl-10 pr-4 w-40 lg:w-64 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:bg-gray-700 transition-all"
              />
              <FaSearch className="absolute left-3 top-2.5 text-gray-400" />
            </form>
            
            <Link href="/login" legacyBehavior>
              <motion.a
                className="flex items-center justify-center rounded-full bg-gray-800 hover:bg-gray-700 w-9 h-9 transition-colors"
                whileHover={{ scale: 1.1 }}
                whileTap={{ scale: 0.9 }}
              >
                <FaUser />
              </motion.a>
            </Link>
          </div>
          
          {/* Mobile menu button */}
          <div className="flex md:hidden">
            <button
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="p-2 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {mobileMenuOpen ? <FaTimes size={24} /> : <FaBars size={24} />}
            </button>
          </div>
        </div>
      </div>
      
      {/* Mobile menu */}
      <AnimatePresence>
        {mobileMenuOpen && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="md:hidden bg-gray-900"
          >
            <div className="container mx-auto px-4 py-4">
              <form onSubmit={handleSearch} className="relative mb-4">
                <input
                  type="text"
                  placeholder="Search videos..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="bg-gray-800 rounded-full py-2 pl-10 pr-4 w-full focus:outline-none focus:ring-2 focus:ring-blue-500 focus:bg-gray-700 transition-all"
                />
                <FaSearch className="absolute left-3 top-2.5 text-gray-400" />
              </form>
              
              <nav className="flex flex-col space-y-4 pb-4">
                <Link href="/" legacyBehavior>
                  <a 
                    className={`hover:text-blue-400 transition-colors ${
                      router.pathname === '/' ? 'text-blue-400' : ''
                    }`}
                    onClick={() => setMobileMenuOpen(false)}
                  >
                    Home
                  </a>
                </Link>
                <Link href="/trending" legacyBehavior>
                  <a 
                    className={`hover:text-blue-400 transition-colors ${
                      router.pathname === '/trending' ? 'text-blue-400' : ''
                    }`}
                    onClick={() => setMobileMenuOpen(false)}
                  >
                    Trending
                  </a>
                </Link>
                <Link href="/categories" legacyBehavior>
                  <a 
                    className={`hover:text-blue-400 transition-colors ${
                      router.pathname === '/categories' ? 'text-blue-400' : ''
                    }`}
                    onClick={() => setMobileMenuOpen(false)}
                  >
                    Categories
                  </a>
                </Link>
                <Link href="/login" legacyBehavior>
                  <a 
                    className="hover:text-blue-400 transition-colors"
                    onClick={() => setMobileMenuOpen(false)}
                  >
                    Login / Register
                  </a>
                </Link>
              </nav>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </header>
  );
};

export default Header;