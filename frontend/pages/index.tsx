import { useState, useEffect } from 'react';
import Head from 'next/head';
import Link from 'next/link';
import { GetStaticProps, NextPage } from 'next';
import { FaArrowRight } from 'react-icons/fa';
import apiService, { Video, Category } from '../services/api';
import VideoGrid from '../components/videos/VideoGrid';

interface HomePageProps {
  featuredVideos: Video[];
  trendingVideos: Video[];
  categories: Category[];
}

const HomePage: NextPage<HomePageProps> = ({ featuredVideos, trendingVideos, categories }) => {
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  return (
    <>
      <Head>
        <title>VibeStream - Watch Amazing Videos</title>
        <meta name="description" content="Discover and watch the best videos on VibeStream" />
      </Head>

      <main className="container mx-auto px-4 py-8">
        {/* Hero Section */}
        <section className="mb-12">
          <div className="bg-gray-800 rounded-lg p-8 md:p-12">
            <h1 className="text-3xl md:text-4xl font-bold mb-4">
              Welcome to VibeStream
            </h1>
            <p className="text-xl text-gray-300 mb-6">
              Discover and enjoy the best video content all in one place.
            </p>
            <div className="flex flex-wrap gap-4">
              <Link href="/trending" legacyBehavior>
                <a className="bg-red-600 hover:bg-red-700 text-white px-6 py-3 rounded-lg font-medium transition-colors">
                  Trending Videos
                </a>
              </Link>
              <Link href="/categories" legacyBehavior>
                <a className="bg-gray-700 hover:bg-gray-600 text-white px-6 py-3 rounded-lg font-medium transition-colors">
                  Browse Categories
                </a>
              </Link>
            </div>
          </div>
        </section>

        {/* Featured Videos Section */}
        {featuredVideos.length > 0 && (
          <section className="mb-12">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-2xl font-bold">Featured Videos</h2>
              <Link href="/featured" legacyBehavior>
                <a className="flex items-center text-blue-400 hover:text-blue-300 transition-colors">
                  <span className="mr-2">View All</span>
                  <FaArrowRight size={14} />
                </a>
              </Link>
            </div>
            <VideoGrid videos={featuredVideos} columns={4} />
          </section>
        )}

        {/* Trending Videos Section */}
        {trendingVideos.length > 0 && (
          <section className="mb-12">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-2xl font-bold">Trending Now</h2>
              <Link href="/trending" legacyBehavior>
                <a className="flex items-center text-blue-400 hover:text-blue-300 transition-colors">
                  <span className="mr-2">View All</span>
                  <FaArrowRight size={14} />
                </a>
              </Link>
            </div>
            <VideoGrid videos={trendingVideos} columns={4} />
          </section>
        )}

        {/* Categories Section */}
        <section className="mb-12">
          <h2 className="text-2xl font-bold mb-6">Browse Categories</h2>
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4">
            {categories.map(category => (
              <Link 
                key={category.id} 
                href={`/categories/${category.slug}`}
                legacyBehavior
              >
                <a className="bg-gray-800 hover:bg-gray-700 rounded-lg p-4 text-center transition-colors">
                  <h3 className="font-medium mb-1">{category.name}</h3>
                  <p className="text-sm text-gray-400 line-clamp-1">
                    {category.description || 'Explore videos'}
                  </p>
                </a>
              </Link>
            ))}
          </div>
        </section>
      </main>
    </>
  );
};

export const getStaticProps: GetStaticProps = async () => {
  try {
    // Fetch data in parallel
    const [featuredVideos, trendingVideos, categories] = await Promise.all([
      apiService.getFeaturedVideos(4),
      apiService.getTrendingVideos(4),
      apiService.getCategories()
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