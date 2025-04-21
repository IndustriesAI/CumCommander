import React, { useEffect, useState } from 'react';
import { GetServerSideProps } from 'next';
import { useRouter } from 'next/router';
import Layout from '../../../components/layout/Layout';
import VideoPlayer from '../../../components/videos/VideoPlayer';
import RelatedVideos from '../../../components/videos/RelatedVideos';
import { Category, Video, categoriesApi, videosApi } from '../../../services/api';
import { FiEye, FiThumbsUp, FiClock, FiTag, FiShare2 } from 'react-icons/fi';
import Link from 'next/link';
import { format } from 'date-fns';

interface VideoPageProps {
  video?: Video;
  categories?: Category[];
  error?: string;
}

export const getServerSideProps: GetServerSideProps = async (context) => {
  const { id, slug } = context.params || {};
  
  if (!id) {
    return {
      notFound: true,
    };
  }
  
  try {
    // Fetch video and categories
    const [video, categories] = await Promise.all([
      videosApi.getVideo(id as string),
      categoriesApi.getCategories(),
    ]);
    
    // Redirect if slug in URL doesn't match video title slug
    const correctSlug = video.title
      .toLowerCase()
      .replace(/[^\w\s-]/g, '')
      .replace(/\s+/g, '-')
      .trim();
    
    if (slug && slug !== correctSlug) {
      return {
        redirect: {
          destination: `/videos/${id}/${correctSlug}`,
          permanent: true,
        },
      };
    }
    
    return {
      props: {
        video,
        categories,
      },
    };
  } catch (error) {
    console.error('Error fetching video:', error);
    return {
      props: {
        error: 'Failed to load the video. It may have been removed or is currently unavailable.',
      },
    };
  }
};

