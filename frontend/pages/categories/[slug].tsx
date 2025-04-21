import React, { useState } from 'react';
import { GetServerSideProps } from 'next';
import Layout from '../../components/layout/Layout';
import VideoGrid from '../../components/videos/VideoGrid';
import Pagination from '../../components/common/Pagination';
import { Category, PaginatedResponse, Video, categoriesApi } from '../../services/api';
import { useRouter } from 'next/router';

interface CategoryPageProps {
  category: Category;
  videos: PaginatedResponse<Video>;
  categories: Category[];
  error?: string;
}

export const getServerSideProps: GetServerSideProps<CategoryPageProps> = async (context) => {
  const { slug } = context.params || {};
  const page = Number(context.query.page) || 1;
  const perPage = Number(context.query.per_page) || 24;
  
  if (!slug) {
    return {
      notFound: true,
    };
  }
  
  try {
    const [category, videos, categories] = await Promise.all([
      categoriesApi.getCategory(slug as string),
      categoriesApi.getCategoryVideos(slug as string, page, perPage),
      categoriesApi.getCategories(),
    ]);
    
    return {
      props: {
        category,
        videos,
        categories,
      },
    };
  } catch (error) {
    console.error('Error fetching category data:', error);
    return {
      props: {
        category: { id: 0, name: '', slug: slug as string },
        videos: { items: [], page: 1, per_page: perPage, total: 0, total_pages: 0 },
        categories: [],
        error: 'Failed to load category data. Please try again later.',
      },
    };
  }
};

const CategoryPage: React.FC<CategoryPageProps> = ({ category, videos, categories, error }) => {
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
      title={`${category.name} Videos - VibeStream`}
      description={category.description || `Browse ${category.name} videos on VibeStream`}
      categories={categories}
    >
      <div className="container mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="text-2xl md:text-3xl font-bold text-gray-900 dark:text-white mb-4">
            {category.name} Videos
          </h1>
          {category.description && (
            <p className="text-gray-600 dark:text-gray-400 mb-4">
              {category.description}
            </p>
          )}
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
          emptyMessage={`No videos found in the ${category.name} category.`}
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

export default CategoryPage;