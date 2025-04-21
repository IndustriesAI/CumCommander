import React, { useEffect, useState } from 'react';
import { FiAlertCircle } from 'react-icons/fi';
import VideoCard from './VideoCard';
import { Video, videosApi } from '../../services/api';

interface RelatedVideosProps {
  currentVideoId: number;
  categoryId?: number;
  limit?: number;
  className?: string;
}

const RelatedVideos: React.FC<RelatedVideosProps> = ({
  currentVideoId,
  categoryId,
  limit = 4,
  className = '',
}) => {
  const [videos, setVideos] = useState<Video[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  
  useEffect(() => {
    const fetchRelatedVideos = async () => {
      setIsLoading(true);
      setError(null);
      
      try {
        // If we have a category, fetch videos from the same category
        if (categoryId) {
          const response = await videosApi.getVideos({
            category_id: categoryId,
            page: 1,
            per_page: limit + 1, // Fetch one extra to account for current video
          });
          
          // Filter out the current video
          const filteredVideos = response.items.filter(video => video.id !== currentVideoId);
          setVideos(filteredVideos.slice(0, limit));
        } else {
          // Otherwise, fetch newest videos (could be improved with real recommendation logic)
          const response = await videosApi.getNewestVideos(1, limit + 1);
          
          // Filter out the current video
          const filteredVideos = response.items.filter(video => video.id !== currentVideoId);
          setVideos(filteredVideos.slice(0, limit));
        }
      } catch (err) {
        console.error('Error fetching related videos:', err);
        setError('Failed to load related videos. Please try again later.');
      } finally {
        setIsLoading(false);
      }
    };
    
    fetchRelatedVideos();
  }, [currentVideoId, categoryId, limit]);
  
  // Loading skeletons
  const renderSkeletons = () => {
    return Array(limit)
      .fill(0)
      .map((_, index) => (
        <div key={`skeleton-${index}`} className="animate-pulse">
          <div className="video-skeleton aspect-video rounded-md"></div>
          <div className="video-skeleton-title mt-2"></div>
          <div className="video-skeleton-info mt-1"></div>
        </div>
      ));
  };
  
  // Error state
  if (error) {
    return (
      <div className={`text-center py-6 ${className}`}>
        <div className="flex justify-center mb-3 text-red-500">
          <FiAlertCircle size={32} />
        </div>
        <p className="text-sm text-gray-600 dark:text-gray-400">{error}</p>
      </div>
    );
  }
  
  // Loading state
  if (isLoading) {
    return (
      <div className={`space-y-4 ${className}`}>
        {renderSkeletons()}
      </div>
    );
  }
  
  // Empty state
  if (videos.length === 0) {
    return (
      <div className={`text-center py-6 ${className}`}>
        <p className="text-sm text-gray-600 dark:text-gray-400">No related videos found.</p>
      </div>
    );
  }
  
  // Render videos
  return (
    <div className={`space-y-4 ${className}`}>
      {videos.map(video => (
        <VideoCard 
          key={video.id} 
          video={video} 
          size="small" 
          showCategory={true}
        />
      ))}
    </div>
  );
};

export default RelatedVideos;