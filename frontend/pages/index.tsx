import { GetServerSideProps } from 'next';
import Head from 'next/head';
import { useState } from 'react';
import Layout from '../components/layout/Layout';
import VideoGrid from '../components/videos/VideoGrid';
import CategoryList from '../components/categories/CategoryList';
import FeaturedVideos from '../components/videos/FeaturedVideos';
import { Video, Category, videosApi, categoriesApi } from '../services/api';

interface HomePageProps {
  trendingVideos: Video[];
  newestVideos: Video[];
  featuredVideos: Video[];
  categories: Category[];
  error?: string;
}

const HomePage = ({ 
  trendingVideos, 
  newestVideos, 
  featuredVideos, 
  categories, 
  error 
}: HomePageProps) => {
  const [activeTab, setActiveTab] = useState<'trending' | 'newest'>('trending');

  return (
    <Layout>
      <Head>
        <title>VibeStream - Adult Content Aggregation Platform</title>
        <meta name="description" content="Discover and enjoy curated adult content." />
      </Head>

      {/* Featured Videos Carousel */}
      {featuredVideos && featuredVideos.length > 0 && (
        <section className="mb-8">
          <FeaturedVideos videos={featuredVideos} />
        </section>
      )}

      <div className="container mx-auto px-4">
        <div className="flex flex-col md:flex-row gap-8">
          {/* Main Content */}
          <div className="md:w-3/4">
            {error ? (
              <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
                <p>{error}</p>
              </div>
            ) : (
              <>
                {/* Tabs for Trending/Newest */}
                <div className="border-b border-gray-700 mb-6">
                  <nav className="flex space-x-8">
                    <button
                      className={`py-3 px-1 font-medium text-sm border-b-2 ${
                        activeTab === 'trending'
                          ? 'border-blue-500 text-blue-500'
                          : 'border-transparent text-gray-400 hover:text-gray-300'
                      }`}
                      onClick={() => setActiveTab('trending')}
                    >
                      Trending
                    </button>
                    <button
                      className={`py-3 px-1 font-medium text-sm border-b-2 ${
                        activeTab === 'newest'
                          ? 'border-blue-500 text-blue-500'
                          : 'border-transparent text-gray-400 hover:text-gray-300'
                      }`}
                      onClick={() => setActiveTab('newest')}
                    >
                      Newest
                    </button>
                  </nav>
                </div>

                {/* Video Grid */}
                {activeTab === 'trending' && trendingVideos && trendingVideos.length > 0 && (
                  <VideoGrid videos={trendingVideos} />
                )}

                {activeTab === 'newest' && newestVideos && newestVideos.length > 0 && (
                  <VideoGrid videos={newestVideos} />
                )}

                {((activeTab === 'trending' && (!trendingVideos || trendingVideos.length === 0)) ||
                  (activeTab === 'newest' && (!newestVideos || newestVideos.length === 0))) && (
                  <div className="text-center py-12">
                    <p className="text-gray-400">No videos found.</p>
                  </div>
                )}
              </>
            )}
          </div>

          {/* Sidebar */}
          <div className="md:w-1/4">
            <div className="bg-gray-800 rounded-lg p-4 mb-6">
              <h2 className="text-xl font-bold mb-4">Categories</h2>
              <CategoryList categories={categories} />
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
};

export const getServerSideProps: GetServerSideProps<HomePageProps> = async () => {
  try {
    // Fetch all required data in parallel
    const [trendingVideos, newestVideos, featuredVideos, categories] = await Promise.all([
      videosApi.getTrendingVideos(12),
      videosApi.getNewestVideos(12),
      videosApi.getFeaturedVideos(5),
      categoriesApi.getCategories(),
    ]);

    return {
      props: {
        trendingVideos,
        newestVideos,
        featuredVideos,
        categories,
      },
    };
  } catch (error) {
    console.error('Error fetching home page data:', error);
    return {
      props: {
        trendingVideos: [],
        newestVideos: [],
        featuredVideos: [],
        categories: [],
        error: 'Failed to load content. Please try again later.',
      },
    };
  }
};

export default HomePage;