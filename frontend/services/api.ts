import axios from 'axios';

// Create axios instance with base configuration
const apiClient = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Define types for our API responses
export interface Video {
  id: number;
  source_id: string;
  source_platform: string;
  title: string;
  duration: number;
  source_url?: string;
  thumbnail_url?: string;
  streamtape_url?: string;
  streamtape_id?: string;
  embed_code?: string;
  category_id?: number;
  category?: Category;
  tags?: string[];
  views: number;
  likes: number;
  created_at: string;
  processed_at?: string;
  is_active: boolean;
  is_featured: boolean;
  is_trending: boolean;
  seo_title?: string;
  seo_description?: string;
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
  total: number;
  page: number;
  per_page: number;
  total_pages: number;
}

export interface VideoFilterParams {
  page?: number;
  per_page?: number;
  category_id?: number;
  category_slug?: string;
  search?: string;
  tags?: string[];
  sort?: 'newest' | 'trending' | 'popular';
  featured?: boolean;
  trending?: boolean;
}

export interface LikeResponse {
  success: boolean;
  likes: number;
  message?: string;
}

// Videos API
export const videosApi = {
  // Get videos with filtering and pagination
  async getVideos(params: VideoFilterParams = {}): Promise<PaginatedResponse<Video>> {
    try {
      const response = await apiClient.get('/videos', { params });
      return response.data;
    } catch (error) {
      console.error('Error fetching videos:', error);
      return { items: [], total: 0, page: 1, per_page: 10, total_pages: 0 };
    }
  },

  // Get a specific video by ID
  async getVideo(videoId: string | number): Promise<Video> {
    try {
      const response = await apiClient.get(`/videos/${videoId}`);
      return response.data;
    } catch (error) {
      console.error(`Error fetching video ${videoId}:`, error);
      throw new Error('Video not found');
    }
  },

  // Like a video
  async likeVideo(videoId: string | number): Promise<LikeResponse> {
    try {
      const response = await apiClient.post(`/videos/${videoId}/like`);
      return response.data;
    } catch (error) {
      console.error(`Error liking video ${videoId}:`, error);
      return { success: false, likes: 0, message: 'Failed to like video' };
    }
  },

  // Search videos
  async searchVideos(query: string, page: number = 1, per_page: number = 20): Promise<PaginatedResponse<Video>> {
    try {
      const response = await apiClient.get('/search', { 
        params: { q: query, page, per_page }
      });
      return response.data;
    } catch (error) {
      console.error('Error searching videos:', error);
      return { items: [], total: 0, page, per_page, total_pages: 0 };
    }
  }
};

// Categories API
export const categoriesApi = {
  // Get all categories
  async getCategories(): Promise<Category[]> {
    try {
      const response = await apiClient.get('/categories');
      return response.data;
    } catch (error) {
      console.error('Error fetching categories:', error);
      return [];
    }
  },

  // Get a specific category by slug
  async getCategory(slug: string): Promise<Category> {
    try {
      const response = await apiClient.get(`/categories/${slug}`);
      return response.data;
    } catch (error) {
      console.error(`Error fetching category ${slug}:`, error);
      throw new Error('Category not found');
    }
  },

  // Get videos for a specific category
  async getCategoryVideos(slug: string, page: number = 1, per_page: number = 20): Promise<PaginatedResponse<Video>> {
    try {
      const response = await apiClient.get(`/categories/${slug}/videos`, {
        params: { page, per_page }
      });
      return response.data;
    } catch (error) {
      console.error(`Error fetching videos for category ${slug}:`, error);
      return { items: [], total: 0, page, per_page, total_pages: 0 };
    }
  }
};