import axios from 'axios';

// Base API configuration
const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Define types
export interface Video {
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

export interface VideoDetail extends Video {
  source_id: string;
  source_platform: string;
  source_url?: string;
  streamtape_url?: string;
  streamtape_id?: string;
  embed_code?: string;
  seo_title?: string;
  seo_description?: string;
  tags: string[];
}

export interface Category {
  id: number;
  name: string;
  slug: string;
  description?: string;
  is_active: boolean;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  per_page: number;
  total_pages: number;
}

// API methods
const apiService = {
  // Video endpoints
  getVideos: async (
    page = 1,
    per_page = 12,
    category_id?: number,
    search?: string,
    sort_by = 'newest'
  ): Promise<PaginatedResponse<Video>> => {
    const response = await api.get('/videos', {
      params: { page, per_page, category_id, search, sort_by },
    });
    return response.data;
  },

  getVideo: async (id: number): Promise<VideoDetail> => {
    const response = await api.get(`/videos/${id}`);
    return response.data;
  },

  getRelatedVideos: async (id: number, limit = 6): Promise<Video[]> => {
    const response = await api.get(`/videos/${id}/related`, {
      params: { limit },
    });
    return response.data;
  },

  likeVideo: async (id: number): Promise<{ likes: number }> => {
    const response = await api.post(`/videos/${id}/like`);
    return response.data;
  },

  // Category endpoints
  getCategories: async (): Promise<Category[]> => {
    const response = await api.get('/categories');
    return response.data;
  },

  getCategory: async (id: number): Promise<Category> => {
    const response = await api.get(`/categories/${id}`);
    return response.data;
  },

  getCategoryBySlug: async (slug: string): Promise<Category> => {
    const response = await api.get(`/categories/slug/${slug}`);
    return response.data;
  },

  getCategoryVideos: async (
    slug: string,
    page = 1,
    per_page = 12
  ): Promise<PaginatedResponse<Video>> => {
    const response = await api.get(`/categories/slug/${slug}/videos`, {
      params: { page, per_page },
    });
    return response.data;
  },

  // Special collections
  getTrendingVideos: async (limit = 8): Promise<Video[]> => {
    const response = await api.get('/trending', {
      params: { limit },
    });
    return response.data;
  },

  getNewestVideos: async (limit = 8): Promise<Video[]> => {
    const response = await api.get('/newest', {
      params: { limit },
    });
    return response.data;
  },

  getFeaturedVideos: async (limit = 5): Promise<Video[]> => {
    const response = await api.get('/featured', {
      params: { limit },
    });
    return response.data;
  },

  // Search
  searchVideos: async (
    query: string,
    page = 1,
    per_page = 12
  ): Promise<PaginatedResponse<Video>> => {
    const response = await api.get('/videos', {
      params: { search: query, page, per_page },
    });
    return response.data;
  },
};

export default apiService;