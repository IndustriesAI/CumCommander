import { useState } from 'react';
import { GetServerSideProps } from 'next';
import { useRouter } from 'next/router';
import { motion } from 'framer-motion';
import { BiArrowBack, BiFilter, BiSortAlt2 } from 'react-icons/bi';
import AnimatedLayout from '../../components/layout/AnimatedLayout';
import EnhancedVideoGrid from '../../components/videos/EnhancedVideoGrid';
import ContentDiscoverySlider from '../../components/discovery/ContentDiscoverySlider';
import { fadeInScale, slideInBottom, staggerContainer } from '../../utils/animations';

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
}

interface Category {
  id: number;
  name: string;
  slug: string;
  description?: string;
  is_active: boolean;
  video_count?: number;
}

interface CategoryPageProps {
  category: Category;
  videos: Video[];
  total: number;
  page: number;
  per_page: number;
  total_pages: number;
  similar_categories: Category[];
}

export default function CategoryPage({
  category,
  videos,
  total,
  page,
  per_page,
  total_pages,
  similar_categories
}: CategoryPageProps) {
  const router = useRouter();
  const [currentPage, setCurrentPage] = useState<number>(page);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [categoryVideos, setCategoryVideos] = useState<Video[]>(videos);

  // Load more videos when scrolling to bottom
  const loadMoreVideos = async () => {
    if (currentPage >= total_pages || isLoading) return;
    
    setIsLoading(true);
    
    try {
      const nextPage = currentPage + 1;
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/categories/${category.slug}/videos?page=${nextPage}&per_page=${per_page}`
      );
      
      if (response.ok) {
        const newVideosData = await response.json();
        setCategoryVideos([...categoryVideos, ...newVideosData.items]);
        setCurrentPage(nextPage);
      }
    } catch (error) {
      console.error('Error loading more videos:', error);
    } finally {
      setIsLoading(false);
    }
  };

  // Go back to categories page
  const handleBackClick = () => {
    router.push('/categories');
  };

  // Random color for the category banner
  const getBannerColor = () => {
    const colors = [
      'from-blue-600 to-blue-800',
      'from-purple-600 to-purple-800',
      'from-red-600 to-red-800',
      'from-green-600 to-green-800',
      'from-pink-600 to-pink-800',
      'from-yellow-600 to-yellow-800',
      'from-indigo-600 to-indigo-800',
    ];
    
    // Use the category ID to pick a consistent color
    return colors[category.id % colors.length];
  };

  return (
    <AnimatedLayout
      title={`${category.name} Videos - VibeStream`}
      description={category.description || `Watch ${category.name} videos on VibeStream`}
    >
      {/* Category Banner */}
      <motion.div 
        className={`relative rounded-xl overflow-hidden bg-gradient-to-r ${getBannerColor()} mb-8`}
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <div className="p-8 md:p-12">
          <div className="flex flex-wrap items-center justify-between">
            <div className="mb-4 md:mb-0">
              <motion.button
                onClick={handleBackClick}
                className="inline-flex items-center text-white opacity-80 hover:opacity-100 mb-4"
                whileHover={{ x: -3 }}
                whileTap={{ scale: 0.98 }}
              >
                <BiArrowBack className="mr-2" /> Back to Categories
              </motion.button>
              
              <motion.div 
                variants={slideInBottom}
                initial="hidden"
                animate="show"
              >
                <h1 className="text-3xl md:text-4xl font-bold text-white mb-2">{category.name}</h1>
                {category.description && (
                  <p className="text-white text-opacity-90 max-w-3xl">{category.description}</p>
                )}
              </motion.div>
            </div>
            
            <motion.div
              className="flex flex-col items-center md:items-end"
              variants={fadeInScale}
              initial="hidden"
              animate="show"
            >
              <div className="text-4xl font-bold text-white">{total.toLocaleString()}</div>
              <div className="text-white text-opacity-80">Videos</div>
            </motion.div>
          </div>
        </div>
      </motion.div>
      
      {/* Filter and Sort Controls */}
      <motion.div 
        className="flex justify-end mb-6"
        initial={{ opacity: 0, y: -10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3 }}
      >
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
      
      {/* Videos Grid */}
      <motion.section 
        className="mb-12"
        variants={staggerContainer}
        initial="hidden"
        animate="show"
      >
        <motion.div variants={fadeInScale}>
          <EnhancedVideoGrid
            videos={categoryVideos}
            loading={isLoading}
            hasMore={currentPage < total_pages}
            onLoadMore={loadMoreVideos}
          />
        </motion.div>
      </motion.section>
      
      {/* Similar Categories Section */}
      {similar_categories.length > 0 && (
        <motion.section 
          className="mb-12"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5, duration: 0.5 }}
        >
          <h2 className="text-2xl font-bold mb-6">Similar Categories</h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {similar_categories.map((similarCategory, index) => (
              <motion.div
                key={similarCategory.id}
                className="bg-gray-800 rounded-lg overflow-hidden cursor-pointer hover:bg-gray-700 transition-colors"
                whileHover={{ scale: 1.03, y: -5 }}
                whileTap={{ scale: 0.98 }}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
                onClick={() => router.push(`/categories/${similarCategory.slug}`)}
              >
                <div className="p-4">
                  <h3 className="text-lg font-semibold text-white mb-1">{similarCategory.name}</h3>
                  <div className="text-sm text-gray-400">{similarCategory.video_count || 0} videos</div>
                </div>
              </motion.div>
            ))}
          </div>
        </motion.section>
      )}
      
      {/* Discovery Recommendation Section */}
      {videos.length > 4 && (
        <motion.section 
          className="mb-8"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.7, duration: 0.5 }}
        >
          <ContentDiscoverySlider
            title="Popular in this Category"
            description="Most viewed videos in this category"
            videos={videos.slice(0, 10).sort((a, b) => b.views - a.views)}
            slidesToShow={4}
            autoplay={true}
          />
        </motion.section>
      )}
    </AnimatedLayout>
  );
}

export const getServerSideProps: GetServerSideProps = async ({ params }) => {
  const slug = params?.slug as string;
  const page = 1;
  const per_page = 24;

  try {
    // Fetch category details
    const categoryResponse = await fetch(
      `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/categories/slug/${slug}`
    );
    
    if (!categoryResponse.ok) {
      throw new Error(`Category not found: ${categoryResponse.statusText}`);
    }
    
    const category = await categoryResponse.json();
    
    // Fetch category videos
    const videosResponse = await fetch(
      `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/categories/${slug}/videos?page=${page}&per_page=${per_page}`
    );
    
    if (!videosResponse.ok) {
      throw new Error(`Failed to fetch videos: ${videosResponse.statusText}`);
    }
    
    const videosData = await videosResponse.json();
    
    // Fetch similar categories
    const similarResponse = await fetch(
      `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/categories/similar/${category.id}?limit=4`
    );
    
    const similarCategories = similarResponse.ok ? await similarResponse.json() : [];
    
    return {
      props: {
        category,
        videos: videosData.items || [],
        total: videosData.total || 0,
        page: videosData.page || 1,
        per_page: videosData.per_page || per_page,
        total_pages: videosData.total_pages || 1,
        similar_categories: similarCategories
      }
    };
  } catch (error) {
    console.error('Error fetching category data:', error);
    return { notFound: true };
  }
};