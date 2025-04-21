import { useState, useEffect } from 'react';
import { useRouter } from 'next/router';
import { GetServerSideProps } from 'next';
import Layout from '../../components/layout/Layout';
import VideoGrid from '../../components/videos/VideoGrid';
import { videosApi, categoriesApi, type Video, type Category, type PaginatedResponse } from '../../services/api';
import { FiChevronLeft, FiChevronRight } from 'react-icons/fi';

interface CategoryDetailProps {
  category?: Category;
  videos?: PaginatedResponse<Video>;
  error?: string;
}

export default function CategoryDetail({ category, videos, error }: CategoryDetailProps) {
  const router = useRouter();
  const { slug } = router.query;
  const [currentPage, setCurrentPage] = useState(videos?.page || 1);
  const [isLoading, setIsLoading] = useState(false);
  const [videoData, setVideoData] = useState(videos);
  
  // Handle page changes
  useEffect(() => {
    if (currentPage !== (videos?.page || 1) && slug && typeof slug === 'string') {
      const fetchPageData = async () => {
        try {
          setIsLoading(true);
          const data = await videosApi.getVideos({
            category_slug: slug,
            page: currentPage,
            per_page: 20
          });
          setVideoData(data);
          setIsLoading(false);
          
          // Scroll to top after page change
          window.scrollTo(0, 0);
        } catch (err) {
          console.error('Error fetching category videos:', err);
          setIsLoading(false);
        }
      };
      
      fetchPageData();
    }
  }, [currentPage, slug, videos?.page]);
  
  if (router.isFallback) {
    return (
      <Layout title="Loading... | VibeStream">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-300 dark:bg-dark-card rounded mb-8 w-1/3"></div>
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-6">
            {[...Array(8)].map((_, i) => (
              <div key={i} className="bg-gray-200 dark:bg-dark-card rounded-lg overflow-hidden">
                <div className="aspect-video bg-gray-300 dark:bg-dark-border"></div>
                <div className="p-3">
                  <div className="h-4 bg-gray-300 dark:bg-dark-border rounded mb-2"></div>
                  <div className="h-3 bg-gray-300 dark:bg-dark-border rounded w-3/4"></div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </Layout>
    );
  }
  
  if (error || !category) {
    return (
      <Layout title="Category Not Found | VibeStream">
        <div className="bg-red-100 dark:bg-red-900/20 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-400 p-6 rounded-lg mb-6">
          <h2 className="text-xl font-bold mb-2">Category Not Found</h2>
          <p>{error || 'The requested category does not exist or has been removed.'}</p>
        </div>
      </Layout>
    );
  }
  
  const currentVideos = videoData || videos;
  
  return (
    <Layout
      title={`${category.name} Videos | VibeStream`}
      description={category.description || `Watch ${category.name} videos on VibeStream. Browse our collection of ${category.name} content.`}
    >
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white capitalize mb-2">
          {category.name} Videos
        </h1>
        {category.description && (
          <p className="text-gray-600 dark:text-gray-400">
            {category.description}
          </p>
        )}
      </div>
      
      <VideoGrid
        videos={currentVideos?.items || []}
        loading={isLoading}
        error={error}
        emptyMessage={`No videos found in the ${category.name} category.`}
      />
      
      {/* Pagination */}
      {currentVideos && currentVideos.pages > 1 && (
        <div className="mt-8 flex justify-center">
          <div className="flex items-center space-x-2">
            <button
              onClick={() => setCurrentPage(currentPage - 1)}
              disabled={currentPage === 1}
              className="px-4 py-2 border border-gray-300 dark:border-dark-border rounded-md text-gray-700 dark:text-gray-300 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <FiChevronLeft />
            </button>
            
            {/* Page numbers */}
            {Array.from({ length: Math.min(5, currentVideos.pages) }, (_, i) => {
              // Show pages around current page
              let pageNum = currentPage - 2 + i;
              if (pageNum < 1) pageNum += 5;
              if (pageNum > currentVideos.pages) pageNum -= 5;
              
              // Ensure we show valid page numbers
              if (pageNum < 1 || pageNum > currentVideos.pages) return null;
              
              return (
                <button
                  key={pageNum}
                  onClick={() => setCurrentPage(pageNum)}
                  className={`w-10 h-10 flex items-center justify-center rounded-md ${
                    pageNum === currentPage
                      ? 'bg-red-600 text-white'
                      : 'border border-gray-300 dark:border-dark-border text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-dark-card'
                  }`}
                >
                  {pageNum}
                </button>
              );
            })}
            
            <button
              onClick={() => setCurrentPage(currentPage + 1)}
              disabled={currentPage === currentVideos.pages}
              className="px-4 py-2 border border-gray-300 dark:border-dark-border rounded-md text-gray-700 dark:text-gray-300 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <FiChevronRight />
            </button>
          </div>
        </div>
      )}
    </Layout>
  );
}

export const getServerSideProps: GetServerSideProps = async (context) => {
  const { slug } = context.params || {};
  const page = Number(context.query.page) || 1;
  
  try {
    // Find the category by slug
    const categories = await categoriesApi.getCategories();
    const category = categories.find(c => c.slug === slug);
    
    if (!category) {
      return {
        props: {
          error: 'Category not found'
        }
      };
    }
    
    // Fetch videos for this category
    const videos = await videosApi.getVideos({
      category_slug: slug as string,
      page,
      per_page: 20
    });
    
    return {
      props: {
        category,
        videos
      }
    };
  } catch (error) {
    console.error('Error fetching category details:', error);
    return {
      props: {
        error: 'Failed to load category data. Please try again later.'
      }
    };
  }
};