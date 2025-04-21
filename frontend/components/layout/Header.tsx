import { useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/router';
import { FiMenu, FiX, FiSearch, FiUser, FiSun, FiMoon } from 'react-icons/fi';

interface HeaderProps {
  isDarkMode: boolean;
  toggleDarkMode: () => void;
}

const Header = ({ isDarkMode, toggleDarkMode }: HeaderProps) => {
  const router = useRouter();
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  
  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      router.push(`/search?q=${encodeURIComponent(searchQuery.trim())}`);
    }
  };
  
  return (
    <header className="bg-white dark:bg-dark-bg shadow-sm sticky top-0 z-30">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link href="/" className="flex-shrink-0 flex items-center">
            <span className="text-xl font-bold text-red-600">VibeStream</span>
          </Link>
          
          {/* Desktop Navigation */}
          <nav className="hidden md:flex space-x-8">
            <Link 
              href="/" 
              className={`${
                router.pathname === '/' 
                  ? 'text-red-600' 
                  : 'text-gray-900 dark:text-gray-200 hover:text-red-600 dark:hover:text-red-500'
              } px-3 py-2 text-sm font-medium`}
            >
              Home
            </Link>
            <Link 
              href="/trending" 
              className={`${
                router.pathname === '/trending' 
                  ? 'text-red-600' 
                  : 'text-gray-900 dark:text-gray-200 hover:text-red-600 dark:hover:text-red-500'
              } px-3 py-2 text-sm font-medium`}
            >
              Trending
            </Link>
            <Link 
              href="/newest" 
              className={`${
                router.pathname === '/newest' 
                  ? 'text-red-600' 
                  : 'text-gray-900 dark:text-gray-200 hover:text-red-600 dark:hover:text-red-500'
              } px-3 py-2 text-sm font-medium`}
            >
              Newest
            </Link>
            <Link 
              href="/categories" 
              className={`${
                router.pathname === '/categories' 
                  ? 'text-red-600' 
                  : 'text-gray-900 dark:text-gray-200 hover:text-red-600 dark:hover:text-red-500'
              } px-3 py-2 text-sm font-medium`}
            >
              Categories
            </Link>
          </nav>
          
          {/* Search and User Controls */}
          <div className="hidden md:flex items-center space-x-4">
            <form onSubmit={handleSearchSubmit} className="relative">
              <input
                type="text"
                placeholder="Search videos..."
                className="bg-gray-100 dark:bg-dark-card pl-10 pr-4 py-2 rounded-full text-sm focus:outline-none focus:ring-2 focus:ring-red-500 dark:focus:ring-red-600 w-48 lg:w-64"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
              <FiSearch className="absolute left-3 top-2.5 text-gray-500 dark:text-gray-400" />
            </form>
            
            <button 
              onClick={toggleDarkMode}
              className="p-2 rounded-full hover:bg-gray-200 dark:hover:bg-dark-card text-gray-700 dark:text-gray-300"
              aria-label={isDarkMode ? 'Switch to light mode' : 'Switch to dark mode'}
            >
              {isDarkMode ? <FiSun size={20} /> : <FiMoon size={20} />}
            </button>
            
            <Link 
              href="/login" 
              className="flex items-center space-x-1 px-4 py-2 rounded-full bg-red-600 text-white hover:bg-red-700"
            >
              <FiUser size={16} />
              <span>Sign In</span>
            </Link>
          </div>
          
          {/* Mobile Menu Button */}
          <div className="flex md:hidden">
            <button
              onClick={() => setIsMenuOpen(!isMenuOpen)}
              className="p-2 rounded-md text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-dark-card"
              aria-label="Toggle menu"
            >
              {isMenuOpen ? <FiX size={24} /> : <FiMenu size={24} />}
            </button>
          </div>
        </div>
      </div>
      
      {/* Mobile Menu */}
      {isMenuOpen && (
        <div className="md:hidden bg-white dark:bg-dark-bg shadow-lg">
          <div className="px-2 pt-2 pb-3 space-y-1 sm:px-3">
            <Link 
              href="/" 
              className={`${
                router.pathname === '/' 
                  ? 'bg-red-600 text-white' 
                  : 'text-gray-900 dark:text-gray-200 hover:bg-gray-100 dark:hover:bg-dark-card'
              } block px-3 py-2 rounded-md text-base font-medium`}
              onClick={() => setIsMenuOpen(false)}
            >
              Home
            </Link>
            <Link 
              href="/trending" 
              className={`${
                router.pathname === '/trending' 
                  ? 'bg-red-600 text-white' 
                  : 'text-gray-900 dark:text-gray-200 hover:bg-gray-100 dark:hover:bg-dark-card'
              } block px-3 py-2 rounded-md text-base font-medium`}
              onClick={() => setIsMenuOpen(false)}
            >
              Trending
            </Link>
            <Link 
              href="/newest" 
              className={`${
                router.pathname === '/newest' 
                  ? 'bg-red-600 text-white' 
                  : 'text-gray-900 dark:text-gray-200 hover:bg-gray-100 dark:hover:bg-dark-card'
              } block px-3 py-2 rounded-md text-base font-medium`}
              onClick={() => setIsMenuOpen(false)}
            >
              Newest
            </Link>
            <Link 
              href="/categories" 
              className={`${
                router.pathname === '/categories' 
                  ? 'bg-red-600 text-white' 
                  : 'text-gray-900 dark:text-gray-200 hover:bg-gray-100 dark:hover:bg-dark-card'
              } block px-3 py-2 rounded-md text-base font-medium`}
              onClick={() => setIsMenuOpen(false)}
            >
              Categories
            </Link>
            
            <form 
              onSubmit={(e) => {
                handleSearchSubmit(e);
                setIsMenuOpen(false);
              }}
              className="relative mt-3"
            >
              <input
                type="text"
                placeholder="Search videos..."
                className="w-full bg-gray-100 dark:bg-dark-card pl-10 pr-4 py-2 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-red-500 dark:focus:ring-red-600"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
              <FiSearch className="absolute left-3 top-2.5 text-gray-500 dark:text-gray-400" />
            </form>
            
            <div className="flex items-center justify-between mt-4 pt-4 border-t border-gray-200 dark:border-dark-border">
              <Link 
                href="/login" 
                className="flex items-center space-x-1 px-4 py-2 rounded-md bg-red-600 text-white hover:bg-red-700"
                onClick={() => setIsMenuOpen(false)}
              >
                <FiUser size={16} />
                <span>Sign In</span>
              </Link>
              
              <button 
                onClick={() => {
                  toggleDarkMode();
                  setIsMenuOpen(false);
                }}
                className="p-2 rounded-md hover:bg-gray-200 dark:hover:bg-dark-card text-gray-700 dark:text-gray-300"
                aria-label={isDarkMode ? 'Switch to light mode' : 'Switch to dark mode'}
              >
                {isDarkMode ? <FiSun size={20} /> : <FiMoon size={20} />}
              </button>
            </div>
          </div>
        </div>
      )}
    </header>
  );
};

export default Header;