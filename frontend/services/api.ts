import axios from 'axios';

// Create API base instance
const api = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Type definitions
export interface Video {
  id: string;
  source_id: string;
  source_platform: string;
  title: string;
  duration: number;
  source_url: string;
  thumbnail_url: string;
  streamtape_url: string;
  streamtape_id: string;
  embed_code: string;
  category_id: number;
  category: Category;
  tags: string[];
  views: number;
  likes: number;
  created_at: string;
  processed_at: string;
  is_active: boolean;
  is_featured: boolean;
  is_trending: boolean;
  seo_title: string;
  seo_description: string;
}

export interface Category {
  id: number;
  name: string;
  slug: string;
  description: string;
  is_active: boolean;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  per_page: number;
  pages: number;
}

// API methods
export const videosApi = {
  // Get videos with pagination and filters
  getVideos: async (params?: {
    page?: number;
    per_page?: number;
    category_id?: number;
    category_slug?: string;
    featured?: boolean;
    trending?: boolean;
    sort?: 'newest' | 'oldest' | 'views' | 'likes';
  }) => {
    const response = await api.get<PaginatedResponse<Video>>('/videos', { params });
    return response.data;
  },

  // Get a single video by ID
  getVideo: async (id: string) => {
    const response = await api.get<Video>(`/videos/${id}`);
    return response.data;
  },

  // Like a video
  likeVideo: async (id: string) => {
    const response = await api.post<{ success: boolean; likes: number }>(`/videos/${id}/like`);
    return response.data;
  },

  // Search videos
  searchVideos: async (query: string, page = 1, per_page = 20) => {
    const response = await api.get<PaginatedResponse<Video>>('/search', {
      params: { q: query, page, per_page }
    });
    return response.data;
  }
};

export const categoriesApi = {
  // Get all categories
  getCategories: async () => {
    const response = await api.get<Category[]>('/categories');
    return response.data;
  }
};

export default api;