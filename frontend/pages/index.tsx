import { GetServerSideProps } from 'next';
import Link from 'next/link';
import Layout from '../components/layout/Layout';
import VideoGrid from '../components/videos/VideoGrid';
import { videosApi, categoriesApi, type Video, type Category, type PaginatedResponse } from '../services/api';
import { FiArrowRight, FiGrid } from 'react-icons/fi';

interface HomeProps {
  featuredVideos?: PaginatedResponse<Video>;
  trendingVideos?: PaginatedResponse<Video>;
  newestVideos?: PaginatedResponse<Video>;
  categories?: Category[];
  error?: string;
}

export default function Home({ 
  featuredVideos, 
  trendingVideos, 
  newestVideos, 
  categories = [],
  error 
}: HomeProps) {
  if (error) {
    return (
      <Layout>
        <div className="bg-red-100 dark:bg-red-900/20 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-400 p-6 rounded-lg mb-6">
          <h2 className="text-xl font-bold mb-2">Error</h2>
          <p>{error}</p>
        </div>
      </Layout>
    );
  }
  
  return (
    <Layout>
      {/* Hero Section with Featured Videos */}
      <section className="mb-12">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Featured Videos</h2>
          <Link 
            href="/featured"
            className="flex items-center text-red-600 dark:text-red-400 hover:underline"
          >
            <span className="mr-1">View All</span>
            <FiArrowRight size={16} />
          </Link>
        </div>
        
        <VideoGrid 
          videos={featuredVideos?.items || []} 
          featured={true}
          loading={!featuredVideos}
          emptyMessage="No featured videos available at the moment."
        />
      </section>
      
      {/* Categories Section */}
      <section className="mb-12">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Categories</h2>
          <Link 
            href="/categories"
            className="flex items-center text-red-600 dark:text-red-400 hover:underline"
          >
            <span className="mr-1">View All</span>
            <FiArrowRight size={16} />
          </Link>
        </div>
        
        {categories.length === 0 ? (
          <div className="bg-gray-100 dark:bg-dark-card border border-gray-200 dark:border-dark-border p-8 rounded-lg text-center">
            <p className="text-gray-500 dark:text-gray-400">No categories found.</p>
          </div>
        ) : (
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-4">
            {categories.slice(0, 12).map((category) => (
              <Link 
                key={category.id}
                href={`/categories/${category.slug}`}
                className="bg-white dark:bg-dark-card rounded-lg overflow-hidden shadow hover:shadow-md transition-shadow text-center p-4 group"
              >
                <div className="flex justify-center items-center mb-3 w-12 h-12 bg-red-100 dark:bg-red-900/20 rounded-full mx-auto">
                  <FiGrid className="text-red-600 dark:text-red-400" size={20} />
                </div>
                <h3 className="text-gray-900 dark:text-white font-medium group-hover:text-red-600 dark:group-hover:text-red-400 transition-colors capitalize">
                  {category.name}
                </h3>
              </Link>
            ))}
          </div>
        )}
      </section>
      
      {/* Trending Section */}
      <section className="mb-12">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Trending Now</h2>
          <Link 
            href="/trending"
            className="flex items-center text-red-600 dark:text-red-400 hover:underline"
          >
            <span className="mr-1">View All</span>
            <FiArrowRight size={16} />
          </Link>
        </div>
        
        <VideoGrid 
          videos={trendingVideos?.items || []} 
          loading={!trendingVideos}
          emptyMessage="No trending videos available at the moment."
          columns={4}
        />
      </section>
      
      {/* Newest Section */}
      <section className="mb-12">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Newest Videos</h2>
          <Link 
            href="/newest"
            className="flex items-center text-red-600 dark:text-red-400 hover:underline"
          >
            <span className="mr-1">View All</span>
            <FiArrowRight size={16} />
          </Link>
        </div>
        
        <VideoGrid 
          videos={newestVideos?.items || []} 
          loading={!newestVideos}
          emptyMessage="No new videos available at the moment."
          columns={4}
        />
      </section>
    </Layout>
  );
}

export const getServerSideProps: GetServerSideProps = async () => {
  try {
    // Fetch data in parallel
    const [featuredVideosResponse, trendingVideosResponse, newestVideosResponse, categoriesResponse] = await Promise.all([
      videosApi.getVideos({ featured: true, per_page: 5 }),
      videosApi.getVideos({ trending: true, per_page: 8 }),
      videosApi.getVideos({ sort: 'newest', per_page: 8 }),
      categoriesApi.getCategories()
    ]);
    
    return {
      props: {
        featuredVideos: featuredVideosResponse,
        trendingVideos: trendingVideosResponse,
        newestVideos: newestVideosResponse,
        categories: categoriesResponse
      }
    };
  } catch (error) {
    console.error('Error fetching home page data:', error);
    return {
      props: {
        error: 'Failed to load content. Please try again later.'
      }
    };
  }
};