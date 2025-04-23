// API Service for VibeStream
import axios from 'axios';

// Define base URL based on environment
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || '/api';

// Define types for our data models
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
  source_platform?: string;
  source_id?: string;
  source_url?: string;
  streamtape_url?: string;
  streamtape_id?: string;
  embed_code?: string;
  seo_title?: string;
  seo_description?: string;
  tags?: string[];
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

// Create axios instance with defaults
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// API service methods
const apiService = {
  // Video endpoints
  async getVideos(
    page = 1,
    perPage = 12,
    categoryId?: number,
    search?: string,
    sortBy = 'newest'
  ): Promise<PaginatedResponse<Video>> {
    const params: any = { page, per_page: perPage, sort_by: sortBy };
    if (categoryId) params.category_id = categoryId;
    if (search) params.search = search;

    const response = await apiClient.get('/videos', { params });
    return response.data;
  },

  async getVideo(id: number): Promise<Video> {
    const response = await apiClient.get(`/videos/${id}`);
    return response.data;
  },

  async getRelatedVideos(id: number, limit = 6): Promise<Video[]> {
    const response = await apiClient.get(`/videos/${id}/related`, {
      params: { limit },
    });
    return response.data;
  },

  async likeVideo(id: number): Promise<{ success: boolean; likes: number }> {
    const response = await apiClient.post(`/videos/${id}/like`);
    return response.data;
  },

  async getTrendingVideos(limit = 8): Promise<Video[]> {
    const response = await apiClient.get('/videos/trending', {
      params: { limit },
    });
    return response.data;
  },

  async getNewestVideos(limit = 8): Promise<Video[]> {
    const response = await apiClient.get('/videos/newest', {
      params: { limit },
    });
    return response.data;
  },

  async getFeaturedVideos(limit = 5): Promise<Video[]> {
    const response = await apiClient.get('/videos/featured', {
      params: { limit },
    });
    return response.data;
  },

  // Category endpoints
  async getCategories(): Promise<Category[]> {
    const response = await apiClient.get('/categories');
    return response.data;
  },

  async getCategory(id: number): Promise<Category> {
    const response = await apiClient.get(`/categories/${id}`);
    return response.data;
  },

  async getCategoryBySlug(slug: string): Promise<Category> {
    const response = await apiClient.get(`/categories/slug/${slug}`);
    return response.data;
  },

  async getCategoryVideos(
    slug: string,
    page = 1,
    perPage = 12
  ): Promise<PaginatedResponse<Video>> {
    const response = await apiClient.get(`/categories/${slug}/videos`, {
      params: { page, per_page: perPage },
    });
    return response.data;
  },

  // Search endpoint
  async searchVideos(
    query: string,
    page = 1,
    perPage = 12
  ): Promise<PaginatedResponse<Video>> {
    const response = await apiClient.get('/search', {
      params: { q: query, page, per_page: perPage },
    });
    return response.data;
  },

  // Server-side fetching helpers
  // These are useful for getStaticProps/getServerSideProps
  fetchTrendingVideos: async (limit = 8): Promise<Video[]> => {
    try {
      const res = await fetch(`${API_BASE_URL}/videos/trending?limit=${limit}`);
      return await res.json();
    } catch (error) {
      console.error('Error fetching trending videos:', error);
      return [];
    }
  },

  fetchNewestVideos: async (limit = 8): Promise<Video[]> => {
    try {
      const res = await fetch(`${API_BASE_URL}/videos/newest?limit=${limit}`);
      return await res.json();
    } catch (error) {
      console.error('Error fetching newest videos:', error);
      return [];
    }
  },

  fetchFeaturedVideos: async (limit = 5): Promise<Video[]> => {
    try {
      const res = await fetch(`${API_BASE_URL}/videos/featured?limit=${limit}`);
      return await res.json();
    } catch (error) {
      console.error('Error fetching featured videos:', error);
      return [];
    }
  },

  fetchCategories: async (): Promise<Category[]> => {
    try {
      const res = await fetch(`${API_BASE_URL}/categories`);
      return await res.json();
    } catch (error) {
      console.error('Error fetching categories:', error);
      return [];
    }
  },

  fetchVideo: async (id: number): Promise<Video | null> => {
    try {
      const res = await fetch(`${API_BASE_URL}/videos/${id}`);
      if (!res.ok) return null;
      return await res.json();
    } catch (error) {
      console.error(`Error fetching video with id ${id}:`, error);
      return null;
    }
  },

  fetchRelatedVideos: async (id: number, limit = 6): Promise<Video[]> => {
    try {
      const res = await fetch(`${API_BASE_URL}/videos/${id}/related?limit=${limit}`);
      return await res.json();
    } catch (error) {
      console.error(`Error fetching related videos for id ${id}:`, error);
      return [];
    }
  },
};

export default apiService;