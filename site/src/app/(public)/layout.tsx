import Brand from "@/components/brand/Brand";
import Theme from "@/components/ui/Theme";
import Link from "next/link";
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <>
      <header className="wrap row">
        <Brand />
        <nav>
          <Theme />
          <Link href="/sign-in">Sign in</Link>
        </nav>
      </header>
      <main>{children}</main>
      <footer className="wrap row">
        <Brand />
        <nav>
          <Link href="/privacy">Privacy</Link>
          <Link href="/terms">Terms</Link>
          <Link href="/ai">AI</Link>
          <Link href="https://github.com/Shmy1234/Axiom">CLI</Link>
        </nav>
      </footer>
    </>
  );
}
