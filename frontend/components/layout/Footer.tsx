import Link from 'next/link';
import { FaGithub, FaTwitter, FaInstagram, FaYoutube } from 'react-icons/fa';

export default function Footer() {
  return (
    <footer className="bg-gray-800 text-white py-8">
      <div className="container mx-auto px-4">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          {/* Brand & Info */}
          <div className="col-span-1 md:col-span-1">
            <Link href="/" legacyBehavior>
              <a className="inline-block mb-4">
                <span className="text-xl font-bold">Vibe<span className="text-blue-400">Stream</span></span>
              </a>
            </Link>
            <p className="text-gray-400 text-sm mb-4">
              Discover and enjoy the best video content. VibeStream offers a premium viewing experience with content from around the world.
            </p>
            <div className="flex space-x-4">
              <a href="https://github.com" target="_blank" rel="noopener noreferrer" className="text-gray-400 hover:text-white transition-colors">
                <FaGithub size={20} />
              </a>
              <a href="https://twitter.com" target="_blank" rel="noopener noreferrer" className="text-gray-400 hover:text-white transition-colors">
                <FaTwitter size={20} />
              </a>
              <a href="https://instagram.com" target="_blank" rel="noopener noreferrer" className="text-gray-400 hover:text-white transition-colors">
                <FaInstagram size={20} />
              </a>
              <a href="https://youtube.com" target="_blank" rel="noopener noreferrer" className="text-gray-400 hover:text-white transition-colors">
                <FaYoutube size={20} />
              </a>
            </div>
          </div>

          {/* Quick Links */}
          <div className="col-span-1">
            <h3 className="font-bold mb-4 text-lg">Quick Links</h3>
            <ul className="space-y-2">
              <li>
                <Link href="/" legacyBehavior>
                  <a className="text-gray-400 hover:text-white transition-colors">Home</a>
                </Link>
              </li>
              <li>
                <Link href="/trending" legacyBehavior>
                  <a className="text-gray-400 hover:text-white transition-colors">Trending</a>
                </Link>
              </li>
              <li>
                <Link href="/categories" legacyBehavior>
                  <a className="text-gray-400 hover:text-white transition-colors">Categories</a>
                </Link>
              </li>
              <li>
                <Link href="/featured" legacyBehavior>
                  <a className="text-gray-400 hover:text-white transition-colors">Featured</a>
                </Link>
              </li>
            </ul>
          </div>

          {/* Legal */}
          <div className="col-span-1">
            <h3 className="font-bold mb-4 text-lg">Legal</h3>
            <ul className="space-y-2">
              <li>
                <Link href="/terms" legacyBehavior>
                  <a className="text-gray-400 hover:text-white transition-colors">Terms of Service</a>
                </Link>
              </li>
              <li>
                <Link href="/privacy" legacyBehavior>
                  <a className="text-gray-400 hover:text-white transition-colors">Privacy Policy</a>
                </Link>
              </li>
              <li>
                <Link href="/content-policy" legacyBehavior>
                  <a className="text-gray-400 hover:text-white transition-colors">Content Policy</a>
                </Link>
              </li>
              <li>
                <Link href="/dmca" legacyBehavior>
                  <a className="text-gray-400 hover:text-white transition-colors">DMCA</a>
                </Link>
              </li>
            </ul>
          </div>

          {/* Contact & Support */}
          <div className="col-span-1">
            <h3 className="font-bold mb-4 text-lg">Support</h3>
            <ul className="space-y-2">
              <li>
                <Link href="/contact" legacyBehavior>
                  <a className="text-gray-400 hover:text-white transition-colors">Contact Us</a>
                </Link>
              </li>
              <li>
                <Link href="/faq" legacyBehavior>
                  <a className="text-gray-400 hover:text-white transition-colors">FAQ</a>
                </Link>
              </li>
              <li>
                <Link href="/report-content" legacyBehavior>
                  <a className="text-gray-400 hover:text-white transition-colors">Report Content</a>
                </Link>
              </li>
              <li>
                <Link href="/premium" legacyBehavior>
                  <a className="text-gray-400 hover:text-white transition-colors">Premium</a>
                </Link>
              </li>
            </ul>
          </div>
        </div>

        <div className="border-t border-gray-700 mt-8 pt-6 text-sm text-gray-500 flex flex-col md:flex-row justify-between items-center">
          <p>&copy; {new Date().getFullYear()} VibeStream. All rights reserved.</p>
          <p className="mt-2 md:mt-0">
            <Link href="/terms" legacyBehavior>
              <a className="text-gray-500 hover:text-gray-400 mr-4">Terms</a>
            </Link>
            <Link href="/privacy" legacyBehavior>
              <a className="text-gray-500 hover:text-gray-400">Privacy</a>
            </Link>
          </p>
        </div>
      </div>
    </footer>
  );
}