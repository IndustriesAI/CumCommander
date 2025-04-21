import { NextApiRequest, NextApiResponse } from 'next';
import axios from 'axios';

export default async function handler(req: NextApiRequest, res: NextApiResponse) {
  // Only allow GET requests
  if (req.method !== 'GET') {
    return res.status(405).json({ error: 'Method not allowed' });
  }
  
  const { q, page, per_page } = req.query;
  
  if (!q) {
    return res.status(400).json({ error: 'Search query is required' });
  }
  
  try {
    // Forward query parameters to the Flask backend
    const response = await axios.get('http://localhost:5000/api/search', {
      params: {
        q,
        page: page || 1,
        per_page: per_page || 20
      }
    });
    
    return res.status(200).json(response.data);
  } catch (error) {
    console.error('Error searching videos:', error);
    return res.status(500).json({ error: 'Failed to search videos' });
  }
}