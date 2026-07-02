import type { Metadata } from "next";
import { ReactNode } from "react";

export const metadata: Metadata = {
  title: "LawGPT - AI Legal Assistant | NyaySetu",
  description:
    "Get instant answers to your Indian legal questions. LawGPT is powered by Gemini and specialises in Indian law - rights, procedures, and what to do next.",
};

// This layout intentionally has NO SiteShell wrapper so LawGPT
// can own the full viewport with its own header/sidebar.
export default function LawGptLayout({ children }: { children: ReactNode }) {
  return <>{children}</>;
}
