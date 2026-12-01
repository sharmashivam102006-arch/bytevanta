import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import { SiteHeader } from "@/components/layout/site-header";
import { AuthProvider } from "@/context/auth-context";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "BYTEVANTA — Code. Judge. Grow.",
  description:
    "BYTEVANTA is an online coding and algorithm practice platform with automated judging.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="en"
      className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col bg-background text-foreground">
        <AuthProvider>
          <SiteHeader />
          <main className="flex-1">{children}</main>
        </AuthProvider>
        <footer className="border-t border-border py-6">
          <p className="mx-auto max-w-5xl px-6 text-sm text-muted">
            BYTEVANTA — Stage 3A: the code editor is live. Code judging
            arrives in a later Stage 3 milestone.
          </p>
        </footer>
      </body>
    </html>
  );
}
