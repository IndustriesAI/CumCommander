import React, { useEffect, useState } from 'react';
import { GetServerSideProps } from 'next';
import Layout from '../components/layout/Layout';
import VideoGrid from '../components/videos/VideoGrid';
import { Category, Video, categoriesApi, videosApi } from '../services/api';
import Link from 'next/link';
import { FiChevronRight } from 'react-icons/fi';

interface HomePageProps {
  categories?: Category[];
  featuredVideos?: Video[];
  trendingVideos?: Video[];
  newestVideos?: Video[];
  initialIsLoading?: boolean;
}

export const getServerSideProps: GetServerSideProps = async () => {
  // Try to fetch data on the server side
  try {
    const [categories, featuredVideos, trendingVideos, newestVideos] = await Promise.all([
      categoriesApi.getCategories(),
      videosApi.getFeaturedVideos(),
      videosApi.getTrendingVideos(1, 6),
      videosApi.getNewestVideos(1, 6),
    ]);

    return {
      props: {
        categories,
        featuredVideos,
        trendingVideos: trendingVideos.items,
        newestVideos: newestVideos.items,
        initialIsLoading: false,
      },
    };
  } catch (error) {
    console.error('Error fetching initial data:', error);
    // Return empty props if server-side fetching fails
    return {
      props: {
        initialIsLoading: true,
      },
    };
  }
};

const HomePage: React.FC<HomePageProps> = ({
  categories: initialCategories,
  featuredVideos: initialFeaturedVideos,
  trendingVideos: initialTrendingVideos,
  newestVideos: initialNewestVideos,
  initialIsLoading = false,
}) => {
  const [featuredVideos, setFeaturedVideos] = useState<Video[]>(initialFeaturedVideos || []);
  const [trendingVideos, setTrendingVideos] = useState<Video[]>(initialTrendingVideos || []);
  const [newestVideos, setNewestVideos] = useState<Video[]>(initialNewestVideos || []);
  const [isLoading, setIsLoading] = useState<boolean>(initialIsLoading);
  const [error, setError] = useState<string | null>(null);

  // Fetch data client-side if server-side fetching failed
  useEffect(() => {
    if (initialIsLoading) {
      const fetchData = async () => {
        setIsLoading(true);
        setError(null);

        try {
          const [featuredRes, trendingRes, newestRes] = await Promise.all([
            videosApi.getFeaturedVideos(),
            videosApi.getTrendingVideos(1, 6),
            videosApi.getNewestVideos(1, 6),
          ]);

          setFeaturedVideos(featuredRes);
          setTrendingVideos(trendingRes.items);
          setNewestVideos(newestRes.items);
        } catch (err) {
          console.error('Error fetching data:', err);
          setError('Failed to load content. Please try again later.');
        } finally {
          setIsLoading(false);
        }
      };

      fetchData();
    }
  }, [initialIsLoading]);

  const renderSectionHeader = (title: string, linkHref: string, linkText: string = 'View All') => (
    <div className="flex items-center justify-between mb-4">
      <h2 className="text-xl md:text-2xl font-bold text-gray-900 dark:text-white">{title}</h2>
      <Link
        href={linkHref}
        className="text-sm text-red-600 dark:text-red-400 hover:underline flex items-center"
      >
        {linkText}
        <FiChevronRight className="ml-1" size={16} />
      </Link>
    </div>
  );

  return (
    <Layout title="VibeStream - Premium Video Content" categories={initialCategories}>
      <div className="container mx-auto px-4 py-6">
        {/* Featured Videos */}
        <section className="mb-12">
          {renderSectionHeader('Featured Videos', '/featured')}
          <VideoGrid
            videos={featuredVideos}
            isLoading={isLoading}
            error={error}
            columns={4}
            size="medium"
            emptyMessage="No featured videos available"
          />
        </section>

        {/* Trending Videos */}
        <section className="mb-12">
          {renderSectionHeader('Trending Now', '/trending')}
          <VideoGrid
            videos={trendingVideos}
            isLoading={isLoading}
            error={error}
            columns={3}
            size="medium"
            emptyMessage="No trending videos available"
          />
        </section>

        {/* Newest Videos */}
        <section className="mb-12">
          {renderSectionHeader('Newest Videos', '/newest')}
          <VideoGrid
            videos={newestVideos}
            isLoading={isLoading}
            error={error}
            columns={3}
            size="medium"
            emptyMessage="No new videos available"
          />
        </section>
      </div>
    </Layout>
  );
};

export default HomePage;