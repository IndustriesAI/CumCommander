import { useState, useEffect } from 'react';
import { GetServerSideProps } from 'next';
import Layout from '../components/layout/Layout';
import VideoGrid from '../components/videos/VideoGrid';
import CategoryGrid from '../components/categories/CategoryGrid';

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
    <Layout>
      {/* Hero Section with Featured Videos */}
      <section className="mb-12">
        <div className="relative rounded-xl overflow-hidden">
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
                <h1 className="text-3xl md:text-5xl font-bold mb-4 text-white">
                  Welcome to VibeStream
                </h1>
                <p className="text-lg md:text-xl text-white mb-8 max-w-2xl">
                  Discover the hottest videos and enjoy an immersive viewing experience
                </p>
                
                <div className="flex flex-wrap justify-center gap-4">
                  <a 
                    href="#trending"
                    className="bg-red-600 hover:bg-red-700 text-white font-bold py-3 px-6 rounded-full transition-colors"
                  >
                    Trending Videos
                  </a>
                  <a 
                    href="#categories"
                    className="bg-transparent border-2 border-white text-white font-bold py-3 px-6 rounded-full hover:bg-white hover:text-black transition-colors"
                  >
                    Browse Categories
                  </a>
                </div>
              </div>
            </div>
          )}
        </div>
      </section>

      {/* Featured Videos Section */}
      <section className="mb-12">
        <h2 className="text-2xl font-bold mb-6">Featured Videos</h2>
        <VideoGrid 
          videos={featured} 
        />
      </section>

      {/* Trending Videos Section */}
      <section id="trending" className="mb-12">
        <h2 className="text-2xl font-bold mb-6">Trending Now</h2>
        <VideoGrid 
          videos={trending} 
        />
      </section>

      {/* Categories Section */}
      <section id="categories" className="mb-12">
        <h2 className="text-2xl font-bold mb-6">Browse Categories</h2>
        <CategoryGrid 
          categories={categories} 
        />
      </section>

      {/* New Videos Section */}
      <section className="mb-12">
        <h2 className="text-2xl font-bold mb-6">Recently Added</h2>
        <VideoGrid 
          videos={newest} 
        />
      </section>

      {/* Floating ad that appears conditionally - replaced with static version */}
      {showAd && (
        <div className="fixed bottom-4 right-4 bg-gray-800 rounded-lg shadow-lg p-4 max-w-xs z-50">
          <div className="flex justify-between items-start mb-2">
            <p className="font-bold text-sm">Special Offer</p>
            <button 
              onClick={() => setShowAd(false)}
              className="text-gray-400 hover:text-white"
            >
              ✕
            </button>
          </div>
          <p className="text-sm mb-3">Upgrade to VibeStream Premium for an ad-free experience!</p>
          <a 
            href="/premium" 
            className="block w-full bg-blue-600 hover:bg-blue-700 text-center py-2 rounded text-sm font-bold transition-colors"
          >
            Learn More
          </a>
        </div>
      )}
    </Layout>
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