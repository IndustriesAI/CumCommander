import Link from 'next/link';
import { useRouter } from 'next/router';
import { useState } from 'react';
import { FaSearch, FaUser, FaBars, FaTimes } from 'react-icons/fa';

export default function Header() {
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const router = useRouter();

  const toggleMenu = () => {
    setIsMenuOpen(!isMenuOpen);
  };

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      router.push(`/search?q=${encodeURIComponent(searchQuery)}`);
    }
  };

  return (
    <header className="bg-gray-800 shadow-md">
      <div className="container mx-auto px-4 py-3">
        <div className="flex items-center justify-between">
          {/* Logo */}
          <Link href="/" legacyBehavior>
            <a className="flex items-center">
              <span className="text-2xl font-bold text-white">Vibe<span className="text-blue-400">Stream</span></span>
            </a>
          </Link>

          {/* Desktop Navigation */}
          <nav className="hidden md:flex items-center space-x-6">
            <Link href="/" legacyBehavior>
              <a className={`text-white hover:text-blue-300 transition-colors ${router.pathname === '/' ? 'font-medium text-blue-400' : ''}`}>
                Home
              </a>
            </Link>
            <Link href="/trending" legacyBehavior>
              <a className={`text-white hover:text-blue-300 transition-colors ${router.pathname === '/trending' ? 'font-medium text-blue-400' : ''}`}>
                Trending
              </a>
            </Link>
            <Link href="/categories" legacyBehavior>
              <a className={`text-white hover:text-blue-300 transition-colors ${router.pathname === '/categories' ? 'font-medium text-blue-400' : ''}`}>
                Categories
              </a>
            </Link>
            <Link href="/featured" legacyBehavior>
              <a className={`text-white hover:text-blue-300 transition-colors ${router.pathname === '/featured' ? 'font-medium text-blue-400' : ''}`}>
                Featured
              </a>
            </Link>
          </nav>

          {/* Search and User */}
          <div className="hidden md:flex items-center space-x-4">
            <form onSubmit={handleSearch} className="relative">
              <input
                type="text"
                placeholder="Search videos..."
                className="bg-gray-700 text-white px-4 py-2 rounded-full w-48 focus:outline-none focus:ring-2 focus:ring-blue-400"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
              />
              <button 
                type="submit" 
                className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-white"
              >
                <FaSearch />
              </button>
            </form>
            <Link href="/login" legacyBehavior>
              <a className="p-2 rounded-full bg-gray-700 hover:bg-gray-600 text-white transition-colors">
                <FaUser />
              </a>
            </Link>
          </div>

          {/* Mobile Menu Button */}
          <button 
            className="md:hidden text-white p-2" 
            onClick={toggleMenu}
            aria-label="Toggle menu"
          >
            {isMenuOpen ? <FaTimes size={24} /> : <FaBars size={24} />}
          </button>
        </div>

        {/* Mobile Menu */}
        {isMenuOpen && (
          <div className="md:hidden mt-2 py-4">
            <nav className="flex flex-col space-y-3">
              <Link href="/" legacyBehavior>
                <a className={`text-white hover:text-blue-300 py-2 transition-colors ${router.pathname === '/' ? 'font-medium text-blue-400' : ''}`}>
                  Home
                </a>
              </Link>
              <Link href="/trending" legacyBehavior>
                <a className={`text-white hover:text-blue-300 py-2 transition-colors ${router.pathname === '/trending' ? 'font-medium text-blue-400' : ''}`}>
                  Trending
                </a>
              </Link>
              <Link href="/categories" legacyBehavior>
                <a className={`text-white hover:text-blue-300 py-2 transition-colors ${router.pathname === '/categories' ? 'font-medium text-blue-400' : ''}`}>
                  Categories
                </a>
              </Link>
              <Link href="/featured" legacyBehavior>
                <a className={`text-white hover:text-blue-300 py-2 transition-colors ${router.pathname === '/featured' ? 'font-medium text-blue-400' : ''}`}>
                  Featured
                </a>
              </Link>
              <form onSubmit={handleSearch} className="relative mt-2">
                <input
                  type="text"
                  placeholder="Search videos..."
                  className="bg-gray-700 text-white px-4 py-2 rounded-full w-full focus:outline-none focus:ring-2 focus:ring-blue-400"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                />
                <button 
                  type="submit" 
                  className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-white"
                >
                  <FaSearch />
                </button>
              </form>
              <Link href="/login" legacyBehavior>
                <a className="text-white hover:text-blue-300 py-2 transition-colors">
                  Login / Register
                </a>
              </Link>
            </nav>
          </div>
        )}
      </div>
    </header>
  );
}