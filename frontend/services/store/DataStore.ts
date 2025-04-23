/**
 * VibeStream DataStore
 * Client-side data management and caching layer
 */
import apiService, { Video, Category, PaginatedResponse } from '../api';
import { formatDuration } from '../../utils/videoUtils';

// Additional types
interface VideoWithFormattedDuration extends Video {
  duration_formatted: string;
  is_premium?: boolean;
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
  private data: StoredData;
  
  constructor() {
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
      const categories = await apiService.fetchCategories();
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
      const response = await apiService.fetchNewestVideos(limit);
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
      const response = await apiService.fetchTrendingVideos(limit);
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
      const response = await apiService.fetchFeaturedVideos(limit);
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
      const video = await apiService.fetchVideo(id);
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
      // Use standard videos endpoint with category filter
      const response = await apiService.getVideos(page, perPage, categoryId);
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
      const response = await apiService.fetchRelatedVideos(videoId, limit);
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
      const response = await apiService.searchVideos(query, page, perPage);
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
      const result = await apiService.likeVideo(videoId);
      if (result && result.success) {
        // Update the cached video if it exists
        const videoIndex = this.data.videos.findIndex(v => v.id === videoId);
        if (videoIndex >= 0) {
          this.data.videos[videoIndex].likes = result.likes || this.data.videos[videoIndex].likes + 1;
        }
        return true;
      }
      return false;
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
      // await apiService.updateUserPreferences(preferences);
      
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