import { useState, useEffect, useCallback } from 'react';
import { useRouter } from 'next/router';
import { GetServerSideProps } from 'next';
import { motion, AnimatePresence } from 'framer-motion';
import { BiSearch, BiX, BiHistory, BiFilterAlt } from 'react-icons/bi';
import AnimatedLayout from '../components/layout/AnimatedLayout';
import EnhancedVideoGrid from '../components/videos/EnhancedVideoGrid';
import { staggerContainer, fadeInScale, slideInBottom } from '../utils/animations';

interface Video {
  id: number;
  title: string;
  thumbnail_url: string;
  duration: number;
  views: number;
  likes: number;
  created_at: string;
  is_trending: boolean;
  is_featured: boolean;
  category_id: number;
  category?: {
    id: number;
    name: string;
    slug: string;
  };
}

interface SearchPageProps {
  initialVideos: Video[];
  initialQuery: string;
  totalResults: number;
}

export default function SearchPage({ initialVideos, initialQuery, totalResults }: SearchPageProps) {
  const router = useRouter();
  const [query, setQuery] = useState<string>(initialQuery);
  const [videos, setVideos] = useState<Video[]>(initialVideos);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [showFilters, setShowFilters] = useState<boolean>(false);
  const [searchHistory, setSearchHistory] = useState<string[]>([]);
  const [suggestions, setsuggestions] = useState<string[]>([]);
  const [isFocused, setIsFocused] = useState<boolean>(false);
  const [total, setTotal] = useState<number>(totalResults);

  // Load search history from local storage
  useEffect(() => {
    const history = localStorage.getItem('searchHistory');
    if (history) {
      setSearchHistory(JSON.parse(history));
    }
  }, []);

  // Update URL when query changes
  const updateUrl = useCallback((q: string) => {
    if (q) {
      setTimeout(() => {
        router.push({
          pathname: '/search',
          query: { q },
        }, undefined, { shallow: true });
      }, 500);
    }
  }, [router]);

  // Search for videos
  const searchVideos = useCallback(async (q: string) => {
    if (!q) {
      setVideos([]);
      setTotal(0);
      return;
    }

    // Add delay for better UX
    const searchTimeout = setTimeout(() => {
      setIsLoading(true);

      (async () => {
        try {
          const response = await fetch(
            `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/videos?search=${encodeURIComponent(q)}&page=1&per_page=24`
          );

          if (response.ok) {
            const data = await response.json();
            setVideos(data.items || []);
            setTotal(data.total || 0);

            // Add to search history
            if (q && q.trim()) {
              setSearchHistory(prev => {
                const newHistory = [q, ...prev.filter(item => item !== q)].slice(0, 10);
                localStorage.setItem('searchHistory', JSON.stringify(newHistory));
                return newHistory;
              });
            }
          }
        } catch (error) {
          console.error('Error searching videos:', error);
        } finally {
          setIsLoading(false);
        }
      })();
    }, 500);

    // Clean up function to cancel timeout if component unmounts or searchVideos is called again
    return () => clearTimeout(searchTimeout);
  }, []);

  // Handle input change
  const handleInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value;
    setQuery(value);
    updateUrl(value);
    searchVideos(value);

    // Generate suggestions based on search history
    if (value) {
      const matches = searchHistory.filter(
        item => item.toLowerCase().includes(value.toLowerCase())
      );
      setsuggestions(matches);
    } else {
      setsuggestions([]);
    }
  };

  // Clear search
  const handleClearSearch = () => {
    setQuery('');
    setVideos([]);
    setTotal(0);
    router.push('/search', undefined, { shallow: true });
  };

  // Handle suggestion click
  const handleSuggestionClick = (suggestion: string) => {
    setQuery(suggestion);
    updateUrl(suggestion);
    searchVideos(suggestion);
    setIsFocused(false);
  };

  // Handle search history item click
  const handleHistoryClick = (item: string) => {
    setQuery(item);
    updateUrl(item);
    searchVideos(item);
  };

  // Remove item from search history
  const handleRemoveHistory = (e: React.MouseEvent, item: string) => {
    e.stopPropagation();
    setSearchHistory(prev => {
      const newHistory = prev.filter(historyItem => historyItem !== item);
      localStorage.setItem('searchHistory', JSON.stringify(newHistory));
      return newHistory;
    });
  };

  return (
    <AnimatedLayout
      title={query ? `Search: ${query} - VibeStream` : 'Search - VibeStream'}
      description="Search for videos on VibeStream"
    >
      {/* Search Header */}
      <motion.div 
        className="mb-8"
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <div className="bg-gray-900 rounded-xl p-6 shadow-lg">
          <h1 className="text-2xl font-bold mb-4">Search Videos</h1>
          
          {/* Search Input */}
          <div className="relative">
            <div className="relative">
              <input
                type="text"
                value={query}
                onChange={handleInputChange}
                onFocus={() => setIsFocused(true)}
                onBlur={() => setTimeout(() => setIsFocused(false), 200)}
                placeholder="Search for videos..."
                className="w-full bg-gray-800 text-white placeholder-gray-400 border border-gray-700 rounded-lg py-3 px-4 pl-12 pr-12 focus:border-blue-500 focus:ring-1 focus:ring-blue-500 transition-colors"
              />
              <BiSearch className="absolute left-4 top-1/2 transform -translate-y-1/2 text-gray-400 text-xl" />
              
              {query && (
                <motion.button
                  onClick={handleClearSearch}
                  className="absolute right-4 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-white"
                  whileHover={{ scale: 1.1 }}
                  whileTap={{ scale: 0.9 }}
                >
                  <BiX className="text-xl" />
                </motion.button>
              )}
            </div>
            
            {/* Search suggestions dropdown */}
            <AnimatePresence>
              {isFocused && (suggestions.length > 0 || searchHistory.length > 0) && (
                <motion.div
                  className="absolute z-10 mt-2 w-full bg-gray-800 border border-gray-700 rounded-lg shadow-lg overflow-hidden"
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -10 }}
                  transition={{ duration: 0.2 }}
                >
                  {suggestions.length > 0 ? (
                    <div className="py-2">
                      <div className="px-3 py-1 text-xs text-gray-400">Suggestions</div>
                      {suggestions.map((suggestion, index) => (
                        <motion.div
                          key={`suggestion-${index}`}
                          className="px-4 py-2 hover:bg-gray-700 cursor-pointer flex items-center"
                          onClick={() => handleSuggestionClick(suggestion)}
                          whileHover={{ backgroundColor: 'rgba(75, 85, 99, 0.6)' }}
                        >
                          <BiSearch className="mr-2 text-gray-400" />
                          <span>{suggestion}</span>
                        </motion.div>
                      ))}
                    </div>
                  ) : searchHistory.length > 0 && (
                    <div className="py-2">
                      <div className="px-3 py-1 text-xs text-gray-400 flex justify-between items-center">
                        <span>Recent Searches</span>
                      </div>
                      {searchHistory.slice(0, 5).map((item, index) => (
                        <motion.div
                          key={`history-${index}`}
                          className="px-4 py-2 hover:bg-gray-700 cursor-pointer flex items-center justify-between"
                          onClick={() => handleHistoryClick(item)}
                          whileHover={{ backgroundColor: 'rgba(75, 85, 99, 0.6)' }}
                        >
                          <div className="flex items-center">
                            <BiHistory className="mr-2 text-gray-400" />
                            <span>{item}</span>
                          </div>
                          <motion.button
                            onClick={(e) => handleRemoveHistory(e, item)}
                            className="text-gray-400 hover:text-white"
                            whileHover={{ scale: 1.1 }}
                            whileTap={{ scale: 0.9 }}
                          >
                            <BiX />
                          </motion.button>
                        </motion.div>
                      ))}
                    </div>
                  )}
                </motion.div>
              )}
            </AnimatePresence>
          </div>
          
          {/* Filter button */}
          <div className="flex justify-end mt-4">
            <motion.button
              onClick={() => setShowFilters(!showFilters)}
              className="flex items-center bg-gray-800 hover:bg-gray-700 text-white px-4 py-2 rounded-lg"
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              <BiFilterAlt className="mr-2" />
              Filters {showFilters ? '(Hide)' : '(Show)'}
            </motion.button>
          </div>
          
          {/* Filters section */}
          <AnimatePresence>
            {showFilters && (
              <motion.div
                className="mt-4 grid grid-cols-1 md:grid-cols-3 gap-4"
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: 'auto' }}
                exit={{ opacity: 0, height: 0 }}
                transition={{ duration: 0.3 }}
              >
                <div className="bg-gray-800 p-4 rounded-lg">
                  <h3 className="font-medium mb-2">Sort By</h3>
                  <div className="flex flex-col space-y-2">
                    <label className="flex items-center">
                      <input type="radio" name="sort" value="relevance" className="mr-2" defaultChecked />
                      <span>Relevance</span>
                    </label>
                    <label className="flex items-center">
                      <input type="radio" name="sort" value="date" className="mr-2" />
                      <span>Date Added</span>
                    </label>
                    <label className="flex items-center">
                      <input type="radio" name="sort" value="views" className="mr-2" />
                      <span>View Count</span>
                    </label>
                  </div>
                </div>
                
                <div className="bg-gray-800 p-4 rounded-lg">
                  <h3 className="font-medium mb-2">Duration</h3>
                  <div className="flex flex-col space-y-2">
                    <label className="flex items-center">
                      <input type="checkbox" className="mr-2" />
                      <span>Short (less than 5 min)</span>
                    </label>
                    <label className="flex items-center">
                      <input type="checkbox" className="mr-2" />
                      <span>Medium (5-15 min)</span>
                    </label>
                    <label className="flex items-center">
                      <input type="checkbox" className="mr-2" />
                      <span>Long (more than 15 min)</span>
                    </label>
                  </div>
                </div>
                
                <div className="bg-gray-800 p-4 rounded-lg">
                  <h3 className="font-medium mb-2">Features</h3>
                  <div className="flex flex-col space-y-2">
                    <label className="flex items-center">
                      <input type="checkbox" className="mr-2" />
                      <span>Trending</span>
                    </label>
                    <label className="flex items-center">
                      <input type="checkbox" className="mr-2" />
                      <span>Featured</span>
                    </label>
                    <label className="flex items-center">
                      <input type="checkbox" className="mr-2" />
                      <span>Most Liked</span>
                    </label>
                  </div>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </motion.div>
      
      {/* Search Results */}
      <motion.div
        variants={staggerContainer}
        initial="hidden"
        animate="show"
      >
        {query ? (
          <motion.div variants={fadeInScale}>
            <div className="mb-6">
              <h2 className="text-xl font-semibold">
                {isLoading ? 'Searching...' : `${total} results for "${query}"`}
              </h2>
            </div>
            
            {videos.length > 0 ? (
              <EnhancedVideoGrid
                videos={videos}
                loading={isLoading}
              />
            ) : !isLoading && (
              <motion.div
                className="text-center py-16 bg-gray-900 rounded-lg"
                variants={slideInBottom}
                initial="hidden"
                animate="show"
              >
                <h3 className="text-xl text-gray-400 mb-4">No videos found</h3>
                <p className="text-gray-500 mb-6">Try a different search term or check your spelling</p>
                <motion.button
                  onClick={handleClearSearch}
                  className="bg-red-600 hover:bg-red-700 text-white font-bold py-2 px-6 rounded-full"
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                >
                  Clear Search
                </motion.button>
              </motion.div>
            )}
          </motion.div>
        ) : (
          <motion.div
            className="text-center py-16 bg-gray-900 rounded-lg"
            variants={fadeInScale}
          >
            <BiSearch className="text-6xl text-gray-600 mx-auto mb-4" />
            <h2 className="text-2xl text-gray-300 mb-2">Search for Videos</h2>
            <p className="text-gray-500 max-w-md mx-auto">Type keywords to search for videos by title, category, or description</p>
            
            {searchHistory.length > 0 && (
              <motion.div
                className="mt-10"
                variants={slideInBottom}
                initial="hidden"
                animate="show"
              >
                <h3 className="text-lg text-gray-400 mb-4">Recent Searches</h3>
                <div className="flex flex-wrap justify-center gap-2">
                  {searchHistory.map((item, index) => (
                    <motion.button
                      key={`chip-${index}`}
                      className="bg-gray-800 text-gray-300 px-4 py-2 rounded-full flex items-center"
                      onClick={() => handleHistoryClick(item)}
                      whileHover={{ scale: 1.05, backgroundColor: 'rgba(75, 85, 99, 0.8)' }}
                      whileTap={{ scale: 0.95 }}
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: index * 0.05 }}
                    >
                      <BiHistory className="mr-2" />
                      {item}
                      <motion.span
                        className="ml-2 text-gray-500 hover:text-gray-300"
                        onClick={(e) => handleRemoveHistory(e, item)}
                        whileHover={{ scale: 1.2 }}
                      >
                        <BiX />
                      </motion.span>
                    </motion.button>
                  ))}
                </div>
              </motion.div>
            )}
          </motion.div>
        )}
      </motion.div>
    </AnimatedLayout>
  );
}

export const getServerSideProps: GetServerSideProps = async ({ query }) => {
  const searchQuery = query.q as string || '';
  
  if (!searchQuery) {
    return {
      props: {
        initialVideos: [],
        initialQuery: '',
        totalResults: 0
      }
    };
  }
  
  try {
    const response = await fetch(
      `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/videos?search=${encodeURIComponent(searchQuery)}&page=1&per_page=24`
    );
    
    if (!response.ok) {
      throw new Error(`Failed to fetch search results: ${response.statusText}`);
    }
    
    const data = await response.json();
    
    return {
      props: {
        initialVideos: data.items || [],
        initialQuery: searchQuery,
        totalResults: data.total || 0
      }
    };
  } catch (error) {
    console.error('Error fetching search results:', error);
    return {
      props: {
        initialVideos: [],
        initialQuery: searchQuery,
        totalResults: 0
      }
    };
  }
};