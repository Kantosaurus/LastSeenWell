import type { Metadata } from "next";
import { Anton, Arimo, Instrument_Serif } from "next/font/google";
import "./globals.css";

const anton = Anton({ variable: "--font-anton", weight: "400", subsets: ["latin"] });
const arimo = Arimo({ variable: "--font-arimo", subsets: ["latin"] });
const instrument = Instrument_Serif({ variable: "--font-instrument", weight: "400", style: ["normal", "italic"], subsets: ["latin"] });

export const metadata: Metadata = {
  metadataBase: new URL("https://lsw.wooainsley.com"),
  title: "Last Seen Well",
  description:
    "A story-driven game set in a city that rents out copies of its dead. Three lives, one month. Free to download for Linux.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={`${anton.variable} ${arimo.variable} ${instrument.variable} antialiased`}>
      <body className="font-sans">{children}</body>
    </html>
  );
}
