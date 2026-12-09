import type { NextConfig } from 'next';

const api = process.env.API_INTERNAL_URL || 'http://api:8000';
const nextConfig: NextConfig = {
  output: 'standalone',
  async rewrites() {
    return [{ source: '/api/:path*', destination: `${api}/api/:path*` }];
  },
};
export default nextConfig;
