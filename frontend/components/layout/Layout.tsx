import React, { useState, useEffect } from 'react';
import Head from 'next/head';
import Header from './Header';
import Footer from './Footer';
import { Category } from '../../services/api';

interface LayoutProps {
  children: React.ReactNode;
  title?: string;
  description?: string;
  categories?: Category[];
}

const Layout: React.FC<LayoutProps> = ({
  children,
  title = 'VibeStream - Premium Video Content',
  description = 'Discover and enjoy premium video content from around the world.',
  categories = []
}) => {
  // Dark mode state
  const [isDarkMode, setIsDarkMode] = useState(false);
  
  // Initialize dark mode from localStorage on client side
  useEffect(() => {
    const savedDarkMode = localStorage.getItem('darkMode');
    const prefersDarkMode = window.matchMedia('(prefers-color-scheme: dark)').matches;
    
    if (savedDarkMode !== null) {
      setIsDarkMode(savedDarkMode === 'true');
    } else if (prefersDarkMode) {
      setIsDarkMode(true);
    }
  }, []);
  
  // Toggle dark mode and save preference
  const toggleDarkMode = () => {
    const newDarkMode = !isDarkMode;
    setIsDarkMode(newDarkMode);
    localStorage.setItem('darkMode', newDarkMode.toString());
  };
  
  // Update document class for dark mode
  useEffect(() => {
    if (isDarkMode) {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  }, [isDarkMode]);
  
  return (
    <>
      <Head>
        <title>{title}</title>
        <meta name="description" content={description} />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link rel="icon" href="/favicon.ico" />
        <meta property="og:title" content={title} />
        <meta property="og:description" content={description} />
        <meta property="og:type" content="website" />
        <meta name="twitter:card" content="summary_large_image" />
        <meta name="twitter:title" content={title} />
        <meta name="twitter:description" content={description} />
      </Head>
      
      <div className="flex flex-col min-h-screen bg-gray-100 dark:bg-dark-bg text-gray-900 dark:text-white">
        <Header categories={categories} isDarkMode={isDarkMode} toggleDarkMode={toggleDarkMode} />
        
        <main className="flex-grow">
          {children}
        </main>
        
        <Footer />
      </div>
    </>
  );
};

export default Layout;