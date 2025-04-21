import { useEffect, useState } from 'react';
import { FiX } from 'react-icons/fi';

interface InterstitialAdProps {
  onClose: () => void;
  duration?: number;
}

const InterstitialAd = ({ onClose, duration = 5 }: InterstitialAdProps) => {
  const [timeLeft, setTimeLeft] = useState(duration);
  
  useEffect(() => {
    if (timeLeft <= 0) {
      onClose();
      return;
    }
    
    const timer = setTimeout(() => {
      setTimeLeft(timeLeft - 1);
    }, 1000);
    
    return () => clearTimeout(timer);
  }, [timeLeft, onClose]);
  
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-80">
      <div className="relative bg-white dark:bg-dark-card rounded-lg shadow-xl p-6 max-w-lg w-full mx-4">
        <button 
          onClick={onClose}
          className="absolute top-2 right-2 text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200"
        >
          <FiX size={24} />
        </button>
        
        <div className="text-center">
          <h3 className="text-xl font-bold text-gray-900 dark:text-white mb-4">
            Special Offer
          </h3>
          
          <div className="bg-red-600 text-white rounded-lg p-4 mb-4">
            <p className="font-bold text-lg mb-2">Are you looking for more?</p>
            <p>Check out our premium partners for exclusive content!</p>
          </div>
          
          <div className="grid grid-cols-2 gap-4 mb-6">
            <a 
              href="#partner1" 
              target="_blank"
              rel="noopener noreferrer"
              className="bg-blue-600 hover:bg-blue-700 text-white py-2 px-4 rounded"
              onClick={(e) => {
                e.preventDefault();
                // Analytics tracking would go here
                window.open('#partner1', '_blank');
              }}
            >
              Partner Site 1
            </a>
            <a 
              href="#partner2" 
              target="_blank"
              rel="noopener noreferrer"
              className="bg-purple-600 hover:bg-purple-700 text-white py-2 px-4 rounded"
              onClick={(e) => {
                e.preventDefault();
                // Analytics tracking would go here
                window.open('#partner2', '_blank');
              }}
            >
              Partner Site 2
            </a>
          </div>
          
          <p className="text-sm text-gray-500 dark:text-gray-400">
            Ad closes in <span className="font-bold">{timeLeft}</span> seconds
          </p>
        </div>
      </div>
    </div>
  );
};

export default InterstitialAd;