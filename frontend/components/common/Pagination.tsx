import React from 'react';
import { useRouter } from 'next/router';
import { FiChevronLeft, FiChevronRight } from 'react-icons/fi';

interface PaginationProps {
  currentPage: number;
  totalPages: number;
  pageSize?: number;
  totalItems?: number;
  onPageChange?: (page: number) => void;
  showPageSize?: boolean;
}

const Pagination: React.FC<PaginationProps> = ({
  currentPage,
  totalPages,
  pageSize = 20,
  totalItems = 0,
  onPageChange,
  showPageSize = false,
}) => {
  const router = useRouter();
  
  // If no custom handler is provided, update the URL query parameters
  const handlePageChange = (page: number) => {
    if (onPageChange) {
      onPageChange(page);
    } else {
      const query = { ...router.query, page: page.toString() };
      router.push({ query }, undefined, { shallow: true });
    }
  };
  
  // Calculate range of visible page numbers
  const getPageNumbers = () => {
    const pageNumbers = [];
    const maxPagesToShow = 5; // Show max 5 page numbers
    
    let startPage = Math.max(1, currentPage - Math.floor(maxPagesToShow / 2));
    let endPage = Math.min(totalPages, startPage + maxPagesToShow - 1);
    
    // Adjust if we're at the end
    if (endPage - startPage + 1 < maxPagesToShow && startPage > 1) {
      startPage = Math.max(1, endPage - maxPagesToShow + 1);
    }
    
    for (let i = startPage; i <= endPage; i++) {
      pageNumbers.push(i);
    }
    
    return pageNumbers;
  };
  
  // Don't render pagination if there's only one page
  if (totalPages <= 1) {
    return null;
  }
  
  const pageNumbers = getPageNumbers();
  const hasPrevious = currentPage > 1;
  const hasNext = currentPage < totalPages;
  
  // Calculate item range being displayed
  const startItem = Math.min((currentPage - 1) * pageSize + 1, totalItems);
  const endItem = Math.min(currentPage * pageSize, totalItems);
  
  return (
    <div className="flex flex-col md:flex-row items-center justify-between mt-6 mb-4 select-none">
      {/* Page size info */}
      {showPageSize && totalItems > 0 && (
        <div className="text-sm text-gray-600 dark:text-gray-400 mb-4 md:mb-0">
          Showing {startItem} - {endItem} of {totalItems} items
        </div>
      )}
      
      {/* Pagination controls */}
      <div className="flex items-center">
        {/* Previous button */}
        <button
          onClick={() => hasPrevious && handlePageChange(currentPage - 1)}
          disabled={!hasPrevious}
          className={`pagination-item ${!hasPrevious ? 'disabled' : ''}`}
          aria-label="Previous page"
        >
          <FiChevronLeft size={16} />
        </button>
        
        {/* First page if not in visible range */}
        {pageNumbers[0] > 1 && (
          <>
            <button
              onClick={() => handlePageChange(1)}
              className="pagination-item"
            >
              1
            </button>
            {pageNumbers[0] > 2 && (
              <span className="mx-1 text-gray-600 dark:text-gray-400">...</span>
            )}
          </>
        )}
        
        {/* Page numbers */}
        {pageNumbers.map((page) => (
          <button
            key={page}
            onClick={() => handlePageChange(page)}
            className={`pagination-item ${page === currentPage ? 'active' : ''}`}
          >
            {page}
          </button>
        ))}
        
        {/* Last page if not in visible range */}
        {pageNumbers[pageNumbers.length - 1] < totalPages && (
          <>
            {pageNumbers[pageNumbers.length - 1] < totalPages - 1 && (
              <span className="mx-1 text-gray-600 dark:text-gray-400">...</span>
            )}
            <button
              onClick={() => handlePageChange(totalPages)}
              className="pagination-item"
            >
              {totalPages}
            </button>
          </>
        )}
        
        {/* Next button */}
        <button
          onClick={() => hasNext && handlePageChange(currentPage + 1)}
          disabled={!hasNext}
          className={`pagination-item ${!hasNext ? 'disabled' : ''}`}
          aria-label="Next page"
        >
          <FiChevronRight size={16} />
        </button>
      </div>
    </div>
  );
};

export default Pagination;