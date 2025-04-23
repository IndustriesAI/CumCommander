/**
 * VibeStream DataStore
 * Client-side data management and caching layer
 */
import { ApiService } from '../api';
import { formatDuration } from '../../utils/videoUtils';

// Types
interface Video {
  id: number;
  title: string;
  duration: number;
  duration_formatted: string;
  thumbnail_url: string;
  category_id: number;
  views: number;
  likes: number;
  is_featured: boolean;
  is_trending: boolean;
  is_premium?: boolean;
  created_at: string;
  tags: string[];
  embed_code?: string;
  streamtape_url?: string;
  streamtape_id?: string;
  source_platform?: string;
  source_id?: string;
}

interface Category {
  id: number;
  name: string;
  slug: string;
  description?: string;
  is_active: boolean;
}

interface User {
  id: number;
  username: string;
  email: string;
  is_active: boolean;
  is_admin: boolean;
  preferences?: Record<string, any>;
  watched?: number[];
  favorites?: number[];
}

interface StoredData {
  categories: Category[];
  videos: Video[];
  users: User[];
}

export class DataStore {
  private apiService: ApiService;
  private data: StoredData;
  
  constructor() {
    this.apiService = new ApiService();
    this.data = {
      categories: [],
      videos: [],
      users: []
    };
    
    // Initialize from localStorage if available
    this.initializeFromStorage();
  }
  
  private initializeFromStorage(): void {
    try {
      const storedData = localStorage.getItem('vibeStreamData');
      if (storedData) {
        const parsedData = JSON.parse(storedData) as Partial<StoredData>;
        // Only load user data from localStorage, not videos/categories
        if (parsedData.users) {
          this.data.users = parsedData.users;
        }
      }
    } catch (error) {
      console.log("Could not load data from localStorage:", error);
    }
  }
  
  private saveData(): void {
    try {
      localStorage.setItem('vibeStreamData', JSON.stringify({
        // Only save user data to localStorage
        users: this.data.users
      }));
    } catch (error) {
      console.log("Could not save data to localStorage:", error);
    }
  }
  
  /**
   * Load categories from API with caching
   */
  async getCategories(): Promise<Category[]> {
    if (this.data.categories.length > 0) {
      return this.data.categories;
    }
    
    try {
      const categories = await this.apiService.getCategories();
      if (categories && categories.length > 0) {
        this.data.categories = categories;
      }
      return this.data.categories;
    } catch (error) {
      console.error("Error fetching categories:", error);
      return [];
    }
  }
  
  /**
   * Get newest videos from API
   */
  async getNewestVideos(limit = 8): Promise<Video[]> {
    try {
      const response = await this.apiService.getNewest(limit);
      if (!response) {
        return [];
      }
      
      // Cache the videos
      this.cacheVideos(response);
      
      return response;
    } catch (error) {
      console.error("Error fetching newest videos:", error);
      return [];
    }
  }
  
  /**
   * Get trending videos from API
   */
  async getTrendingVideos(limit = 8): Promise<Video[]> {
    try {
      const response = await this.apiService.getTrending(limit);
      if (!response) {
        return [];
      }
      
      // Cache the videos
      this.cacheVideos(response);
      
      return response;
    } catch (error) {
      console.error("Error fetching trending videos:", error);
      return [];
    }
  }
  
  /**
   * Get featured videos from API
   */
  async getFeaturedVideos(limit = 5): Promise<Video[]> {
    try {
      const response = await this.apiService.getFeatured(limit);
      if (!response) {
        return [];
      }
      
      // Cache the videos
      this.cacheVideos(response);
      
      return response;
    } catch (error) {
      console.error("Error fetching featured videos:", error);
      return [];
    }
  }
  
