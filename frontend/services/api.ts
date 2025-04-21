import axios from 'axios';

// API base URL
const API_URL = '/api';

// Create axios instance
const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Types
export interface Video {
  id: number;
  source_id: string;
  source_platform: string;
  title: string;
  duration?: number;
  source_url?: string;
  thumbnail_url?: string;
  streamtape_url?: string;
  streamtape_id?: string;
  embed_code?: string;
  category_id?: number;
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
  category?: Category;
  monetizations?: VideoMonetization[];
  get_slug?: string;
}

export interface Category {
  id: number;
  name: string;
  slug: string;
  description?: string;
  is_active: boolean;
  created_at: string;
}

export interface VideoMonetization {
  id: number;
  video_id: number;
  monetization_type: string;
  ad_frequency: number;
  primary_link?: MonetizationLink;
  secondary_link?: MonetizationLink;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface MonetizationLink {
  id: number;
  name: string;
  base_url: string;
  affiliate_id?: string;
  tracking_params?: Record<string, string>;
  is_active: boolean;
  created_at: string;
  updated_at: string;
  get_redirect_url?: string;
}

export interface PaginatedResponse<T> {
  items: T[];
  page: number;
  per_page: number;
  total: number;
  total_pages: number;
}

// Videos API
export const videosApi = {
  // Get videos with pagination
  getVideos: async (page = 1, perPage = 24): Promise<PaginatedResponse<Video>> => {
    const response = await api.get('/videos', {
      params: { page, per_page: perPage },
    });
    return response.data;
  },
  
  // Get featured videos
  getFeaturedVideos: async (page = 1, perPage = 8): Promise<PaginatedResponse<Video>> => {
    const response = await api.get('/videos/featured', {
      params: { page, per_page: perPage },
    });
    return response.data;
  },
  
  // Get trending videos
  getTrendingVideos: async (page = 1, perPage = 24): Promise<PaginatedResponse<Video>> => {
    const response = await api.get('/videos/trending', {
      params: { page, per_page: perPage },
    });
    return response.data;
  },
  
  // Get newest videos
  getNewestVideos: async (page = 1, perPage = 24): Promise<PaginatedResponse<Video>> => {
    const response = await api.get('/videos/newest', {
      params: { page, per_page: perPage },
    });
    return response.data;
  },
  
  // Get a single video by ID
  getVideo: async (id: string | number): Promise<Video> => {
    const response = await api.get(`/videos/${id}`);
    return response.data;
  },
  
  // Get related videos
  getRelatedVideos: async (videoId: number | string, categoryId?: number, limit = 8): Promise<Video[]> => {
    const response = await api.get(`/videos/${videoId}/related`, {
      params: { category_id: categoryId, limit },
    });
    return response.data;
  },
  
  // Like a video
  likeVideo: async (videoId: number | string): Promise<void> => {
    await api.post(`/videos/${videoId}/like`);
  },
  
  // Search videos
  searchVideos: async (query: string, page = 1, perPage = 24): Promise<PaginatedResponse<Video>> => {
    const response = await api.get('/search', {
      params: { q: query, page, per_page: perPage },
    });
    return response.data;
  },
};

// Categories API
export const categoriesApi = {
  // Get all categories
  getCategories: async (): Promise<Category[]> => {
    const response = await api.get('/categories');
    return response.data;
  },
  
  // Get a single category by slug
  getCategory: async (slug: string): Promise<Category> => {
    const response = await api.get(`/categories/${slug}`);
    return response.data;
  },
  
  // Get videos in a category
  getCategoryVideos: async (
    slug: string,
    page = 1,
    perPage = 24
  ): Promise<PaginatedResponse<Video>> => {
    const response = await api.get(`/categories/${slug}/videos`, {
      params: { page, per_page: perPage },
    });
    return response.data;
  },
};

export default api;