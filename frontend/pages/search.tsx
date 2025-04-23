import { useState, useEffect } from 'react';
import { GetServerSideProps, NextPage } from 'next';
import Head from 'next/head';
import { useRouter } from 'next/router';
import { motion } from 'framer-motion';
import { FaSearch } from 'react-icons/fa';
import apiService, { Video } from '../services/api';
import AnimatedVideoGrid from '../components/videos/AnimatedVideoGrid';

interface SearchPageProps {
  videos: Video[];
  query: string;
  page: number;
  totalPages: number;
}

const SearchPage: NextPage<SearchPageProps> = ({ videos: initialVideos, query, page: initialPage, totalPages }) => {
  const [mounted, setMounted] = useState(false);
  const [videos, setVideos] = useState<Video[]>(initialVideos);
  const [page, setPage] = useState(initialPage);
  const [loading, setLoading] = useState(false);
  const [searchQuery, setSearchQuery] = useState(query);
  const router = useRouter();

  useEffect(() => {
    setMounted(true);
  }, []);

  // Update state when props change (e.g., user searches something new)
  useEffect(() => {
    setVideos(initialVideos);
    setPage(initialPage);
    setSearchQuery(query);
  }, [initialVideos, initialPage, query]);

  // Handle search form submission
  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      router.push(`/search?q=${encodeURIComponent(searchQuery.trim())}`);
    }
  };

  // Load more videos when the user clicks "Load More"
  const loadMore = async () => {
    if (loading || page >= totalPages) return;

    setLoading(true);
    try {
      const nextPage = page + 1;
      const response = await apiService.searchVideos(query, nextPage, 12);
      
      setVideos(prevVideos => [...prevVideos, ...response.items]);
      setPage(nextPage);
    } catch (error) {
      console.error('Error loading more videos:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <Head>
        <title>{query ? `Search: ${query}` : 'Search'} - VibeStream</title>
        <meta name="description" content={`Search results for "${query}" on VibeStream`} />
        <meta property="og:title" content={`Search: ${query} - VibeStream`} />
        <meta property="og:description" content={`Search results for "${query}" on VibeStream`} />
        <meta property="og:type" content="website" />
      </Head>

      <main className="container mx-auto px-4 py-8">
        {/* Search Form */}
        <motion.section
          className="mb-8"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          <div className="bg-gray-800 rounded-lg p-6 shadow-lg">
            <form onSubmit={handleSearch} className="flex flex-col md:flex-row gap-4">
              <div className="relative flex-grow">
                <FaSearch className="absolute left-4 top-1/2 transform -translate-y-1/2 text-gray-400" />
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="w-full bg-gray-700 rounded-lg border border-gray-600 py-3 pl-12 pr-4 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  placeholder="Search videos..."
                />
              </div>
              <motion.button
                type="submit"
                className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg font-medium transition-colors shadow-md"
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                Search
              </motion.button>
            </form>
          </div>
        </motion.section>

        {/* Search Results */}
        <section>
          {query && (
            <motion.h2
              className="text-2xl font-bold mb-6"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ duration: 0.5, delay: 0.2 }}
            >
              Search Results for: <span className="text-blue-400">"{query}"</span>
            </motion.h2>
          )}

          {videos.length > 0 ? (
            <>
              <AnimatedVideoGrid videos={videos} columns={4} showCategory={true} />
              
              {/* Load More Button */}
              {page < totalPages && (
                <div className="mt-10 text-center">
                  <motion.button
                    onClick={loadMore}
                    className="bg-blue-600 hover:bg-blue-700 px-6 py-3 rounded-lg font-medium transition-colors shadow-md"
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                    disabled={loading}
                  >
                    {loading ? (
                      <>
                        <span className="inline-block w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin mr-2"></span>
                        Loading...
                      </>
                    ) : (
                      'Load More'
                    )}
                  </motion.button>
                </div>
              )}
            </>
          ) : query ? (
            <div className="text-center py-20">
              <h3 className="text-xl font-bold mb-4">No results found for "{query}"</h3>
              <p className="text-gray-400 mb-8">
                Try different keywords or browse our categories instead.
              </p>
              <a href="/categories" className="inline-block bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg font-medium transition-colors">
                Browse Categories
              </a>
            </div>
          ) : (
            <div className="text-center py-20">
              <h3 className="text-xl font-bold mb-4">Enter a search term to find videos</h3>
              <p className="text-gray-400">
                Search for video titles, categories, or keywords.
              </p>
            </div>
          )}
        </section>
      </main>
    </>
  );
};

export const getServerSideProps: GetServerSideProps = async ({ query }) => {
  try {
    const searchQuery = query.q as string || '';
    const page = Number(query.page) || 1;

    if (!searchQuery.trim()) {
      return {
        props: {
          videos: [],
          query: '',
          page: 1,
          totalPages: 1
        }
      };
    }

    const response = await apiService.searchVideos(searchQuery, page, 12);
    
    return {
      props: {
        videos: response.items,
        query: searchQuery,
        page: response.page,
        totalPages: response.total_pages
      }
    };
  } catch (error) {
    console.error('Error searching videos:', error);
    
    return {
      props: {
        videos: [],
        query: query.q || '',
        page: 1,
        totalPages: 1
      }
    };
  }
};

export default SearchPage;