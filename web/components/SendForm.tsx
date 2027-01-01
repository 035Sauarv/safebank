"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useRef, useState } from "react";
import type { Company } from "@/lib/companies";
import { rupees } from "@/lib/format";

const RESULTS: Record<string, { title: string; text: string }> = {
  COMPLETED: { title: "Money sent", text: "The payment is complete." },
  WAITING_APPROVAL: { title: "Waiting for approval", text: "A checker in your company must approve it." },
  BLOCKED: { title: "Payment blocked", text: "It looked unusual, so we stopped it. The money is safe." },
  FAILED: { title: "Payment not sent", text: "There is not enough money for this payment." },
};
const TRY_AGAIN = "Something went wrong, try again";

export default function SendForm({ companies }: { companies: Company[] }) {
  const router = useRouter();
  const paymentId = useRef<string | null>(null);
  const [from, setFrom] = useState("");
  const [account, setAccount] = useState("");
  const [name, setName] = useState("");
  const [amount, setAmount] = useState("");
  const [step, setStep] = useState<"form" | "review" | "result">("form");
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const paise = Math.round(Number(amount) * 100);
  const company = companies.find((item) => String(item.account_id) === from);

  async function review(event: FormEvent) {
    event.preventDefault();
    if (!/^\d+$/.test(account)) return setError("Enter an account number");
    if (!/^\d+(\.\d{1,2})?$/.test(amount) || paise <= 0) return setError("Enter a valid amount");
    setError("");
    setLoading(true);
    try {
      const response = await fetch(`/api/name?account=${account}`);
      const data = await response.json();
      if (response.status === 401) return router.push("/");
      if (!response.ok) {
        return setError(typeof data.detail === "string" ? data.detail : TRY_AGAIN);
      }
      setName(data.name);
      paymentId.current = crypto.randomUUID();
      setStep("review");
    } catch {
      setError(TRY_AGAIN);
    } finally {
      setLoading(false);
    }
  }

  async function approve() {
    setError("");
    setLoading(true);
    try {
      const response = await fetch("/api/payments", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          payment_id: paymentId.current,
          from_account_id: company?.account_id,
          to_account_id: Number(account),
          amount: paise,
        }),
      });
      const data = await response.json();
      if (response.status === 401) return router.push("/");
      if (!response.ok) {
        return setError(typeof data.detail === "string" ? data.detail : TRY_AGAIN);
      }
      if (data.status === "HELD") return router.push(`/payment?id=${data.id}`);
      setStatus(data.status);
      setStep("result");
    } catch {
      setError("Something went wrong. Try again, you will not be charged twice.");
    } finally {
      setLoading(false);
    }
  }

  if (step === "result") {
    const result = RESULTS[status] ?? { title: "Payment received", text: "We are still processing it. Do not send it again. Check Home in a minute." };
    return (
      <section className={`send-card result ${status.toLowerCase()}`} role="status">
        <h1>{result.title}</h1>
        <p className="send-amount">{rupees(paise)}</p>
        <p>To {name}. {result.text}</p>
        <Link href="/home" className="button send-link">Back to Home</Link>
      </section>
    );
  }

  if (step === "review") {
    return (
      <section className="send-card">
        <h1>Check before you {company ? "submit" : "approve"}</h1>
        <dl>
          <div><dt>From</dt><dd>{company?.name ?? "My account"}</dd></div>
          <div><dt>Name</dt><dd>{name}</dd></div>
          <div><dt>Account</dt><dd>{account}</dd></div>
          <div><dt>Amount</dt><dd>{rupees(paise)}</dd></div>
        </dl>
        <button className="button" onClick={approve} disabled={loading}>
          {loading ? "Sending..." : company ? "Send for approval" : `Pay ${name} ${rupees(paise)}`}
        </button>
        <button className="send-back" onClick={() => setStep("form")} disabled={loading}>
          Go back
        </button>
        <p className="error" role="alert">{error}</p>
      </section>
    );
  }

  return (
    <form className="send-card" onSubmit={review}>
      <h1>Send money</h1>
      {companies.length > 0 && (
        <>
          <label htmlFor="from">Pay from</label>
          <select id="from" value={from} onChange={(e) => setFrom(e.target.value)}>
            <option value="">My account</option>
            {companies.map((item) => (
              <option key={item.account_id} value={item.account_id}>{item.name}</option>
            ))}
          </select>
        </>
      )}
      <label htmlFor="account">Account number</label>
      <input id="account" inputMode="numeric" value={account} onChange={(e) => setAccount(e.target.value.trim())} />
      <label htmlFor="amount">Amount in rupees</label>
      <input id="amount" className="big-input" inputMode="decimal" value={amount} onChange={(e) => setAmount(e.target.value.trim())} />
      <button className="button" disabled={loading}>{loading ? "Checking..." : "Continue"}</button>
      <p className="error" role="alert">{error}</p>
    </form>
  );
}
