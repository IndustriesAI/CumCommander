import Link from 'next/link';
import { FaArrowRight } from 'react-icons/fa';

interface SectionProps {
  title: string;
  viewAllLink?: string;
  className?: string;
  children: React.ReactNode;
}

export default function Section({
  title,
  viewAllLink,
  className = '',
  children
}: SectionProps) {
  return (
    <section className={`mb-12 ${className}`}>
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold">
          {title}
        </h2>
        
        {viewAllLink && (
          <Link href={viewAllLink} legacyBehavior>
            <a className="flex items-center text-blue-400 hover:text-blue-300 transition-colors">
              <span className="mr-2">View All</span>
              <FaArrowRight size={14} />
            </a>
          </Link>
        )}
      </div>
      
      <div>
        {children}
      </div>
    </section>
  );
}