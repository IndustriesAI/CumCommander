import React from 'react';
import { GetServerSideProps } from 'next';
import { useRouter } from 'next/router';
import Layout from '../components/layout/Layout';
import VideoGrid from '../components/videos/VideoGrid';
import Pagination from '../components/common/Pagination';
import { Category, PaginatedResponse, Video, categoriesApi, videosApi } from '../services/api';

interface TrendingPageProps {
  videos: PaginatedResponse<Video>;
  categories: Category[];
  error?: string;
}

export const getServerSideProps: GetServerSideProps<TrendingPageProps> = async (context) => {
  const page = Number(context.query.page) || 1;
  const perPage = Number(context.query.per_page) || 24;
  
  try {
    const [videos, categories] = await Promise.all([
      videosApi.getTrendingVideos(page, perPage),
      categoriesApi.getCategories(),
    ]);
    
    return {
      props: {
        videos,
        categories,
      },
    };
  } catch (error) {
    console.error('Error fetching trending videos:', error);
    return {
      props: {
        videos: { items: [], page: 1, per_page: perPage, total: 0, total_pages: 0 },
        categories: [],
        error: 'Failed to load trending videos. Please try again later.',
      },
    };
  }
};

const TrendingPage: React.FC<TrendingPageProps> = ({ videos, categories, error }) => {
  const router = useRouter();
  const currentPage = Number(router.query.page) || 1;
  
  // Handle pagination
  const handlePageChange = (page: number) => {
    router.push({
      pathname: router.pathname,
      query: { ...router.query, page },
    });
  };
  
  return (
    <Layout 
      title="Trending Videos - VibeStream"
      description="Explore the currently trending videos on VibeStream"
      categories={categories}
    >
      <div className="container mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="text-2xl md:text-3xl font-bold text-gray-900 dark:text-white mb-4">
            Trending Videos
          </h1>
          <p className="text-gray-600 dark:text-gray-400 mb-4">
            Discover the hottest and most popular videos right now on VibeStream.
          </p>
          <div className="text-sm text-gray-600 dark:text-gray-400">
            {videos.total} videos found
          </div>
        </div>
        
        <VideoGrid 
          videos={videos.items}
          isLoading={false}
          error={error}
          columns={4}
          size="medium"
          emptyMessage="No trending videos available at the moment."
        />
        
        {videos.total_pages > 1 && (
          <Pagination 
            currentPage={currentPage}
            totalPages={videos.total_pages}
            onPageChange={handlePageChange}
            pageSize={videos.per_page}
            totalItems={videos.total}
            showPageSize={true}
          />
        )}
      </div>
    </Layout>
  );
};

export default TrendingPage;