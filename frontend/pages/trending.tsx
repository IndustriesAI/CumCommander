import { useState } from 'react';
import { GetServerSideProps } from 'next';
import { motion } from 'framer-motion';
import AnimatedLayout from '../components/layout/AnimatedLayout';
import EnhancedVideoGrid from '../components/videos/EnhancedVideoGrid';
import { fadeInScale, pulse, staggerContainer } from '../utils/animations';
import { BiTrendingUp, BiFilter, BiSortAlt2 } from 'react-icons/bi';

// API types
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

interface TrendingPageProps {
  videos: Video[];
  total: number;
  page: number;
  per_page: number;
  total_pages: number;
}

export default function TrendingPage({ videos, total, page, per_page, total_pages }: TrendingPageProps) {
  const [currentPage, setCurrentPage] = useState<number>(page);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [trendingVideos, setTrendingVideos] = useState<Video[]>(videos);

  const loadMoreVideos = async () => {
    if (currentPage >= total_pages || isLoading) return;
    
    setIsLoading(true);
    
    try {
      const nextPage = currentPage + 1;
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/videos/trending?page=${nextPage}&per_page=${per_page}`);
      
      if (response.ok) {
        const newVideosData = await response.json();
        setTrendingVideos([...trendingVideos, ...newVideosData.items]);
        setCurrentPage(nextPage);
      }
    } catch (error) {
      console.error('Error loading more videos:', error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <AnimatedLayout
      title="Trending Videos - VibeStream"
      description="Discover the hottest trending videos on VibeStream"
    >
      {/* Page Header */}
      <motion.div 
        className="flex items-center justify-between mb-8"
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <div className="flex items-center">
          <motion.div
            variants={pulse}
            initial="hidden"
            animate="show" 
            className="mr-3 bg-red-600 p-3 rounded-full"
          >
            <BiTrendingUp className="text-white text-2xl" />
          </motion.div>
          <h1 className="text-3xl font-bold">Trending Videos</h1>
        </div>
        
        <div className="flex space-x-2">
          <motion.button
            className="flex items-center bg-gray-800 hover:bg-gray-700 text-white px-4 py-2 rounded-lg"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            <BiFilter className="mr-2" />
            Filter
          </motion.button>
          <motion.button
            className="flex items-center bg-gray-800 hover:bg-gray-700 text-white px-4 py-2 rounded-lg"
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            <BiSortAlt2 className="mr-2" />
            Sort
          </motion.button>
        </div>
      </motion.div>

      {/* Trending Stats */}
      <motion.div 
        className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8"
        variants={staggerContainer}
        initial="hidden"
        animate="show"
      >
        <motion.div 
          className="bg-gradient-to-r from-red-600 to-red-500 p-6 rounded-lg shadow-lg"
          variants={fadeInScale}
        >
          <h3 className="text-xl font-bold text-white mb-2">Total Trending</h3>
          <p className="text-3xl font-bold text-white">{total.toLocaleString()}</p>
        </motion.div>
        
        <motion.div 
          className="bg-gradient-to-r from-blue-600 to-blue-500 p-6 rounded-lg shadow-lg"
          variants={fadeInScale}
        >
          <h3 className="text-xl font-bold text-white mb-2">Most Views</h3>
          <p className="text-3xl font-bold text-white">
            {videos.length > 0 ? Math.max(...videos.map(v => v.views)).toLocaleString() : 0}
          </p>
        </motion.div>
        
        <motion.div 
          className="bg-gradient-to-r from-purple-600 to-purple-500 p-6 rounded-lg shadow-lg"
          variants={fadeInScale}
        >
          <h3 className="text-xl font-bold text-white mb-2">Most Likes</h3>
          <p className="text-3xl font-bold text-white">
            {videos.length > 0 ? Math.max(...videos.map(v => v.likes)).toLocaleString() : 0}
          </p>
        </motion.div>
      </motion.div>

      {/* Videos Grid */}
      <EnhancedVideoGrid
        videos={trendingVideos}
        loading={isLoading}
        hasMore={currentPage < total_pages}
        onLoadMore={loadMoreVideos}
      />

      {/* Pagination Indicator */}
      {total_pages > 1 && (
        <motion.div 
          className="mt-8 text-center text-gray-400"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.5 }}
        >
          Showing page {currentPage} of {total_pages}
        </motion.div>
      )}
    </AnimatedLayout>
  );
}

export const getServerSideProps: GetServerSideProps = async ({ query }) => {
  const page = Number(query.page) || 1;
  const per_page = Number(query.per_page) || 24;

  try {
    const response = await fetch(
      `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/videos/trending?page=${page}&per_page=${per_page}`
    );

    if (!response.ok) {
      throw new Error(`Failed to fetch trending videos: ${response.statusText}`);
    }

    const data = await response.json();

    return {
      props: {
        videos: data.items || [],
        total: data.total || 0,
        page: data.page || 1,
        per_page: data.per_page || per_page,
        total_pages: data.total_pages || 1
      }
    };
  } catch (error) {
    console.error('Error fetching trending videos:', error);
    return {
      props: {
        videos: [],
        total: 0,
        page: 1,
        per_page: per_page,
        total_pages: 1
      }
    };
  }
};