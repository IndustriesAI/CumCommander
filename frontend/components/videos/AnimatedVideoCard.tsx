import Link from 'next/link';
import { Video } from '../../services/api';
import { motion } from 'framer-motion';

// Define animation variants
const cardVariants = {
  hidden: { opacity: 0, y: 20 },
  visible: { 
    opacity: 1, 
    y: 0,
    transition: { duration: 0.4 }
  },
  hover: { 
    scale: 1.05,
    boxShadow: "0px 10px 25px rgba(0, 0, 0, 0.3)",
    transition: { duration: 0.2 }
  }
};

const imageVariants = {
  hover: { 
    scale: 1.1,
    transition: { duration: 0.3 }
  }
};

// Featured shimmer overlay
const shimmerOverlayVariants = {
  initial: { opacity: 0 },
  shimmer: { 
    opacity: [0, 0.1, 0],
    backgroundImage: "linear-gradient(45deg, rgba(59, 130, 246, 0) 0%, rgba(59, 130, 246, 0.4) 50%, rgba(59, 130, 246, 0) 100%)",
    backgroundSize: "200% 100%",
    backgroundPosition: ["100% 0%", "0% 0%", "100% 0%"],
    transition: {
      duration: 2,
      repeat: Infinity,
      ease: "easeInOut"
    }
  }
};

const badgeVariants = {
  hidden: { opacity: 0, scale: 0.6 },
  visible: { 
    opacity: 1, 
    scale: 1,
    transition: { duration: 0.3, delay: 0.2 }
  }
};

// Special animated badges
const trendingBadgeVariants = {
  hidden: { opacity: 0, scale: 0.6 },
  visible: { 
    opacity: 1, 
    scale: 1,
    transition: { duration: 0.3, delay: 0.2 }
  },
  pulse: {
    scale: [1, 1.1, 1],
    opacity: [1, 0.8, 1],
    transition: {
      duration: 1.5,
      repeat: Infinity,
      repeatType: "reverse" as const
    }
  }
};

const infoVariants = {
  hidden: { opacity: 0, y: 10 },
  visible: { 
    opacity: 1, 
    y: 0,
    transition: { duration: 0.3, delay: 0.1 }
  }
};

// Add size options for different card styles
type VideoCardSize = 'small' | 'medium' | 'large';

interface AnimatedVideoCardProps {
  video: Video;
  size?: VideoCardSize;
  showCategory?: boolean;
  className?: string;
  index?: number;
}

export default function AnimatedVideoCard({
  video,
  size = 'medium',
  showCategory = false,
  className = '',
  index = 0
}: AnimatedVideoCardProps) {
  // Format duration (seconds to MM:SS)
  const formatDuration = (seconds: number): string => {
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = seconds % 60;
    return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
  };

  // Format view count with K/M suffix
  const formatViews = (views: number): string => {
    if (views >= 1000000) {
      return `${(views / 1000000).toFixed(1)}M views`;
    } else if (views >= 1000) {
      return `${(views / 1000).toFixed(1)}K views`;
    } else {
      return `${views} views`;
    }
  };

  // Handle different card sizes
  const getCardStyles = (): { [key: string]: string } => {
    switch (size) {
      case 'small':
        return {
          card: 'max-w-[220px]',
          imageContainer: 'aspect-video',
          title: 'text-sm line-clamp-1',
          info: 'text-xs',
        };
      case 'large':
        return {
          card: 'max-w-full',
          imageContainer: 'aspect-video',
          title: 'text-xl line-clamp-2',
          info: 'text-sm',
        };
      case 'medium':
      default:
        return {
          card: 'max-w-[350px]',
          imageContainer: 'aspect-video',
          title: 'text-base line-clamp-2',
          info: 'text-sm',
        };
    }
  };

  const styles = getCardStyles();

  return (
    <Link href={`/videos/${video.id}`} legacyBehavior>
      <motion.a 
        className={`block ${styles.card} ${className}`}
        variants={cardVariants}
        initial="hidden"
        animate="visible"
        whileHover="hover"
        custom={index}
        // Adding staggered animation based on index
        style={{ 
          originX: 0.5, 
          originY: 0.5 
        }}
        transition={{
          type: "spring",
          stiffness: 260,
          damping: 20,
          delay: index * 0.1 // Stagger effect
        }}
      >
        <motion.div className="bg-gray-800 rounded-lg overflow-hidden">
          {/* Thumbnail with hover animation */}
          <div className={`relative ${styles.imageContainer} overflow-hidden`}>
            <motion.img
              src={video.thumbnail_url}
              alt={video.title}
              className="w-full h-full object-cover"
              loading="lazy"
              variants={imageVariants}
              whileHover="hover"
            />
            <motion.div 
              className="absolute bottom-2 right-2 bg-black bg-opacity-70 px-2 py-1 text-xs rounded"
              variants={badgeVariants}
              initial="hidden"
              animate="visible"
            >
              {formatDuration(video.duration)}
            </motion.div>
            {video.is_trending && (
              <motion.div 
                className="absolute top-2 left-2 bg-red-500 px-2 py-1 text-xs rounded"
                initial={{ opacity: 0, scale: 0.6 }}
                animate={{ 
                  opacity: 1, 
                  scale: [1, 1.1, 1],
                  transition: {
                    opacity: { duration: 0.3, delay: 0.2 },
                    scale: { 
                      duration: 1.5, 
                      repeat: Infinity, 
                      repeatType: "reverse" as const 
                    }
                  }
                }}
              >
                Trending
              </motion.div>
            )}
            {video.is_featured && (
              <>
                <motion.div 
                  className="absolute top-2 right-2 bg-blue-500 px-2 py-1 text-xs rounded"
                  variants={badgeVariants}
                  initial="hidden"
                  animate="visible"
                  transition={{ delay: 0.3 }}
                >
                  Featured
                </motion.div>
                <motion.div 
                  className="absolute inset-0 pointer-events-none"
                  initial={{ opacity: 0 }}
                  animate={{ 
                    opacity: [0, 0.1, 0],
                    transition: {
                      duration: 2.5,
                      repeat: Infinity,
                      repeatType: "reverse" as const
                    }
                  }}
                  style={{
                    backgroundImage: "linear-gradient(45deg, rgba(59, 130, 246, 0) 0%, rgba(59, 130, 246, 0.4) 50%, rgba(59, 130, 246, 0) 100%)",
                    backgroundSize: "200% 100%",
                    backgroundPosition: "100% 0%"
                  }}
                />
              </>
            )}
          </div>
          
          {/* Video info with fade in animation */}
          <motion.div 
            className="p-3"
            variants={infoVariants}
            initial="hidden"
            animate="visible"
          >
            <h3 className={`font-medium ${styles.title} mb-1`} title={video.title}>
              {video.title}
            </h3>
            <div className={`flex justify-between text-gray-400 ${styles.info}`}>
              <span>{formatViews(video.views)}</span>
              <span>{new Date(video.created_at).toLocaleDateString()}</span>
            </div>
          </motion.div>
        </motion.div>
      </motion.a>
    </Link>
  );
}