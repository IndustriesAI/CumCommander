import React from 'react';
import Link from 'next/link';
import { FaGithub, FaTwitter, FaInstagram, FaEnvelope } from 'react-icons/fa';

const Footer: React.FC = () => {
  const currentYear = new Date().getFullYear();
  
  return (
    <footer className="bg-gray-900 border-t border-gray-800 pt-12 pb-8 mt-16">
      <div className="container mx-auto px-4">
        {/* Footer main content */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
          {/* Column 1: About */}
          <div>
            <h3 className="text-lg font-bold text-white mb-4">About VibeStream</h3>
            <p className="text-gray-400 text-sm leading-relaxed">
              VibeStream is an adult content aggregation platform bringing you the best videos from around the web, categorized and curated for your enjoyment.
            </p>
          </div>
          
          {/* Column 2: Quick Links */}
          <div>
            <h3 className="text-lg font-bold text-white mb-4">Quick Links</h3>
            <ul className="space-y-2">
              <li>
                <Link
                  href="/"
                  className="text-gray-400 hover:text-blue-400 transition-colors text-sm"
                >
                  Home
                </Link>
              </li>
              <li>
                <Link
                  href="/categories"
                  className="text-gray-400 hover:text-blue-400 transition-colors text-sm"
                >
                  Categories
                </Link>
              </li>
              <li>
                <Link
                  href="/trending"
                  className="text-gray-400 hover:text-blue-400 transition-colors text-sm"
                >
                  Trending
                </Link>
              </li>
              <li>
                <Link
                  href="/newest"
                  className="text-gray-400 hover:text-blue-400 transition-colors text-sm"
                >
                  Newest
                </Link>
              </li>
            </ul>
          </div>
          
          {/* Column 3: Legal */}
          <div>
            <h3 className="text-lg font-bold text-white mb-4">Legal</h3>
            <ul className="space-y-2">
              <li>
                <Link
                  href="/terms"
                  className="text-gray-400 hover:text-blue-400 transition-colors text-sm"
                >
                  Terms of Service
                </Link>
              </li>
              <li>
                <Link
                  href="/privacy"
                  className="text-gray-400 hover:text-blue-400 transition-colors text-sm"
                >
                  Privacy Policy
                </Link>
              </li>
              <li>
                <Link
                  href="/dmca"
                  className="text-gray-400 hover:text-blue-400 transition-colors text-sm"
                >
                  DMCA
                </Link>
              </li>
              <li>
                <Link
                  href="/2257"
                  className="text-gray-400 hover:text-blue-400 transition-colors text-sm"
                >
                  2257 Statement
                </Link>
              </li>
            </ul>
          </div>
          
          {/* Column 4: Contact */}
          <div>
            <h3 className="text-lg font-bold text-white mb-4">Connect With Us</h3>
            <div className="flex space-x-4">
              <a
                href="https://github.com"
                target="_blank"
                rel="noopener noreferrer"
                className="text-gray-400 hover:text-blue-400 transition-colors"
                aria-label="GitHub"
              >
                <FaGithub size={20} />
              </a>
              <a
                href="https://twitter.com"
                target="_blank"
                rel="noopener noreferrer"
                className="text-gray-400 hover:text-blue-400 transition-colors"
                aria-label="Twitter"
              >
                <FaTwitter size={20} />
              </a>
              <a
                href="https://instagram.com"
                target="_blank"
                rel="noopener noreferrer"
                className="text-gray-400 hover:text-blue-400 transition-colors"
                aria-label="Instagram"
              >
                <FaInstagram size={20} />
              </a>
              <a
                href="mailto:contact@vibestream.com"
                className="text-gray-400 hover:text-blue-400 transition-colors"
                aria-label="Email"
              >
                <FaEnvelope size={20} />
              </a>
            </div>
            <p className="text-gray-500 text-xs mt-4">
              For business inquiries: contact@vibestream.com
            </p>
          </div>
        </div>
        
        {/* Copyright and bottom bar */}
        <div className="border-t border-gray-800 pt-6 mt-6 flex flex-col md:flex-row justify-between items-center">
          <p className="text-gray-500 text-sm">
            &copy; {currentYear} VibeStream. All Rights Reserved.
          </p>
          <p className="text-gray-500 text-xs mt-2 md:mt-0">
            This website contains age-restricted materials. If you are under the age of 18 years, or under the age of majority in your location, you do not have permission to enter this website.
          </p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;