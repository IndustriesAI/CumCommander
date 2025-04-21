import React, { useState, useEffect } from 'react';
import VideoCard from './VideoCard';
import { FaSpinner } from 'react-icons/fa';
import { videosApi, Video } from '../../services/api';

interface RelatedVideosProps {
  videoId: number;
  categoryId?: number;
  limit?: number;
}

const RelatedVideos: React.FC<RelatedVideosProps> = ({
  videoId,
  categoryId,
  limit = 8,
}) => {
  const [videos, setVideos] = useState<Video[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchRelatedVideos = async () => {
      setIsLoading(true);
      setError(null);
      
      try {
        const relatedVideos = await videosApi.getRelatedVideos(videoId, limit);
        setVideos(relatedVideos);
      } catch (err) {
        console.error('Error fetching related videos:', err);
        setError('Failed to load related videos');
      } finally {
        setIsLoading(false);
      }
    };

    if (videoId) {
      fetchRelatedVideos();
    }
  }, [videoId, limit]);

  if (isLoading) {
    return (
      <div className="py-12 flex justify-center items-center">
        <FaSpinner className="text-gray-400 animate-spin text-2xl" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="py-12 text-center">
        <p className="text-red-500">{error}</p>
      </div>
    );
  }

  if (!videos || videos.length === 0) {
    return (
      <div className="py-12 text-center">
        <p className="text-gray-400">No related videos found</p>
      </div>
    );
  }

  return (
    <div className="related-videos">
      <h2 className="text-xl font-bold mb-4">Related Videos</h2>
      <div className="flex flex-wrap -mx-2">
        {videos.map((video) => (
          <VideoCard key={video.id} video={video} size="medium" />
        ))}
      </div>
    </div>
  );
};

export default RelatedVideos;