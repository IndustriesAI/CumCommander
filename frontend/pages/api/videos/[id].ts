import { NextApiRequest, NextApiResponse } from 'next';
import axios from 'axios';

export default async function handler(req: NextApiRequest, res: NextApiResponse) {
  const { id } = req.query;
  
  // Only allow GET and POST requests
  if (req.method !== 'GET' && req.method !== 'POST') {
    return res.status(405).json({ error: 'Method not allowed' });
  }
  
  try {
    if (req.method === 'GET') {
      // Get video details
      const response = await axios.get(`http://localhost:5000/api/videos/${id}`);
      return res.status(200).json(response.data);
    } else {
      // POST request for liking a video
      const response = await axios.post(`http://localhost:5000/api/videos/${id}/like`);
      return res.status(200).json(response.data);
    }
  } catch (error) {
    console.error(`Error with video ID ${id}:`, error);
    return res.status(500).json({ error: 'Failed to process video request' });
  }
}