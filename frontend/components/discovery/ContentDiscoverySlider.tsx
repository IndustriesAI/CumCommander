import React, { useState, useRef, useEffect } from 'react';
import { motion } from 'framer-motion';
import { BiChevronLeft, BiChevronRight, BiInfoCircle } from 'react-icons/bi';
import EnhancedVideoCard from '../videos/EnhancedVideoCard';
import { fadeInScale } from '../../utils/animations';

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
  category?: {
    id: number;
    name: string;
    slug: string;
  };
}

interface ContentDiscoverySliderProps {
  title: string;
  description?: string;
  videos: Video[];
  slidesToShow?: number;
  autoplay?: boolean;
  autoplaySpeed?: number;
}

const ContentDiscoverySlider: React.FC<ContentDiscoverySliderProps> = ({
  title,
  description,
  videos,
  slidesToShow = 4,
  autoplay = false,
  autoplaySpeed = 5000,
}) => {
  const [currentIndex, setCurrentIndex] = useState(0);
  const [isDragging, setIsDragging] = useState(false);
  const [startX, setStartX] = useState(0);
  const [showInfo, setShowInfo] = useState(false);
  const sliderRef = useRef<HTMLDivElement>(null);
  const autoplayTimerRef = useRef<ReturnType<typeof setTimeout>>();

  // Adjust slides to show based on screen size
  const getResponsiveSlidesToShow = () => {
    if (typeof window !== 'undefined') {
      const width = window.innerWidth;
      if (width < 640) return 1; // Small mobile
      if (width < 768) return 2; // Mobile
      if (width < 1024) return 3; // Tablet
      return slidesToShow; // Desktop
    }
    return slidesToShow;
  };

  const [actualSlidesToShow, setActualSlidesToShow] = useState<number>(slidesToShow);
  
  // Update responsive slides on window resize
  useEffect(() => {
    setActualSlidesToShow(getResponsiveSlidesToShow());
    
    const handleResize = () => {
      setActualSlidesToShow(getResponsiveSlidesToShow());
    };
    
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, [slidesToShow]);
  const maxIndex = videos.length - actualSlidesToShow >= 0 ? videos.length - actualSlidesToShow : 0;

  // Set up autoplay
  useEffect(() => {
    if (autoplay && videos.length > actualSlidesToShow) {
      const startAutoplay = () => {
        autoplayTimerRef.current = setInterval(() => {
          setCurrentIndex((prevIndex) => {
            if (prevIndex >= maxIndex) {
              return 0;
            }
            return prevIndex + 1;
          });
        }, autoplaySpeed);
      };

      startAutoplay();

      return () => {
        if (autoplayTimerRef.current) {
          clearInterval(autoplayTimerRef.current);
        }
      };
    }
  }, [autoplay, autoplaySpeed, maxIndex, videos.length, actualSlidesToShow]);

  // Handle navigation
  const goToPrevious = () => {
    setCurrentIndex((prevIndex) => Math.max(0, prevIndex - 1));
  };

  const goToNext = () => {
    setCurrentIndex((prevIndex) => Math.min(maxIndex, prevIndex + 1));
  };

  // Handle drag to scroll functionality
  const handleDragStart = (e: React.MouseEvent<HTMLDivElement> | React.TouchEvent<HTMLDivElement>) => {
    setIsDragging(true);
    
    if ('touches' in e) {
      setStartX(e.touches[0].clientX);
    } else {
      setStartX(e.clientX);
    }
    
    // Pause autoplay while dragging
    if (autoplayTimerRef.current) {
      clearInterval(autoplayTimerRef.current);
    }
  };

  const handleDragMove = (e: React.MouseEvent<HTMLDivElement> | React.TouchEvent<HTMLDivElement>) => {
    if (!isDragging) return;
    
    const clientX = 'touches' in e ? e.touches[0].clientX : e.clientX;
    const diff = startX - clientX;
    
    if (Math.abs(diff) > 50) {
      if (diff > 0) {
        goToNext();
      } else {
        goToPrevious();
      }
      setIsDragging(false);
    }
  };

  const handleDragEnd = () => {
    setIsDragging(false);
    
    // Resume autoplay
    if (autoplay && videos.length > actualSlidesToShow) {
      autoplayTimerRef.current = setInterval(() => {
        setCurrentIndex((prevIndex) => {
          if (prevIndex >= maxIndex) {
            return 0;
          }
          return prevIndex + 1;
        });
      }, autoplaySpeed);
    }
  };

  // Show info popup when clicking the info icon
  const toggleInfo = () => {
    setShowInfo(!showInfo);
  };

  // Calculate width for each slide
  const slideWidth = 100 / actualSlidesToShow;

  return (
    <div className="mb-8">
      {/* Header with title and navigation */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center">
          <motion.h2 
            className="text-2xl font-bold mr-2"
            variants={fadeInScale}
            initial="hidden"
            animate="show"
          >
            {title}
          </motion.h2>
          
          {description && (
            <motion.div 
              className="relative"
              whileHover="hover"
            >
              <motion.button
                onClick={toggleInfo}
                className="text-gray-400 hover:text-white"
                whileHover={{ scale: 1.2 }}
                whileTap={{ scale: 0.9 }}
              >
                <BiInfoCircle size={18} />
              </motion.button>
              
              {showInfo && (
                <motion.div 
                  className="absolute z-10 left-0 top-6 w-64 bg-gray-800 p-3 rounded-lg shadow-lg text-sm text-gray-300"
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -10 }}
                >
                  {description}
                </motion.div>
              )}
            </motion.div>
          )}
        </div>
        
        <div className="flex space-x-2">
          <motion.button
            onClick={goToPrevious}
            disabled={currentIndex === 0}
            className={`p-2 rounded-full ${currentIndex === 0 ? 'text-gray-600 bg-gray-800' : 'text-white bg-gray-700 hover:bg-gray-600'}`}
            whileHover={currentIndex !== 0 ? { scale: 1.1 } : undefined}
            whileTap={currentIndex !== 0 ? { scale: 0.9 } : undefined}
          >
            <BiChevronLeft size={24} />
          </motion.button>
          
          <motion.button
            onClick={goToNext}
            disabled={currentIndex >= maxIndex}
            className={`p-2 rounded-full ${currentIndex >= maxIndex ? 'text-gray-600 bg-gray-800' : 'text-white bg-gray-700 hover:bg-gray-600'}`}
            whileHover={currentIndex < maxIndex ? { scale: 1.1 } : undefined}
            whileTap={currentIndex < maxIndex ? { scale: 0.9 } : undefined}
          >
            <BiChevronRight size={24} />
          </motion.button>
        </div>
      </div>
      
      {/* Slider container */}
      <div 
        className="relative overflow-hidden"
        onMouseDown={handleDragStart}
        onMouseMove={handleDragMove}
        onMouseUp={handleDragEnd}
        onMouseLeave={handleDragEnd}
        onTouchStart={handleDragStart}
        onTouchMove={handleDragMove}
        onTouchEnd={handleDragEnd}
        ref={sliderRef}
      >
        <motion.div 
          className="flex transition-transform"
          initial={{ x: 0 }}
          animate={{ x: `-${currentIndex * slideWidth}%` }}
          transition={{ type: 'spring', stiffness: 300, damping: 30 }}
          style={{ cursor: isDragging ? 'grabbing' : 'grab' }}
        >
          {videos.map((video, index) => (
            <div 
              key={`${video.id}-${index}`} 
              className="flex-shrink-0 px-2"
              style={{ width: `${slideWidth}%` }}
            >
              <EnhancedVideoCard
                id={video.id}
                title={video.title}
                thumbnail_url={video.thumbnail_url}
                duration={video.duration}
                views={video.views}
                likes={video.likes}
                created_at={video.created_at}
                is_trending={video.is_trending}
                is_featured={video.is_featured}
                category_name={video.category?.name}
                custom={index}
              />
            </div>
          ))}
        </motion.div>
      </div>
      
      {/* Progress indicators */}
      {videos.length > actualSlidesToShow && (
        <div className="flex justify-center mt-4 space-x-1">
          {Array.from({ length: maxIndex + 1 }).map((_, index) => (
            <motion.button
              key={index}
              className={`h-1 rounded-full ${index === currentIndex ? 'bg-red-500 w-6' : 'bg-gray-600 w-3'}`}
              onClick={() => setCurrentIndex(index)}
              whileHover={{ scale: 1.2 }}
              whileTap={{ scale: 0.9 }}
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: index * 0.05 }}
            />
          ))}
        </div>
      )}
    </div>
  );
};

export default ContentDiscoverySlider;