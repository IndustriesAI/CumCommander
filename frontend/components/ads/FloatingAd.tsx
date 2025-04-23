import { useState, useEffect } from 'react';
import { FiX } from 'react-icons/fi';

const FloatingAd = () => {
  const [isVisible, setIsVisible] = useState(false);
  const [position, setPosition] = useState<'bottom-right' | 'bottom-left' | 'top-right' | 'top-left'>('bottom-right');
  const [adContent, setAdContent] = useState<React.ReactNode | null>(null);
  
  useEffect(() => {
    // Randomly decide if we should show an ad (70% chance)
    const shouldShowAd = Math.random() < 0.7;
    
    if (shouldShowAd) {
      // Random delay before showing ad (2-5 seconds)
      const delay = 2000 + Math.random() * 3000;
      
      // Set random position
      const positions: Array<'bottom-right' | 'bottom-left' | 'top-right' | 'top-left'> = [
        'bottom-right',
        'bottom-left',
        'top-right',
        'top-left'
      ];
      setPosition(positions[Math.floor(Math.random() * positions.length)]);
      
      // Set random ad content
      setAdContent(getRandomAdContent());
      
      // Show ad after delay
      const timer = setTimeout(() => {
        setIsVisible(true);
      }, delay);
      
      return () => clearTimeout(timer);
    }
  }, []);
  
  // Close the ad
  const handleClose = () => {
    setIsVisible(false);
  };
  
  // Click the ad
  const handleClick = (e: React.MouseEvent) => {
    // Don't propagate clicks on the ad to the close button
    e.stopPropagation();
    
    // In a real app, you would track this click
    console.log('Ad clicked');
  };
  
  // Get position classes
  const getPositionClasses = () => {
    switch (position) {
      case 'bottom-right':
        return 'bottom-4 right-4';
      case 'bottom-left':
        return 'bottom-4 left-4';
      case 'top-right':
        return 'top-4 right-4';
      case 'top-left':
        return 'top-4 left-4';
      default:
        return 'bottom-4 right-4';
    }
  };
  
  // Generate random ad content
  const getRandomAdContent = () => {
    const adTypes = [
      // Simple text ad
      <div key="text" className="text-center">
        <h4 className="font-bold text-lg mb-2">Special Offer!</h4>
        <p className="mb-2">Get premium access for 50% off today only!</p>
        <button className="bg-yellow-500 hover:bg-yellow-600 text-black font-bold py-2 px-4 rounded">
          Claim Now
        </button>
      </div>,
      
      // Image ad
      <div key="image" className="text-center">
        <div className="h-32 bg-gradient-to-r from-purple-500 to-blue-500 flex items-center justify-center mb-2 rounded">
          <span className="text-white font-bold text-xl">PREMIUM CONTENT</span>
        </div>
        <p className="font-bold">Unlock exclusive videos now!</p>
      </div>
    ];
    
    return adTypes[Math.floor(Math.random() * adTypes.length)];
  };
  
  if (!isVisible || !adContent) {
    return null;
  }
  
  return (
    <div
      className={`fixed z-50 ${getPositionClasses()} max-w-xs w-full transition-all duration-300 transform translate-y-0 opacity-100`}
    >
      <div className="bg-white dark:bg-dark-card shadow-lg rounded-lg overflow-hidden border border-gray-200 dark:border-dark-border">
        {/* Close button */}
        <button
          onClick={handleClose}
          className="absolute top-2 right-2 text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200 z-10"
          aria-label="Close ad"
        >
          <FiX size={20} />
        </button>
        
        {/* Ad content */}
        <div
          className="p-4 cursor-pointer"
          onClick={handleClick}
        >
          {adContent}
        </div>
        
        {/* Ad indicator */}
        <div className="bg-gray-100 dark:bg-dark-border px-2 py-1 text-xs text-gray-500 dark:text-gray-400">
          Advertisement
        </div>
      </div>
    </div>
  );
};

export default FloatingAd;