import React, { useState, useEffect } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/router';
import { FaSearch, FaBars, FaTimes, FaUser } from 'react-icons/fa';

const Header: React.FC = () => {
  const router = useRouter();
  const [searchQuery, setSearchQuery] = useState('');
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const [isScrolled, setIsScrolled] = useState(false);

  // Handle scroll event to update header style
  useEffect(() => {
    const handleScroll = () => {
      setIsScrolled(window.scrollY > 50);
    };

    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  // Handle search submission
  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      router.push(`/search?q=${encodeURIComponent(searchQuery.trim())}`);
      setSearchQuery('');
      setIsMobileMenuOpen(false);
    }
  };

  return (
    <header
      className={`fixed top-0 left-0 right-0 z-50 transition-all duration-300 ${
        isScrolled
          ? 'bg-gray-900 bg-opacity-95 shadow-md py-2'
          : 'bg-gradient-to-b from-gray-900 to-transparent py-4'
      }`}
    >
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between">
          {/* Logo */}
          <div className="flex-shrink-0">
            <Link href="/" className="text-2xl font-bold text-white hover:text-blue-400 transition-colors">
              VibeStream
            </Link>
          </div>

          {/* Navigation - Desktop */}
          <nav className="hidden md:flex items-center space-x-6 mx-4">
            <Link
              href="/"
              className={`text-sm font-medium ${
                router.pathname === '/' ? 'text-blue-400' : 'text-gray-300 hover:text-white'
              } transition-colors`}
            >
              Home
            </Link>
            <Link
              href="/categories"
              className={`text-sm font-medium ${
                router.pathname.startsWith('/categories') ? 'text-blue-400' : 'text-gray-300 hover:text-white'
              } transition-colors`}
            >
              Categories
            </Link>
            <Link
              href="/trending"
              className={`text-sm font-medium ${
                router.pathname === '/trending' ? 'text-blue-400' : 'text-gray-300 hover:text-white'
              } transition-colors`}
            >
              Trending
            </Link>
            <Link
              href="/newest"
              className={`text-sm font-medium ${
                router.pathname === '/newest' ? 'text-blue-400' : 'text-gray-300 hover:text-white'
              } transition-colors`}
            >
              Newest
            </Link>
          </nav>

          {/* Search and User - Desktop */}
          <div className="hidden md:flex items-center space-x-4">
            {/* Search form */}
            <form onSubmit={handleSearch} className="relative">
              <input
                type="text"
                placeholder="Search videos..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="bg-gray-800 text-gray-200 rounded-full py-2 px-4 pl-10 w-56 focus:outline-none focus:ring-2 focus:ring-blue-500 text-sm"
              />
              <button
                type="submit"
                className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400"
              >
                <FaSearch />
              </button>
            </form>

            {/* User menu */}
            <div className="relative">
              <Link
                href="/login"
                className="flex items-center space-x-1 bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-full text-sm transition-colors"
              >
                <FaUser className="text-xs" />
                <span>Login</span>
              </Link>
            </div>
          </div>

          {/* Mobile menu button */}
          <div className="md:hidden flex items-center">
            <button
              type="button"
              onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
              className="text-gray-300 hover:text-white focus:outline-none"
              aria-label="Toggle menu"
            >
              {isMobileMenuOpen ? <FaTimes size={24} /> : <FaBars size={24} />}
            </button>
          </div>
        </div>

        {/* Mobile Menu */}
        {isMobileMenuOpen && (
          <div className="md:hidden pt-4 pb-3">
            <form onSubmit={handleSearch} className="mb-4">
              <div className="relative">
                <input
                  type="text"
                  placeholder="Search videos..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="bg-gray-800 text-gray-200 rounded-full py-2 px-4 pl-10 w-full focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
                <button
                  type="submit"
                  className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400"
                >
                  <FaSearch />
                </button>
              </div>
            </form>
            <div className="flex flex-col space-y-3">
              <Link
                href="/"
                className={`text-base font-medium ${
                  router.pathname === '/' ? 'text-blue-400' : 'text-gray-300'
                }`}
                onClick={() => setIsMobileMenuOpen(false)}
              >
                Home
              </Link>
              <Link
                href="/categories"
                className={`text-base font-medium ${
                  router.pathname.startsWith('/categories') ? 'text-blue-400' : 'text-gray-300'
                }`}
                onClick={() => setIsMobileMenuOpen(false)}
              >
                Categories
              </Link>
              <Link
                href="/trending"
                className={`text-base font-medium ${
                  router.pathname === '/trending' ? 'text-blue-400' : 'text-gray-300'
                }`}
                onClick={() => setIsMobileMenuOpen(false)}
              >
                Trending
              </Link>
              <Link
                href="/newest"
                className={`text-base font-medium ${
                  router.pathname === '/newest' ? 'text-blue-400' : 'text-gray-300'
                }`}
                onClick={() => setIsMobileMenuOpen(false)}
              >
                Newest
              </Link>
              <Link
                href="/login"
                className="flex items-center justify-center space-x-1 bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-full text-sm transition-colors"
                onClick={() => setIsMobileMenuOpen(false)}
              >
                <FaUser className="text-xs" />
                <span>Login</span>
              </Link>
            </div>
          </div>
        )}
      </div>
    </header>
  );
};

export default Header;