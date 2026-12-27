"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useRef, useState } from "react";
import { rupees } from "@/lib/format";

const RESULTS: Record<string, { title: string; text: string }> = {
    COMPLETED: { title: "Money sent", text: "The payment is complete." },
    HELD: { title: "Payment on hold", text: "This is a large payment to someone new, so it will be sent in 30 minutes." },
    BLOCKED: { title: "Payment blocked", text: "It looked unusual, so we stopped it. Your money is safe." },
    FAILED: { title: "Payment not sent", text: "You don't have enough money, or the account doesn't exist." },
};

export default function SendForm() {
    const router = useRouter();
    const paymentId = useRef<string | null>(null);
    const [account, setAccount] = useState("");
    const [amount, setAmount] = useState("");
    const [step, setStep] = useState<"form" | "review" | "result">("form");
    const [status, setStatus] = useState("");
    const [error, setError] = useState("");
    const [sending, setSending] = useState(false);

    const paise = Math.round(Number(amount) * 100);

    function review(event: FormEvent) {
        event.preventDefault();
        if (!/^\d+$/.test(account)) return setError("Enter an account number");
        if (!/^\d+(\.\d{1,2})?$/.test(amount) || paise <= 0) return setError("Enter a valid amount");
        setError("");
        paymentId.current = crypto.randomUUID();
        setStep("review");
    }

    async function approve() {
        setSending(true);
        setError("");
        try {
            const response = await fetch("/api/payments", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    payment_id: paymentId.current,
                    to_account_id: Number(account),
                    amount: paise,
                }),
            });
            const data = await response.json();
            if (response.status === 401) return router.push("/");
            if (response.ok) {
                setStatus(data.status);
                setStep("result");
            } else {
                setError(typeof data.detail === "string" ? data.detail : "Check the details and try again");
            }
        } catch {
            setError("Something went wrong. Try again, you won't be charged twice.");
        } finally {
            setSending(false);
        }
    }

    if (step === "result") {
        const result = RESULTS[status] ?? { title: "Payment received", text: `Status: ${status}` };
        return (
            <section className={`send-card result ${status.toLowerCase()}`} role="status">
                <h1>{result.title}</h1>
                <p className="send-amount">{rupees(paise)}</p>
                <p>{result.text}</p>
                <Link href="/home" className="button send-link">Back to Home</Link>
            </section>
        );
    }

    if (step === "review") {
        return (
            <section className="send-card">
                <h1>Check before you approve</h1>
                <dl>
                    <div><dt>To account</dt><dd>{account}</dd></div>
                    <div><dt>Amount</dt><dd>{rupees(paise)}</dd></div>
                </dl>
                <button className="button" onClick={approve} disabled={sending}>
                    {sending ? "Sending..." : `Approve ${rupees(paise)}`}
                </button>
                <button className="send-back" onClick={() => setStep("form")} disabled={sending}>
                    Go back
                </button>
                <p className="error" role="alert">{error}</p>
            </section>
        );
    }

    return (
        <form className="send-card" onSubmit={review}>
            <h1>Send money</h1>
            <label htmlFor="account">Account number</label>
            <input id="account" inputMode="numeric" value={account} onChange={(e) => setAccount(e.target.value.trim())} />
            <label htmlFor="amount">Amount in rupees</label>
            <input id="amount" className="big-input" inputMode="decimal" value={amount} onChange={(e) => setAmount(e.target.value.trim())} />
            <button className="button">Continue</button>
            <p className="error" role="alert">{error}</p>
        </form>
    );
}