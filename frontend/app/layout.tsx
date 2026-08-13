import type { Metadata } from "next";
import "./globals.css";
import { DisclaimerFooter } from "@/components/disclaimer-footer";

export const metadata: Metadata = {
  title: "Construction Document Summariser",
  description:
    "Upload QLD construction documents for plain-language summaries.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body
        className="flex flex-col min-h-screen"
        style={{ background: "var(--ks-lacquer)" }}
      >
        <main className="flex-1 flex flex-col">{children}</main>
        <DisclaimerFooter />
      </body>
    </html>
  );
}
