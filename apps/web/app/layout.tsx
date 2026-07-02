import "./globals.css";
import type { Metadata } from "next";
import { SiteShell } from "../components/layout";

export const metadata: Metadata = {
  title: "NyaySetu",
  description: "AI-guided legal support, lawyer matchmaking, and legal document drafting for India.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>
        <style>{`:root { --header-h: 68px; }`}</style>
        <SiteShell>{children}</SiteShell>
      </body>
    </html>
  );
}
