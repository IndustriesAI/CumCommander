import { useState, useEffect } from 'react';
import { GetServerSideProps } from 'next';
import Head from 'next/head';
import { motion } from 'framer-motion';
import axios from 'axios';
import apiService, { Video, Category } from '../../services/api';
import VideoPlayer from '../../components/player/VideoPlayer';
import VideoMetadata from '../../components/player/VideoMetadata';
import AnimatedVideoGrid from '../../components/videos/AnimatedVideoGrid';
import AnimatedSection from '../../components/sections/AnimatedSection';

interface VideoPageProps {
  video: Video | null;
  relatedVideos: Video[];
  categories: Category[];
}

export default function VideoPage({ video, relatedVideos, categories }: VideoPageProps) {
  const [mounted, setMounted] = useState(false);
  const [isLiking, setIsLiking] = useState(false);
  
  useEffect(() => {
    setMounted(true);
  }, []);
  
  // Handle case where video is not found
  if (!video) {
    return (
      <div className="container mx-auto px-4 py-12">
        <div className="max-w-3xl mx-auto text-center">
          <h1 className="text-3xl font-bold mb-4">Video Not Found</h1>
          <p className="text-xl text-gray-400 mb-8">
            The video you're looking for doesn't exist or has been removed.
          </p>
          <a href="/" className="inline-block bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-lg font-medium transition-colors">
            Go Back Home
          </a>
        </div>
      </div>
    );
  }
  
  // Handle video like function
  const handleLike = async () => {
    if (isLiking) return;
    
    try {
      setIsLiking(true);
      const response = await apiService.likeVideo(video.id);
      // Success is handled by the VideoMetadata component
    } catch (error) {
      console.error('Error liking video:', error);
    } finally {
      setIsLiking(false);
    }
  };
  
  return (
    <>
      <Head>
        <title>{video.seo_title || video.title} - VibeStream</title>
        <meta name="description" content={video.seo_description || `Watch ${video.title} on VibeStream`} />
        <meta property="og:title" content={video.seo_title || video.title} />
        <meta property="og:description" content={video.seo_description || `Watch ${video.title} on VibeStream`} />
        <meta property="og:image" content={video.thumbnail_url} />
        <meta property="og:type" content="video" />
      </Head>
      
      <main className="container mx-auto px-4 py-8">
        <div className="max-w-6xl mx-auto">
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.5 }}
          >
            {/* Video Player */}
            <VideoPlayer video={video} className="mb-6 rounded-lg overflow-hidden shadow-xl" />
            
            {/* Video Metadata */}
            <VideoMetadata video={video} categories={categories} onLike={handleLike} />
          </motion.div>
          
          {/* Related Videos Section */}
          {relatedVideos.length > 0 && (
            <AnimatedSection title="Related Videos" viewAllLink="/">
              <AnimatedVideoGrid videos={relatedVideos} columns={4} showCategory={true} />
            </AnimatedSection>
          )}
        </div>
      </main>
    </>
  );
}

export const getServerSideProps: GetServerSideProps = async ({ params }) => {
  try {
    // Get video ID from params
    const id = Number(params?.id);
    if (isNaN(id)) {
      return { props: { video: null, relatedVideos: [], categories: [] } };
    }
    
    // Fetch data in parallel
    const [video, relatedVideos, categories] = await Promise.all([
      apiService.fetchVideo(id),
      apiService.fetchRelatedVideos(id, 6),
      apiService.fetchCategories()
    ]);
    
    // Record a view for this video if a valid video was found
    if (video) {
      try {
        // We don't await this to avoid slowing down the page load
        // This is just incrementing the view count in the background
        axios.post(`/api/videos/${id}/view`).catch(() => {});
      } catch (error) {
        // Silently fail - views are not critical
        console.error('Error recording view:', error);
      }
    }
    
    return {
      props: {
        video,
        relatedVideos: relatedVideos || [],
        categories: categories || []
      }
    };
  } catch (error) {
    console.error('Error fetching video data:', error);
    
    return {
      props: {
        video: null,
        relatedVideos: [],
        categories: []
      }
    };
  }
};