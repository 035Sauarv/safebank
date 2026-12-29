"use client";

import { useRouter } from "next/navigation";
import { FormEvent, useState } from "react";
import Logo from "@/components/Logo";
import PaymentArt from "@/components/PaymentArt";
import { explain, loginWithDevice } from "@/lib/passkeys";
import "./login.css";

export default function LoginPage() {
  const router = useRouter();
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function deviceLogin() {
    setError("");
    setLoading(true);
    try {
      await loginWithDevice();
      router.push("/home");
    } catch (problem) {
      setError(explain(problem));
      setLoading(false);
    }
  }

  async function passwordLogin(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setLoading(true);
    const form = new FormData(event.currentTarget);

    try {
      const response = await fetch("/api/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email: form.get("email"),
          password: form.get("password"),
        }),
      });
      if (response.ok) {
        router.push("/home");
        return;
      }
      setError((await response.json()).detail);
    } catch {
      setError("Something went wrong, try again");
    }
    setLoading(false);
  }

  return (
    <div className="login">
      <section className="login-side">
        <div className="brand">
          <Logo shield="#ffffff" size={46} /> SafeBank
        </div>
        <div>
          <PaymentArt />
          <h1>Your money waits until you&apos;re sure.</h1>
          <p>Large payments to someone new are held for 30 minutes, so you can cancel them.</p>
        </div>
        <p>Learning project. No real money.</p>
      </section>

      <main className="login-main">
        <form className="login-form" onSubmit={passwordLogin}>
          <h2>Log in</h2>
          <button type="button" className="button device-button" onClick={deviceLogin} disabled={loading}>
            Use fingerprint or PIN
          </button>
          <p className="or">or use your password</p>
          <label htmlFor="email">Email</label>
          <input id="email" name="email" type="email" autoComplete="username" required />
          <label htmlFor="password">Password</label>
          <input
            id="password"
            name="password"
            type="password"
            autoComplete="current-password"
            required
          />
          <button className="button password-button" disabled={loading}>
            Log in with password
          </button>
          <p className="error" role="alert">{error}</p>
          <p className="hint">Login locks for 15 minutes after 5 wrong tries.</p>
        </form>
      </main>
    </div>
  );
}
