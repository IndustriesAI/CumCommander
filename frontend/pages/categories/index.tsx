import { useState, useEffect } from 'react';
import { GetServerSideProps } from 'next';
import { motion } from 'framer-motion';
import { BiSearch, BiCategory } from 'react-icons/bi';
import AnimatedLayout from '../../components/layout/AnimatedLayout';
import EnhancedCategoryGrid from '../../components/categories/EnhancedCategoryGrid';
import { staggerContainer, fadeInScale, slideInBottom } from '../../utils/animations';

interface Category {
  id: number;
  name: string;
  slug: string;
  description?: string;
  is_active: boolean;
  video_count?: number;
}

interface CategoriesPageProps {
  categories: Category[];
}

export default function CategoriesPage({ categories }: CategoriesPageProps) {
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [filteredCategories, setFilteredCategories] = useState<Category[]>(categories);
  const [isSearchFocused, setIsSearchFocused] = useState<boolean>(false);

  // Filter categories based on search query
  useEffect(() => {
    if (!searchQuery) {
      setFilteredCategories(categories);
      return;
    }

    const filtered = categories.filter(
      category =>
        category.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        (category.description && category.description.toLowerCase().includes(searchQuery.toLowerCase()))
    );
    
    setFilteredCategories(filtered);
  }, [searchQuery, categories]);

  return (
    <AnimatedLayout
      title="Browse Categories - VibeStream"
      description="Discover content by category on VibeStream"
    >
      {/* Hero Section */}
      <motion.section 
        className="mb-10"
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <div className="relative rounded-xl overflow-hidden bg-gradient-to-r from-purple-800 to-blue-800 h-64">
          <div className="absolute inset-0 bg-grid-pattern opacity-20"></div>
          
          <div className="absolute inset-0 flex flex-col justify-center items-center p-6 text-center">
            <motion.div
              className="bg-red-600 rounded-full p-4 mb-4"
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ 
                type: "spring", 
                stiffness: 300, 
                damping: 15, 
                delay: 0.2 
              }}
            >
              <BiCategory className="text-white text-3xl" />
            </motion.div>
            
            <motion.h1 
              className="text-4xl font-bold mb-2 text-white"
              variants={slideInBottom}
              initial="hidden"
              animate="show"
              transition={{ delay: 0.3 }}
            >
              Explore Categories
            </motion.h1>
            
            <motion.p 
              className="text-lg text-white opacity-90 max-w-2xl mb-6"
              variants={slideInBottom}
              initial="hidden"
              animate="show"
              transition={{ delay: 0.4 }}
            >
              Discover videos organized by genre, theme, and interest
            </motion.p>
            
            {/* Search box */}
            <motion.div 
              className={`relative w-full max-w-lg transition-all duration-300 ${isSearchFocused ? 'scale-105' : 'scale-100'}`}
              variants={fadeInScale}
              initial="hidden"
              animate="show"
              transition={{ delay: 0.5 }}
            >
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onFocus={() => setIsSearchFocused(true)}
                onBlur={() => setIsSearchFocused(false)}
                placeholder="Search categories..."
                className="w-full py-3 px-5 pl-12 rounded-full bg-white bg-opacity-20 backdrop-blur-sm text-white placeholder-white placeholder-opacity-70 border border-white border-opacity-30 focus:outline-none focus:ring-2 focus:ring-white focus:ring-opacity-50 focus:bg-opacity-30"
              />
              <BiSearch className="absolute left-4 top-1/2 transform -translate-y-1/2 text-white text-xl" />
            </motion.div>
          </div>
        </div>
      </motion.section>

      {/* Categories Section */}
      <motion.section 
        className="mb-10"
        variants={staggerContainer}
        initial="hidden"
        animate="show"
      >
        <motion.div variants={fadeInScale}>
          <EnhancedCategoryGrid 
            categories={filteredCategories} 
            loading={false}
          />
        </motion.div>
        
        {filteredCategories.length === 0 && (
          <motion.div 
            className="text-center py-12"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.3 }}
          >
            <h3 className="text-xl text-gray-400 mb-4">No categories found</h3>
            <p className="text-gray-500">Try a different search term or browse all categories by clearing your search.</p>
            
            <motion.button
              onClick={() => setSearchQuery('')}
              className="mt-6 bg-red-600 hover:bg-red-700 text-white font-medium py-2 px-6 rounded-full"
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              Clear Search
            </motion.button>
          </motion.div>
        )}
      </motion.section>

      {/* Category Quick Facts */}
      <motion.section 
        className="mb-10"
        variants={staggerContainer}
        initial="hidden"
        animate="show"
        transition={{ delayChildren: 0.5 }}
      >
        <h2 className="text-2xl font-bold mb-6">Category Quick Facts</h2>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <motion.div 
            className="bg-gray-800 rounded-lg p-6 text-center"
            variants={fadeInScale}
          >
            <div className="text-4xl font-bold text-red-500 mb-2">{categories.length}</div>
            <div className="text-gray-400">Total Categories</div>
          </motion.div>
          
          <motion.div 
            className="bg-gray-800 rounded-lg p-6 text-center"
            variants={fadeInScale}
          >
            <div className="text-4xl font-bold text-blue-500 mb-2">
              {categories.reduce((total, category) => total + (category.video_count || 0), 0).toLocaleString()}
            </div>
            <div className="text-gray-400">Total Videos</div>
          </motion.div>
          
          <motion.div 
            className="bg-gray-800 rounded-lg p-6 text-center"
            variants={fadeInScale}
          >
            <div className="text-4xl font-bold text-purple-500 mb-2">
              {categories.length > 0
                ? Math.max(...categories.map(c => c.video_count || 0)).toLocaleString()
                : 0}
            </div>
            <div className="text-gray-400">Most Videos in a Category</div>
          </motion.div>
        </div>
      </motion.section>
    </AnimatedLayout>
  );
}

export const getServerSideProps: GetServerSideProps = async () => {
  try {
    const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/categories`);
    
    if (!response.ok) {
      throw new Error(`Failed to fetch categories: ${response.statusText}`);
    }
    
    const categories = await response.json();
    
    return {
      props: {
        categories
      }
    };
  } catch (error) {
    console.error('Error fetching categories:', error);
    return {
      props: {
        categories: []
      }
    };
  }
};