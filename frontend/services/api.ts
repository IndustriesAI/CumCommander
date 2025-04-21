import axios from 'axios';

// Base API URL
const API_URL = '/api';

// API Type Definitions
export interface Category {
  id: number;
  name: string;
  slug: string;
  description?: string;
  is_active: boolean;
  video_count?: number;
  created_at: string;
}

export interface Video {
  id: number;
  source_id: string;
  source_platform: string;
  title: string;
  duration: number;
  source_url?: string;
  thumbnail_url: string;
  streamtape_url?: string;
  streamtape_id?: string;
  embed_code?: string;
  category_id: number;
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

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  per_page: number;
  total_pages: number;
}

export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  message?: string;
  error?: string;
}

export interface LikeResponse {
  success: boolean;
  likes: number;
  message?: string;
}

// API Service Implementation
const handleApiError = (error: any) => {
  console.error('API Error:', error);
  
  if (error.response) {
    // Server responded with error
    const errorMessage = error.response.data?.error || error.response.data?.message || 'Server error';
    throw new Error(errorMessage);
  } else if (error.request) {
    // Request made but no response
    throw new Error('No response from server. Please check your connection.');
  } else {
    // Error setting up request
    throw new Error(error.message || 'Request failed. Please try again.');
  }
};

// Videos API
export const videosApi = {
  // Get videos with pagination and filtering
  async getVideos(
    page = 1,
    per_page = 20,
    category_id?: number,
    search?: string,
    sort_by = 'created_at'
  ): Promise<PaginatedResponse<Video>> {
    try {
      const params: any = { page, per_page, sort_by };
      if (category_id) params.category_id = category_id;
      if (search) params.search = search;

      const response = await axios.get(`${API_URL}/videos`, { params });
      return response.data;
    } catch (error) {
      handleApiError(error);
      return {
        items: [],
        total: 0,
        page: 1,
        per_page: 20,
        total_pages: 0
      };
    }
  },

  // Get trending videos
  async getTrendingVideos(limit = 8): Promise<Video[]> {
    try {
      const response = await axios.get(`${API_URL}/trending`, { params: { limit } });
      return response.data;
    } catch (error) {
      handleApiError(error);
      return [];
    }
  },

  // Get newest videos
  async getNewestVideos(limit = 8): Promise<Video[]> {
    try {
      const response = await axios.get(`${API_URL}/newest`, { params: { limit } });
      return response.data;
    } catch (error) {
      handleApiError(error);
      return [];
    }
  },

  // Get featured videos
  async getFeaturedVideos(limit = 5): Promise<Video[]> {
    try {
      const response = await axios.get(`${API_URL}/featured`, { params: { limit } });
      return response.data;
    } catch (error) {
      handleApiError(error);
      return [];
    }
  },

  // Get a specific video
  async getVideo(id: number): Promise<Video> {
    try {
      const response = await axios.get(`${API_URL}/videos/${id}`);
      return response.data;
    } catch (error) {
      handleApiError(error);
      throw error;
    }
  },

  // Get related videos
  async getRelatedVideos(videoId: number, limit = 8): Promise<Video[]> {
    try {
      const response = await axios.get(`${API_URL}/videos/${videoId}/related`, {
        params: { limit }
      });
      return response.data;
    } catch (error) {
      handleApiError(error);
      return [];
    }
  },

  // Like a video
  async likeVideo(videoId: number): Promise<LikeResponse> {
    try {
      const response = await axios.post(`${API_URL}/videos/${videoId}/like`);
      return response.data;
    } catch (error) {
      handleApiError(error);
      return { success: false, likes: 0, message: 'Failed to like video' };
    }
  }
};

// Categories API
export const categoriesApi = {
  // Get all categories
  async getCategories(): Promise<Category[]> {
    try {
      const response = await axios.get(`${API_URL}/categories`);
      return response.data;
    } catch (error) {
      handleApiError(error);
      return [];
    }
  },

  // Get a specific category
  async getCategory(slug: string): Promise<Category> {
    try {
      const response = await axios.get(`${API_URL}/categories/${slug}`);
      return response.data;
    } catch (error) {
      handleApiError(error);
      throw error;
    }
  },

  // Get videos in a category
  async getCategoryVideos(
    slug: string,
    page = 1,
    per_page = 20
  ): Promise<PaginatedResponse<Video>> {
    try {
      const response = await axios.get(`${API_URL}/categories/${slug}/videos`, {
        params: { page, per_page }
      });
      return response.data;
    } catch (error) {
      handleApiError(error);
      return {
        items: [],
        total: 0,
        page: 1,
        per_page: 20,
        total_pages: 0
      };
    }
  }
};

// Search API
export const searchApi = {
  // Search videos
  async searchVideos(
    query: string,
    page = 1,
    per_page = 20
  ): Promise<PaginatedResponse<Video>> {
    try {
      const response = await axios.get(`${API_URL}/search`, {
        params: { q: query, page, per_page }
      });
      return response.data;
    } catch (error) {
      handleApiError(error);
      return {
        items: [],
        total: 0,
        page: 1,
        per_page: 20,
        total_pages: 0
      };
    }
  }
};