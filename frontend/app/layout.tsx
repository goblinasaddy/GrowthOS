import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'GrowthOS — Autonomous Merchant Growth Scientist',
  description: 'Closed-loop autonomous merchant growth scientist with deterministic Agent Firewall governance.',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" className="dark">
      <body className="bg-slate-950 text-slate-100 min-h-screen antialiased">
        {children}
      </body>
    </html>
  )
}
