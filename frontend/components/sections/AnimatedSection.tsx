import React from 'react';
import { motion } from 'framer-motion';
import Link from 'next/link';
import { FaArrowRight } from 'react-icons/fa';

interface AnimatedSectionProps {
  title: string;
  viewAllLink?: string;
  className?: string;
  children: React.ReactNode;
}

// Animation variants
const sectionVariants = {
  hidden: { opacity: 0, y: 30 },
  visible: {
    opacity: 1,
    y: 0,
    transition: {
      duration: 0.5,
      when: "beforeChildren",
      staggerChildren: 0.2
    }
  }
};

const titleVariants = {
  hidden: { opacity: 0, x: -20 },
  visible: {
    opacity: 1,
    x: 0,
    transition: {
      duration: 0.3,
      ease: "easeOut"
    }
  }
};

const linkVariants = {
  hidden: { opacity: 0, x: 20 },
  visible: {
    opacity: 1,
    x: 0,
    transition: {
      duration: 0.3,
      ease: "easeOut"
    }
  },
  hover: {
    x: 5,
    color: "#60a5fa", // text-blue-400 hover
    transition: {
      duration: 0.2,
      ease: "easeInOut"
    }
  }
};

export default function AnimatedSection({
  title,
  viewAllLink,
  className = '',
  children
}: AnimatedSectionProps) {
  return (
    <motion.section
      className={`mb-12 ${className}`}
      variants={sectionVariants}
      initial="hidden"
      whileInView="visible"
      viewport={{ once: true, amount: 0.1 }}
    >
      <div className="flex justify-between items-center mb-6">
        <motion.h2 
          className="text-2xl font-bold"
          variants={titleVariants}
        >
          {title}
        </motion.h2>
        
        {viewAllLink && (
          <Link href={viewAllLink} legacyBehavior>
            <motion.a 
              className="flex items-center text-blue-400 hover:text-blue-300"
              variants={linkVariants}
              whileHover="hover"
            >
              <span className="mr-2">View All</span>
              <motion.span
                whileHover={{ x: 5 }}
                transition={{ duration: 0.2 }}
              >
                <FaArrowRight size={14} />
              </motion.span>
            </motion.a>
          </Link>
        )}
      </div>
      
      {children}
    </motion.section>
  );
}