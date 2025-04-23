import { useState, useEffect } from 'react';
import { GetServerSideProps, NextPage } from 'next';
import Head from 'next/head';
import { motion } from 'framer-motion';
import apiService, { Video } from '../services/api';
import AnimatedVideoGrid from '../components/videos/AnimatedVideoGrid';

interface TrendingPageProps {
  videos: Video[];
  page: number;
  totalPages: number;
}

const TrendingPage: NextPage<TrendingPageProps> = ({ videos: initialVideos, page: initialPage, totalPages }) => {
  const [mounted, setMounted] = useState(false);
  const [videos, setVideos] = useState<Video[]>(initialVideos);
  const [page, setPage] = useState(initialPage);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  // Load more videos when the user clicks "Load More"
  const loadMore = async () => {
    if (loading || page >= totalPages) return;

    setLoading(true);
    try {
      const nextPage = page + 1;
      const response = await apiService.getVideos(nextPage, 12, undefined, undefined, 'trending');
      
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
        <title>Trending Videos - VibeStream</title>
        <meta name="description" content="Watch the most trending videos on VibeStream" />
        <meta property="og:title" content="Trending Videos - VibeStream" />
        <meta property="og:description" content="Watch the most trending videos on VibeStream" />
        <meta property="og:type" content="website" />
      </Head>

      <main className="container mx-auto px-4 py-8">
        {/* Hero Section */}
        <motion.section
          className="mb-8"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          <div className="bg-gradient-to-r from-red-900 to-red-700 rounded-lg p-8 text-center shadow-lg">
            <h1 className="text-3xl md:text-4xl font-bold mb-4">
              Trending Videos
            </h1>
            <p className="text-xl text-gray-100 max-w-2xl mx-auto">
              Discover what's hot right now. These videos are gaining popularity and trending across our platform.
            </p>
          </div>
        </motion.section>

        {/* Videos Grid */}
        <section>
          {videos.length > 0 ? (
            <>
              <AnimatedVideoGrid videos={videos} columns={4} />
              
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
          ) : (
            <div className="text-center py-20">
              <h2 className="text-2xl font-bold mb-4">No trending videos found</h2>
              <p className="text-gray-400 mb-8">
                Check back later for trending content.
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
    const page = Number(query.page) || 1;
    const response = await apiService.getVideos(page, 12, undefined, undefined, 'trending');
    
    return {
      props: {
        videos: response.items,
        page: response.page,
        totalPages: response.total_pages
      }
    };
  } catch (error) {
    console.error('Error fetching trending videos:', error);
    
    return {
      props: {
        videos: [],
        page: 1,
        totalPages: 1
      }
    };
  }
};

export default TrendingPage;