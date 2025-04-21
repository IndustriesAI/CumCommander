import axios from 'axios';

// Types
export interface Video {
  id: number;
  title: string;
  duration: number;
  thumbnail_url: string;
  source_platform: string;
  streamtape_url?: string;
  embed_code?: string;
  views: number;
  likes: number;
  category_id?: number;
  tags?: string[];
  created_at: string;
  processed_at?: string;
  is_active: boolean;
  is_featured: boolean;
  is_trending: boolean;
  seo_title?: string;
  seo_description?: string;
  category?: Category;
}

export interface Category {
  id: number;
  name: string;
  slug: string;
  description?: string;
  is_active: boolean;
  created_at: string;
}

export interface PaginatedResponse<T> {
  items: T[];
  page: number;
  pages: number;
  per_page: number;
  total: number;
}

export interface VideoQueryParams {
  page?: number;
  per_page?: number;
  category_id?: number;
  category_slug?: string;
  featured?: boolean;
  trending?: boolean;
  sort?: 'newest' | 'popular' | 'trending';
  tags?: string[];
}

// API Services
export const videosApi = {
  /**
   * Get a list of videos with optional filtering
   */
  async getVideos(params: VideoQueryParams = {}): Promise<PaginatedResponse<Video>> {
    const response = await axios.get('/api/videos', { params });
    return response.data;
  },
  
  /**
   * Get a specific video by ID
   */
  async getVideo(id: number | string): Promise<Video> {
    const response = await axios.get(`/api/videos/${id}`);
    return response.data;
  },
  
  /**
   * Like a video
   */
  async likeVideo(id: number | string): Promise<{ success: boolean; likes: number }> {
    const response = await axios.post('/api/videos/like', { videoId: id });
    return response.data;
  },
  
  /**
   * Search for videos
   */
  async searchVideos(query: string, page: number = 1, perPage: number = 20): Promise<PaginatedResponse<Video>> {
    const response = await axios.get('/api/search', { 
      params: { q: query, page, per_page: perPage }
    });
    return response.data;
  }
};

export const categoriesApi = {
  /**
   * Get all categories
   */
  async getCategories(): Promise<Category[]> {
    const response = await axios.get('/api/categories');
    return response.data;
  }
};

// Create an axios instance with default config
const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json'
  }
});

// Add a response interceptor for error handling
api.interceptors.response.use(
  response => response,
  error => {
    // Log errors and handle specific status codes
    if (error.response) {
      console.error('API Error:', error.response.status, error.response.data);
      
      // Handle authentication errors
      if (error.response.status === 401) {
        // Redirect to login or show auth error
        window.location.href = '/login';
      }
    } else if (error.request) {
      console.error('No response received:', error.request);
    } else {
      console.error('Error setting up request:', error.message);
    }
    
    return Promise.reject(error);
  }
);

export default api;