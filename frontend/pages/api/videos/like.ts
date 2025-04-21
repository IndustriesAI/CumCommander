import { NextApiRequest, NextApiResponse } from 'next';
import axios from 'axios';

export default async function handler(req: NextApiRequest, res: NextApiResponse) {
  // Only allow POST requests
  if (req.method !== 'POST') {
    return res.status(405).json({ error: 'Method not allowed' });
  }
  
  const { videoId } = req.body;
  
  if (!videoId) {
    return res.status(400).json({ error: 'Video ID is required' });
  }
  
  try {
    // Post like to the Flask backend
    const response = await axios.post(`http://localhost:5000/api/videos/${videoId}/like`);
    return res.status(200).json(response.data);
  } catch (error) {
    console.error('Error liking video:', error);
    return res.status(500).json({ error: 'Failed to like video' });
  }
}