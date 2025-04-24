import React, { useState, useEffect, useRef } from 'react';
import './App.css';
import io from 'socket.io-client';

// Define available personas for the dropdown
const PERSONAS = [
  { id: 'dirtyTalkGPT', name: 'DirtyTalkGPT', description: 'Flirtatious, suggestive, romantic AI companion' },
  { id: 'subDomBot', name: 'SubDomBot', description: 'Dominant or submissive roleplay specialist' },
  { id: 'aiGirlfriend', name: 'AI Girlfriend', description: 'Caring, attentive virtual girlfriend' },
  { id: 'cumCommanderPro', name: 'CumCommander Pro', description: 'Aggressive, kinky, AI domme persona (Premium)' },
];

// Mock user data - in a real app, this would come from authentication
const CURRENT_USER = {
  id: 'user2', // Non-premium user
  premium: false
};

// Socket.io connection for streaming responses
const SOCKET_URL = process.env.SOCKET_URL || 'http://localhost:5000';

function App() {
  // State variables
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [selectedPersona, setSelectedPersona] = useState('dirtyTalkGPT');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [suggestedPrompts, setSuggestedPrompts] = useState([]);
  const [showPrompts, setShowPrompts] = useState(false);
  const [useStreaming, setUseStreaming] = useState(true);
  const [streamingText, setStreamingText] = useState('');
  const [isStreaming, setIsStreaming] = useState(false);
  
  // Refs
  const messagesEndRef = useRef(null);
  const socketRef = useRef(null);
  
  // Initialize socket connection
  useEffect(() => {
    // Connect to socket.io server
    socketRef.current = io(SOCKET_URL);
    
    // Set up event listeners
    socketRef.current.on('connect', () => {
      console.log('Socket connected');
    });
    
    socketRef.current.on('disconnect', () => {
      console.log('Socket disconnected');
    });
    
    socketRef.current.on('stream-start', (data) => {
      console.log('Stream started:', data);
      setIsStreaming(true);
      setStreamingText('');
      
      // Add empty message that will be filled with streaming content
      setMessages(prev => [
        ...prev, 
        { 
          sender: 'bot', 
          text: '', 
          timestamp: new Date().toISOString(),
          streaming: true 
        }
      ]);
    });
    
    socketRef.current.on('stream-token', (data) => {
      setStreamingText(prev => prev + data.token);
      
      // If this is the last token, mark streaming as complete
      if (data.isLast) {
        setIsStreaming(false);
        
        // Update the message with the completed text
        setMessages(prev => {
          const updatedMessages = [...prev];
          const lastMessage = updatedMessages[updatedMessages.length - 1];
          
          if (lastMessage.streaming) {
            updatedMessages[updatedMessages.length - 1] = {
              ...lastMessage,
              text: streamingText + data.token,
              streaming: false
            };
          }
          
          return updatedMessages;
        });
      }
    });
    
    socketRef.current.on('stream-error', (data) => {
      console.error('Stream error:', data);
      setError(data.message);
      setIsStreaming(false);
      setIsLoading(false);
      
      if (data.requiresPremium) {
        // Show premium upgrade prompt
        setError('Unlock Premium to use this exclusive bot');
      }
    });
    
    // Clean up on unmount
    return () => {
      if (socketRef.current) {
        socketRef.current.disconnect();
      }
    };
  }, []);
  
  // Update streaming message in real-time
  useEffect(() => {
    if (isStreaming) {
      setMessages(prev => {
        const updatedMessages = [...prev];
        const lastMessage = updatedMessages[updatedMessages.length - 1];
        
        if (lastMessage.streaming) {
          updatedMessages[updatedMessages.length - 1] = {
            ...lastMessage,
            text: streamingText
          };
        }
        
        return updatedMessages;
      });
    }
  }, [streamingText, isStreaming]);
  
  // Fetch suggested prompts when persona changes
  useEffect(() => {
    const fetchPrompts = async () => {
      try {
        const response = await fetch(`/api/poe/prompts/${selectedPersona}`);
        const data = await response.json();
        
        if (data.success) {
          setSuggestedPrompts(data.prompts || []);
        }
      } catch (err) {
        console.error('Error fetching prompts:', err);
      }
    };
    
    fetchPrompts();
  }, [selectedPersona]);
  
  // Scroll to bottom of messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, streamingText]);
  
  // Handle form submission - with streaming option
  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!input.trim()) return;
    
    // Add user message to chat
    const userMessage = { sender: 'user', text: input, timestamp: new Date().toISOString() };
    setMessages(prev => [...prev, userMessage]);
    
    // Save the prompt for streaming
    const currentPrompt = input;
    
    // Clear input field
    setInput('');
    
    // Set loading state
    setIsLoading(true);
    setError(null);
    
    try {
      if (useStreaming) {
        // Use socket.io for streaming response
        socketRef.current.emit('request-stream', {
          prompt: currentPrompt,
          persona: selectedPersona,
          userId: CURRENT_USER.id
        });
      } else {
        // Use regular fetch for non-streaming response
        const response = await fetch('/api/poe-chat', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            prompt: currentPrompt,
            persona: selectedPersona,
            userId: CURRENT_USER.id,
            streaming: false
          }),
        });
        
        const data = await response.json();
        
        // Check for premium-only error
        if (!data.success && data.requiresPremium) {
          setError('Unlock Premium to use this exclusive bot');
        } else if (!data.success) {
          setError(data.message || 'Error getting response');
        } else {
          // Add bot message to chat
          const botMessage = { sender: 'bot', text: data.message, timestamp: new Date().toISOString() };
          setMessages(prev => [...prev, botMessage]);
        }
        
        setIsLoading(false);
      }
    } catch (err) {
      console.error('Error sending message:', err);
      setError('Failed to connect to the server');
      setIsLoading(false);
    }
  };
  
  // Handle persona change
  const handlePersonaChange = (e) => {
    setSelectedPersona(e.target.value);
    setError(null);
  };
  
  // Apply a suggested prompt
  const applyPrompt = (prompt) => {
    setInput(prompt);
    setShowPrompts(false);
  };
  
  // Toggle streaming mode
  const toggleStreaming = () => {
    setUseStreaming(!useStreaming);
  };
  
  // Handle premium upgrade
  const handleUpgrade = async () => {
    try {
      const response = await fetch('/api/payment/create-checkout-session', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          userId: CURRENT_USER.id,
          planId: 'premium_monthly'
        }),
      });
      
      const data = await response.json();
      
      if (data.success) {
        // In a real app, this would redirect to Stripe checkout
        alert('Redirecting to payment page...');
        console.log('Checkout URL:', data.url);
      } else {
        alert('Error creating checkout session: ' + data.error);
      }
    } catch (err) {
      console.error('Error starting checkout:', err);
      alert('Failed to start checkout process');
    }
  };
  
  return (
    <div className="app-container">
      <header className="app-header">
        <h1>PoE AI Chat Interface</h1>
        <div className="persona-selector">
          <label htmlFor="persona-select">Choose a Persona:</label>
          <select 
            id="persona-select" 
            value={selectedPersona} 
            onChange={handlePersonaChange}
            className="persona-dropdown"
          >
            {PERSONAS.map(persona => (
              <option key={persona.id} value={persona.id}>
                {persona.name} {persona.id === 'cumCommanderPro' && !CURRENT_USER.premium ? '(Premium)' : ''}
              </option>
            ))}
          </select>
          <div className="persona-description">
            {PERSONAS.find(p => p.id === selectedPersona)?.description}
          </div>
        </div>
      </header>
      
      <main className="chat-container">
        <div className="messages-container">
          {messages.length === 0 ? (
            <div className="welcome-message">
              <h2>Welcome to PoE AI Chat</h2>
              <p>Select a persona and start chatting!</p>
              <p>Try asking the AI to introduce itself or use one of the suggested prompts below.</p>
            </div>
          ) : (
            messages.map((msg, index) => (
              <div 
                key={index} 
                className={`message ${msg.sender === 'user' ? 'user-message' : 'bot-message'} ${msg.streaming ? 'streaming' : ''}`}
              >
                <div className="message-content">
                  {msg.text}
                  {msg.streaming && <span className="cursor">|</span>}
                </div>
                <div className="message-timestamp">
                  {new Date(msg.timestamp).toLocaleTimeString()}
                </div>
              </div>
            ))
          )}
          {isLoading && !isStreaming && (
            <div className="message bot-message">
              <div className="message-content loading">
                <span className="dot"></span>
                <span className="dot"></span>
                <span className="dot"></span>
              </div>
            </div>
          )}
          {error && (
            <div className="error-message">
              {error}
              {error.includes('Premium') && (
                <button className="upgrade-button" onClick={handleUpgrade}>
                  Upgrade to Premium
                </button>
              )}
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>
        
        <div className="suggested-prompts">
          <div className="prompts-header">
            <button 
              className="prompts-toggle"
              onClick={() => setShowPrompts(!showPrompts)}
            >
              {showPrompts ? 'Hide Suggested Prompts' : 'Show Suggested Prompts'}
            </button>
            
            <label className="streaming-toggle">
              <input 
                type="checkbox" 
                checked={useStreaming}
                onChange={toggleStreaming}
              />
              <span>Enable streaming responses</span>
            </label>
          </div>
          
          {showPrompts && (
            <div className="prompts-container">
              {suggestedPrompts.length > 0 ? (
                suggestedPrompts.map((prompt, index) => (
                  <button 
                    key={index} 
                    className="prompt-item"
                    onClick={() => applyPrompt(prompt.prompt)}
                  >
                    {prompt.title}
                  </button>
                ))
              ) : (
                <p>No suggested prompts available for this persona.</p>
              )}
            </div>
          )}
        </div>
        
        <form className="input-form" onSubmit={handleSubmit}>
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Type your message here..."
            className="message-input"
            disabled={isLoading || isStreaming}
          />
          <button 
            type="submit" 
            className="send-button"
            disabled={isLoading || isStreaming || !input.trim()}
          >
            Send
          </button>
        </form>
      </main>
      
      <footer className="app-footer">
        <p>{CURRENT_USER.premium ? 'Premium User' : 'Free User'} • 
          {CURRENT_USER.premium ? (
            <span className="premium-badge"> Premium Active</span>
          ) : (
            <button className="upgrade-link" onClick={handleUpgrade}>Upgrade to Premium</button>
          )}
        </p>
      </footer>
    </div>
  );
}

export default App;