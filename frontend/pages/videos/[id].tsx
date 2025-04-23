import { useState, useEffect } from 'react';
import { GetServerSideProps } from 'next';
import { useRouter } from 'next/router';
import { motion } from 'framer-motion';
import AnimatedLayout from '../../components/layout/AnimatedLayout';
import EnhancedVideoPlayer from '../../components/player/EnhancedVideoPlayer';
import AnimatedVideoMetadata from '../../components/videos/AnimatedVideoMetadata';
import EnhancedVideoGrid from '../../components/videos/EnhancedVideoGrid';
import { fadeInScale, staggerContainer } from '../../utils/animations';
import { generateStreamtapeEmbed } from '../../utils/streamtape';
import FloatingAd from '../../components/ads/FloatingAd';

// API types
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
  category_id: number;
  source_id: string;
  source_platform: string;
  source_url: string | null;
  streamtape_url: string | null;
  streamtape_id: string | null;
  embed_code: string | null;
  seo_title: string | null;
  seo_description: string | null;
  tags: string[];
  category?: {
    id: number;
    name: string;
    slug: string;
  };
}

interface VideoDetailProps {
  video: Video | null;
  relatedVideos: Video[];
  error?: string;
}

export default function VideoDetail({ video, relatedVideos, error }: VideoDetailProps) {
  const router = useRouter();
  const { id } = router.query;
  const [videoSrc, setVideoSrc] = useState<string>('');
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [showAd, setShowAd] = useState<boolean>(false);

  useEffect(() => {
    // Initialize video source
    if (video) {
      setIsLoading(true);
      
      if (video.embed_code) {
        setVideoSrc(video.embed_code);
      } else if (video.streamtape_id) {
        const embedCode = generateStreamtapeEmbed(video.streamtape_id);
        setVideoSrc(embedCode);
      } else if (video.source_url) {
        setVideoSrc(video.source_url);
      }
      
      setIsLoading(false);
      
      // Show ad with 50% probability after 5 seconds
      const timer = setTimeout(() => {
        if (Math.random() > 0.5) {
          setShowAd(true);
        }
      }, 5000);
      
      return () => clearTimeout(timer);
    }
  }, [video]);

  // If error or no video found
  if (error || !video) {
    return (
      <AnimatedLayout title="Video Not Found">
        <div className="flex flex-col items-center justify-center py-20">
          <motion.h1 
            className="text-3xl font-bold mb-4 text-red-500"
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5 }}
          >
            {error || "Video Not Found"}
          </motion.h1>
          <motion.p 
            className="text-gray-400 mb-8"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 0.5, delay: 0.2 }}
          >
            The video you're looking for doesn't exist or has been removed.
          </motion.p>
          <motion.button
            className="bg-red-600 text-white px-6 py-2 rounded-full"
            onClick={() => router.push('/')}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            Back to Home
          </motion.button>
        </div>
      </AnimatedLayout>
    );
  }

  const videoTitle = video.seo_title || video.title;
  const videoDescription = video.seo_description || '';

  return (
    <AnimatedLayout 
      title={`${videoTitle} - VibeStream`}
      description={videoDescription}
    >
      <motion.div 
        className="grid grid-cols-1 lg:grid-cols-3 gap-6"
        variants={staggerContainer}
        initial="hidden"
        animate="show"
      >
        {/* Video player column */}
        <motion.div 
          className="lg:col-span-2"
          variants={fadeInScale}
        >
          {isLoading ? (
            <div className="aspect-video bg-gray-800 animate-pulse rounded-lg" />
          ) : (
            <EnhancedVideoPlayer
              src={videoSrc}
              poster={video.thumbnail_url}
              title={video.title}
              autoplay={true}
              isEmbedded={!!video.embed_code || !!video.streamtape_id}
            />
          )}
          
          <div className="mt-4">
            <AnimatedVideoMetadata
              id={video.id}
              title={video.title}
              views={video.views}
              likes={video.likes}
              created_at={video.created_at}
              category={video.category}
              tags={video.tags}
              description={videoDescription}
            />
          </div>
        </motion.div>

        {/* Related videos column */}
        <motion.div 
          className="lg:col-span-1"
          variants={fadeInScale}
        >
          <EnhancedVideoGrid
            videos={relatedVideos}
            title="Related Videos"
            className="grid-cols-1 sm:grid-cols-2 lg:grid-cols-1"
          />
        </motion.div>
      </motion.div>

      {/* Floating ad that appears conditionally */}
      {showAd && (
        <FloatingAd 
          position="bottom-right" 
          onClose={() => setShowAd(false)} 
        />
      )}
    </AnimatedLayout>
  );
}

export const getServerSideProps: GetServerSideProps = async (context) => {
  const { id } = context.params as { id: string };
  
  try {
    // Fetch video details
    const videoRes = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/videos/${id}`);
    if (!videoRes.ok) {
      throw new Error(`Video not found: ${videoRes.statusText}`);
    }
    const video = await videoRes.json();
    
    // Fetch related videos
    const relatedRes = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/videos/${id}/related`);
    const relatedVideos = relatedRes.ok ? await relatedRes.json() : [];
    
    // Increment view count (this could be done client-side too)
    fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/videos/${id}/view`, { method: 'POST' }).catch(console.error);
    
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
        video: null,
        relatedVideos: [],
        error: 'Failed to load video'
      }
    };
  }
};