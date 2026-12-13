import localFont from "next/font/local";
import "../theme/tokens.css";
import type { Metadata } from "next";
const display = localFont({
  src: "../../node_modules/@fontsource-variable/fraunces/files/fraunces-latin-wght-normal.woff2",
  variable: "--display",
});
const body = localFont({
  src: "../../node_modules/@fontsource-variable/inter/files/inter-latin-wght-normal.woff2",
  variable: "--body",
});
const mono = localFont({
  src: "../../node_modules/@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-400-normal.woff2",
  variable: "--mono",
  preload: false,
});
export const metadata: Metadata = {
  title: "Axiom · Experiment notebook",
  description:
    "Replay simulated experiments and see when a confident model gets the law wrong.",
  icons: {
    icon: ["/brand/mark.svg", "/brand/16.png", "/brand/32.png"],
    apple: "/brand/180.png",
  },
  openGraph: { images: ["/brand/preview.png"] },
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html
      lang="en"
      suppressHydrationWarning
      className={[display.variable, body.variable, mono.variable].join(" ")}
    >
      <body>
        <script
          dangerouslySetInnerHTML={{
            __html: `try{document.documentElement.dataset.theme=localStorage.theme||'system'}catch{};if('serviceWorker' in navigator)navigator.serviceWorker.register('/sw.js').catch(()=>{})`,
          }}
        />
        {children}
      </body>
    </html>
  );
}
