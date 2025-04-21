import { useState, useEffect } from 'react';
import axios from 'axios';

// Simple types for our data
interface Video {
  id: number;
  title: string;
  duration: number;
  thumbnail_url: string;
  category_id: number;
  views: number;
  likes: number;
  created_at: string;
  is_featured: boolean;
  is_trending: boolean;
}

interface Category {
  id: number;
  name: string;
  slug: string;
  description: string;
  is_active: boolean;
}

export default function TestPage() {
  const [videos, setVideos] = useState<Video[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        // Fetch videos
        const videosResponse = await axios.get('/api/videos');
        setVideos(videosResponse.data.data.items);
        
        // Fetch categories
        const categoriesResponse = await axios.get('/api/categories');
        setCategories(categoriesResponse.data.data);
        
        setLoading(false);
      } catch (err) {
        console.error('Error fetching data:', err);
        setError('Failed to load data');
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  // Function to format duration (seconds to MM:SS)
  const formatDuration = (seconds: number): string => {
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = seconds % 60;
    return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
  };

  // Function to find category name by ID
  const getCategoryName = (categoryId: number): string => {
    const category = categories.find(c => c.id === categoryId);
    return category ? category.name : 'Unknown';
  };

  if (loading) return <div className="p-8 text-center">Loading...</div>;
  if (error) return <div className="p-8 text-center text-red-500">{error}</div>;

  return (
    <div className="p-8">
      <h1 className="text-3xl font-bold mb-6">API Test Page</h1>
      
      <div className="mb-8">
        <h2 className="text-2xl font-semibold mb-4">Categories</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {categories.map(category => (
            <div 
              key={category.id}
              className="p-4 bg-gray-800 rounded-lg hover:bg-gray-700 transition"
            >
              <h3 className="font-medium">{category.name}</h3>
              <p className="text-sm text-gray-400">{category.description}</p>
            </div>
          ))}
        </div>
      </div>
      
      <div>
        <h2 className="text-2xl font-semibold mb-4">Videos</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {videos.map(video => (
            <div 
              key={video.id}
              className="bg-gray-800 rounded-lg overflow-hidden hover:shadow-lg transition"
            >
              <div className="relative">
                <img 
                  src={video.thumbnail_url} 
                  alt={video.title}
                  className="w-full aspect-video object-cover"
                />
                <span className="absolute bottom-2 right-2 bg-black bg-opacity-70 px-2 py-1 text-xs rounded">
                  {formatDuration(video.duration)}
                </span>
                {video.is_trending && (
                  <span className="absolute top-2 left-2 bg-red-500 px-2 py-1 text-xs rounded">
                    Trending
                  </span>
                )}
              </div>
              <div className="p-4">
                <h3 className="font-medium text-lg mb-1 line-clamp-2">{video.title}</h3>
                <div className="flex justify-between text-sm text-gray-400">
                  <span>{getCategoryName(video.category_id)}</span>
                  <span>{video.views} views</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}