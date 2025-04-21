import React, { useState, useEffect } from 'react';
import { useRouter } from 'next/router';
import Image from 'next/image';
import { FaPlay } from 'react-icons/fa';
import { Video } from '../../services/api';

interface FeaturedVideosProps {
  videos: Video[];
}

const FeaturedVideos: React.FC<FeaturedVideosProps> = ({ videos }) => {
  const router = useRouter();
  const [activeIndex, setActiveIndex] = useState(0);

  // Auto-advance carousel every 5 seconds
  useEffect(() => {
    if (videos.length <= 1) return;

    const intervalId = setInterval(() => {
      setActiveIndex((current) => (current + 1) % videos.length);
    }, 5000);

    return () => clearInterval(intervalId);
  }, [videos.length]);

  if (!videos || videos.length === 0) {
    return null;
  }

  const handleVideoClick = (videoId: number) => {
    router.push(`/videos/${videoId}`);
  };

  return (
    <div className="featured-videos">
      <div className="relative overflow-hidden bg-black" style={{ height: '500px' }}>
        {/* Feature video carousel */}
        <div className="absolute inset-0">
          {videos.map((video, index) => (
            <div
              key={video.id}
              className={`absolute inset-0 transition-opacity duration-1000 ${
                index === activeIndex ? 'opacity-100' : 'opacity-0'
              }`}
              style={{ zIndex: index === activeIndex ? 10 : 0 }}
            >
              <div className="relative h-full w-full">
                {/* Thumbnail */}
                <Image
                  src={video.thumbnail_url || '/images/placeholder.jpg'}
                  alt={video.title}
                  fill
                  className="object-cover"
                  priority={index === 0}
                />
                {/* Gradient overlay */}
                <div className="absolute inset-0 bg-gradient-to-t from-black via-transparent to-transparent" />
                
                {/* Content */}
                <div className="absolute bottom-0 left-0 p-8 text-white z-20 w-full">
                  <h2 className="text-3xl font-bold mb-4 line-clamp-2">{video.title}</h2>
                  <div className="flex space-x-4 items-center mb-6">
                    {video.category && (
                      <span className="bg-blue-600 px-3 py-1 rounded text-sm">
                        {video.category.name}
                      </span>
                    )}
                    <span className="text-sm opacity-80">{video.views} views</span>
                  </div>
                  <button
                    onClick={() => handleVideoClick(video.id)}
                    className="flex items-center space-x-2 bg-red-600 hover:bg-red-700 transition-colors px-6 py-3 rounded-lg text-white font-medium"
                  >
                    <FaPlay />
                    <span>Watch Now</span>
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Navigation dots */}
        {videos.length > 1 && (
          <div className="absolute bottom-6 right-8 flex space-x-2 z-30">
            {videos.map((_, index) => (
              <button
                key={index}
                onClick={() => setActiveIndex(index)}
                className={`w-3 h-3 rounded-full transition-all ${
                  activeIndex === index ? 'bg-white scale-125' : 'bg-gray-500 opacity-70'
                }`}
                aria-label={`Go to slide ${index + 1}`}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default FeaturedVideos;