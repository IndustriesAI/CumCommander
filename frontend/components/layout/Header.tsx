import React, { useState, useEffect, useRef } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/router';
import { FiSearch, FiMenu, FiMoon, FiSun, FiX } from 'react-icons/fi';
import { Category } from '../../services/api';

interface HeaderProps {
  categories: Category[];
  isDarkMode: boolean;
  toggleDarkMode: () => void;
}

const Header: React.FC<HeaderProps> = ({
  categories,
  isDarkMode,
  toggleDarkMode,
}) => {
  const router = useRouter();
  const [searchQuery, setSearchQuery] = useState('');
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const [isCategoriesOpen, setIsCategoriesOpen] = useState(false);
  const categoriesRef = useRef<HTMLDivElement>(null);
  
  // Close the categories dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (categoriesRef.current && !categoriesRef.current.contains(event.target as Node)) {
        setIsCategoriesOpen(false);
      }
    };
    
    document.addEventListener('mousedown', handleClickOutside);
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, []);
  
  // Handle search form submission
  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      router.push(`/search?q=${encodeURIComponent(searchQuery.trim())}`);
      setSearchQuery('');
      setIsMobileMenuOpen(false);
    }
  };
  
  // Toggle mobile menu
  const toggleMobileMenu = () => {
    setIsMobileMenuOpen(!isMobileMenuOpen);
    // Close categories dropdown when opening/closing mobile menu
    setIsCategoriesOpen(false);
  };
  
  // Toggle categories dropdown
  const toggleCategories = () => {
    setIsCategoriesOpen(!isCategoriesOpen);
  };
  
  return (
    <header className="bg-white dark:bg-gray-800 shadow-md sticky top-0 z-30">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <div className="flex-shrink-0">
            <Link href="/" className="flex items-center">
              <img
                src="/logo.svg"
                alt="VibeStream Logo"
                className="h-8 w-auto"
              />
              <span className="ml-2 text-xl font-bold text-red-600 dark:text-red-500">
                VibeStream
              </span>
            </Link>
          </div>
          
          {/* Desktop Navigation */}
          <nav className="hidden md:flex items-center space-x-4">
            <Link 
              href="/"
              className={`px-3 py-2 rounded-md font-medium ${
                router.pathname === '/' 
                  ? 'text-red-600 dark:text-red-500' 
                  : 'text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
              }`}
            >
              Home
            </Link>
            
            <Link 
              href="/trending"
              className={`px-3 py-2 rounded-md font-medium ${
                router.pathname === '/trending' 
                  ? 'text-red-600 dark:text-red-500' 
                  : 'text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
              }`}
            >
              Trending
            </Link>
            
            <Link 
              href="/newest"
              className={`px-3 py-2 rounded-md font-medium ${
                router.pathname === '/newest' 
                  ? 'text-red-600 dark:text-red-500' 
                  : 'text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
              }`}
            >
              Newest
            </Link>
            
            {/* Categories dropdown */}
            <div className="relative" ref={categoriesRef}>
              <button
                onClick={toggleCategories}
                className={`px-3 py-2 rounded-md font-medium ${
                  router.pathname.startsWith('/categories') 
                    ? 'text-red-600 dark:text-red-500' 
                    : 'text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
                }`}
              >
                Categories
              </button>
              
              {isCategoriesOpen && (
                <div className="absolute mt-2 w-48 rounded-md shadow-lg bg-white dark:bg-gray-800 ring-1 ring-black ring-opacity-5 z-50">
                  <div className="py-1">
                    <Link
                      href="/categories"
                      className="block px-4 py-2 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700"
                      onClick={() => setIsCategoriesOpen(false)}
                    >
                      All Categories
                    </Link>
                    
                    <div className="border-t border-gray-200 dark:border-gray-700 my-1"></div>
                    
                    {categories.slice(0, 6).map((category) => (
                      <Link
                        key={category.id}
                        href={`/categories/${category.slug}`}
                        className="block px-4 py-2 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700"
                        onClick={() => setIsCategoriesOpen(false)}
                      >
                        {category.name}
                      </Link>
                    ))}
                    
                    {categories.length > 6 && (
                      <Link
                        href="/categories"
                        className="block px-4 py-2 text-sm text-gray-500 dark:text-gray-400 italic hover:bg-gray-100 dark:hover:bg-gray-700"
                        onClick={() => setIsCategoriesOpen(false)}
                      >
                        View All...
                      </Link>
                    )}
                  </div>
                </div>
              )}
            </div>
          </nav>
          
          {/* Search and Dark Mode Toggle */}
          <div className="hidden md:flex items-center space-x-4">
            {/* Search Form */}
            <form onSubmit={handleSearch} className="relative">
              <input
                type="text"
                placeholder="Search..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-48 pl-10 pr-4 py-2 rounded-md border dark:bg-gray-700 dark:border-gray-600 focus:outline-none focus:ring-2 focus:ring-red-500 dark:text-white"
              />
              <FiSearch className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" />
            </form>
            
            {/* Dark Mode Toggle */}
            <button
              onClick={toggleDarkMode}
              className="p-2 rounded-full text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700"
              aria-label="Toggle dark mode"
            >
              {isDarkMode ? <FiSun size={20} /> : <FiMoon size={20} />}
            </button>
          </div>
          
          {/* Mobile Menu Button */}
          <div className="flex md:hidden items-center space-x-2">
            <button
              onClick={toggleDarkMode}
              className="p-2 rounded-full text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700"
              aria-label="Toggle dark mode"
            >
              {isDarkMode ? <FiSun size={20} /> : <FiMoon size={20} />}
            </button>
            
            <button
              onClick={toggleMobileMenu}
              className="p-2 rounded-md text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700"
              aria-label="Toggle mobile menu"
            >
              {isMobileMenuOpen ? <FiX size={24} /> : <FiMenu size={24} />}
            </button>
          </div>
        </div>
      </div>
      
      {/* Mobile Menu */}
      {isMobileMenuOpen && (
        <div className="md:hidden bg-white dark:bg-gray-800 shadow-md">
          <div className="px-4 pt-2 pb-4 space-y-3">
            {/* Mobile Search Form */}
            <form onSubmit={handleSearch} className="relative mb-4">
              <input
                type="text"
                placeholder="Search..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full pl-10 pr-4 py-2 rounded-md border dark:bg-gray-700 dark:border-gray-600 focus:outline-none focus:ring-2 focus:ring-red-500 dark:text-white"
              />
              <FiSearch className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" />
            </form>
            
            <Link 
              href="/"
              className={`block px-3 py-2 rounded-md font-medium ${
                router.pathname === '/' 
                  ? 'text-red-600 dark:text-red-500' 
                  : 'text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
              }`}
              onClick={toggleMobileMenu}
            >
              Home
            </Link>
            
            <Link 
              href="/trending"
              className={`block px-3 py-2 rounded-md font-medium ${
                router.pathname === '/trending' 
                  ? 'text-red-600 dark:text-red-500' 
                  : 'text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
              }`}
              onClick={toggleMobileMenu}
            >
              Trending
            </Link>
            
            <Link 
              href="/newest"
              className={`block px-3 py-2 rounded-md font-medium ${
                router.pathname === '/newest' 
                  ? 'text-red-600 dark:text-red-500' 
                  : 'text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
              }`}
              onClick={toggleMobileMenu}
            >
              Newest
            </Link>
            
            <Link 
              href="/categories"
              className={`block px-3 py-2 rounded-md font-medium ${
                router.pathname.startsWith('/categories') 
                  ? 'text-red-600 dark:text-red-500' 
                  : 'text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700'
              }`}
              onClick={toggleMobileMenu}
            >
              All Categories
            </Link>
            
            {/* Top Categories */}
            <div className="mt-2 pt-2 border-t border-gray-200 dark:border-gray-700">
              <h3 className="px-3 py-1 text-sm font-semibold text-gray-500 dark:text-gray-400">
                Popular Categories
              </h3>
              
              <div className="grid grid-cols-2 gap-1 mt-1">
                {categories.slice(0, 6).map((category) => (
                  <Link
                    key={category.id}
                    href={`/categories/${category.slug}`}
                    className="px-3 py-1.5 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 rounded"
                    onClick={toggleMobileMenu}
                  >
                    {category.name}
                  </Link>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </header>
  );
};

export default Header;