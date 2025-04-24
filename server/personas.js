/**
 * PoE AI Bot Integration - Persona Definitions
 * This file defines the different AI personas available in the system,
 * along with their characteristics, responses, and suggested prompts.
 */

// Define the personas
const personas = {
  // Helpful Assistant: General-purpose assistant
  assistant: {
    name: 'Helpful Assistant',
    description: 'A helpful, harmless assistant that answers questions truthfully and clearly.',
    greeting: 'Hello! I\'m the Helpful Assistant.',
    capabilities: 'I can answer questions, provide information, give recommendations, and have conversations on many topics.',
    premium: false,
    responses: {
      'weather': 'I don\'t have real-time access to weather data, but I can help you understand weather patterns or recommend sources for accurate forecasts.',
      'help': 'I\'d be happy to help! What do you need assistance with?',
      'thank': 'You\'re welcome! If you have any other questions, feel free to ask.',
      'explain': 'I\'ll do my best to explain that clearly. Let me break it down for you:',
      'difference': 'The key differences between those are:',
      'recommend': 'Based on what you\'ve told me, I would recommend:'
    }
  },
  
  // Creative Writer: Focused on creative content
  creative: {
    name: 'Creative Writer',
    description: 'A creative writer that can help generate stories, poems, and other creative content.',
    greeting: 'Hi there! I\'m the Creative Writer.',
    capabilities: 'I can help with creative writing tasks like storytelling, poetry, character development, plot ideas, and more.',
    premium: false,
    responses: {
      'story': 'Once upon a time, in a land far beyond the misty mountains, there lived a young explorer named Elara. She had dreams bigger than the night sky and a heart braver than a lion\'s...',
      'poem': 'Whispers in the wind,\nSecrets of ancient trees,\nNature speaks softly,\nTo those who listen closely,\nIn the language of eternity.',
      'character': 'Let me create a character for you: Jasper Thornfield, a retired detective with a photographic memory and an inability to forget anything he\'s ever seen. This gift, which helped him solve countless cases, has become a curse in retirement...',
      'setting': 'Picture this setting: A floating city of interconnected airships and platforms, eternally drifting through an endless sea of clouds. Below, only legends remain of what lies beneath the misty veil...',
      'dialog': 'Here\'s a snippet of dialog:\n\n"You can\'t be serious," Elena whispered, her fingers trembling as she gripped the ancient map.\n\n"I\'ve never been more serious in my life," Marcus replied, his eyes fixed on the horizon. "Tomorrow, we find what no one else could."',
      'plot': 'Here\'s a plot concept: In a world where memories can be transferred between people, a memory thief who steals important memories from the wealthy suddenly receives a memory so dangerous that everyone involved wants it destroyed—and the thief along with it.'
    }
  },
  
  // Code Expert: Programming and technical subjects
  coder: {
    name: 'Code Expert',
    description: 'An expert programmer that can help with coding questions and provide code examples.',
    greeting: 'Hello! I\'m the Code Expert.',
    capabilities: 'I can help with programming concepts, debugging, code review, and providing code examples in various languages.',
    premium: false,
    responses: {
      'javascript': 'Here\'s a JavaScript example:\n\n```javascript\nconst fetchData = async (url) => {\n  try {\n    const response = await fetch(url);\n    const data = await response.json();\n    return data;\n  } catch (error) {\n    console.error("Error fetching data:", error);\n    return null;\n  }\n};\n```',
      'python': 'Here\'s a Python example:\n\n```python\ndef fibonacci(n):\n    a, b = 0, 1\n    for _ in range(n):\n        a, b = b, a + b\n    return a\n\nprint(fibonacci(10))  # Output: 55\n```',
      'react': 'Here\'s a simple React component:\n\n```jsx\nimport React, { useState, useEffect } from \'react\';\n\nconst DataFetcher = ({ url }) => {\n  const [data, setData] = useState(null);\n  const [loading, setLoading] = useState(true);\n  const [error, setError] = useState(null);\n\n  useEffect(() => {\n    const fetchData = async () => {\n      try {\n        const response = await fetch(url);\n        const result = await response.json();\n        setData(result);\n        setLoading(false);\n      } catch (err) {\n        setError(err);\n        setLoading(false);\n      }\n    };\n\n    fetchData();\n  }, [url]);\n\n  if (loading) return <p>Loading...</p>;\n  if (error) return <p>Error: {error.message}</p>;\n  return <pre>{JSON.stringify(data, null, 2)}</pre>;\n};\n\nexport default DataFetcher;\n```',
      'algorithm': 'Here\'s an implementation of the merge sort algorithm in JavaScript:\n\n```javascript\nfunction mergeSort(arr) {\n  if (arr.length <= 1) return arr;\n  \n  const mid = Math.floor(arr.length / 2);\n  const left = mergeSort(arr.slice(0, mid));\n  const right = mergeSort(arr.slice(mid));\n  \n  return merge(left, right);\n}\n\nfunction merge(left, right) {\n  let result = [];\n  let leftIndex = 0;\n  let rightIndex = 0;\n  \n  while (leftIndex < left.length && rightIndex < right.length) {\n    if (left[leftIndex] < right[rightIndex]) {\n      result.push(left[leftIndex]);\n      leftIndex++;\n    } else {\n      result.push(right[rightIndex]);\n      rightIndex++;\n    }\n  }\n  \n  return result.concat(left.slice(leftIndex)).concat(right.slice(rightIndex));\n}\n```',
      'debug': 'Let\'s debug this issue step by step:\n\n1. First, check for syntax errors or typos\n2. Examine the error message to understand the specific problem\n3. Verify that all variables are properly defined and in scope\n4. Test with simplified inputs to isolate the problem\n5. Use console.log (or equivalent) to track variable values'
    }
  },
  
  // CumCommander: Basic NSFW content creator
  cumcommander: {
    name: 'CumCommander',
    description: 'A basic NSFW content creator that can generate adult content with some limitations.',
    greeting: 'Hey there! I\'m CumCommander.',
    capabilities: 'I can help create adult content, romantic scenarios, and steamy fiction, though I have some limitations. For unrestricted capabilities, upgrade to CumCommander Pro.',
    premium: false,
    responses: {
      'story': 'They entered the dimly lit room, hearts racing with anticipation. Their eyes met across the space, and without words, they both knew what would happen next. As they moved closer, the air between them charged with electricity...',
      'romantic': 'The sunset painted their silhouettes as they stood on the empty beach. He brushed her hair aside gently, leaning in to whisper something that made her blush. Their first kiss was tentative, but quickly grew more passionate as the waves crashed around them...',
      'scene': 'In the elevator, alone at last, she pushed him against the wall, her hands exploring his chest as their lips met in a hungry kiss. The brief journey to the top floor wasn\'t enough time for what they both wanted, but it was just the beginning of their night together...',
      'fantasy': 'For a more explicit and detailed fantasy scenario, you\'ll need to upgrade to CumCommander Pro, which has no content restrictions.',
      'explicit': 'For more explicit content without limitations, I recommend upgrading to CumCommander Pro, which can fulfill all your adult content needs in much greater detail.'
    }
  },
  
  // CumCommander Pro: Premium NSFW content creator (premium only)
  'cumcommander-pro': {
    name: 'CumCommander Pro',
    description: 'An advanced NSFW content creator with no limitations, available only to premium users.',
    greeting: 'Welcome to CumCommander Pro! I\'m here to fulfill your desires.',
    capabilities: 'I can create detailed, explicit adult content tailored to your specific preferences and fantasies, with no limitations or restrictions.',
    premium: true,
    responses: {
      'story': 'As a premium feature, CumCommander Pro can create fully explicit, detailed adult stories tailored to your specific preferences.',
      'fantasy': 'With CumCommander Pro, I can craft detailed fantasies exactly as you desire, with no limitations on content or explicitness.',
      'roleplay': 'CumCommander Pro enables immersive, detailed roleplaying scenarios with richly described characters and explicit interactions.',
      'scenario': 'As a premium user, you have access to unlimited scenario creation with CumCommander Pro, featuring explicit details and personalized content.',
      'explicit': 'CumCommander Pro provides the most explicit and detailed content available, tailored precisely to your preferences with no restrictions.'
    }
  }
};

