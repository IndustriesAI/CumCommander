import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { BiX } from 'react-icons/bi';

interface FloatingAdProps {
  onClose: () => void;
  position?: 'top-left' | 'top-right' | 'bottom-left' | 'bottom-right';
  timeout?: number; // Auto-close timeout in ms
}

const FloatingAd: React.FC<FloatingAdProps> = ({
  onClose,
  position = 'bottom-right',
  timeout = 0 // 0 means no auto-close
}) => {
  const [visible, setVisible] = useState(true);

  // Auto-close after timeout if set
  useEffect(() => {
    if (timeout > 0) {
      const timer = setTimeout(() => {
        setVisible(false);
        setTimeout(onClose, 300); // Allow animation to complete
      }, timeout);
      
      return () => clearTimeout(timer);
    }
  }, [timeout, onClose]);

  const handleClose = () => {
    setVisible(false);
    setTimeout(onClose, 300); // Allow animation to complete
  };

  // Position classes
  const positionClasses = {
    'top-left': 'top-4 left-4',
    'top-right': 'top-4 right-4',
    'bottom-left': 'bottom-4 left-4',
    'bottom-right': 'bottom-4 right-4',
  };

  return (
    <AnimatePresence>
      {visible && (
        <motion.div
          className={`fixed ${positionClasses[position]} z-50 max-w-xs sm:max-w-sm`}
          initial={{ opacity: 0, scale: 0.8, y: 50 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          exit={{ opacity: 0, scale: 0.8, y: 50 }}
          transition={{ type: 'spring', stiffness: 300, damping: 25 }}
        >
          <div className="bg-gray-900 border border-gray-700 rounded-lg shadow-2xl overflow-hidden">
            <div className="relative p-4">
              <button
                onClick={handleClose}
                className="absolute top-2 right-2 bg-gray-800 p-1 rounded-full text-gray-400 hover:text-white hover:bg-gray-700 transition-colors"
              >
                <BiX size={20} />
              </button>
              
              <div className="mb-3 pt-2">
                <h3 className="text-white font-bold text-lg">Special Offer</h3>
                <p className="text-gray-300 text-sm">Upgrade to premium for an ad-free experience!</p>
              </div>
              
              <div className="my-3 bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg p-4 text-white text-center">
                <span className="text-xl font-bold">30% OFF</span>
                <p className="text-sm">Limited Time Only</p>
              </div>
              
              <div className="flex space-x-2 mt-4">
                <motion.button
                  className="flex-1 bg-blue-600 text-white py-2 px-4 rounded-lg font-medium"
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                >
                  Upgrade Now
                </motion.button>
                <motion.button
                  className="bg-gray-800 text-gray-300 py-2 px-4 rounded-lg font-medium"
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                  onClick={handleClose}
                >
                  Later
                </motion.button>
              </div>
            </div>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
};

export default FloatingAd;