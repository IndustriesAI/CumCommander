import Head from 'next/head';
import { ReactNode } from 'react';
import Header from './Header';
import Footer from './Footer';

interface LayoutProps {
  children: ReactNode;
  title?: string;
  description?: string;
  className?: string;
}

export default function Layout({
  children,
  title = 'VibeStream - Video Content Platform',
  description = 'Discover and enjoy the best video content on VibeStream',
  className = ''
}: LayoutProps) {
  return (
    <div className="flex flex-col min-h-screen bg-gray-900 text-white">
      <Head>
        <title>{title}</title>
        <meta name="description" content={description} />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link rel="icon" href="/favicon.ico" />
      </Head>
      
      <Header />
      
      <main className={`flex-grow container mx-auto px-4 pt-6 pb-12 ${className}`}>
        {children}
      </main>
      
      <Footer />
    </div>
  );
}