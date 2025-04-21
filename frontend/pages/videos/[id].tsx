import { GetServerSideProps } from 'next';
import { useState } from 'react';
import { useRouter } from 'next/router';
import Head from 'next/head';
import { FaThumbsUp, FaEye, FaClock, FaShare } from 'react-icons/fa';
import Layout from '../../components/layout/Layout';
import VideoPlayer from '../../components/videos/VideoPlayer';
import RelatedVideos from '../../components/videos/RelatedVideos';
import { Video, Category, videosApi, categoriesApi } from '../../services/api';

interface VideoPageProps {
  video: Video;
  categories: Category[];
  error?: string;
}

const formatDuration = (seconds: number): string => {
  const minutes = Math.floor(seconds / 60);
  const remainingSeconds = Math.floor(seconds % 60);
  return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
};

const formatViews = (views: number): string => {
  if (views >= 1000000) {
    return `${(views / 1000000).toFixed(1)}M`;
  }
  if (views >= 1000) {
    return `${(views / 1000).toFixed(1)}k`;
  }
  return views.toString();
};

const VideoPage = ({ video, categories, error }: VideoPageProps) => {
  const router = useRouter();
  const [isLiking, setIsLiking] = useState(false);
  const [likes, setLikes] = useState(video?.likes || 0);

  // Handle video like
  const handleLike = async () => {
    if (isLiking || !video) return;
    
    setIsLiking(true);
    try {
      const response = await videosApi.likeVideo(video.id);
      if (response.success) {
        setLikes(response.likes);
      }
    } catch (err) {
      console.error('Error liking video:', err);
    } finally {
      setIsLiking(false);
    }
  };

  // Handle video end
  const handleVideoEnd = () => {
    // Auto-play related videos or show recommendations
    console.log('Video ended');
  };

  // Handle share
  const handleShare = () => {
    if (navigator.share) {
      navigator.share({
        title: video.title,
        url: window.location.href,
      }).catch(err => console.error('Error sharing:', err));
    } else {
      // Fallback: copy to clipboard
      navigator.clipboard.writeText(window.location.href)
        .then(() => alert('Link copied to clipboard!'))
        .catch(err => console.error('Error copying to clipboard:', err));
    }
  };

  if (router.isFallback) {
    return (
      <Layout>
        <div className="container mx-auto px-4 py-32">
          <div className="flex justify-center items-center h-64">
            <div className="text-gray-400 animate-pulse">Loading video...</div>
          </div>
        </div>
      </Layout>
    );
  }

  if (error) {
    return (
      <Layout>
        <div className="container mx-auto px-4 py-32">
          <div className="flex justify-center items-center h-64">
            <div className="text-red-500">{error}</div>
          </div>
        </div>
      </Layout>
    );
  }

  if (!video) {
    return (
      <Layout>
        <div className="container mx-auto px-4 py-32">
          <div className="flex justify-center items-center h-64">
            <div className="text-gray-400">Video not found</div>
          </div>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <Head>
        <title>{video.title} - VibeStream</title>
        <meta
          name="description"
          content={video.seo_description || `Watch ${video.title} on VibeStream`}
        />
        <meta property="og:title" content={video.title} />
        <meta property="og:description" content={video.seo_description || `Watch ${video.title} on VibeStream`} />
        <meta property="og:image" content={video.thumbnail_url} />
        <meta property="og:type" content="video.other" />
      </Head>

      <div className="pt-16 md:pt-20">
        {/* Video Player Section */}
        <div className="bg-black">
          <div className="container mx-auto">
            <div className="relative aspect-video mx-auto">
              <VideoPlayer 
                video={video} 
                onEnded={handleVideoEnd}
                autoplay={false}
                showControls={true}
                fluid={true}
              />
            </div>
          </div>
        </div>

        <div className="container mx-auto px-4 mt-6">
          <div className="flex flex-col md:flex-row gap-8">
            {/* Main Content */}
            <div className="md:w-3/4">
              {/* Video Title and Info */}
              <div className="mb-6">
                <h1 className="text-2xl font-bold text-white mb-4">{video.title}</h1>
                
                <div className="flex flex-wrap justify-between items-center">
                  <div className="flex space-x-4 text-gray-400 text-sm">
                    <div className="flex items-center">
                      <FaEye className="mr-2" />
                      <span>{formatViews(video.views)} views</span>
                    </div>
                    <div className="flex items-center">
                      <FaClock className="mr-2" />
                      <span>{formatDuration(video.duration)}</span>
                    </div>
                    {video.category && (
                      <div>
                        <a
                          href={`/categories/${video.category.slug}`}
                          className="text-blue-400 hover:underline"
                        >
                          {video.category.name}
                        </a>
                      </div>
                    )}
                  </div>
                  
                  <div className="flex space-x-3 mt-2 md:mt-0">
                    <button
                      className={`flex items-center space-x-1 px-4 py-2 rounded-full ${
                        isLiking ? 'bg-gray-700' : 'bg-gray-800 hover:bg-gray-700'
                      } transition-colors`}
                      onClick={handleLike}
                      disabled={isLiking}
                    >
                      <FaThumbsUp className="text-red-500" />
                      <span className="ml-1">{formatViews(likes)}</span>
                    </button>
                    
                    <button
                      className="flex items-center space-x-1 px-4 py-2 rounded-full bg-gray-800 hover:bg-gray-700 transition-colors"
                      onClick={handleShare}
                    >
                      <FaShare />
                      <span className="ml-1">Share</span>
                    </button>
                  </div>
                </div>
              </div>
              
              {/* Tags */}
              {video.tags && video.tags.length > 0 && (
                <div className="mb-8">
                  <div className="flex flex-wrap gap-2">
                    {video.tags.map((tag, index) => (
                      <a
                        key={index}
                        href={`/search?q=${encodeURIComponent(tag)}`}
                        className="bg-gray-800 hover:bg-gray-700 text-gray-300 px-3 py-1 rounded-full text-xs transition-colors"
                      >
                        {tag}
                      </a>
                    ))}
                  </div>
                </div>
              )}
              
              {/* Description - if available */}
              {video.seo_description && (
                <div className="bg-gray-800 p-4 rounded-lg mb-8">
                  <h3 className="text-lg font-medium mb-2">Description</h3>
                  <p className="text-gray-300 text-sm whitespace-pre-line">{video.seo_description}</p>
                </div>
              )}
            </div>
            
            {/* Sidebar */}
            <div className="md:w-1/4">
              <div className="bg-gray-800 rounded-lg p-4 mb-6">
                <h2 className="text-xl font-bold mb-4">Categories</h2>
                <ul className="space-y-2">
                  {categories.map((category) => (
                    <li key={category.id}>
                      <a
                        href={`/categories/${category.slug}`}
                        className={`flex items-center justify-between text-sm text-gray-300 hover:text-blue-400 transition-colors ${
                          video.category && video.category.id === category.id
                            ? 'text-blue-400 font-medium'
                            : ''
                        }`}
                      >
                        <span>{category.name}</span>
                        {category.video_count && (
                          <span className="bg-gray-700 text-gray-300 text-xs px-2 py-1 rounded-full">
                            {category.video_count}
                          </span>
                        )}
                      </a>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
          
          {/* Related Videos */}
          <div className="mt-8">
            <RelatedVideos videoId={video.id} categoryId={video.category_id} limit={12} />
          </div>
        </div>
      </div>
    </Layout>
  );
};

export const getServerSideProps: GetServerSideProps<VideoPageProps> = async (context) => {
  const { id } = context.params || {};
  
  if (!id || isNaN(Number(id))) {
    return {
      props: {
        video: null as any,
        categories: [],
        error: 'Invalid video ID',
      },
    };
  }
  
  try {
    // Fetch video details and categories
    const [video, categories] = await Promise.all([
      videosApi.getVideo(Number(id)),
      categoriesApi.getCategories(),
    ]);
    
    return {
      props: {
        video,
        categories,
      },
    };
  } catch (error) {
    console.error('Error fetching video details:', error);
    return {
      props: {
        video: null as any,
        categories: [],
        error: 'Failed to load video. Please try again later.',
      },
    };
  }
};

export default VideoPage;