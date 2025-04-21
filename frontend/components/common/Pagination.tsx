import React from 'react';
import { FiChevronLeft, FiChevronRight, FiChevronsLeft, FiChevronsRight } from 'react-icons/fi';

interface PaginationProps {
  currentPage: number;
  totalPages: number;
  onPageChange: (page: number) => void;
  pageSize?: number;
  totalItems?: number;
  showPageSize?: boolean;
}

const Pagination: React.FC<PaginationProps> = ({
  currentPage,
  totalPages,
  onPageChange,
  pageSize = 24,
  totalItems = 0,
  showPageSize = false,
}) => {
  // Calculate visible page numbers
  const getVisiblePages = () => {
    const MAX_VISIBLE = 5;
    
    if (totalPages <= MAX_VISIBLE) {
      return Array.from({ length: totalPages }, (_, i) => i + 1);
    }
    
    // Always show current page and some pages around it
    let startPage = Math.max(1, currentPage - Math.floor(MAX_VISIBLE / 2));
    let endPage = startPage + MAX_VISIBLE - 1;
    
    if (endPage > totalPages) {
      endPage = totalPages;
      startPage = Math.max(1, endPage - MAX_VISIBLE + 1);
    }
    
    return Array.from({ length: endPage - startPage + 1 }, (_, i) => startPage + i);
  };
  
  const visiblePages = getVisiblePages();
  
  // Calculate item ranges for display
  const firstItemIndex = (currentPage - 1) * pageSize + 1;
  const lastItemIndex = Math.min(currentPage * pageSize, totalItems);
  
  // No pagination needed for single page
  if (totalPages <= 1) {
    return null;
  }
  
  return (
    <div className="mt-8 flex flex-col items-center">
      {/* Item counts */}
      {showPageSize && totalItems > 0 && (
        <div className="text-sm text-gray-600 dark:text-gray-400 mb-3">
          Showing {firstItemIndex}-{lastItemIndex} of {totalItems} items
        </div>
      )}
      
      <div className="flex items-center">
        {/* Previous page button */}
        <button
          onClick={() => onPageChange(1)}
          disabled={currentPage === 1}
          className={`p-2 rounded-l-md border border-r-0 ${
            currentPage === 1
              ? 'bg-gray-100 text-gray-400 dark:bg-gray-800 dark:text-gray-600 cursor-not-allowed'
              : 'bg-white text-gray-700 hover:bg-gray-50 dark:bg-gray-800 dark:text-gray-300 dark:hover:bg-gray-700'
          }`}
          aria-label="First page"
        >
          <FiChevronsLeft />
        </button>
        
        <button
          onClick={() => onPageChange(currentPage - 1)}
          disabled={currentPage === 1}
          className={`p-2 border border-r-0 ${
            currentPage === 1
              ? 'bg-gray-100 text-gray-400 dark:bg-gray-800 dark:text-gray-600 cursor-not-allowed'
              : 'bg-white text-gray-700 hover:bg-gray-50 dark:bg-gray-800 dark:text-gray-300 dark:hover:bg-gray-700'
          }`}
          aria-label="Previous page"
        >
          <FiChevronLeft />
        </button>
        
        {/* Page numbers */}
        {visiblePages.map((page) => (
          <button
            key={page}
            onClick={() => onPageChange(page)}
            className={`p-2 min-w-[40px] border border-r-0 ${
              page === currentPage
                ? 'bg-red-600 text-white dark:bg-red-700'
                : 'bg-white text-gray-700 hover:bg-gray-50 dark:bg-gray-800 dark:text-gray-300 dark:hover:bg-gray-700'
            }`}
            aria-label={`Page ${page}`}
            aria-current={page === currentPage ? 'page' : undefined}
          >
            {page}
          </button>
        ))}
        
        {/* Next page button */}
        <button
          onClick={() => onPageChange(currentPage + 1)}
          disabled={currentPage === totalPages}
          className={`p-2 border ${
            currentPage === totalPages
              ? 'bg-gray-100 text-gray-400 dark:bg-gray-800 dark:text-gray-600 cursor-not-allowed'
              : 'bg-white text-gray-700 hover:bg-gray-50 dark:bg-gray-800 dark:text-gray-300 dark:hover:bg-gray-700'
          }`}
          aria-label="Next page"
        >
          <FiChevronRight />
        </button>
        
        <button
          onClick={() => onPageChange(totalPages)}
          disabled={currentPage === totalPages}
          className={`p-2 rounded-r-md border border-l-0 ${
            currentPage === totalPages
              ? 'bg-gray-100 text-gray-400 dark:bg-gray-800 dark:text-gray-600 cursor-not-allowed'
              : 'bg-white text-gray-700 hover:bg-gray-50 dark:bg-gray-800 dark:text-gray-300 dark:hover:bg-gray-700'
          }`}
          aria-label="Last page"
        >
          <FiChevronsRight />
        </button>
      </div>
    </div>
  );
};

export default Pagination;