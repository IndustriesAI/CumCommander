import { useState, useEffect } from 'react';
import { GetServerSideProps } from 'next';
import { useRouter } from 'next/router';
import Layout from '../../../components/layout/Layout';
import VideoPlayer from '../../../components/videos/VideoPlayer';
import VideoGrid from '../../../components/videos/VideoGrid';
import InterstitialAd from '../../../components/ads/InterstitialAd';
import { Video, Category, categoriesApi, videosApi } from '../../../services/api';
import { FiClock, FiEye, FiThumbsUp, FiCalendar, FiTag } from 'react-icons/fi';

interface VideoDetailPageProps {
  video: Video;
  relatedVideos: Video[];
  categories: Category[];
  error?: string;
}

export const getServerSideProps: GetServerSideProps<VideoDetailPageProps> = async (context) => {
  const { id } = context.params || {};
  
  if (!id) {
    return {
      notFound: true,
    };
  }
  
  try {
    const [video, categories] = await Promise.all([
      videosApi.getVideo(id as string),
      categoriesApi.getCategories(),
    ]);
    
    // Fetch related videos (same category)
    let relatedVideos: Video[] = [];
    if (video.category_id) {
      const related = await videosApi.getRelatedVideos(video.id, video.category_id);
      relatedVideos = related;
    }
    
    return {
      props: {
        video,
        relatedVideos,
        categories,
      },
    };
  } catch (error) {
    console.error('Error fetching video data:', error);
    return {
      notFound: true,
    };
  }
};

const VideoDetailPage: React.FC<VideoDetailPageProps> = ({ 
  video, 
  relatedVideos, 
  categories,
  error 
}) => {
  const router = useRouter();
  const [isLiked, setIsLiked] = useState(false);
  const [showAd, setShowAd] = useState(false);
  
  // Format date from string to readable format
  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    });
  };
  
  // Format duration from seconds to MM:SS
  const formatDuration = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };
  
  // Handle like button click
  const handleLikeClick = async () => {
    if (isLiked) return;
    
    try {
      await videosApi.likeVideo(video.id);
      setIsLiked(true);
      // Optional: Increment likes count locally
    } catch (error) {
      console.error('Error liking video:', error);
    }
  };
  
  // Show ad based on video monetization settings
  useEffect(() => {
    // In a real implementation, this would check video.monetizations
    // and decide when to show ads based on settings
    const adTimer = setTimeout(() => {
      setShowAd(true);
    }, 30000); // Show ad after 30 seconds
    
    return () => clearTimeout(adTimer);
  }, []);
  
  // Close the ad
  const handleCloseAd = () => {
    setShowAd(false);
  };
  
  return (
    <Layout
      title={`${video.title} - VibeStream`}
      description={video.seo_description || `Watch ${video.title} on VibeStream`}
      categories={categories}
    >
      <div className="container mx-auto px-4 py-6">
        {/* Video player section */}
        <div className="mb-8">
          <VideoPlayer
            src={video.streamtape_url || ""}
            poster={video.thumbnail_url || ""}
            title={video.title}
            videoId={video.id}
            onEnded={() => {}}
            adFrequency={video.monetizations?.[0]?.ad_frequency || 0}
          />
        </div>
        
        {/* Video info section */}
        <div className="mb-8">
          <h1 className="text-2xl md:text-3xl font-bold text-gray-900 dark:text-white mb-4">
            {video.title}
          </h1>
          
          <div className="flex flex-wrap gap-4 text-sm text-gray-600 dark:text-gray-400 mb-6">
            <div className="flex items-center">
              <FiEye className="mr-2" />
              <span>{video.views} views</span>
            </div>
            
            <div className="flex items-center">
              <FiThumbsUp className="mr-2" />
              <span>{video.likes} likes</span>
            </div>
            
            <div className="flex items-center">
              <FiClock className="mr-2" />
              <span>{formatDuration(video.duration || 0)}</span>
            </div>
            
            <div className="flex items-center">
              <FiCalendar className="mr-2" />
              <span>{formatDate(video.created_at)}</span>
            </div>
          </div>
          
          {/* Category and tags */}
          <div className="mb-6">
            {video.category && (
              <div className="mb-2">
                <span className="text-gray-700 dark:text-gray-300 mr-2">Category:</span>
                <a 
                  href={`/categories/${video.category.slug}`}
                  className="text-blue-600 dark:text-blue-400 hover:underline"
                >
                  {video.category.name}
                </a>
              </div>
            )}
            
            {video.tags && video.tags.length > 0 && (
              <div className="flex flex-wrap items-center">
                <FiTag className="mr-2 text-gray-700 dark:text-gray-300" />
                <div className="flex flex-wrap gap-2">
                  {video.tags.map((tag, i) => (
                    <a 
                      key={i}
                      href={`/search?q=${encodeURIComponent(tag)}`}
                      className="bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-300 
                                rounded-full py-1 px-3 text-sm hover:bg-gray-300 dark:hover:bg-gray-600 
                                transition-colors"
                    >
                      {tag}
                    </a>
                  ))}
                </div>
              </div>
            )}
          </div>
          
          {/* Action buttons */}
          <div className="flex flex-wrap gap-4 mb-8">
            <button 
              onClick={handleLikeClick}
              disabled={isLiked}
              className={`btn ${
                isLiked ? 'btn-success' : 'btn-primary'
              } flex items-center`}
            >
              <FiThumbsUp className="mr-2" />
              <span>{isLiked ? 'Liked' : 'Like'}</span>
            </button>
          </div>
        </div>
        
        {/* Related videos section */}
        {relatedVideos.length > 0 && (
          <div className="mb-8">
            <h2 className="text-xl font-bold text-gray-900 dark:text-white mb-4">
              Related Videos
            </h2>
            <VideoGrid 
              videos={relatedVideos}
              isLoading={false}
              error={error}
              columns={4}
              size="small"
              emptyMessage="No related videos found."
            />
          </div>
        )}
      </div>
      
      {/* Interstitial ad */}
      {showAd && (
        <InterstitialAd 
          linkUrl={video.monetizations?.[0]?.primary_link?.get_redirect_url || "#"}
          imageUrl="/ads/video-ad.jpg"
          onClose={handleCloseAd}
        />
      )}
    </Layout>
  );
};

export default VideoDetailPage;