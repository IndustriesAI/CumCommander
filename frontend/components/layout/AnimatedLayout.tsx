import React, { ReactNode } from 'react';
import Head from 'next/head';
import { motion, AnimatePresence } from 'framer-motion';
import AnimatedNavigation from './AnimatedNavigation';
import { pageTransition } from '../../utils/animations';

interface LayoutProps {
  children: ReactNode;
  title?: string;
  description?: string;
  className?: string;
}

const AnimatedLayout: React.FC<LayoutProps> = ({
  children,
  title = 'VibeStream - Video Content Platform',
  description = 'Discover and watch the latest trending videos on VibeStream',
  className = '',
}) => {
  return (
    <>
      <Head>
        <title>{title}</title>
        <meta name="description" content={description} />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link rel="icon" href="/favicon.ico" />
      </Head>

      <div className="min-h-screen bg-gray-950 text-white flex flex-col">
        <AnimatedNavigation />
        
        <AnimatePresence mode="wait">
          <motion.main
            className={`container mx-auto px-4 pb-20 md:pb-8 flex-grow ${className}`}
            variants={pageTransition}
            initial="hidden"
            animate="show"
            exit="exit"
            key={title} // Re-animate when title changes (page change)
          >
            {children}
          </motion.main>
        </AnimatePresence>

        <motion.footer
          className="mt-auto py-6 border-t border-gray-800"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 1, duration: 0.5 }}
        >
          <div className="container mx-auto px-4 text-center text-gray-500 text-sm">
            <p>© {new Date().getFullYear()} VibeStream. All rights reserved.</p>
            <div className="flex justify-center space-x-4 mt-2">
              <motion.a 
                href="#" 
                className="hover:text-gray-300 transition-colors"
                whileHover={{ scale: 1.1 }}
                whileTap={{ scale: 0.95 }}
              >
                Terms
              </motion.a>
              <motion.a 
                href="#" 
                className="hover:text-gray-300 transition-colors"
                whileHover={{ scale: 1.1 }}
                whileTap={{ scale: 0.95 }}
              >
                Privacy
              </motion.a>
              <motion.a 
                href="#" 
                className="hover:text-gray-300 transition-colors"
                whileHover={{ scale: 1.1 }}
                whileTap={{ scale: 0.95 }}
              >
                Contact
              </motion.a>
            </div>
          </div>
        </motion.footer>
      </div>
    </>
  );
};

export default AnimatedLayout;