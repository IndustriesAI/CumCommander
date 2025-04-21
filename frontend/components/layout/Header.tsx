import React, { useState, useEffect } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/router';
import { FiSearch, FiMenu, FiX, FiMoon, FiSun, FiUser } from 'react-icons/fi';
import { categoriesApi, type Category } from '../../services/api';

interface HeaderProps {}

const Header: React.FC<HeaderProps> = () => {
  const router = useRouter();
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const [isSearchOpen, setIsSearchOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [isDarkMode, setIsDarkMode] = useState(false);
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);

  // Fetch categories for the navigation
  useEffect(() => {
    const fetchCategories = async () => {
      try {
        const data = await categoriesApi.getCategories();
        setCategories(data);
        setLoading(false);
      } catch (error) {
        console.error('Error fetching categories:', error);
        setLoading(false);
      }
    };
    
    fetchCategories();
  }, []);

  // Toggle dark mode
  useEffect(() => {
    // Check local storage or system preference for dark mode
    const darkModePreference = localStorage.getItem('darkMode') === 'true' || 
      (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
    
    setIsDarkMode(darkModePreference);
    
    if (darkModePreference) {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  }, []);

  const toggleDarkMode = () => {
    const newMode = !isDarkMode;
    setIsDarkMode(newMode);
    
    if (newMode) {
      document.documentElement.classList.add('dark');
      localStorage.setItem('darkMode', 'true');
    } else {
      document.documentElement.classList.remove('dark');
      localStorage.setItem('darkMode', 'false');
    }
  };

  // Handle search form submission
  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      router.push(`/search?q=${encodeURIComponent(searchQuery)}`);
      setIsSearchOpen(false);
      setSearchQuery('');
    }
  };

  // Close menu when navigating to a new page
  useEffect(() => {
    const handleRouteChange = () => {
      setIsMenuOpen(false);
      setIsSearchOpen(false);
    };

    router.events.on('routeChangeStart', handleRouteChange);
    return () => {
      router.events.off('routeChangeStart', handleRouteChange);
    };
  }, [router.events]);

  return (
    <header className="bg-white dark:bg-dark-card shadow-sm border-b border-gray-200 dark:border-dark-border sticky top-0 z-30">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link href="/" className="flex items-center">
            <span className="text-xl font-bold text-red-600 dark:text-red-500">
              VibeStream
            </span>
          </Link>
          
          {/* Desktop Navigation */}
          <nav className="hidden md:flex items-center space-x-6">
            <Link 
              href="/"
              className={`text-gray-700 dark:text-gray-300 hover:text-red-600 dark:hover:text-red-400 ${
                router.pathname === '/' ? 'font-medium text-red-600 dark:text-red-400' : ''
              }`}
            >
              Home
            </Link>
            <Link 
              href="/trending"
              className={`text-gray-700 dark:text-gray-300 hover:text-red-600 dark:hover:text-red-400 ${
                router.pathname === '/trending' ? 'font-medium text-red-600 dark:text-red-400' : ''
              }`}
            >
              Trending
            </Link>
            <Link 
              href="/newest"
              className={`text-gray-700 dark:text-gray-300 hover:text-red-600 dark:hover:text-red-400 ${
                router.pathname === '/newest' ? 'font-medium text-red-600 dark:text-red-400' : ''
              }`}
            >
              Newest
            </Link>
            <Link 
              href="/categories"
              className={`text-gray-700 dark:text-gray-300 hover:text-red-600 dark:hover:text-red-400 ${
                router.pathname === '/categories' || router.pathname.startsWith('/categories/')
                ? 'font-medium text-red-600 dark:text-red-400' : ''
              }`}
            >
              Categories
            </Link>
          </nav>
          
          {/* Right Side - Search, User, Dark Mode Toggle */}
          <div className="flex items-center space-x-4">
            {/* Search Toggle */}
            <button
              onClick={() => setIsSearchOpen(!isSearchOpen)}
              className="p-2 rounded-full text-gray-500 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-dark-border"
              aria-label="Search"
            >
              <FiSearch size={20} />
            </button>
            
            {/* Dark Mode Toggle */}
            <button
              onClick={toggleDarkMode}
              className="p-2 rounded-full text-gray-500 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-dark-border"
              aria-label={isDarkMode ? 'Switch to light mode' : 'Switch to dark mode'}
            >
              {isDarkMode ? <FiSun size={20} /> : <FiMoon size={20} />}
            </button>
            
            {/* User Menu - Not implemented yet */}
            <button
              className="p-2 rounded-full text-gray-500 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-dark-border md:block hidden"
              aria-label="User menu"
            >
              <FiUser size={20} />
            </button>
            
            {/* Mobile Menu Toggle */}
            <button
              onClick={() => setIsMenuOpen(!isMenuOpen)}
              className="p-2 rounded-full text-gray-500 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-dark-border md:hidden block"
              aria-label={isMenuOpen ? 'Close menu' : 'Open menu'}
            >
              {isMenuOpen ? <FiX size={20} /> : <FiMenu size={20} />}
            </button>
          </div>
        </div>
        
        {/* Search Dropdown */}
        {isSearchOpen && (
          <div className="absolute left-0 right-0 bg-white dark:bg-dark-card shadow-lg border-t border-gray-200 dark:border-dark-border p-4 z-40">
            <form onSubmit={handleSearch} className="flex max-w-xl mx-auto">
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search videos..."
                className="flex-grow px-4 py-2 border border-gray-300 dark:border-dark-border rounded-l-md focus:outline-none focus:ring-2 focus:ring-red-500 dark:focus:ring-red-600 dark:bg-dark-bg"
              />
              <button
                type="submit"
                className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-r-md"
              >
                <FiSearch size={20} />
              </button>
            </form>
          </div>
        )}
        
        {/* Mobile Menu */}
        {isMenuOpen && (
          <div className="absolute left-0 right-0 bg-white dark:bg-dark-card shadow-lg border-t border-gray-200 dark:border-dark-border p-4 md:hidden z-40">
            <nav className="flex flex-col space-y-4">
              <Link 
                href="/"
                className={`text-gray-700 dark:text-gray-300 hover:text-red-600 dark:hover:text-red-400 ${
                  router.pathname === '/' ? 'font-medium text-red-600 dark:text-red-400' : ''
                }`}
              >
                Home
              </Link>
              <Link 
                href="/trending"
                className={`text-gray-700 dark:text-gray-300 hover:text-red-600 dark:hover:text-red-400 ${
                  router.pathname === '/trending' ? 'font-medium text-red-600 dark:text-red-400' : ''
                }`}
              >
                Trending
              </Link>
              <Link 
                href="/newest"
                className={`text-gray-700 dark:text-gray-300 hover:text-red-600 dark:hover:text-red-400 ${
                  router.pathname === '/newest' ? 'font-medium text-red-600 dark:text-red-400' : ''
                }`}
              >
                Newest
              </Link>
              <Link 
                href="/categories"
                className={`text-gray-700 dark:text-gray-300 hover:text-red-600 dark:hover:text-red-400 ${
                  router.pathname === '/categories' || router.pathname.startsWith('/categories/') 
                  ? 'font-medium text-red-600 dark:text-red-400' : ''
                }`}
              >
                Categories
              </Link>
              
              {/* Top Categories for Mobile */}
              {categories.slice(0, 5).map((category) => (
                <Link 
                  key={category.id}
                  href={`/categories/${category.slug}`}
                  className="text-gray-700 dark:text-gray-300 hover:text-red-600 dark:hover:text-red-400 capitalize pl-4"
                >
                  {category.name}
                </Link>
              ))}
            </nav>
          </div>
        )}
      </div>
    </header>
  );
};

export default Header;