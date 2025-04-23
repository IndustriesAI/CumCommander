/**
 * StreamTape API Utility Functions
 * Functions for interacting with the StreamTape API
 */
import axios from 'axios';

// Constants
const STREAMTAPE_BASE_URL = 'https://api.streamtape.com';
const LOGIN = process.env.NEXT_PUBLIC_STREAMTAPE_LOGIN || '';
const KEY = process.env.NEXT_PUBLIC_STREAMTAPE_KEY || '';

// Types
interface StreamTapeFile {
  id: string;
  name: string;
  size: number;
  url: string;
  linked: number;
  created: number;
}

interface StreamTapeResponse {
  status: number;
  msg: string;
  result: any;
}

/**
 * Get files from StreamTape account
 * @param folder Folder to get files from (optional)
 * @returns Promise with list of files
 */
export const getFiles = async (folder = ''): Promise<StreamTapeFile[]> => {
  if (!LOGIN || !KEY) {
    console.error('StreamTape API credentials not set');
    return [];
  }

  try {
    const response = await axios.get(`${STREAMTAPE_BASE_URL}/file/listfolder`, {
      params: {
        login: LOGIN,
        key: KEY,
        folder
      }
    });

    const data: StreamTapeResponse = response.data;
    if (data.status === 200 && data.result && data.result.files) {
      return data.result.files;
    } else {
      console.error('Error fetching StreamTape files:', data.msg);
      return [];
    }
  } catch (error) {
    console.error('Error fetching StreamTape files:', error);
    return [];
  }
};

/**
 * Get a single file by ID
 * @param fileId StreamTape file ID
 * @returns Promise with file info or null
 */
export const getFile = async (fileId: string): Promise<StreamTapeFile | null> => {
  if (!LOGIN || !KEY) {
    console.error('StreamTape API credentials not set');
    return null;
  }

  try {
    const response = await axios.get(`${STREAMTAPE_BASE_URL}/file/info`, {
      params: {
        login: LOGIN,
        key: KEY,
        file: fileId
      }
    });

    const data: StreamTapeResponse = response.data;
    if (data.status === 200 && data.result) {
      return data.result;
    } else {
      console.error('Error fetching StreamTape file:', data.msg);
      return null;
    }
  } catch (error) {
    console.error('Error fetching StreamTape file:', error);
    return null;
  }
};

/**
 * Delete a file from StreamTape
 * @param fileId StreamTape file ID
 * @returns Promise with success status
 */
export const deleteFile = async (fileId: string): Promise<boolean> => {
  if (!LOGIN || !KEY) {
    console.error('StreamTape API credentials not set');
    return false;
  }

  try {
    const response = await axios.get(`${STREAMTAPE_BASE_URL}/file/remove`, {
      params: {
        login: LOGIN,
        key: KEY,
        file: fileId
      }
    });

    const data: StreamTapeResponse = response.data;
    return data.status === 200;
  } catch (error) {
    console.error('Error deleting StreamTape file:', error);
    return false;
  }
};

/**
 * Generate a direct/embed link for a file
 * @param fileId StreamTape file ID
 * @returns Promise with embed URL or null
 */
export const getEmbedLink = async (fileId: string): Promise<string | null> => {
  if (!LOGIN || !KEY) {
    console.error('StreamTape API credentials not set');
    return null;
  }

  try {
    const response = await axios.get(`${STREAMTAPE_BASE_URL}/file/dlticket`, {
      params: {
        login: LOGIN,
        key: KEY,
        file: fileId
      }
    });

    const ticketData: StreamTapeResponse = response.data;
    if (ticketData.status === 200 && ticketData.result && ticketData.result.ticket) {
      // Need to wait before getting the download link
      await new Promise(resolve => setTimeout(resolve, ticketData.result.wait_time * 1000));

      const dlResponse = await axios.get(`${STREAMTAPE_BASE_URL}/file/dl`, {
        params: {
          file: fileId,
          ticket: ticketData.result.ticket
        }
      });

      const dlData: StreamTapeResponse = dlResponse.data;
      if (dlData.status === 200 && dlData.result && dlData.result.url) {
        return dlData.result.url;
      }
    }

    console.error('Error generating StreamTape embed link:', ticketData.msg);
    return null;
  } catch (error) {
    console.error('Error generating StreamTape embed link:', error);
    return null;
  }
};

/**
 * Get the public embed URL for a file (without API call)
 * @param fileId StreamTape file ID
 * @returns Embed URL
 */
export const getPublicEmbedUrl = (fileId: string): string => {
  return `https://streamtape.com/e/${fileId}`;
};

/**
 * Get the video URL for a file (without API call)
 * @param fileId StreamTape file ID
 * @returns Video URL
 */
export const getPublicVideoUrl = (fileId: string): string => {
  return `https://streamtape.com/v/${fileId}`;
};