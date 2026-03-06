import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'CiteSync — AI Manuscript Formatter',
  description: 'Automated formatting and compliance scoring for academic manuscripts.',
  keywords: ['academic formatting', 'APA', 'IEEE', 'citation', 'manuscript', 'research paper'],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body suppressHydrationWarning>{children}</body>
    </html>
  );
}
