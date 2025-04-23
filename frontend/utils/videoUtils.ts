/**
 * Utility functions for video formatting and manipulation
 */

/**
 * Format duration in seconds to MM:SS format
 * @param seconds Duration in seconds
 * @returns Formatted duration string
 */
export const formatDuration = (seconds: number): string => {
  if (isNaN(seconds) || seconds < 0) return '0:00';
  
  const minutes = Math.floor(seconds / 60);
  const remainingSeconds = Math.floor(seconds % 60);
  return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
};

/**
 * Format view count with K/M suffix for large numbers
 * @param views Number of views
 * @returns Formatted view count string
 */
export const formatViews = (views: number): string => {
  if (isNaN(views) || views < 0) return '0 views';
  
  if (views >= 1000000) {
    return `${(views / 1000000).toFixed(1)}M views`;
  } else if (views >= 1000) {
    return `${(views / 1000).toFixed(1)}K views`;
  } else {
    return `${views} views`;
  }
};

/**
 * Format a date to a readable format
 * @param dateString Date string to format
 * @returns Formatted date string
 */
export const formatDate = (dateString: string): string => {
  try {
    const date = new Date(dateString);
    if (isNaN(date.getTime())) return '';
    
    return new Intl.DateTimeFormat('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    }).format(date);
  } catch (error) {
    console.error('Error formatting date:', error);
    return '';
  }
};

/**
 * Format a date to a relative time (e.g., "2 days ago")
 * @param dateString Date string to format
 * @returns Relative time string
 */
export const formatRelativeTime = (dateString: string): string => {
  try {
    const date = new Date(dateString);
    if (isNaN(date.getTime())) return '';
    
    const now = new Date();
    const diffTime = Math.abs(now.getTime() - date.getTime());
    const diffDays = Math.floor(diffTime / (1000 * 60 * 60 * 24));
    
    if (diffDays === 0) {
      const diffHours = Math.floor(diffTime / (1000 * 60 * 60));
      if (diffHours === 0) {
        const diffMinutes = Math.floor(diffTime / (1000 * 60));
        if (diffMinutes === 0) {
          return 'just now';
        }
        return `${diffMinutes} minute${diffMinutes > 1 ? 's' : ''} ago`;
      }
      return `${diffHours} hour${diffHours > 1 ? 's' : ''} ago`;
    } else if (diffDays < 7) {
      return `${diffDays} day${diffDays > 1 ? 's' : ''} ago`;
    } else if (diffDays < 30) {
      const diffWeeks = Math.floor(diffDays / 7);
      return `${diffWeeks} week${diffWeeks > 1 ? 's' : ''} ago`;
    } else if (diffDays < 365) {
      const diffMonths = Math.floor(diffDays / 30);
      return `${diffMonths} month${diffMonths > 1 ? 's' : ''} ago`;
    } else {
      const diffYears = Math.floor(diffDays / 365);
      return `${diffYears} year${diffYears > 1 ? 's' : ''} ago`;
    }
  } catch (error) {
    console.error('Error formatting relative time:', error);
    return '';
  }
};

/**
 * Get a category name by ID from a list of categories
 * @param categoryId Category ID to find
 * @param categories Array of categories to search
 * @returns Category name or empty string if not found
 */
export const getCategoryName = (
  categoryId: number,
  categories: { id: number; name: string }[]
): string => {
  const category = categories.find(cat => cat.id === categoryId);
  return category ? category.name : '';
};

/**
 * Generate StreamTape embed code from a file ID
 * @param fileId StreamTape file ID
 * @returns HTML string for embedding StreamTape player
 */
export const generateStreamtapeEmbed = (fileId: string): string => {
  const embedUrl = `https://streamtape.com/e/${fileId}`;
  return `<iframe src="${embedUrl}" width="100%" height="100%" allowfullscreen allowtransparency allow="autoplay" scrolling="no" frameborder="0"></iframe>`;
};

/**
 * Get a video embed HTML from various sources
 * @param video Video object with embed details
 * @returns HTML string for embedding
 */
export const getVideoEmbed = (video: any): string => {
  if (video.embed_code) {
    return video.embed_code;
  }
  
  if (video.streamtape_url) {
    return `<iframe src="${video.streamtape_url}" width="100%" height="100%" style="border:none;" allowfullscreen allowtransparency allow="autoplay" scrolling="no" frameborder="0"></iframe>`;
  }
  
  if (video.streamtape_id) {
    return generateStreamtapeEmbed(video.streamtape_id);
  }
  
  if (video.source_platform === 'youtube' && video.source_id) {
    return `<iframe width="100%" height="100%" src="https://www.youtube.com/embed/${video.source_id}" frameborder="0" allowfullscreen></iframe>`;
  }
  
  return '';
};

/**
 * Check if a video can be played
 * @param video Video object to check
 * @returns Boolean indicating if video is playable
 */
export const isPlayable = (video: any): boolean => {
  return !!(
    video.streamtape_url || 
    video.streamtape_id ||
    video.embed_code || 
    (video.source_platform === 'youtube' && video.source_id)
  );
};

/**
 * Truncate text to a maximum length with ellipsis
 * @param text Text to truncate
 * @param maxLength Maximum length before truncation
 * @returns Truncated text
 */
export const truncateText = (text: string, maxLength: number): string => {
  if (!text || text.length <= maxLength) return text;
  return text.substring(0, maxLength) + '...';
};