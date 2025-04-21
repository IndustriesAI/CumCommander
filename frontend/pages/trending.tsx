import { useState, useEffect } from 'react';
import { GetServerSideProps } from 'next';
import Layout from '../components/layout/Layout';
import VideoGrid from '../components/videos/VideoGrid';
import { videosApi, type Video, type PaginatedResponse } from '../services/api';
import { FiChevronLeft, FiChevronRight } from 'react-icons/fi';

interface TrendingProps {
  videos?: PaginatedResponse<Video>;
  error?: string;
}

export default function Trending({ videos, error }: TrendingProps) {
  const [currentPage, setCurrentPage] = useState(videos?.page || 1);
  const [isLoading, setIsLoading] = useState(false);
  const [videoData, setVideoData] = useState(videos);
  
  // Handle page changes
  useEffect(() => {
    if (currentPage !== (videos?.page || 1)) {
      const fetchPageData = async () => {
        try {
          setIsLoading(true);
          const data = await videosApi.getVideos({
            trending: true,
            page: currentPage,
            per_page: 20
          });
          setVideoData(data);
          setIsLoading(false);
          
          // Scroll to top after page change
          window.scrollTo(0, 0);
        } catch (err) {
          console.error('Error fetching trending videos:', err);
          setIsLoading(false);
        }
      };
      
      fetchPageData();
    }
  }, [currentPage, videos?.page]);
  
  const currentVideos = videoData || videos;
  
  return (
    <Layout
      title="Trending Videos | VibeStream"
      description="Watch the most popular and trending adult videos on VibeStream. Stay updated with what's hot right now."
    >
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">
          Trending Videos
        </h1>
        <p className="text-gray-600 dark:text-gray-400">
          The most viewed and liked videos from the past week
        </p>
      </div>
      
      <VideoGrid
        videos={currentVideos?.items || []}
        loading={isLoading}
        error={error}
        emptyMessage="No trending videos found at the moment."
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
  const page = Number(context.query.page) || 1;
  
  try {
    // Fetch trending videos
    const videos = await videosApi.getVideos({
      trending: true,
      page,
      per_page: 20
    });
    
    return {
      props: {
        videos
      }
    };
  } catch (error) {
    console.error('Error fetching trending videos:', error);
    return {
      props: {
        error: 'Failed to load trending videos. Please try again later.'
      }
    };
  }
};