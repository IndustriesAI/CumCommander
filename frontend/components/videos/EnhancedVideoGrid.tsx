import React, { useRef, useEffect } from 'react';
import { motion, useInView } from 'framer-motion';
import { BiLoaderCircle } from 'react-icons/bi';
import EnhancedVideoCard from './EnhancedVideoCard';
import { staggerContainer } from '../../utils/animations';

interface Video {
  id: number;
  title: string;
  thumbnail_url: string;
  duration: number;
  views: number;
  likes: number;
  created_at: string;
  is_trending: boolean;
  is_featured: boolean;
  category?: {
    name: string;
    slug: string;
  };
}

interface VideoGridProps {
  videos: Video[];
  loading?: boolean;
  error?: string;
  title?: string;
  hasMore?: boolean;
  onLoadMore?: () => void;
  className?: string;
}

const EnhancedVideoGrid: React.FC<VideoGridProps> = ({
  videos,
  loading = false,
  error,
  title,
  hasMore = false,
  onLoadMore,
  className = '',
}) => {
  const loadMoreRef = useRef<HTMLDivElement>(null);
  const isLoadMoreInView = useInView(loadMoreRef, { once: false, amount: 0.5 });

  useEffect(() => {
    if (isLoadMoreInView && hasMore && !loading && onLoadMore) {
      onLoadMore();
    }
  }, [isLoadMoreInView, hasMore, loading, onLoadMore]);

  // Grid item breakpoints for responsive layout
  const gridClassName = `grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4 ${className}`;

  if (error) {
    return (
      <div className="p-4 bg-red-500 bg-opacity-20 text-red-500 rounded-lg text-center">
        Error: {error}
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {title && (
        <motion.h2 
          className="text-2xl font-bold mb-4"
          initial={{ y: -20, opacity: 0 }}
          animate={{ y: 0, opacity: 1 }}
          transition={{ duration: 0.5, ease: "easeOut" }}
        >
          {title}
        </motion.h2>
      )}

      {videos.length === 0 && !loading ? (
        <motion.div 
          className="p-8 text-center text-gray-400 bg-gray-800 bg-opacity-30 rounded-lg"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.5 }}
        >
          No videos found
        </motion.div>
      ) : (
        <motion.div
          className={gridClassName}
          variants={staggerContainer}
          initial="hidden"
          animate="show"
          viewport={{ once: true, amount: 0.1 }}
        >
          {videos.map((video, index) => (
            <EnhancedVideoCard
              key={`${video.id}-${index}`}
              id={video.id}
              title={video.title}
              thumbnail_url={video.thumbnail_url}
              duration={video.duration}
              views={video.views}
              likes={video.likes}
              created_at={video.created_at}
              is_trending={video.is_trending}
              is_featured={video.is_featured}
              category_name={video.category?.name}
              custom={index} // For staggered animation
            />
          ))}
        </motion.div>
      )}

      {/* Load more indicator */}
      {hasMore && (
        <div ref={loadMoreRef} className="mt-8 flex justify-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: loading ? 1 : 0, y: loading ? 0 : 20 }}
            className="flex items-center justify-center space-x-2 text-gray-400"
          >
            <BiLoaderCircle className="animate-spin text-2xl" />
            <span>Loading more...</span>
          </motion.div>
        </div>
      )}
    </div>
  );
};

export default EnhancedVideoGrid;