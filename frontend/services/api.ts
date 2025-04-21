/**
 * VibeStream API Service
 */
import axios from 'axios';

// Define API response types
export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  per_page: number;
  total_pages: number;
}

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
  description: string;
  is_active: boolean;
}

// API service class
class ApiService {
  /**
   * Get videos with pagination, filtering and sorting
   */
  async getVideos(
    page = 1,
    per_page = 12,
    category_id?: number,
    search?: string,
    sort_by = 'newest'
  ): Promise<PaginatedResponse<Video>> {
    try {
      // Build query parameters
      const params: any = { page, per_page };
      if (category_id) params.category_id = category_id;
      if (search) params.search = search;
      if (sort_by) params.sort_by = sort_by;
      
      // Make API request
      const response = await axios.get('/api/videos', { params });
      return response.data.data as PaginatedResponse<Video>;
    } catch (error) {
      console.error('Error fetching videos:', error);
      throw error;
    }
  }

  /**
   * Get trending videos
   */
  async getTrendingVideos(limit = 8): Promise<Video[]> {
    try {
      const response = await axios.get('/api/videos/trending', { params: { limit } });
      return response.data.data as Video[];
    } catch (error) {
      console.error('Error fetching trending videos:', error);
      throw error;
    }
  }

  /**
   * Get featured videos
   */
  async getFeaturedVideos(limit = 5): Promise<Video[]> {
    try {
      const response = await axios.get('/api/videos/featured', { params: { limit } });
      return response.data.data as Video[];
    } catch (error) {
      console.error('Error fetching featured videos:', error);
      throw error;
    }
  }

  /**
   * Get video details by ID
   */
  async getVideo(id: number): Promise<VideoDetail> {
    try {
      const response = await axios.get(`/api/videos/${id}`);
      return response.data.data as VideoDetail;
    } catch (error) {
      console.error(`Error fetching video ${id}:`, error);
      throw error;
    }
  }

  /**
   * Get related videos by ID
   */
  async getRelatedVideos(id: number, limit = 6): Promise<Video[]> {
    try {
      const response = await axios.get(`/api/videos/${id}/related`, { params: { limit } });
      return response.data.data as Video[];
    } catch (error) {
      console.error(`Error fetching related videos for ${id}:`, error);
      throw error;
    }
  }

  /**
   * Get all categories
   */
  async getCategories(): Promise<Category[]> {
    try {
      const response = await axios.get('/api/categories');
      return response.data.data as Category[];
    } catch (error) {
      console.error('Error fetching categories:', error);
      throw error;
    }
  }

  /**
   * Get category by slug
   */
  async getCategory(slug: string): Promise<Category> {
    try {
      const response = await axios.get(`/api/categories/${slug}`);
      return response.data.data as Category;
    } catch (error) {
      console.error(`Error fetching category ${slug}:`, error);
      throw error;
    }
  }

  /**
   * Get videos in category
   */
  async getCategoryVideos(
    slug: string,
    page = 1,
    per_page = 12
  ): Promise<{ category: Category; data: PaginatedResponse<Video> }> {
    try {
      const response = await axios.get(`/api/categories/${slug}/videos`, {
        params: { page, per_page }
      });
      return {
        category: response.data.category as Category,
        data: response.data.data as PaginatedResponse<Video>
      };
    } catch (error) {
      console.error(`Error fetching videos for category ${slug}:`, error);
      throw error;
    }
  }

  /**
   * Like a video
   */
  async likeVideo(videoId: number): Promise<{ likes: number }> {
    try {
      const response = await axios.post(`/api/videos/${videoId}/like`);
      return { likes: response.data.likes };
    } catch (error) {
      console.error(`Error liking video ${videoId}:`, error);
      throw error;
    }
  }
}

// Export singleton instance
export const apiService = new ApiService();

export default apiService;