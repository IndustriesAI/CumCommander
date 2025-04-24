/**
 * PoE AI Bot Integration - Node.js Relay Server
 * This server handles the communication with the Poe API and provides endpoints for 
 * bot chat, persona prompts, and premium subscriptions.
 */

const express = require('express');
const http = require('http');
const socketIo = require('socket.io');
const cors = require('cors');
const bodyParser = require('body-parser');
const { router: stripeRouter, users } = require('./stripe');
const { personas, getPersonaPrompts } = require('./personas');

// Initialize express app
const app = express();
const server = http.createServer(app);
const io = socketIo(server, {
  cors: {
    origin: '*',
    methods: ['GET', 'POST']
  }
});

// Middleware
app.use(cors());
app.use(bodyParser.json());
app.use(bodyParser.urlencoded({ extended: true }));

// Port
const PORT = process.env.NODE_PORT || 5001;

/**
 * Socket.io connection
 * Handles real-time response streaming
 */
io.on('connection', (socket) => {
  console.log('New client connected:', socket.id);
  
  socket.on('disconnect', () => {
    console.log('Client disconnected:', socket.id);
  });
});

/**
 * Mock function to simulate API response streaming
 * In a real implementation, this would connect to Poe's API
 */
const streamMockResponse = (socket, responseData) => {
  const { message, persona } = responseData;
  const words = message.split(' ');
  let currentIndex = 0;
  
  // Stream each word with a delay
  const interval = setInterval(() => {
    if (currentIndex < words.length) {
      socket.emit('response_chunk', {
        chunk: words[currentIndex] + ' ',
        done: false
      });
      currentIndex++;
    } else {
      socket.emit('response_chunk', {
        chunk: '',
        done: true
      });
      clearInterval(interval);
    }
  }, 100);
};

/**
 * Chat with Poe AI
 * Handles chat requests and streams responses
 */
app.post('/api/poe-chat', async (req, res) => {
  try {
    const { prompt, persona = 'assistant', userId, socketId } = req.body;
    
    if (!prompt) {
      return res.status(400).json({
        success: false,
        message: 'Prompt is required'
      });
    }
    
    // Check if this is a premium-only persona and the user has access
    const personaConfig = personas[persona];
    if (personaConfig && personaConfig.premium) {
      const isPremium = userId ? users[userId]?.premium : false;
      if (!isPremium) {
        return res.status(403).json({
          success: false,
          message: 'This persona requires a premium subscription'
        });
      }
    }
    
    // For streaming responses, we'll use socket.io if a socketId is provided
    if (socketId) {
      const socket = io.sockets.sockets.get(socketId);
      if (socket) {
        // Get a mock response
        const responseText = getMockResponse(prompt, persona);
        
        // Stream the response
        streamMockResponse(socket, {
          message: responseText,
          persona
        });
      }
    }
    
    // For non-streaming responses, return immediately
    const responseText = getMockResponse(prompt, persona);
    
    res.json({
      success: true,
      response: responseText,
      persona
    });
  } catch (error) {
    console.error('Error in poe-chat endpoint:', error);
    res.status(500).json({
      success: false,
      message: 'Internal server error',
      error: error.message
    });
  }
});

/**
 * Get suggested prompts for a persona
 */
app.get('/api/poe/prompts/:persona', (req, res) => {
  try {
    const { persona } = req.params;
    const prompts = getPersonaPrompts(persona);
    
    res.json({
      success: true,
      prompts
    });
  } catch (error) {
    console.error('Error in prompts endpoint:', error);
    res.status(500).json({
      success: false,
      message: 'Internal server error',
      error: error.message
    });
  }
});

/**
 * Generate a mock response based on the persona
 * In a real implementation, this would call the Poe API
 */
function getMockResponse(prompt, persona = 'assistant') {
  const personaConfig = personas[persona] || personas.assistant;
  
  // Generic responses for any persona
  const genericResponses = [
    "I'm processing your request. Could you provide more details?",
    "That's an interesting question! Let me think about that...",
    "I understand your question, but I'd need more context to give a helpful answer.",
    "Thanks for reaching out! Could you clarify what exactly you're looking for?",
    "I'm here to help with that. Could you be more specific about what you need?"
  ];
  
  // Simple keyword-based response system
  const lowerPrompt = prompt.toLowerCase();
  
  // Check for greetings
  if (/^(hi|hello|hey|greetings)/i.test(lowerPrompt)) {
    return `${personaConfig.greeting} How can I assist you today?`;
  }
  
  // Check for questions about capabilities
  if (/what can you do|help me with|your capabilities/i.test(lowerPrompt)) {
    return personaConfig.capabilities;
  }
  
  // Check for persona-specific keywords
  for (const keyword of Object.keys(personaConfig.responses)) {
    if (lowerPrompt.includes(keyword)) {
      return personaConfig.responses[keyword];
    }
  }
  
  // Default to a random generic response
  return genericResponses[Math.floor(Math.random() * genericResponses.length)];
}

// Use Stripe router for payment endpoints
app.use('/api/payment', stripeRouter);

// Health check endpoint
app.get('/health', (req, res) => {
  res.json({
    status: 'ok',
    timestamp: new Date().toISOString()
  });
});

// Start the server
server.listen(PORT, '0.0.0.0', () => {
  console.log(`PoE Relay server running on port ${PORT}`);
});

module.exports = app;