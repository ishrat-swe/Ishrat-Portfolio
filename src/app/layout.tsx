import type { Metadata } from "next";
import { Manrope, Space_Grotesk } from "next/font/google";
import "./globals.css";
import Navigation from "./components/Navigation";

const manrope = Manrope({
  subsets: ["latin"],
  variable: "--font-body",
});

const spaceGrotesk = Space_Grotesk({
  subsets: ["latin"],
  variable: "--font-display",
});

export const metadata: Metadata = {
  title: "Ishrat Jahan Rintu | Software Engineer",
  description:
    "Portfolio of Ishrat Jahan Rintu, Software Engineer focused on scalable web products and AI-enabled applications.",
};

// Applies the saved or system theme before the first paint, so dark mode never
// flashes white. ThemeToggle keeps it in sync after React has loaded.
const themeScript = `(function(){var t=null;try{t=localStorage.getItem("theme")}catch(e){}if(t==="dark"||(t!=="light"&&window.matchMedia("(prefers-color-scheme: dark)").matches))document.documentElement.classList.add("dark")})()`;

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    // The script above may add a class to <html> before React hydrates.
    <html lang='en' suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeScript }} />
      </head>
      <body className={`${manrope.variable} ${spaceGrotesk.variable}`}>
        <a href="#main-content" className="skip-link">Skip to content</a>
        <Navigation />
        {children}
      </body>
    </html>
  );
}
