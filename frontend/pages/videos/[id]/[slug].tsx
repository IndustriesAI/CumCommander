import VideoPage from './index';

// This is just a wrapper that renders the main video page component
// The getServerSideProps in the index.tsx file handles the slug validation
export default VideoPage;

// Export getServerSideProps from index.tsx
export { getServerSideProps } from './index';