import React, { useState, useEffect } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/router';
import { FiSearch, FiMenu, FiX, FiMoon, FiSun, FiUser } from 'react-icons/fi';
import { Category } from '../../services/api';

interface HeaderProps {
  categories?: Category[];
  isDarkMode?: boolean;
  toggleDarkMode?: () => void;
}

const Header: React.FC<HeaderProps> = ({ 
  categories = [], 
  isDarkMode = false,
  toggleDarkMode 
}) => {
  const router = useRouter();
  const [searchQuery, setSearchQuery] = useState('');
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const [isSearchOpen, setIsSearchOpen] = useState(false);
  
  // Close menu when route changes
  useEffect(() => {
    const handleRouteChange = () => {
      setIsMenuOpen(false);
      setIsSearchOpen(false);
    };
    
    router.events.on('routeChangeStart', handleRouteChange);
    
    return () => {
      router.events.off('routeChangeStart', handleRouteChange);
    };
  }, [router]);
  
  // Handle search form submission
  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      router.push(`/search?q=${encodeURIComponent(searchQuery.trim())}`);
      setSearchQuery('');
      setIsSearchOpen(false);
    }
  };
  
  return (
    <header className="bg-white dark:bg-dark-card shadow-sm sticky top-0 z-30">
      {/* Top Navigation Bar */}
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <div className="flex-shrink-0">
            <Link href="/" className="flex items-center">
              <span className="text-2xl font-bold text-red-600 dark:text-red-500">
                VibeStream
              </span>
            </Link>
          </div>
          
          {/* Desktop Navigation */}
          <nav className="hidden md:flex space-x-6 text-gray-700 dark:text-gray-300">
            <Link 
              href="/" 
              className={`hover:text-red-600 dark:hover:text-red-400 font-medium ${
                router.pathname === '/' ? 'text-red-600 dark:text-red-400' : ''
              }`}
            >
              Home
            </Link>
            <Link 
              href="/trending" 
              className={`hover:text-red-600 dark:hover:text-red-400 font-medium ${
                router.pathname === '/trending' ? 'text-red-600 dark:text-red-400' : ''
              }`}
            >
              Trending
            </Link>
            <Link 
              href="/newest" 
              className={`hover:text-red-600 dark:hover:text-red-400 font-medium ${
                router.pathname === '/newest' ? 'text-red-600 dark:text-red-400' : ''
              }`}
            >
              Newest
            </Link>
            <Link 
              href="/categories" 
              className={`hover:text-red-600 dark:hover:text-red-400 font-medium ${
                router.pathname.startsWith('/categories') ? 'text-red-600 dark:text-red-400' : ''
              }`}
            >
              Categories
            </Link>
          </nav>
          
          {/* Right Side Actions */}
          <div className="flex items-center space-x-3">
            {/* Desktop Search Button */}
            <button 
              onClick={() => setIsSearchOpen(!isSearchOpen)} 
              className="p-2 text-gray-600 dark:text-gray-300 hover:text-red-600 dark:hover:text-red-400 hidden md:flex"
              aria-label="Search"
            >
              <FiSearch size={20} />
            </button>
            
            {/* Dark Mode Toggle */}
            {toggleDarkMode && (
              <button 
                onClick={toggleDarkMode} 
                className="p-2 text-gray-600 dark:text-gray-300 hover:text-red-600 dark:hover:text-red-400"
                aria-label={isDarkMode ? 'Switch to light mode' : 'Switch to dark mode'}
              >
                {isDarkMode ? <FiSun size={20} /> : <FiMoon size={20} />}
              </button>
            )}
            
            {/* User Menu (placeholder) */}
            <Link 
              href="/login" 
              className="p-2 text-gray-600 dark:text-gray-300 hover:text-red-600 dark:hover:text-red-400"
              aria-label="User account"
            >
              <FiUser size={20} />
            </Link>
            
            {/* Mobile Menu Button */}
            <button 
              onClick={() => setIsMenuOpen(!isMenuOpen)}
              className="p-2 text-gray-600 dark:text-gray-300 hover:text-red-600 dark:hover:text-red-400 md:hidden"
              aria-label={isMenuOpen ? 'Close menu' : 'Open menu'}
            >
              {isMenuOpen ? <FiX size={24} /> : <FiMenu size={24} />}
            </button>
          </div>
        </div>
      </div>
      
      {/* Mobile Navigation Menu */}
      {isMenuOpen && (
        <div className="md:hidden bg-white dark:bg-dark-card shadow-md">
          <div className="container mx-auto px-4 py-3">
            <nav className="flex flex-col space-y-3 text-gray-700 dark:text-gray-300">
              <Link 
                href="/" 
                className={`py-2 hover:text-red-600 dark:hover:text-red-400 font-medium ${
                  router.pathname === '/' ? 'text-red-600 dark:text-red-400' : ''
                }`}
              >
                Home
              </Link>
              <Link 
                href="/trending" 
                className={`py-2 hover:text-red-600 dark:hover:text-red-400 font-medium ${
                  router.pathname === '/trending' ? 'text-red-600 dark:text-red-400' : ''
                }`}
              >
                Trending
              </Link>
              <Link 
                href="/newest" 
                className={`py-2 hover:text-red-600 dark:hover:text-red-400 font-medium ${
                  router.pathname === '/newest' ? 'text-red-600 dark:text-red-400' : ''
                }`}
              >
                Newest
              </Link>
              <Link 
                href="/categories" 
                className={`py-2 hover:text-red-600 dark:hover:text-red-400 font-medium ${
                  router.pathname.startsWith('/categories') ? 'text-red-600 dark:text-red-400' : ''
                }`}
              >
                Categories
              </Link>
              
              {/* Mobile Search Button */}
              <button 
                onClick={() => {
                  setIsSearchOpen(!isSearchOpen);
                  setIsMenuOpen(false);
                }} 
                className="flex items-center py-2 text-gray-600 dark:text-gray-300"
              >
                <FiSearch size={18} className="mr-2" />
                <span>Search</span>
              </button>
              
              {/* Categories Dropdown on Mobile */}
              {categories.length > 0 && (
                <div className="py-2 border-t border-gray-100 dark:border-dark-border mt-2">
                  <h3 className="text-sm font-semibold text-gray-400 dark:text-gray-500 uppercase mb-2">
                    Popular Categories
                  </h3>
                  <div className="grid grid-cols-2 gap-2">
                    {categories.slice(0, 6).map((category) => (
                      <Link 
                        key={category.id}
                        href={`/categories/${category.slug}`}
                        className="py-1 text-sm hover:text-red-600 dark:hover:text-red-400"
                      >
                        {category.name}
                      </Link>
                    ))}
                  </div>
                </div>
              )}
            </nav>
          </div>
        </div>
      )}
      
      {/* Search Bar */}
      {isSearchOpen && (
        <div className="border-t border-gray-100 dark:border-dark-border bg-white dark:bg-dark-card shadow-md">
          <div className="container mx-auto px-4 py-3">
            <form onSubmit={handleSearch} className="flex items-center">
              <input
                type="text"
                placeholder="Search videos..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="flex-1 py-2 px-4 bg-gray-100 dark:bg-dark-border text-gray-800 dark:text-white rounded-l-md focus:outline-none"
              />
              <button
                type="submit"
                className="px-4 py-2 bg-red-600 text-white rounded-r-md hover:bg-red-700 focus:outline-none"
              >
                <FiSearch size={20} />
              </button>
            </form>
          </div>
        </div>
      )}
      
      {/* Categories Bar (Desktop) */}
      {categories.length > 0 && (
        <div className="hidden md:block border-t border-gray-100 dark:border-dark-border overflow-x-auto">
          <div className="container mx-auto px-4">
            <div className="flex items-center space-x-6 py-2 text-sm text-gray-600 dark:text-gray-400 whitespace-nowrap">
              {categories.map((category) => (
                <Link 
                  key={category.id}
                  href={`/categories/${category.slug}`}
                  className={`hover:text-red-600 dark:hover:text-red-400 py-1 ${
                    router.asPath === `/categories/${category.slug}` 
                      ? 'text-red-600 dark:text-red-400 font-medium' 
                      : ''
                  }`}
                >
                  {category.name}
                </Link>
              ))}
            </div>
          </div>
        </div>
      )}
    </header>
  );
};

export default Header;