  /**
   * Get video details from API with caching
   */
  async getVideo(id: number): Promise<Video | null> {
    // Check cache first
    const cachedVideo = this.data.videos.find(v => v.id === id);
    if (cachedVideo) {
      return cachedVideo;
    }
    
    try {
      const video = await this.apiService.getVideo(id);
      if (video) {
        this.cacheVideos([video]);
        return video;
      }
      return null;
    } catch (error) {
      console.error(`Error fetching video ${id}:`, error);
      return null;
    }
  }
  
  /**
   * Get videos by category from API
   */
  async getVideosByCategory(categoryId: number, page = 1, perPage = 12): Promise<{videos: Video[], total: number, totalPages: number}> {
    try {
      const response = await this.apiService.getVideos(page, perPage, categoryId);
      if (!response) {
        return {videos: [], total: 0, totalPages: 0};
      }
      
      // Cache the videos
      this.cacheVideos(response.items);
      
      return {
        videos: response.items,
        total: response.total,
        totalPages: response.total_pages
      };
    } catch (error) {
      console.error(`Error fetching videos for category ${categoryId}:`, error);
      return {videos: [], total: 0, totalPages: 0};
    }
  }
  
  /**
   * Get related videos from API
   */
  async getRelatedVideos(videoId: number, limit = 6): Promise<Video[]> {
    try {
      const response = await this.apiService.getRelatedVideos(videoId, limit);
      if (!response) {
        return [];
      }
      
      // Cache the videos
      this.cacheVideos(response);
      
      return response;
    } catch (error) {
      console.error(`Error fetching related videos for ${videoId}:`, error);
      return [];
    }
  }
  
  /**
   * Search videos from API
   */
  async searchVideos(query: string, page = 1, perPage = 12): Promise<{videos: Video[], total: number, totalPages: number}> {
    try {
      const response = await this.apiService.searchVideos(query, page, perPage);
      if (!response) {
        return {videos: [], total: 0, totalPages: 0};
      }
      
      // Cache the videos
      this.cacheVideos(response.items);
      
      return {
        videos: response.items,
        total: response.total,
        totalPages: response.total_pages
      };
    } catch (error) {
      console.error(`Error searching videos for "${query}":`, error);
      return {videos: [], total: 0, totalPages: 0};
    }
  }
  
  /**
   * Like a video (requires authentication)
   */
  async likeVideo(videoId: number): Promise<boolean> {
    try {
      const success = await this.apiService.likeVideo(videoId);
      if (success) {
        // Update the cached video if it exists
        const videoIndex = this.data.videos.findIndex(v => v.id === videoId);
        if (videoIndex >= 0) {
          this.data.videos[videoIndex].likes++;
        }
      }
      return success;
    } catch (error) {
      console.error(`Error liking video ${videoId}:`, error);
      return false;
    }
  }
  
  /**
   * Update user preferences (requires authentication)
   */
  async updateUserPreferences(preferences: Record<string, any>): Promise<boolean> {
    // This would connect to an actual API endpoint in production
    try {
      // Simulate API call
      // await this.apiService.updateUserPreferences(preferences);
      
      // Update local storage
      if (this.data.users.length > 0) {
        this.data.users[0].preferences = {
          ...(this.data.users[0].preferences || {}),
          ...preferences
        };
        this.saveData();
      }
      
      return true;
    } catch (error) {
      console.error("Error updating user preferences:", error);
      return false;
    }
  }
  
  /**
   * Cache videos for better performance
   */
  private cacheVideos(videos: Video[]): void {
    videos.forEach(video => {
      const existingIndex = this.data.videos.findIndex(v => v.id === video.id);
      if (existingIndex >= 0) {
        this.data.videos[existingIndex] = { ...this.data.videos[existingIndex], ...video };
      } else {
        this.data.videos.push(video);
      }
    });
  }
}

// Singleton instance
let dataStoreInstance: DataStore | null = null;

export const getDataStore = (): DataStore => {
  if (!dataStoreInstance) {
    dataStoreInstance = new DataStore();
  }
  return dataStoreInstance;
};