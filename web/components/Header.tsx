import Link from "next/link";
import Logo from "./Logo";

export default function Header() {
  return (
    <header className="header">
      <div className="header-inner">
        <Link href="/home" className="header-brand">
          <Logo /> SafeBank
        </Link>
        <nav className="nav" aria-label="Main">
          <Link href="/home">Home</Link>
          <Link href="/send">Send money</Link>
          <Link href="/company">Company</Link>
          <Link href="/approvals">Approvals</Link>
          <Link href="/security">Security</Link>
          <form action="/api/logout" method="post">
            <button className="nav-button">Log out</button>
          </form>
        </nav>
      </div>
    </header>
  );
}