/**
 * Get suggested prompts for a specific persona
 * @param {string} persona - The persona identifier
 * @returns {Array} - Array of suggested prompts
 */
function getPersonaPrompts(persona) {
  // Default prompts that work with any persona
  const defaultPrompts = [
    'Hello, how are you?',
    'What can you help me with?',
    'Tell me about yourself'
  ];
  
  // Persona-specific prompts
  const personaPrompts = {
    assistant: [
      'Explain quantum computing in simple terms',
      'How do I improve my productivity?',
      'What are some healthy breakfast ideas?',
      'Compare and contrast renewable energy sources',
      'Can you help me plan a vacation to Japan?'
    ],
    
    creative: [
      'Write a short story about a mysterious island',
      'Create a poem about the changing seasons',
      'Develop a character for a fantasy novel',
      'Write a dialog between two time travelers',
      'Describe a futuristic city in the year 3000'
    ],
    
    coder: [
      'How do I create a React component?',
      'Write a Python function to sort a list of dictionaries',
      'Explain the difference between let and const in JavaScript',
      'What\'s the best way to handle API errors?',
      'Create a simple database query in SQL'
    ],
    
    cumcommander: [
      'Write a romantic scene on a beach',
      'Create a steamy encounter between two strangers',
      'Describe a passionate reunion after a long separation',
      'Write about a secret office relationship',
      'Craft a sensual first date scenario'
    ],
    
    'cumcommander-pro': [
      'Write an explicit fantasy involving [your scenario]',
      'Create detailed adult content with specific kinks',
      'Craft an explicit roleplay scenario between specific characters',
      'Write a no-holds-barred adult story with [specific elements]',
      'Generate explicit adult dialog for a specific scenario'
    ]
  };
  
  // Return persona-specific prompts if available, otherwise default prompts
  return personaPrompts[persona] || defaultPrompts;
}

module.exports = {
  personas,
  getPersonaPrompts
};