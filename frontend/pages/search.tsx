import React, { useEffect, useState } from 'react';
import { GetServerSideProps } from 'next';
import { useRouter } from 'next/router';
import Layout from '../components/layout/Layout';
import VideoGrid from '../components/videos/VideoGrid';
import Pagination from '../components/common/Pagination';
import { Category, PaginatedResponse, Video, categoriesApi, videosApi } from '../services/api';
import { FiSearch } from 'react-icons/fi';

interface SearchPageProps {
  searchResults: PaginatedResponse<Video>;
  categories: Category[];
  searchQuery: string;
  error?: string;
}

export const getServerSideProps: GetServerSideProps<SearchPageProps> = async (context) => {
  const { q } = context.query;
  const page = Number(context.query.page) || 1;
  const perPage = Number(context.query.per_page) || 24;
  
  // If no search query provided, redirect to home
  if (!q) {
    return {
      redirect: {
        destination: '/',
        permanent: false,
      },
    };
  }
  
  try {
    const [searchResults, categories] = await Promise.all([
      videosApi.searchVideos(q as string, page, perPage),
      categoriesApi.getCategories(),
    ]);
    
    return {
      props: {
        searchResults,
        categories,
        searchQuery: q as string,
      },
    };
  } catch (error) {
    console.error('Error performing search:', error);
    return {
      props: {
        searchResults: { items: [], page: 1, per_page: perPage, total: 0, total_pages: 0 },
        categories: [],
        searchQuery: q as string,
        error: 'Failed to perform search. Please try again later.',
      },
    };
  }
};

const SearchPage: React.FC<SearchPageProps> = ({ 
  searchResults, 
  categories, 
  searchQuery,
  error 
}) => {
  const router = useRouter();
  const [query, setQuery] = useState(searchQuery);
  const currentPage = Number(router.query.page) || 1;
  
  // Update query state when URL parameter changes
  useEffect(() => {
    setQuery(searchQuery);
  }, [searchQuery]);
  
  // Handle pagination
  const handlePageChange = (page: number) => {
    router.push({
      pathname: router.pathname,
      query: { ...router.query, page },
    });
  };
  
  // Handle search form submission
  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim()) {
      router.push({
        pathname: '/search',
        query: { q: query.trim(), page: 1 },
      });
    }
  };
  
  return (
    <Layout 
      title={`Search: ${searchQuery} - VibeStream`}
      description={`Search results for "${searchQuery}" on VibeStream`}
      categories={categories}
    >
      <div className="container mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="text-2xl md:text-3xl font-bold text-gray-900 dark:text-white mb-6">
            Search Results
          </h1>
          
          {/* Search form */}
          <form onSubmit={handleSearch} className="mb-6 flex">
            <div className="relative flex-grow">
              <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
                <FiSearch className="text-gray-400" />
              </div>
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Search videos..."
                className="form-input pl-10 py-3 w-full"
              />
            </div>
            <button 
              type="submit" 
              className="btn btn-primary ml-2"
            >
              Search
            </button>
          </form>
          
          <div className="text-gray-600 dark:text-gray-400 mb-4">
            {searchResults.total === 0 ? (
              <p>No results found for "<span className="font-medium">{searchQuery}</span>"</p>
            ) : (
              <p>
                Found {searchResults.total} {searchResults.total === 1 ? 'result' : 'results'} for
                "<span className="font-medium">{searchQuery}</span>"
              </p>
            )}
          </div>
        </div>
        
        <VideoGrid 
          videos={searchResults.items}
          isLoading={false}
          error={error}
          columns={4}
          size="medium"
          emptyMessage={`No videos matching "${searchQuery}" were found.`}
        />
        
        {searchResults.total_pages > 1 && (
          <Pagination 
            currentPage={currentPage}
            totalPages={searchResults.total_pages}
            onPageChange={handlePageChange}
            pageSize={searchResults.per_page}
            totalItems={searchResults.total}
            showPageSize={true}
          />
        )}
      </div>
    </Layout>
  );
};

export default SearchPage;