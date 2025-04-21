import React, { useState, useEffect } from 'react';
import { GetServerSideProps } from 'next';
import Link from 'next/link';
import Layout from '../components/layout/Layout';
import VideoGrid from '../components/videos/VideoGrid';
import { 
  Category, 
  Video, 
  PaginatedResponse, 
  categoriesApi, 
  videosApi 
} from '../services/api';
import { FiChevronRight } from 'react-icons/fi';

interface HomePageProps {
  featuredVideos: Video[];
  trendingVideos: Video[];
  newestVideos: Video[];
  categories: Category[];
  error?: string;
}

export const getServerSideProps: GetServerSideProps<HomePageProps> = async () => {
  try {
    // Fetch all data in parallel
    const [featuredResponse, trendingResponse, newestResponse, categories] = await Promise.all([
      videosApi.getFeaturedVideos(1, 8),
      videosApi.getTrendingVideos(1, 8),
      videosApi.getNewestVideos(1, 12),
      categoriesApi.getCategories(),
    ]);

    return {
      props: {
        featuredVideos: featuredResponse.items,
        trendingVideos: trendingResponse.items,
        newestVideos: newestResponse.items,
        categories,
      },
    };
  } catch (error) {
    console.error('Error fetching homepage data:', error);
    return {
      props: {
        featuredVideos: [],
        trendingVideos: [],
        newestVideos: [],
        categories: [],
        error: 'Failed to load homepage data. Please try again later.',
      },
    };
  }
};

const HomePage: React.FC<HomePageProps> = ({
  featuredVideos,
  trendingVideos,
  newestVideos,
  categories,
  error,
}) => {
  const [isLoading, setIsLoading] = useState(false);
  
  // Section component for code reuse
  const Section = ({ 
    title, 
    videos, 
    viewAllLink, 
    columns = 4,
    size = 'medium'
  }: { 
    title: string; 
    videos: Video[]; 
    viewAllLink: string;
    columns?: 2 | 3 | 4 | 5;
    size?: 'small' | 'medium' | 'large';
  }) => (
    <section className="mb-12">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl md:text-2xl font-bold text-gray-900 dark:text-white">
          {title}
        </h2>
        <Link 
          href={viewAllLink}
          className="flex items-center text-red-600 dark:text-red-500 hover:underline"
        >
          View All <FiChevronRight className="ml-1" />
        </Link>
      </div>
      
      <VideoGrid 
        videos={videos}
        isLoading={isLoading}
        columns={columns}
        size={size}
        emptyMessage={`No ${title.toLowerCase()} videos available.`}
      />
    </section>
  );
  
  return (
    <Layout title="VibeStream - Discover Amazing Videos" categories={categories}>
      <div className="container mx-auto px-4 py-8">
        {error && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-8">
            <p>{error}</p>
          </div>
        )}
        
        {/* Featured Videos Section */}
        {featuredVideos.length > 0 && (
          <Section 
            title="Featured Videos" 
            videos={featuredVideos} 
            viewAllLink="/trending" 
            columns={4}
            size="large"
          />
        )}
        
        {/* Trending Videos Section */}
        <Section 
          title="Trending Videos" 
          videos={trendingVideos} 
          viewAllLink="/trending" 
          columns={4}
        />
        
        {/* Newest Videos Section */}
        <Section 
          title="Newest Videos" 
          videos={newestVideos} 
          viewAllLink="/newest" 
          columns={4}
        />
        
        {/* Categories Section */}
        <section className="mb-12">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl md:text-2xl font-bold text-gray-900 dark:text-white">
              Popular Categories
            </h2>
            <Link 
              href="/categories"
              className="flex items-center text-red-600 dark:text-red-500 hover:underline"
            >
              View All <FiChevronRight className="ml-1" />
            </Link>
          </div>
          
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {categories.slice(0, 8).map(category => (
              <Link
                key={category.id}
                href={`/categories/${category.slug}`}
                className="bg-gray-200 dark:bg-gray-800 rounded-md overflow-hidden transition-transform hover:scale-[1.02]"
              >
                <div className="p-4 text-center">
                  <h3 className="text-lg font-medium text-gray-900 dark:text-white">
                    {category.name}
                  </h3>
                </div>
              </Link>
            ))}
          </div>
        </section>
      </div>
    </Layout>
  );
};

export default HomePage;