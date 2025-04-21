import { useState, useEffect } from 'react';
import Layout from '../components/layout/Layout';
import VideoGrid from '../components/videos/VideoGrid';
import { videosApi, categoriesApi, type Video, type Category } from '../services/api';
import Link from 'next/link';
import { FiChevronRight } from 'react-icons/fi';

export default function Home() {
  const [featuredVideos, setFeaturedVideos] = useState<Video[]>([]);
  const [trendingVideos, setTrendingVideos] = useState<Video[]>([]);
  const [newestVideos, setNewestVideos] = useState<Video[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        
        // Fetch featured videos
        const featuredResponse = await videosApi.getVideos({
          featured: true,
          per_page: 4
        });
        setFeaturedVideos(featuredResponse.items);
        
        // Fetch trending videos
        const trendingResponse = await videosApi.getVideos({
          trending: true,
          per_page: 8
        });
        setTrendingVideos(trendingResponse.items);
        
        // Fetch newest videos
        const newestResponse = await videosApi.getVideos({
          sort: 'newest',
          per_page: 8
        });
        setNewestVideos(newestResponse.items);
        
        // Fetch categories
        const categoriesResponse = await categoriesApi.getCategories();
        setCategories(categoriesResponse);
        
        setLoading(false);
      } catch (err) {
        console.error('Error fetching data:', err);
        setError('Failed to load videos. Please try again later.');
        setLoading(false);
      }
    };
    
    fetchData();
  }, []);
  
  return (
    <Layout>
      {/* Hero Section - Featured Videos */}
      <section className="mb-12">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white">
            Featured Videos
          </h2>
        </div>
        
        <VideoGrid 
          videos={featuredVideos} 
          loading={loading && featuredVideos.length === 0}
          error={error || undefined}
        />
      </section>
      
      {/* Trending Videos */}
      <section className="mb-12">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white">
            Trending Videos
          </h2>
          <Link 
            href="/trending" 
            className="flex items-center text-red-600 hover:text-red-700 dark:text-red-500 dark:hover:text-red-400 text-sm font-medium"
          >
            View All
            <FiChevronRight className="ml-1" />
          </Link>
        </div>
        
        <VideoGrid 
          videos={trendingVideos} 
          loading={loading && trendingVideos.length === 0}
          error={error || undefined}
        />
      </section>
      
      {/* Newest Videos */}
      <section className="mb-12">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white">
            Newest Videos
          </h2>
          <Link 
            href="/newest" 
            className="flex items-center text-red-600 hover:text-red-700 dark:text-red-500 dark:hover:text-red-400 text-sm font-medium"
          >
            View All
            <FiChevronRight className="ml-1" />
          </Link>
        </div>
        
        <VideoGrid 
          videos={newestVideos} 
          loading={loading && newestVideos.length === 0}
          error={error || undefined}
        />
      </section>
      
      {/* Categories */}
      <section>
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white">
            Categories
          </h2>
          <Link 
            href="/categories" 
            className="flex items-center text-red-600 hover:text-red-700 dark:text-red-500 dark:hover:text-red-400 text-sm font-medium"
          >
            View All
            <FiChevronRight className="ml-1" />
          </Link>
        </div>
        
        {loading && categories.length === 0 ? (
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
            {[...Array(10)].map((_, i) => (
              <div key={i} className="bg-gray-200 dark:bg-dark-card h-20 rounded animate-pulse"></div>
            ))}
          </div>
        ) : error ? (
          <div className="bg-red-100 dark:bg-red-900/20 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-400 p-4 rounded-lg">
            <p>{error}</p>
          </div>
        ) : (
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
            {categories.slice(0, 10).map((category) => (
              <Link 
                key={category.id} 
                href={`/categories/${category.slug}`}
                className="bg-white dark:bg-dark-card rounded-lg shadow overflow-hidden hover:shadow-md transition-shadow"
              >
                <div className="p-4 text-center">
                  <h3 className="font-medium text-gray-900 dark:text-white capitalize">
                    {category.name}
                  </h3>
                </div>
              </Link>
            ))}
          </div>
        )}
      </section>
    </Layout>
  );
}