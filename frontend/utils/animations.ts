import { Variants } from 'framer-motion';

// Stagger children animations in a grid or list
export const staggerContainer: Variants = {
  hidden: { opacity: 0 },
  show: {
    opacity: 1,
    transition: {
      staggerChildren: 0.1,
      delayChildren: 0.1,
    },
  },
};

// Fade in and scale up animation for cards
export const fadeInScale: Variants = {
  hidden: { 
    opacity: 0, 
    scale: 0.9 
  },
  show: {
    opacity: 1,
    scale: 1,
    transition: {
      duration: 0.4,
      ease: [0.25, 0.1, 0.25, 1.0],
    },
  },
  hover: {
    scale: 1.05,
    boxShadow: '0 10px 30px rgba(0, 0, 0, 0.15)',
    transition: {
      duration: 0.3,
      ease: 'easeOut',
    },
  },
  tap: {
    scale: 0.98,
    transition: {
      duration: 0.1,
    },
  },
};

// Shimmer loading effect for placeholders
export const shimmer: Variants = {
  hidden: {
    backgroundPosition: '200% 0',
  },
  show: {
    backgroundPosition: '-200% 0',
    transition: {
      repeat: Infinity,
      duration: 1.5,
      ease: 'linear',
    },
  },
};

// Slide in from bottom animation
export const slideInBottom: Variants = {
  hidden: { 
    y: 20, 
    opacity: 0 
  },
  show: {
    y: 0,
    opacity: 1,
    transition: {
      duration: 0.5,
      ease: 'easeOut',
    },
  },
};

// Slide in from left animation
export const slideInLeft: Variants = {
  hidden: { 
    x: -30, 
    opacity: 0 
  },
  show: {
    x: 0,
    opacity: 1,
    transition: {
      duration: 0.5,
      ease: 'easeOut',
    },
  },
};

// Slide in from right animation
export const slideInRight: Variants = {
  hidden: { 
    x: 30, 
    opacity: 0 
  },
  show: {
    x: 0,
    opacity: 1,
    transition: {
      duration: 0.5,
      ease: 'easeOut',
    },
  },
};

// Pulse animation for attention
export const pulse: Variants = {
  hidden: { 
    scale: 1 
  },
  show: {
    scale: [1, 1.05, 1],
    transition: {
      duration: 1.5,
      ease: 'easeInOut',
      repeat: Infinity,
      repeatType: 'reverse',
    },
  },
};

// Rotate animation
export const rotate: Variants = {
  hidden: { 
    rotate: 0 
  },
  show: {
    rotate: 360,
    transition: {
      duration: 1.5,
      ease: 'linear',
      repeat: Infinity,
    },
  },
};

// Bounce animation
export const bounce: Variants = {
  hidden: { 
    y: 0 
  },
  show: {
    y: [0, -10, 0],
    transition: {
      duration: 0.6,
      ease: 'easeInOut',
      repeat: Infinity,
      repeatType: 'reverse',
      repeatDelay: 0.8,
    },
  },
};

// Page transition
export const pageTransition: Variants = {
  hidden: {
    opacity: 0,
  },
  show: {
    opacity: 1,
    transition: {
      duration: 0.5,
    },
  },
  exit: {
    opacity: 0,
    transition: {
      duration: 0.3,
    },
  },
};

// Progressive reveal for text
export const progressiveReveal: Variants = {
  hidden: { 
    opacity: 0,
    y: 10, 
  },
  show: (custom: number) => ({
    opacity: 1,
    y: 0,
    transition: {
      delay: custom * 0.1,
      duration: 0.4,
    },
  }),
};