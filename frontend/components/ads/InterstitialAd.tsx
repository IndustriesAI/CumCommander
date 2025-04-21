import React, { useEffect, useState } from 'react';
import { FiX } from 'react-icons/fi';

interface InterstitialAdProps {
  redirectUrl?: string;
  displayTime?: number;
  onClose?: () => void;
  onRedirect?: () => void;
  title?: string;
  message?: string;
  showSkip?: boolean;
  skipCountdown?: number;
}

const InterstitialAd: React.FC<InterstitialAdProps> = ({
  redirectUrl,
  displayTime = 10,
  onClose,
  onRedirect,
  title = 'Special Offer',
  message = 'Check out this exclusive deal from our sponsors.',
  showSkip = true,
  skipCountdown = 5,
}) => {
  const [visible, setVisible] = useState(true);
  const [countdown, setCountdown] = useState(displayTime);
  const [skipTimer, setSkipTimer] = useState(showSkip ? skipCountdown : 0);
  
  // Countdown timer
  useEffect(() => {
    if (!visible) return;
    
    // Main countdown
    const timer = setInterval(() => {
      setCountdown((prev) => {
        if (prev <= 1) {
          clearInterval(timer);
          if (redirectUrl) {
            handleRedirect();
          } else {
            handleClose();
          }
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    
    // Skip button countdown
    let skipTimerInterval: NodeJS.Timeout | null = null;
    if (showSkip && skipTimer > 0) {
      skipTimerInterval = setInterval(() => {
        setSkipTimer((prev) => {
          if (prev <= 1) {
            skipTimerInterval && clearInterval(skipTimerInterval);
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
    }
    
    return () => {
      clearInterval(timer);
      skipTimerInterval && clearInterval(skipTimerInterval);
    };
  }, [visible, redirectUrl, showSkip, skipTimer]);
  
  const handleClose = () => {
    setVisible(false);
    onClose?.();
  };
  
  const handleRedirect = () => {
    if (redirectUrl) {
      onRedirect?.();
      window.open(redirectUrl, '_blank');
    }
    handleClose();
  };
  
  if (!visible) return null;
  
  return (
    <div className="fixed inset-0 bg-black bg-opacity-75 z-50 flex items-center justify-center p-4">
      <div className="bg-white dark:bg-dark-card rounded-lg shadow-lg max-w-md w-full overflow-hidden">
        {/* Header */}
        <div className="px-4 py-3 bg-red-600 text-white flex items-center justify-between">
          <h3 className="font-medium">{title}</h3>
          {showSkip && skipTimer === 0 && (
            <button 
              onClick={handleClose}
              className="p-1 hover:bg-red-700 rounded-full"
              aria-label="Close"
            >
              <FiX size={18} />
            </button>
          )}
        </div>
        
        {/* Content */}
        <div className="p-6">
          <p className="text-center text-gray-800 dark:text-gray-200 mb-6">
            {message}
          </p>
          
          {/* Buttons */}
          <div className="flex flex-col space-y-3">
            <button
              onClick={handleRedirect}
              className="btn btn-primary w-full py-3"
            >
              Continue ({countdown}s)
            </button>
            
            {showSkip && (
              <button
                onClick={handleClose}
                disabled={skipTimer > 0}
                className={`btn w-full ${
                  skipTimer > 0 ? 'btn-secondary opacity-50 cursor-not-allowed' : 'btn-outline'
                }`}
              >
                {skipTimer > 0 ? `Skip in ${skipTimer}s` : 'Skip'}
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default InterstitialAd;