const VideoPage: React.FC<VideoPageProps> = ({ video, categories, error }) => {
  const router = useRouter();
  const [isLiking, setIsLiking] = useState(false);
  const [likes, setLikes] = useState(video?.likes || 0);
  
  // Format date to readable format
  const formatDate = (dateString?: string) => {
    if (!dateString) return '';
    return format(new Date(dateString), 'MMMM d, yyyy');
  };
  
  // Format duration from seconds to HH:MM:SS
  const formatDuration = (seconds?: number) => {
    if (!seconds) return '';
    
    const hrs = Math.floor(seconds / 3600);
    const mins = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    
    if (hrs > 0) {
      return `${hrs}:${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    } else {
      return `${mins}:${secs.toString().padStart(2, '0')}`;
    }
  };
  
  // Handle like button click
  const handleLike = async () => {
    if (!video || isLiking) return;
    
    setIsLiking(true);
    try {
      const response = await videosApi.likeVideo(video.id);
      if (response.success) {
        setLikes(response.likes);
      }
    } catch (error) {
      console.error('Error liking video:', error);
    } finally {
      setIsLiking(false);
    }
  };
  
  // Handle share button click
  const handleShare = () => {
    if (navigator.share) {
      navigator.share({
        title: video?.title || 'Check out this video',
        url: window.location.href,
      }).catch(err => console.error('Error sharing:', err));
    } else {
      // Fallback - copy to clipboard
      navigator.clipboard.writeText(window.location.href)
        .then(() => alert('Link copied to clipboard!'))
        .catch(err => console.error('Error copying to clipboard:', err));
    }
  };
  
  // If error occurred during SSR
  if (error) {
    return (
      <Layout title="Video Not Found" categories={categories}>
        <div className="container mx-auto px-4 py-16 text-center">
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white mb-4">
            Video Not Found
          </h1>
          <p className="text-gray-600 dark:text-gray-400 mb-6">{error}</p>
          <button
            onClick={() => router.back()}
            className="btn btn-primary"
          >
            Go Back
          </button>
        </div>
      </Layout>
    );
  }
  
  // If video is not loaded yet (fallback for CSR)
  if (!video) {
    return (
      <Layout title="Loading..." categories={categories}>
        <div className="container mx-auto px-4 py-8">
          <div className="animate-pulse">
            <div className="aspect-video bg-gray-300 dark:bg-dark-border rounded-lg mb-6"></div>
            <div className="h-8 bg-gray-300 dark:bg-dark-border rounded w-3/4 mb-4"></div>
            <div className="h-4 bg-gray-300 dark:bg-dark-border rounded w-1/2 mb-6"></div>
            <div className="flex space-x-4 mb-6">
              <div className="h-10 bg-gray-300 dark:bg-dark-border rounded w-24"></div>
              <div className="h-10 bg-gray-300 dark:bg-dark-border rounded w-24"></div>
            </div>
            <div className="h-4 bg-gray-300 dark:bg-dark-border rounded w-full mb-2"></div>
            <div className="h-4 bg-gray-300 dark:bg-dark-border rounded w-full mb-2"></div>
            <div className="h-4 bg-gray-300 dark:bg-dark-border rounded w-2/3"></div>
          </div>
        </div>
      </Layout>
    );
  }
  
  return (
    <Layout 
      title={`${video.title} - VibeStream`}
      description={video.title}
      categories={categories}
    >
      <div className="container mx-auto px-4 py-6">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2">
            {/* Video Player */}
            <div className="rounded-lg overflow-hidden mb-4">
              <VideoPlayer 
                video={video}
                onPlay={() => console.log('Video started playing')}
                onEnded={() => console.log('Video ended')}
              />
            </div>
            
            {/* Video Info */}
            <div className="mb-6">
              <h1 className="text-xl md:text-2xl font-bold text-gray-900 dark:text-white mb-2">
                {video.title}
              </h1>
              
              <div className="flex flex-wrap items-center text-sm text-gray-600 dark:text-gray-400 mb-4">
                <div className="flex items-center mr-6 mb-2">
                  <FiEye className="mr-1" />
                  <span>{video.views.toLocaleString()} views</span>
                </div>
                <div className="flex items-center mr-6 mb-2">
                  <FiClock className="mr-1" />
                  <span>{formatDuration(video.duration)}</span>
                </div>
                <div className="flex items-center mr-6 mb-2">
                  <FiClock className="mr-1" />
                  <span>Added {formatDate(video.created_at)}</span>
                </div>
                {video.category && (
                  <Link 
                    href={`/categories/${video.category.slug}`}
                    className="flex items-center text-red-600 dark:text-red-400 hover:underline mb-2"
                  >
                    <FiTag className="mr-1" />
                    <span>{video.category.name}</span>
                  </Link>
                )}
              </div>
              
              {/* Action Buttons */}
              <div className="flex flex-wrap gap-3 mb-6">
                <button
                  onClick={handleLike}
                  disabled={isLiking}
                  className="btn btn-outline flex items-center"
                >
                  <FiThumbsUp className="mr-2" />
                  <span>Like ({likes})</span>
                </button>
                <button
                  onClick={handleShare}
                  className="btn btn-outline flex items-center"
                >
                  <FiShare2 className="mr-2" />
                  <span>Share</span>
                </button>
              </div>
              
              {/* Tags */}
              {video.tags && video.tags.length > 0 && (
                <div className="mb-6">
                  <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Tags
                  </h3>
                  <div className="flex flex-wrap gap-2">
                    {video.tags.map((tag, index) => (
                      <Link
                        key={index}
                        href={`/search?q=${encodeURIComponent(tag)}`}
                        className="badge badge-secondary"
                      >
                        {tag}
                      </Link>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
          
          {/* Sidebar */}
          <div>
            <h3 className="text-lg font-medium text-gray-900 dark:text-white mb-4">
              Related Videos
            </h3>
            <RelatedVideos 
              currentVideoId={video.id}
              categoryId={video.category?.id}
              limit={6}
            />
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default VideoPage;