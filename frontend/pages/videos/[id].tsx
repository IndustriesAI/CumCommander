import { useState, useEffect } from 'react';
import { GetServerSideProps } from 'next';
import { useRouter } from 'next/router';
import Layout from '../../components/layout/Layout';
import VideoPlayer from '../../components/videos/VideoPlayer';
import VideoGrid from '../../components/videos/VideoGrid';
import { videosApi, type Video } from '../../services/api';
import { FiClock, FiEye, FiHeart, FiTag, FiCalendar, FiShare2 } from 'react-icons/fi';
import Link from 'next/link';

interface VideoDetailProps {
  video?: Video;
  relatedVideos?: Video[];
  error?: string;
}

export default function VideoDetail({ video, relatedVideos = [], error }: VideoDetailProps) {
  const router = useRouter();
  const { id } = router.query;

  const [isLiking, setIsLiking] = useState(false);
  const [likes, setLikes] = useState(video?.likes || 0);
  const [shareUrl, setShareUrl] = useState('');
  
  useEffect(() => {
    // Update likes count if video prop changes
    if (video) {
      setLikes(video.likes);
    }
    
    // Set share URL
    if (typeof window !== 'undefined') {
      setShareUrl(window.location.href);
    }
  }, [video]);
  
  const handleLike = async () => {
    if (isLiking || !video) return;
    
    try {
      setIsLiking(true);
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
  
  const handleShare = () => {
    if (navigator.share) {
      navigator.share({
        title: video?.title,
        url: shareUrl
      }).catch(console.error);
    } else {
      // Fallback - copy to clipboard
      navigator.clipboard.writeText(shareUrl).then(() => {
        alert('Link copied to clipboard!');
      }).catch(console.error);
    }
  };
  
  // Format date to readable format
  const formatDate = (dateString?: string) => {
    if (!dateString) return '';
    
    const date = new Date(dateString);
    return new Intl.DateTimeFormat('en-US', { 
      year: 'numeric', 
      month: 'long', 
      day: 'numeric' 
    }).format(date);
  };
  
  // Format seconds to MM:SS or HH:MM:SS
  const formatDuration = (seconds?: number) => {
    if (!seconds) return '00:00';
    
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    
    if (hours > 0) {
      return `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    }
    
    return `${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };
  
  if (router.isFallback) {
    return (
      <Layout title="Loading... | VibeStream">
        <div className="animate-pulse">
          <div className="aspect-video bg-gray-300 dark:bg-dark-card rounded-lg mb-4"></div>
          <div className="h-8 bg-gray-300 dark:bg-dark-card rounded mb-4 w-3/4"></div>
          <div className="h-4 bg-gray-300 dark:bg-dark-card rounded mb-2 w-1/2"></div>
          <div className="h-4 bg-gray-300 dark:bg-dark-card rounded mb-2 w-1/3"></div>
        </div>
      </Layout>
    );
  }
  
  if (error || !video) {
    return (
      <Layout title="Video Not Found | VibeStream">
        <div className="bg-red-100 dark:bg-red-900/20 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-400 p-6 rounded-lg mb-6">
          <h2 className="text-xl font-bold mb-2">Video Not Found</h2>
          <p>{error || 'The requested video does not exist or has been removed.'}</p>
          <Link href="/" className="mt-4 inline-block bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-md">
            Back to Home
          </Link>
        </div>
      </Layout>
    );
  }
  
  return (
    <Layout
      title={`${video.title} | VibeStream`}
      description={video.seo_description || `Watch ${video.title} on VibeStream. High quality adult content.`}
      keywords={video.tags?.join(', ') || 'adult videos, porn, xxx videos'}
    >
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2">
          {/* Video Player */}
          <div className="rounded-lg overflow-hidden bg-black mb-6">
            <VideoPlayer video={video} />
          </div>
          
          {/* Video Info */}
          <div className="mb-8">
            <h1 className="text-2xl font-bold text-gray-900 dark:text-white mb-4">
              {video.title}
            </h1>
            
            {/* Meta Info */}
            <div className="flex flex-wrap items-center gap-4 text-sm text-gray-600 dark:text-gray-400 mb-6">
              {video.category && (
                <Link 
                  href={`/categories/${video.category.slug}`}
                  className="bg-gray-200 dark:bg-dark-card px-3 py-1 rounded-full text-gray-800 dark:text-gray-300 hover:bg-red-100 dark:hover:bg-red-900/20 hover:text-red-600 dark:hover:text-red-400 transition-colors capitalize"
                >
                  {video.category.name}
                </Link>
              )}
              
              <div className="flex items-center">
                <FiEye className="mr-1" />
                <span>{video.views} views</span>
              </div>
              
              <div className="flex items-center">
                <FiClock className="mr-1" />
                <span>{formatDuration(video.duration)}</span>
              </div>
              
              <div className="flex items-center">
                <FiCalendar className="mr-1" />
                <span>{formatDate(video.created_at)}</span>
              </div>
              
              <div className="flex items-center">
                <FiHeart className="mr-1" />
                <span>{likes} likes</span>
              </div>
            </div>
            
            {/* Action Buttons */}
            <div className="flex flex-wrap gap-3 mb-6">
              <button
                onClick={handleLike}
                disabled={isLiking}
                className={`flex items-center px-4 py-2 rounded-md ${
                  isLiking 
                    ? 'bg-gray-300 dark:bg-dark-card text-gray-500 dark:text-gray-400 cursor-not-allowed' 
                    : 'bg-red-600 hover:bg-red-700 text-white'
                }`}
              >
                <FiHeart className="mr-2" />
                <span>Like</span>
              </button>
              
              <button
                onClick={handleShare}
                className="flex items-center px-4 py-2 bg-gray-200 dark:bg-dark-card text-gray-800 dark:text-gray-300 hover:bg-gray-300 dark:hover:bg-dark-border rounded-md"
              >
                <FiShare2 className="mr-2" />
                <span>Share</span>
              </button>
            </div>
            
            {/* Tags */}
            {video.tags && video.tags.length > 0 && (
              <div className="mb-6">
                <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2 flex items-center">
                  <FiTag className="mr-2" />
                  <span>Tags</span>
                </h3>
                <div className="flex flex-wrap gap-2">
                  {video.tags.map((tag, index) => (
                    <Link 
                      key={index}
                      href={`/search?q=${encodeURIComponent(tag)}`}
                      className="bg-gray-100 dark:bg-dark-card px-3 py-1 rounded-full text-gray-700 dark:text-gray-400 hover:bg-gray-200 dark:hover:bg-dark-border text-sm"
                    >
                      {tag}
                    </Link>
                  ))}
                </div>
              </div>
            )}
            
            {/* Description - only if provided */}
            {video.seo_description && (
              <div className="mb-6">
                <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
                  Description
                </h3>
                <p className="text-gray-700 dark:text-gray-400">
                  {video.seo_description}
                </p>
              </div>
            )}
          </div>
        </div>
        
        {/* Related Videos Sidebar */}
        <div>
          <h2 className="text-xl font-bold text-gray-900 dark:text-white mb-4">
            Related Videos
          </h2>
          
          {relatedVideos.length === 0 ? (
            <div className="bg-gray-100 dark:bg-dark-card p-4 rounded-lg text-center text-gray-500 dark:text-gray-400">
              No related videos found.
            </div>
          ) : (
            <div className="grid grid-cols-1 gap-4">
              {relatedVideos.map((relatedVideo) => (
                <Link 
                  key={relatedVideo.id}
                  href={`/videos/${relatedVideo.id}/${relatedVideo.seo_title ? 
                    relatedVideo.seo_title.toLowerCase().replace(/[^\w\s-]/g, '').replace(/\s+/g, '-') : 
                    relatedVideo.title.toLowerCase().replace(/[^\w\s-]/g, '').replace(/\s+/g, '-')}`}
                  className="flex gap-3 group bg-white dark:bg-dark-card rounded-lg overflow-hidden hover:shadow-md p-2"
                >
                  <div className="w-24 flex-shrink-0 relative aspect-video bg-gray-200 dark:bg-dark-border rounded overflow-hidden">
                    <img 
                      src={relatedVideo.thumbnail_url || '/images/placeholder-thumbnail.jpg'} 
                      alt={relatedVideo.title}
                      className="object-cover w-full h-full group-hover:scale-105 transition-transform duration-300" 
                    />
                    <div className="absolute bottom-1 right-1 bg-black/70 text-white text-[10px] px-1 rounded">
                      {formatDuration(relatedVideo.duration)}
                    </div>
                  </div>
                  
                  <div className="flex-grow">
                    <h3 className="text-sm font-medium text-gray-900 dark:text-white line-clamp-2 group-hover:text-red-600 dark:group-hover:text-red-400">
                      {relatedVideo.title}
                    </h3>
                    <div className="flex items-center mt-1 text-xs text-gray-500 dark:text-gray-400">
                      <span>{relatedVideo.views} views</span>
                    </div>
                  </div>
                </Link>
              ))}
            </div>
          )}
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
    if (video && video.category_id) {
      const relatedResponse = await videosApi.getVideos({
        category_id: video.category_id,
        per_page: 10
      });
      
      // Filter out the current video
      relatedVideos = relatedResponse.items.filter(v => v.id !== video.id);
    }
    
    return {
      props: {
        video,
        relatedVideos
      }
    };
  } catch (error) {
    console.error('Error fetching video details:', error);
    return {
      props: {
        error: 'Failed to load video. Please try again later.'
      }
    };
  }
};