import { AppProps } from 'next/app';
import { useEffect } from 'react';
import Head from 'next/head';
import Layout from '../components/layout/Layout';
import { DataProvider } from '../services/store';
import '../styles/globals.css';

function MyApp({ Component, pageProps }: AppProps) {
  // Fix issue with server-side rendering of motion animations
  useEffect(() => {
    const style = document.getElementById('server-side-styles');
    if (style) {
      style.parentNode?.removeChild(style);
    }
  }, []);

  return (
    <>
      <Head>
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <meta name="theme-color" content="#111827" />
        <link rel="icon" href="/favicon.ico" />
        <title>VibeStream - Watch Amazing Videos</title>
      </Head>
      <DataProvider>
        <Layout>
          <Component {...pageProps} />
        </Layout>
      </DataProvider>
    </>
  );
}

export default MyApp;