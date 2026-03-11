import type { Metadata } from "next";
import "@/styles/globals.css";

export const metadata: Metadata = {
  title: "System Design Playground",
  description: "Design distributed systems and simulate performance metrics",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
