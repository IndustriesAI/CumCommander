import { useState, useEffect } from 'react';
import { useRouter } from 'next/router';
import { GetServerSideProps } from 'next';
import Layout from '../../components/layout/Layout';
import VideoPlayer from '../../components/videos/VideoPlayer';
import VideoGrid from '../../components/videos/VideoGrid';
import { videosApi, type Video } from '../../services/api';
import { formatDistanceToNow } from 'date-fns';
import { FiThumbsUp, FiEye, FiClock, FiTag } from 'react-icons/fi';

interface VideoDetailProps {
  video?: Video;
  error?: string;
  relatedVideos?: Video[];
}

export default function VideoDetail({ video, error, relatedVideos = [] }: VideoDetailProps) {
  const router = useRouter();
  const { id } = router.query;
  const [likes, setLikes] = useState(video?.likes || 0);
  const [hasLiked, setHasLiked] = useState(false);
  const [loading, setLoading] = useState(false);
  
  // Redirect to 404 if no video and not loading
  useEffect(() => {
    if (!video && !router.isFallback && !loading) {
      router.push('/404');
    }
  }, [video, router, loading]);
  
  // Fetch video if needed (client-side fallback)
  useEffect(() => {
    if (!video && id && typeof id === 'string') {
      const fetchVideo = async () => {
        try {
          setLoading(true);
          const videoData = await videosApi.getVideo(id);
          // This would set state in a client-side rendered version
          setLoading(false);
        } catch (err) {
          console.error('Error fetching video:', err);
          setLoading(false);
        }
      };
      
      fetchVideo();
    }
  }, [id, video]);
  
  const handleLikeClick = async () => {
    if (hasLiked || !video) return;
    
    try {
      const response = await videosApi.likeVideo(video.id);
      setLikes(response.likes);
      setHasLiked(true);
      
      // Store liked videos in localStorage
      const likedVideos = JSON.parse(localStorage.getItem('likedVideos') || '[]');
      likedVideos.push(video.id);
      localStorage.setItem('likedVideos', JSON.stringify(likedVideos));
    } catch (err) {
      console.error('Error liking video:', err);
    }
  };
  
  // Check if video was previously liked
  useEffect(() => {
    if (video) {
      const likedVideos = JSON.parse(localStorage.getItem('likedVideos') || '[]');
      if (likedVideos.includes(video.id)) {
        setHasLiked(true);
      }
    }
  }, [video]);
  
  if (router.isFallback || loading) {
    return (
      <Layout title="Loading... | VibeStream">
        <div className="animate-pulse">
          <div className="bg-gray-300 dark:bg-dark-card rounded-lg aspect-video mb-6"></div>
          <div className="h-8 bg-gray-300 dark:bg-dark-card rounded mb-4 w-3/4"></div>
          <div className="h-4 bg-gray-300 dark:bg-dark-card rounded mb-2 w-1/2"></div>
          <div className="h-4 bg-gray-300 dark:bg-dark-card rounded mb-6 w-1/4"></div>
        </div>
      </Layout>
    );
  }
  
  if (error || !video) {
    return (
      <Layout title="Error | VibeStream">
        <div className="bg-red-100 dark:bg-red-900/20 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-400 p-6 rounded-lg mb-6">
          <h2 className="text-xl font-bold mb-2">Error Loading Video</h2>
          <p>{error || 'Video not found or has been removed.'}</p>
        </div>
      </Layout>
    );
  }
  
  const formattedDate = video.created_at 
    ? formatDistanceToNow(new Date(video.created_at), { addSuffix: true })
    : 'Unknown date';
  
  return (
    <Layout
      title={video.seo_title || video.title}
      description={video.seo_description || `Watch ${video.title} on VibeStream`}
    >
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2">
          {/* Video Player */}
          <div className="bg-black rounded-lg overflow-hidden mb-6">
            <VideoPlayer
              embedUrl={video.streamtape_url || video.source_url}
              poster={video.thumbnail_url}
              autoplay={false}
              showAds={true}
            />
          </div>
          
          {/* Video Info */}
          <div className="mb-8">
            <h1 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">
              {video.title}
            </h1>
            
            <div className="flex flex-wrap items-center text-sm text-gray-600 dark:text-gray-400 mb-4 gap-x-6 gap-y-2">
              <div className="flex items-center">
                <FiEye className="mr-1" />
                <span>{video.views.toLocaleString()} views</span>
              </div>
              <div className="flex items-center">
                <FiClock className="mr-1" />
                <span>{formattedDate}</span>
              </div>
              {video.category && (
                <div>
                  <span>Category: </span>
                  <a
                    href={`/categories/${video.category.slug}`}
                    className="text-red-600 hover:text-red-700 dark:text-red-500 dark:hover:text-red-400"
                  >
                    {video.category.name}
                  </a>
                </div>
              )}
            </div>
            
            {/* Actions */}
            <div className="flex items-center mb-6">
              <button
                onClick={handleLikeClick}
                disabled={hasLiked}
                className={`flex items-center px-4 py-2 rounded-full ${
                  hasLiked
                    ? 'bg-red-100 text-red-600 dark:bg-red-900/20 dark:text-red-500'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200 dark:bg-dark-card dark:text-gray-300 dark:hover:bg-dark-border'
                }`}
              >
                <FiThumbsUp className={`mr-2 ${hasLiked ? 'fill-current' : ''}`} />
                <span>{likes.toLocaleString()}</span>
              </button>
            </div>
            
            {/* Tags */}
            {video.tags && video.tags.length > 0 && (
              <div className="mb-6">
                <h3 className="text-lg font-medium text-gray-900 dark:text-white mb-2 flex items-center">
                  <FiTag className="mr-2" />
                  Tags
                </h3>
                <div className="flex flex-wrap gap-2">
                  {video.tags.map((tag) => (
                    <a
                      key={tag}
                      href={`/search?q=${tag}`}
                      className="bg-gray-100 dark:bg-dark-card text-gray-700 dark:text-gray-300 px-3 py-1 rounded-full text-sm hover:bg-gray-200 dark:hover:bg-dark-border"
                    >
                      {tag}
                    </a>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
        
        {/* Sidebar - Related Videos */}
        <div>
          <h2 className="text-xl font-bold text-gray-900 dark:text-white mb-4">
            Related Videos
          </h2>
          <div className="space-y-4">
            {relatedVideos.map((relatedVideo) => (
              <a 
                key={relatedVideo.id}
                href={`/videos/${relatedVideo.id}`}
                className="flex gap-3 group"
              >
                <div className="w-40 h-24 relative flex-shrink-0 bg-gray-200 dark:bg-dark-card rounded overflow-hidden">
                  <img
                    src={relatedVideo.thumbnail_url || '/images/placeholder.jpg'}
                    alt={relatedVideo.title}
                    className="w-full h-full object-cover"
                  />
                  {relatedVideo.duration && (
                    <div className="absolute bottom-1 right-1 bg-black bg-opacity-70 text-white text-xs px-1 rounded">
                      {Math.floor(relatedVideo.duration / 60)}:{(relatedVideo.duration % 60).toString().padStart(2, '0')}
                    </div>
                  )}
                </div>
                <div>
                  <h3 className="text-sm font-medium text-gray-900 dark:text-white group-hover:text-red-600 dark:group-hover:text-red-500 line-clamp-2">
                    {relatedVideo.title}
                  </h3>
                  <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                    {relatedVideo.views.toLocaleString()} views
                  </p>
                </div>
              </a>
            ))}
          </div>
        </div>
      </div>
    </Layout>
  );
}

export const getServerSideProps: GetServerSideProps = async (context) => {
  const { id } = context.params || {};
  
  try {
    // Fetch video details
    const video = await videosApi.getVideo(id as string);
    
    // Fetch related videos (same category)
    let relatedVideos: Video[] = [];
    if (video.category_id) {
      const relatedResponse = await videosApi.getVideos({
        category_id: video.category_id,
        per_page: 6
      });
      // Filter out the current video
      relatedVideos = relatedResponse.items.filter(v => v.id !== video.id);
    }
    
    // Increment view count (this would typically be handled by the backend)
    
    return {
      props: {
        video,
        relatedVideos
      }
    };
  } catch (error) {
    console.error('Error fetching video:', error);
    return {
      props: {
        error: 'Failed to load the video. It may have been removed or is unavailable.'
      }
    };
  }
};