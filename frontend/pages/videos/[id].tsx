import { useState, useEffect } from 'react';
import { GetServerSideProps, NextPage } from 'next';
import Head from 'next/head';
import Link from 'next/link';
import { FaThumbsUp, FaEye, FaCalendarAlt, FaTags } from 'react-icons/fa';
import apiService, { VideoDetail, Video, Category } from '../../services/api';
import VideoPlayer from '../../components/videos/VideoPlayer';
import VideoGrid from '../../components/videos/VideoGrid';

interface VideoPageProps {
  video: VideoDetail;
  relatedVideos: Video[];
  categories: Category[];
}

const VideoPage: NextPage<VideoPageProps> = ({ video, relatedVideos, categories }) => {
  const [likes, setLikes] = useState(video.likes);
  const [hasLiked, setHasLiked] = useState(false);

  const handleLike = async () => {
    if (hasLiked) return;
    
    try {
      const result = await apiService.likeVideo(video.id);
      setLikes(result.likes);
      setHasLiked(true);
      // Save liked state in localStorage
      localStorage.setItem(`liked_${video.id}`, 'true');
    } catch (error) {
      console.error('Error liking video:', error);
    }
  };

  // Check if user has already liked this video
  useEffect(() => {
    const hasLikedBefore = localStorage.getItem(`liked_${video.id}`) === 'true';
    setHasLiked(hasLikedBefore);
  }, [video.id]);

  // Find category name by ID
  const getCategory = () => {
    const category = categories.find(c => c.id === video.category_id);
    return category ? category.name : 'Unknown';
  };

  // Format date
  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });
  };

  // Format views with K/M suffix
  const formatViews = (views: number): string => {
    if (views >= 1000000) {
      return `${(views / 1000000).toFixed(1)}M`;
    } else if (views >= 1000) {
      return `${(views / 1000).toFixed(1)}K`;
    } else {
      return `${views}`;
    }
  };

  return (
    <>
      <Head>
        <title>{video.seo_title || video.title}</title>
        <meta name="description" content={video.seo_description || `Watch ${video.title}`} />
      </Head>

      <main className="container mx-auto px-4 py-8">
        {/* Video player */}
        <div className="bg-gray-800 rounded-lg overflow-hidden mb-6">
          <VideoPlayer video={video} />
        </div>

        {/* Video info */}
        <div className="bg-gray-800 rounded-lg p-6 mb-8">
          <h1 className="text-2xl md:text-3xl font-bold mb-4">{video.title}</h1>
          
          <div className="flex flex-wrap gap-4 text-gray-400 mb-6">
            <div className="flex items-center">
              <FaEye className="mr-2" />
              <span>{formatViews(video.views)} views</span>
            </div>
            <div className="flex items-center">
              <FaCalendarAlt className="mr-2" />
              <span>{formatDate(video.created_at)}</span>
            </div>
            <div className="flex items-center">
              <Link href={`/categories/${getCategory().toLowerCase()}`} legacyBehavior>
                <a className="hover:text-white hover:underline transition-colors">
                  {getCategory()}
                </a>
              </Link>
            </div>
          </div>

          {/* Like button */}
          <button
            onClick={handleLike}
            disabled={hasLiked}
            className={`flex items-center px-4 py-2 rounded-full transition-colors ${
              hasLiked 
                ? 'bg-green-700 text-white cursor-default' 
                : 'bg-gray-700 hover:bg-gray-600 text-white'
            }`}
          >
            <FaThumbsUp className="mr-2" />
            <span>{likes} Likes</span>
          </button>

          {/* Tags */}
          {video.tags && video.tags.length > 0 && (
            <div className="mt-6">
              <div className="flex items-center mb-2">
                <FaTags className="mr-2 text-gray-400" />
                <span className="text-gray-400">Tags</span>
              </div>
              <div className="flex flex-wrap gap-2">
                {video.tags.map((tag, index) => (
                  <span 
                    key={index} 
                    className="bg-gray-700 px-3 py-1 rounded-full text-sm"
                  >
                    {tag}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Related videos */}
        <div className="mb-8">
          <h2 className="text-xl font-bold mb-4">Related Videos</h2>
          <VideoGrid 
            videos={relatedVideos} 
            columns={4}
            size="small"
          />
        </div>
      </main>
    </>
  );
};

export const getServerSideProps: GetServerSideProps = async (context) => {
  const { id } = context.params || {};
  
  try {
    // Convert id to number
    const videoId = Number(id);
    
    // Fetch video, related videos, and categories
    const [video, relatedVideos, categories] = await Promise.all([
      apiService.getVideo(videoId),
      apiService.getRelatedVideos(videoId),
      apiService.getCategories()
    ]);

    return {
      props: {
        video,
        relatedVideos,
        categories
      }
    };
  } catch (error) {
    console.error('Error fetching video page data:', error);
    
    // Return 404 if video not found
    return {
      notFound: true
    };
  }
};

export default VideoPage;