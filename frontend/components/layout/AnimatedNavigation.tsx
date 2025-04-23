import React, { useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/router';
import { motion, AnimatePresence } from 'framer-motion';
import { BiHomeAlt, BiTrendingUp, BiCategory, BiSearchAlt, BiMenuAltRight, BiX, BiHeart, BiBookmark } from 'react-icons/bi';

interface NavigationLink {
  name: string;
  href: string;
  icon: React.ReactNode;
}

const AnimatedNavigation: React.FC = () => {
  const router = useRouter();
  const [isMenuOpen, setIsMenuOpen] = useState(false);

  const mainLinks: NavigationLink[] = [
    { name: 'Home', href: '/', icon: <BiHomeAlt /> },
    { name: 'Trending', href: '/trending', icon: <BiTrendingUp /> },
    { name: 'Categories', href: '/categories', icon: <BiCategory /> },
    { name: 'Search', href: '/search', icon: <BiSearchAlt /> },
  ];

  const secondaryLinks: NavigationLink[] = [
    { name: 'Favorites', href: '/favorites', icon: <BiHeart /> },
    { name: 'Saved', href: '/saved', icon: <BiBookmark /> },
  ];

  const isActive = (href: string) => {
    if (href === '/') {
      return router.pathname === '/';
    }
    return router.pathname.startsWith(href);
  };

  const toggleMenu = () => {
    setIsMenuOpen(!isMenuOpen);
  };

  // Animations
  const menuVariants = {
    closed: {
      opacity: 0,
      x: '100%',
      transition: {
        type: 'spring',
        stiffness: 300,
        damping: 30,
      }
    },
    open: {
      opacity: 1,
      x: 0,
      transition: {
        type: 'spring',
        stiffness: 300,
        damping: 30,
        staggerChildren: 0.1,
        delayChildren: 0.2,
      }
    }
  };

  const linkVariants = {
    closed: { y: 20, opacity: 0 },
    open: { 
      y: 0, 
      opacity: 1,
      transition: {
        type: 'spring',
        stiffness: 300,
        damping: 30,
      }
    }
  };

  const iconButtonVariants = {
    initial: { scale: 1 },
    hover: { scale: 1.1 },
    tap: { scale: 0.95 }
  };

  return (
    <>
      {/* Desktop Navigation */}
      <nav className="hidden md:block bg-gray-900 py-3 px-4 mb-6 shadow-lg rounded-xl">
        <div className="container mx-auto flex justify-between items-center">
          <Link href="/" passHref>
            <motion.div 
              className="flex items-center cursor-pointer"
              initial={{ opacity: 0, y: -20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5 }}
            >
              <div className="text-red-500 font-bold text-2xl mr-2">VibeStream</div>
            </motion.div>
          </Link>

          <motion.div 
            className="flex items-center space-x-6"
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.1 }}
          >
            {mainLinks.map((link, index) => (
              <Link href={link.href} passHref key={link.name}>
                <motion.div
                  className={`cursor-pointer ${
                    isActive(link.href) 
                      ? 'text-red-500 font-semibold' 
                      : 'text-gray-300 hover:text-white'
                  }`}
                  initial={{ opacity: 0, y: -20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.3, delay: index * 0.1 + 0.2 }}
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                >
                  <div className="flex items-center space-x-1">
                    <span className="text-xl">{link.icon}</span>
                    <span>{link.name}</span>
                  </div>
                  {isActive(link.href) && (
                    <motion.div
                      className="h-1 bg-red-500 mt-1 rounded-full"
                      layoutId="activeNavIndicator"
                      transition={{ duration: 0.3 }}
                    />
                  )}
                </motion.div>
              </Link>
            ))}
          </motion.div>

          <motion.div 
            className="flex items-center space-x-4"
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.3 }}
          >
            {secondaryLinks.map((link, index) => (
              <Link href={link.href} passHref key={link.name}>
                <motion.div
                  className={`cursor-pointer ${
                    isActive(link.href) 
                      ? 'text-red-500' 
                      : 'text-gray-300 hover:text-white'
                  }`}
                  whileHover={{ scale: 1.1 }}
                  whileTap={{ scale: 0.95 }}
                >
                  <span className="text-xl" title={link.name}>{link.icon}</span>
                </motion.div>
              </Link>
            ))}
          </motion.div>
        </div>
      </nav>

      {/* Mobile Navigation */}
      <nav className="md:hidden bg-gray-900 py-3 px-4 mb-4 shadow-lg sticky top-0 z-50">
        <div className="flex justify-between items-center">
          <Link href="/" passHref>
            <motion.div 
              className="cursor-pointer"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.3 }}
            >
              <div className="text-red-500 font-bold text-xl">VibeStream</div>
            </motion.div>
          </Link>

          <motion.button
            className="text-gray-300 focus:outline-none"
            onClick={toggleMenu}
            variants={iconButtonVariants}
            initial="initial"
            whileHover="hover"
            whileTap="tap"
          >
            <BiMenuAltRight className="text-2xl" />
          </motion.button>
        </div>

        <AnimatePresence>
          {isMenuOpen && (
            <>
              {/* Backdrop */}
              <motion.div
                className="fixed inset-0 bg-black bg-opacity-50 z-40"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                onClick={() => setIsMenuOpen(false)}
              />

              {/* Mobile menu */}
              <motion.div
                className="fixed top-0 right-0 h-full w-64 bg-gray-900 z-50 shadow-lg py-4 px-6"
                variants={menuVariants}
                initial="closed"
                animate="open"
                exit="closed"
              >
                <div className="flex justify-between items-center mb-6">
                  <div className="text-red-500 font-bold text-xl">VibeStream</div>
                  <motion.button
                    onClick={toggleMenu}
                    variants={iconButtonVariants}
                    initial="initial"
                    whileHover="hover"
                    whileTap="tap"
                    className="text-gray-300"
                  >
                    <BiX className="text-2xl" />
                  </motion.button>
                </div>

                <div className="space-y-4">
                  {mainLinks.map((link) => (
                    <motion.div key={link.name} variants={linkVariants}>
                      <Link href={link.href} passHref>
                        <div
                          className={`flex items-center space-x-3 py-2 px-3 rounded-lg cursor-pointer ${
                            isActive(link.href)
                              ? 'bg-red-500 bg-opacity-10 text-red-500'
                              : 'text-gray-300 hover:bg-gray-800'
                          }`}
                          onClick={() => setIsMenuOpen(false)}
                        >
                          <span className="text-xl">{link.icon}</span>
                          <span>{link.name}</span>
                        </div>
                      </Link>
                    </motion.div>
                  ))}

                  <motion.div
                    className="border-t border-gray-800 my-4"
                    variants={linkVariants}
                  />

                  {secondaryLinks.map((link) => (
                    <motion.div key={link.name} variants={linkVariants}>
                      <Link href={link.href} passHref>
                        <div
                          className={`flex items-center space-x-3 py-2 px-3 rounded-lg cursor-pointer ${
                            isActive(link.href)
                              ? 'bg-red-500 bg-opacity-10 text-red-500'
                              : 'text-gray-300 hover:bg-gray-800'
                          }`}
                          onClick={() => setIsMenuOpen(false)}
                        >
                          <span className="text-xl">{link.icon}</span>
                          <span>{link.name}</span>
                        </div>
                      </Link>
                    </motion.div>
                  ))}
                </div>
              </motion.div>
            </>
          )}
        </AnimatePresence>
      </nav>

      {/* Mobile Bottom Navigation */}
      <motion.div 
        className="md:hidden fixed bottom-0 left-0 right-0 bg-gray-900 shadow-lg z-40"
        initial={{ y: 100 }}
        animate={{ y: 0 }}
        transition={{ duration: 0.3, delay: 0.5 }}
      >
        <div className="grid grid-cols-4 py-2">
          {mainLinks.map((link) => (
            <Link href={link.href} passHref key={link.name}>
              <motion.div
                className={`flex flex-col items-center justify-center py-1 ${
                  isActive(link.href) ? 'text-red-500' : 'text-gray-400'
                }`}
                whileHover={{ scale: 1.1 }}
                whileTap={{ scale: 0.95 }}
              >
                <span className="text-xl">{link.icon}</span>
                <span className="text-xs mt-1">{link.name}</span>
                {isActive(link.href) && (
                  <motion.div
                    className="h-1 w-6 bg-red-500 mt-1 rounded-full"
                    layoutId="mobileNavIndicator"
                  />
                )}
              </motion.div>
            </Link>
          ))}
        </div>
      </motion.div>
    </>
  );
};

export default AnimatedNavigation;