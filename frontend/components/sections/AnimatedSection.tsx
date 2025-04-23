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
const titleVariants = {
  hidden: { opacity: 0, y: 15 },
  visible: {
    opacity: 1,
    y: 0,
    transition: {
      duration: 0.5,
      ease: "easeOut"
    }
  }
};

const linkVariants = {
  hidden: { opacity: 0, x: -10 },
  visible: {
    opacity: 1,
    x: 0,
    transition: {
      duration: 0.5,
      delay: 0.2,
      ease: "easeOut"
    }
  },
  hover: {
    x: 5,
    color: "#60a5fa", // Equivalent to text-blue-400 hover effect
    transition: {
      duration: 0.2
    }
  }
};

const contentVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      duration: 0.6,
      delay: 0.3,
      ease: "easeOut"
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
    <section className={`mb-12 ${className}`}>
      <div className="flex justify-between items-center mb-6">
        <motion.h2 
          className="text-2xl font-bold"
          variants={titleVariants}
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true, margin: "-50px" }}
        >
          {title}
        </motion.h2>
        
        {viewAllLink && (
          <Link href={viewAllLink} legacyBehavior>
            <motion.a 
              className="flex items-center text-blue-400 hover:text-blue-300 transition-colors"
              variants={linkVariants}
              initial="hidden"
              whileInView="visible"
              whileHover="hover"
              viewport={{ once: true, margin: "-50px" }}
            >
              <span className="mr-2">View All</span>
              <FaArrowRight size={14} />
            </motion.a>
          </Link>
        )}
      </div>
      
      <motion.div
        variants={contentVariants}
        initial="hidden"
        whileInView="visible"
        viewport={{ once: true, margin: "-50px" }}
      >
        {children}
      </motion.div>
    </section>
  );
}