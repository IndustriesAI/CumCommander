import { useState, useEffect } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/router';
import { FaSearch, FaBars, FaTimes, FaHome, FaFire, FaCompass, FaClock } from 'react-icons/fa';

const Header = () => {
  const router = useRouter();
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [isScrolled, setIsScrolled] = useState(false);

  // Handle search form submission
  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      router.push(`/search?q=${encodeURIComponent(searchQuery.trim())}`);
      setIsMenuOpen(false);
    }
  };

  // Close menu when route changes
  useEffect(() => {
    const handleRouteChange = () => setIsMenuOpen(false);
    router.events.on('routeChangeComplete', handleRouteChange);
    
    return () => {
      router.events.off('routeChangeComplete', handleRouteChange);
    };
  }, [router.events]);

  // Add shadow to header on scroll
  useEffect(() => {
    const handleScroll = () => {
      setIsScrolled(window.scrollY > 10);
    };
    
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  return (
    <header 
      className={`sticky top-0 z-50 bg-gray-900 transition-shadow ${
        isScrolled ? 'shadow-lg shadow-gray-900/50' : ''
      }`}
    >
      <div className="container mx-auto px-4 py-3">
        <div className="flex justify-between items-center">
          {/* Logo */}
          <Link href="/" legacyBehavior>
            <a className="flex items-center">
              <span className="text-xl font-bold text-white">
                <span className="text-red-500">Vibe</span>Stream
              </span>
            </a>
          </Link>

          {/* Desktop Navigation */}
          <nav className="hidden md:flex items-center space-x-1">
            <Link href="/" legacyBehavior>
              <a className={`px-3 py-2 rounded-lg text-sm flex items-center hover:bg-gray-800 ${
                router.pathname === '/' ? 'bg-gray-800 font-medium' : 'text-gray-300'
              }`}>
                <FaHome className="mr-2" />
                Home
              </a>
            </Link>
            <Link href="/trending" legacyBehavior>
              <a className={`px-3 py-2 rounded-lg text-sm flex items-center hover:bg-gray-800 ${
                router.pathname === '/trending' ? 'bg-gray-800 font-medium' : 'text-gray-300'
              }`}>
                <FaFire className="mr-2" />
                Trending
              </a>
            </Link>
            <Link href="/categories" legacyBehavior>
              <a className={`px-3 py-2 rounded-lg text-sm flex items-center hover:bg-gray-800 ${
                router.pathname === '/categories' ? 'bg-gray-800 font-medium' : 'text-gray-300'
              }`}>
                <FaCompass className="mr-2" />
                Categories
              </a>
            </Link>
            <Link href="/newest" legacyBehavior>
              <a className={`px-3 py-2 rounded-lg text-sm flex items-center hover:bg-gray-800 ${
                router.pathname === '/newest' ? 'bg-gray-800 font-medium' : 'text-gray-300'
              }`}>
                <FaClock className="mr-2" />
                Newest
              </a>
            </Link>
          </nav>

          {/* Search Form */}
          <div className="hidden md:block">
            <form onSubmit={handleSearch} className="flex items-center">
              <input
                type="text"
                placeholder="Search videos..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="bg-gray-800 text-white px-4 py-2 rounded-l-lg focus:outline-none w-48 lg:w-64"
              />
              <button
                type="submit"
                className="bg-gray-700 hover:bg-gray-600 text-white px-4 py-2 rounded-r-lg"
              >
                <FaSearch />
              </button>
            </form>
          </div>

          {/* Mobile Menu Button */}
          <button
            className="md:hidden text-gray-300 hover:text-white"
            onClick={() => setIsMenuOpen(!isMenuOpen)}
            aria-label="Toggle menu"
          >
            {isMenuOpen ? <FaTimes size={24} /> : <FaBars size={24} />}
          </button>
        </div>
      </div>

      {/* Mobile Menu */}
      {isMenuOpen && (
        <div className="md:hidden bg-gray-900 pb-4 px-4">
          <form onSubmit={handleSearch} className="mb-4 flex">
            <input
              type="text"
              placeholder="Search videos..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="bg-gray-800 text-white px-4 py-2 rounded-l-lg focus:outline-none flex-1"
            />
            <button
              type="submit"
              className="bg-gray-700 hover:bg-gray-600 text-white px-4 py-2 rounded-r-lg"
            >
              <FaSearch />
            </button>
          </form>
          
          <nav className="flex flex-col space-y-2">
            <Link href="/" legacyBehavior>
              <a className={`px-4 py-2 rounded-lg flex items-center ${
                router.pathname === '/' ? 'bg-gray-800 font-medium' : 'text-gray-300'
              }`}>
                <FaHome className="mr-3" />
                Home
              </a>
            </Link>
            <Link href="/trending" legacyBehavior>
              <a className={`px-4 py-2 rounded-lg flex items-center ${
                router.pathname === '/trending' ? 'bg-gray-800 font-medium' : 'text-gray-300'
              }`}>
                <FaFire className="mr-3" />
                Trending
              </a>
            </Link>
            <Link href="/categories" legacyBehavior>
              <a className={`px-4 py-2 rounded-lg flex items-center ${
                router.pathname === '/categories' ? 'bg-gray-800 font-medium' : 'text-gray-300'
              }`}>
                <FaCompass className="mr-3" />
                Categories
              </a>
            </Link>
            <Link href="/newest" legacyBehavior>
              <a className={`px-4 py-2 rounded-lg flex items-center ${
                router.pathname === '/newest' ? 'bg-gray-800 font-medium' : 'text-gray-300'
              }`}>
                <FaClock className="mr-3" />
                Newest
              </a>
            </Link>
          </nav>
        </div>
      )}
    </header>
  );
};

export default Header;