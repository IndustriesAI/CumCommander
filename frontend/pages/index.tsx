import { useState, useEffect } from 'react';
import Head from 'next/head';
import Link from 'next/link';
import { GetStaticProps, NextPage } from 'next';
import { FaArrowRight } from 'react-icons/fa';
import { motion } from 'framer-motion';
import apiService, { Video, Category } from '../services/api';
import { useDataStore } from '../services/store';
import AnimatedVideoGrid from '../components/videos/AnimatedVideoGrid';
import AnimatedSection from '../components/sections/AnimatedSection';
import AnimatedCategoryGrid from '../components/categories/AnimatedCategoryGrid';

interface HomePageProps {
  featuredVideos: Video[];
  trendingVideos: Video[];
  categories: Category[];
}

const HomePage: NextPage<HomePageProps> = ({ featuredVideos, trendingVideos, categories }) => {
  const [mounted, setMounted] = useState(false);
  const dataStore = useDataStore();
  
  // Local state for client-side data updates
  const [clientFeaturedVideos, setClientFeaturedVideos] = useState<Video[]>(featuredVideos);
  const [clientTrendingVideos, setClientTrendingVideos] = useState<Video[]>(trendingVideos);
  const [clientCategories, setClientCategories] = useState<Category[]>(categories);

  useEffect(() => {
    setMounted(true);
    
    // Update data from store on client-side for fresher data
    const fetchClientData = async () => {
      // Only update if we have data in the store
      const storeFeatured = await dataStore.getFeaturedVideos(4);
      const storeTrending = await dataStore.getTrendingVideos(4);
      const storeCategories = await dataStore.getCategories();
      
      if (storeFeatured.length > 0) setClientFeaturedVideos(storeFeatured);
      if (storeTrending.length > 0) setClientTrendingVideos(storeTrending);
      if (storeCategories.length > 0) setClientCategories(storeCategories);
    };
    
    fetchClientData();
  }, []);

  return (
    <>
      <Head>
        <title>VibeStream - Watch Amazing Videos</title>
        <meta name="description" content="Discover and watch the best videos on VibeStream" />
        <meta property="og:title" content="VibeStream - Watch Amazing Videos" />
        <meta property="og:description" content="Discover and watch the best videos on VibeStream" />
        <meta property="og:type" content="website" />
      </Head>

      <main className="container mx-auto px-4 py-8">
        {/* Hero Section */}
        <motion.section
          className="mb-12"
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
        >
          <div className="bg-gray-800 rounded-lg p-8 md:p-12 shadow-lg">
            <motion.h1 
              className="text-3xl md:text-4xl font-bold mb-4 bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-purple-500"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.4, delay: 0.2 }}
            >
              Welcome to VibeStream
            </motion.h1>
            <motion.p 
              className="text-xl text-gray-300 mb-6"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ duration: 0.4, delay: 0.4 }}
            >
              Discover and enjoy the best video content all in one place.
            </motion.p>
            <motion.div 
              className="flex flex-wrap gap-4"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.4, delay: 0.6 }}
            >
              <Link href="/trending" legacyBehavior>
                <motion.a 
                  className="bg-red-600 hover:bg-red-700 text-white px-6 py-3 rounded-lg font-medium transition-colors shadow-md"
                  whileHover={{ scale: 1.05, boxShadow: "0px 5px 15px rgba(0, 0, 0, 0.2)" }}
                  whileTap={{ scale: 0.95 }}
                >
                  Trending Videos
                </motion.a>
              </Link>
              <Link href="/categories" legacyBehavior>
                <motion.a 
                  className="bg-gray-700 hover:bg-gray-600 text-white px-6 py-3 rounded-lg font-medium transition-colors shadow-md"
                  whileHover={{ scale: 1.05, boxShadow: "0px 5px 15px rgba(0, 0, 0, 0.2)" }}
                  whileTap={{ scale: 0.95 }}
                >
                  Browse Categories
                </motion.a>
              </Link>
            </motion.div>
          </div>
        </motion.section>

        {/* Featured Videos Section */}
        {clientFeaturedVideos.length > 0 && (
          <AnimatedSection title="Featured Videos" viewAllLink="/featured">
            <AnimatedVideoGrid videos={clientFeaturedVideos} columns={4} />
          </AnimatedSection>
        )}

        {/* Trending Videos Section */}
        {clientTrendingVideos.length > 0 && (
          <AnimatedSection title="Trending Now" viewAllLink="/trending">
            <AnimatedVideoGrid videos={clientTrendingVideos} columns={4} />
          </AnimatedSection>
        )}

        {/* Categories Section */}
        <AnimatedSection title="Browse Categories">
          <AnimatedCategoryGrid categories={clientCategories} columns={6} />
        </AnimatedSection>
      </main>
    </>
  );
};

export const getStaticProps: GetStaticProps = async () => {
  try {
    // Fetch data in parallel using server-side safe methods
    const [featuredVideos, trendingVideos, categories] = await Promise.all([
      apiService.fetchFeaturedVideos(4),
      apiService.fetchTrendingVideos(4),
      apiService.fetchCategories()
    ]);

    return {
      props: {
        featuredVideos,
        trendingVideos,
        categories
      },
      // Revalidate every hour
      revalidate: 3600
    };
  } catch (error) {
    console.error('Error fetching home page data:', error);
    
    // Return empty data on error
    return {
      props: {
        featuredVideos: [],
        trendingVideos: [],
        categories: []
      },
      revalidate: 60 // Try again sooner if there was an error
    };
  }
};

export default HomePage;