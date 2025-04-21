import { useState, useEffect } from 'react';
import { useRouter } from 'next/router';
import Layout from '../components/layout/Layout';
import VideoGrid from '../components/videos/VideoGrid';
import { videosApi, type Video, type PaginatedResponse } from '../services/api';
import { FiChevronLeft, FiChevronRight, FiSearch } from 'react-icons/fi';

export default function Search() {
  const router = useRouter();
  const { q } = router.query;
  const query = typeof q === 'string' ? q : '';
  const initialPage = Number(router.query.page) || 1;
  
  const [currentPage, setCurrentPage] = useState(initialPage);
  const [searchQuery, setSearchQuery] = useState(query);
  const [isLoading, setIsLoading] = useState(false);
  const [videos, setVideos] = useState<PaginatedResponse<Video> | null>(null);
  const [error, setError] = useState<string | null>(null);
  
  // Search function
  const handleSearch = async (page = 1) => {
    if (!searchQuery.trim()) return;
    
    try {
      setIsLoading(true);
      setError(null);
      
      const results = await videosApi.searchVideos(searchQuery, page);
      setVideos(results);
      setIsLoading(false);
      
      // Update URL with query
      router.push({
        pathname: '/search',
        query: { q: searchQuery, page }
      }, undefined, { shallow: true });
      
      // Scroll to top after search
      window.scrollTo(0, 0);
    } catch (err) {
      console.error('Error searching videos:', err);
      setError('Failed to load search results. Please try again later.');
      setIsLoading(false);
    }
  };
  
  // Handle initial search when query changes
  useEffect(() => {
    if (query) {
      setSearchQuery(query);
      handleSearch(initialPage);
    }
  }, [query, initialPage]);
  
  // Handle form submission
  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setCurrentPage(1);
    handleSearch(1);
  };
  
  // Handle page changes
  const handlePageChange = (page: number) => {
    setCurrentPage(page);
    handleSearch(page);
  };
  
  return (
    <Layout
      title={query ? `Search: ${query} | VibeStream` : 'Search Videos | VibeStream'}
      description={query ? `Search results for "${query}" on VibeStream.` : 'Search for adult videos on VibeStream.'}
    >
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-6">
          {query ? `Search Results: "${query}"` : 'Search Videos'}
        </h1>
        
        {/* Search form */}
        <form onSubmit={handleSubmit} className="mb-8">
          <div className="flex max-w-xl">
            <div className="relative flex-grow">
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search videos..."
                className="w-full px-4 py-3 pl-10 border border-gray-300 dark:border-dark-border rounded-l-md focus:outline-none focus:ring-2 focus:ring-red-500 dark:focus:ring-red-600 dark:bg-dark-card"
              />
              <FiSearch className="absolute left-3 top-3.5 text-gray-500 dark:text-gray-400" />
            </div>
            <button
              type="submit"
              className="bg-red-600 hover:bg-red-700 text-white px-6 py-3 rounded-r-md font-medium"
            >
              Search
            </button>
          </div>
        </form>
      </div>
      
      {/* Search results */}
      {query ? (
        <VideoGrid
          videos={videos?.items || []}
          loading={isLoading}
          error={error || undefined}
          emptyMessage={`No videos found for "${query}". Try a different search term.`}
        />
      ) : (
        <div className="bg-gray-100 dark:bg-dark-card border border-gray-200 dark:border-dark-border p-8 rounded-lg text-center">
          <p className="text-gray-600 dark:text-gray-400">
            Enter a search term to find videos.
          </p>
        </div>
      )}
      
      {/* Pagination */}
      {videos && videos.pages > 1 && (
        <div className="mt-8 flex justify-center">
          <div className="flex items-center space-x-2">
            <button
              onClick={() => handlePageChange(currentPage - 1)}
              disabled={currentPage === 1}
              className="px-4 py-2 border border-gray-300 dark:border-dark-border rounded-md text-gray-700 dark:text-gray-300 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <FiChevronLeft />
            </button>
            
            {/* Page numbers */}
            {Array.from({ length: Math.min(5, videos.pages) }, (_, i) => {
              // Show pages around current page
              let pageNum = currentPage - 2 + i;
              if (pageNum < 1) pageNum += 5;
              if (pageNum > videos.pages) pageNum -= 5;
              
              // Ensure we show valid page numbers
              if (pageNum < 1 || pageNum > videos.pages) return null;
              
              return (
                <button
                  key={pageNum}
                  onClick={() => handlePageChange(pageNum)}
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
              onClick={() => handlePageChange(currentPage + 1)}
              disabled={currentPage === videos.pages}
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