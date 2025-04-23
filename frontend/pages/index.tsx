import { useState, useEffect } from 'react';
import { GetServerSideProps } from 'next';
import { motion } from 'framer-motion';
import AnimatedLayout from '../components/layout/AnimatedLayout';
import EnhancedVideoGrid from '../components/videos/EnhancedVideoGrid';
import EnhancedCategoryGrid from '../components/categories/EnhancedCategoryGrid';
import { fadeInScale, slideInBottom, staggerContainer } from '../utils/animations';
import FloatingAd from '../components/ads/FloatingAd';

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

interface Category {
  id: number;
  name: string;
  slug: string;
  description?: string;
  is_active: boolean;
  video_count?: number;
}

interface HomePageProps {
  featured: Video[];
  trending: Video[];
  newest: Video[];
  categories: Category[];
}

export default function Home({ featured, trending, newest, categories }: HomePageProps) {
  const [showAd, setShowAd] = useState<boolean>(false);
  const [isLoading, setIsLoading] = useState<boolean>(false);

  useEffect(() => {
    // Show ad with 40% probability after 7 seconds
    const timer = setTimeout(() => {
      if (Math.random() > 0.6) {
        setShowAd(true);
      }
    }, 7000);
    
    return () => clearTimeout(timer);
  }, []);

  return (
    <AnimatedLayout>
      {/* Hero Section with Featured Videos */}
      <section className="mb-12">
        <motion.div
          className="relative rounded-xl overflow-hidden"
          variants={fadeInScale}
          initial="hidden"
          animate="show"
          whileHover="hover"
        >
          {featured && featured.length > 0 && (
            <div className="relative aspect-video">
              <div 
                className="absolute inset-0 bg-center bg-cover bg-no-repeat"
                style={{ 
                  backgroundImage: `url(${featured[0].thumbnail_url})`,
                  filter: 'blur(3px)',
                  transform: 'scale(1.1)'
                }}
              />
              <div className="absolute inset-0 bg-black bg-opacity-60" />
              
              <div className="absolute inset-0 flex flex-col justify-center items-center p-6 text-center">
                <motion.h1 
                  className="text-3xl md:text-5xl font-bold mb-4 text-white"
                  initial={{ opacity: 0, y: -20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.5, delay: 0.2 }}
                >
                  Welcome to VibeStream
                </motion.h1>
                <motion.p 
                  className="text-lg md:text-xl text-white mb-8 max-w-2xl"
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ duration: 0.5, delay: 0.4 }}
                >
                  Discover the hottest videos and enjoy an immersive viewing experience
                </motion.p>
                
                <motion.div
                  className="flex flex-wrap justify-center gap-4"
                  variants={staggerContainer}
                  initial="hidden"
                  animate="show"
                >
                  <motion.a 
                    href="#trending"
                    className="bg-red-600 hover:bg-red-700 text-white font-bold py-3 px-6 rounded-full transition-colors"
                    variants={fadeInScale}
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                  >
                    Trending Videos
                  </motion.a>
                  <motion.a 
                    href="#categories"
                    className="bg-transparent border-2 border-white text-white font-bold py-3 px-6 rounded-full hover:bg-white hover:text-black transition-colors"
                    variants={fadeInScale}
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                  >
                    Browse Categories
                  </motion.a>
                </motion.div>
              </div>
            </div>
          )}
        </motion.div>
      </section>

      {/* Featured Videos Section */}
      <motion.section 
        className="mb-12"
        variants={slideInBottom}
        initial="hidden"
        animate="show"
        viewport={{ once: true }}
      >
        <EnhancedVideoGrid 
          videos={featured} 
          title="Featured Videos" 
          loading={isLoading}
        />
      </motion.section>

      {/* Trending Videos Section */}
      <motion.section 
        id="trending" 
        className="mb-12"
        variants={slideInBottom}
        initial="hidden"
        animate="show"
        viewport={{ once: true }}
      >
        <EnhancedVideoGrid 
          videos={trending} 
          title="Trending Now" 
          loading={isLoading}
        />
      </motion.section>

      {/* Categories Section */}
      <motion.section 
        id="categories" 
        className="mb-12"
        variants={slideInBottom}
        initial="hidden"
        animate="show"
        viewport={{ once: true }}
      >
        <EnhancedCategoryGrid 
          categories={categories} 
          title="Browse Categories" 
          loading={isLoading}
        />
      </motion.section>

      {/* New Videos Section */}
      <motion.section 
        className="mb-12"
        variants={slideInBottom}
        initial="hidden"
        animate="show"
        viewport={{ once: true }}
      >
        <EnhancedVideoGrid 
          videos={newest} 
          title="Recently Added" 
          loading={isLoading}
        />
      </motion.section>

      {/* Floating ad that appears conditionally */}
      {showAd && (
        <FloatingAd 
          position="bottom-right" 
          onClose={() => setShowAd(false)} 
        />
      )}
    </AnimatedLayout>
  );
}

export const getServerSideProps: GetServerSideProps = async () => {
  try {
    // Fetch featured videos
    const featuredRes = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/videos/featured?limit=4`);
    const featured = featuredRes.ok ? await featuredRes.json() : [];
    
    // Fetch trending videos
    const trendingRes = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/videos/trending?limit=8`);
    const trending = trendingRes.ok ? await trendingRes.json() : [];
    
    // Fetch newest videos
    const newestRes = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/videos/newest?limit=8`);
    const newest = newestRes.ok ? await newestRes.json() : [];
    
    // Fetch categories
    const categoriesRes = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/categories`);
    const categories = categoriesRes.ok ? await categoriesRes.json() : [];
    
    return {
      props: {
        featured,
        trending,
        newest,
        categories
      }
    };
  } catch (error) {
    console.error('Error fetching homepage data:', error);
    return {
      props: {
        featured: [],
        trending: [],
        newest: [],
        categories: []
      }
    };
  }
};