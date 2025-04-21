import axios from 'axios';

// API client configuration
const apiClient = axios.create({
  baseURL: '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Error handling interceptor
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    // Log errors to console in development
    console.error('API Error:', error.response || error);
    return Promise.reject(error);
  }
);

// Type definitions
export interface Category {
  id: number;
  name: string;
  slug: string;
  description?: string;
}

export interface Video {
  id: number;
  title: string;
  duration: number;
  thumbnail_url: string;
  streamtape_url?: string;
  embed_code?: string;
  views: number;
  likes: number;
  created_at: string;
  category?: Category;
  tags?: string[];
  is_featured?: boolean;
  is_trending?: boolean;
}

export interface PaginatedResponse<T> {
  items: T[];
  page: number;
  per_page: number;
  total: number;
  total_pages: number;
}

export interface SearchQuery {
  q?: string;
  category_id?: number;
  page?: number;
  per_page?: number;
  sort_by?: 'newest' | 'popular' | 'trending';
}

// Videos API
export const videosApi = {
  // Get a list of videos with optional filters
  async getVideos(params?: SearchQuery): Promise<PaginatedResponse<Video>> {
    const response = await apiClient.get('/videos', { params });
    return response.data;
  },

  // Get featured videos for the homepage
  async getFeaturedVideos(): Promise<Video[]> {
    const response = await apiClient.get('/videos/featured');
    return response.data;
  },

  // Get trending videos
  async getTrendingVideos(page = 1, per_page = 20): Promise<PaginatedResponse<Video>> {
    const response = await apiClient.get('/videos/trending', {
      params: { page, per_page },
    });
    return response.data;
  },

  // Get newest videos
  async getNewestVideos(page = 1, per_page = 20): Promise<PaginatedResponse<Video>> {
    const response = await apiClient.get('/videos/newest', {
      params: { page, per_page },
    });
    return response.data;
  },

  // Get a specific video by ID
  async getVideo(id: number | string): Promise<Video> {
    const response = await apiClient.get(`/videos/${id}`);
    return response.data;
  },

  // Like a video
  async likeVideo(id: number | string): Promise<{ success: boolean; likes: number }> {
    const response = await apiClient.post(`/videos/${id}/like`);
    return response.data;
  },

  // Search videos
  async searchVideos(query: string, page = 1, per_page = 20): Promise<PaginatedResponse<Video>> {
    const response = await apiClient.get('/search', {
      params: { q: query, page, per_page },
    });
    return response.data;
  },
};

// Categories API
export const categoriesApi = {
  // Get all categories
  async getCategories(): Promise<Category[]> {
    const response = await apiClient.get('/categories');
    return response.data;
  },

  // Get a specific category by slug
  async getCategory(slug: string): Promise<Category> {
    const response = await apiClient.get(`/categories/${slug}`);
    return response.data;
  },

  // Get videos for a specific category
  async getCategoryVideos(
    slug: string,
    page = 1,
    per_page = 20
  ): Promise<PaginatedResponse<Video>> {
    const response = await apiClient.get(`/categories/${slug}/videos`, {
      params: { page, per_page },
    });
    return response.data;
  },
};

// Auth API (placeholder for future implementation)
export const authApi = {
  async login(username: string, password: string): Promise<{ success: boolean; token?: string }> {
    const response = await apiClient.post('/auth/login', { username, password });
    return response.data;
  },

  async register(
    username: string,
    email: string,
    password: string
  ): Promise<{ success: boolean; message?: string }> {
    const response = await apiClient.post('/auth/register', { username, email, password });
    return response.data;
  },
};

// Default export for convenience
export default {
  videos: videosApi,
  categories: categoriesApi,
  auth: authApi,
};