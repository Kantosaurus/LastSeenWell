import type { Metadata } from "next";
import { Anton, Instrument_Sans, Instrument_Serif } from "next/font/google";
import "./globals.css";
import { Header } from "./header";
import { Footer } from "./footer";

const anton = Anton({ variable: "--font-anton", weight: "400", subsets: ["latin"] });
const instrumentSans = Instrument_Sans({ variable: "--font-instrument-sans", subsets: ["latin"] });
const instrument = Instrument_Serif({ variable: "--font-instrument", weight: "400", style: ["normal", "italic"], subsets: ["latin"] });

export const metadata: Metadata = {
  metadataBase: new URL("https://lsw.wooainsley.com"),
  title: { default: "Last Seen Well", template: "%s · Last Seen Well" },
  description:
    "A story-driven game set in a city that rents out copies of its dead. Three lives, one month. Free to download for Linux.",
};

const themeScript = `document.documentElement.dataset.js="";try{document.documentElement.dataset.theme=localStorage.getItem("theme")||(matchMedia("(prefers-color-scheme: light)").matches?"light":"dark")}catch(e){}`;

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={`${anton.variable} ${instrumentSans.variable} ${instrument.variable} antialiased`} suppressHydrationWarning>
      <head>
        {/* Pick the theme before first paint: the saved choice, else the system setting. No JS = dark.
            data-js lets CSS keep the hero's loader and scroll track for visitors with JS. */}
        <script dangerouslySetInnerHTML={{ __html: themeScript }} />
      </head>
      <body className="font-sans">
        <Header />
        <main>{children}</main>
        <Footer />
      </body>
    </html>
  );
}
