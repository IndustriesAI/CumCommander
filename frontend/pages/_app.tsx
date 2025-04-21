import '../styles/globals.css';
import type { AppProps } from 'next/app';
import { useEffect } from 'react';
import { useRouter } from 'next/router';

function MyApp({ Component, pageProps }: AppProps) {
  const router = useRouter();
  
  // Track page views (can be connected to analytics service)
  useEffect(() => {
    const handleRouteChange = (url: string) => {
      // In a real app, this would connect to an analytics service like Google Analytics
      console.log(`App navigated to: ${url}`);
    };
    
    router.events.on('routeChangeComplete', handleRouteChange);
    
    return () => {
      router.events.off('routeChangeComplete', handleRouteChange);
    };
  }, [router.events]);
  
  return <Component {...pageProps} />;
}

export default MyApp;