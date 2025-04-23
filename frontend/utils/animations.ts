import { Variants } from 'framer-motion';

// Fade in with scale animation for elements
export const fadeInScale: Variants = {
  hidden: { opacity: 0, scale: 0.95 },
  show: { 
    opacity: 1, 
    scale: 1,
    transition: {
      type: 'spring',
      stiffness: 350,
      damping: 25
    }
  }
};

// Slide in from bottom animation
export const slideInBottom: Variants = {
  hidden: { opacity: 0, y: 20 },
  show: { 
    opacity: 1, 
    y: 0,
    transition: {
      type: 'spring',
      stiffness: 300,
      damping: 30
    }
  }
};

// Slide in from top animation
export const slideInTop: Variants = {
  hidden: { opacity: 0, y: -20 },
  show: { 
    opacity: 1, 
    y: 0,
    transition: {
      type: 'spring',
      stiffness: 300,
      damping: 30
    }
  }
};

// Slide in from left animation
export const slideInLeft: Variants = {
  hidden: { opacity: 0, x: -20 },
  show: { 
    opacity: 1, 
    x: 0,
    transition: {
      type: 'spring',
      stiffness: 300,
      damping: 30
    }
  }
};

// Slide in from right animation
export const slideInRight: Variants = {
  hidden: { opacity: 0, x: 20 },
  show: { 
    opacity: 1, 
    x: 0,
    transition: {
      type: 'spring',
      stiffness: 300,
      damping: 30
    }
  }
};

// Container for staggered animations
export const staggerContainer: Variants = {
  hidden: { opacity: 1 },
  show: {
    opacity: 1,
    transition: {
      staggerChildren: 0.1,
      delayChildren: 0.05
    }
  }
};

// Shimmer effect for loading states
export const shimmer: Variants = {
  hidden: { opacity: 0.3 },
  show: {
    opacity: 0.7,
    transition: {
      repeat: Infinity,
      repeatType: 'reverse',
      duration: 1.5
    }
  }
};

// Hover effect for cards
export const cardHover: Variants = {
  initial: { scale: 1 },
  hover: { 
    scale: 1.05,
    y: -5,
    boxShadow: '0 10px 25px rgba(0, 0, 0, 0.2)',
    transition: {
      type: 'spring',
      stiffness: 350,
      damping: 20
    }
  },
  tap: { scale: 0.98 }
};

// Hover effect for buttons
export const buttonHover: Variants = {
  initial: { scale: 1 },
  hover: { 
    scale: 1.05,
    transition: {
      type: 'spring',
      stiffness: 400,
      damping: 20
    }
  },
  tap: { scale: 0.95 }
};

// Pulse animation for notifications or highlights
export const pulse: Variants = {
  initial: { scale: 1 },
  pulse: {
    scale: [1, 1.05, 1],
    transition: {
      duration: 1.5,
      repeat: Infinity,
      repeatType: 'loop',
      ease: 'easeInOut'
    }
  }
};

// Bounce animation for attention-grabbing elements
export const bounce: Variants = {
  initial: { y: 0 },
  bounce: {
    y: [0, -15, 0],
    transition: {
      duration: 0.5,
      repeat: Infinity,
      repeatType: 'loop',
      repeatDelay: 3
    }
  }
};

// Rotate animation for loading spinners
export const rotate: Variants = {
  initial: { rotate: 0 },
  rotate: {
    rotate: 360,
    transition: {
      duration: 1,
      repeat: Infinity,
      ease: 'linear'
    }
  }
};