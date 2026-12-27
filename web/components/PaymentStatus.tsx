"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { rupees } from "@/lib/format";

export type Payment = {
    id: string;
    to_account_id: number;
    amount: number;
    status: string;
    updated_at: string;
};

const HOLD_MINUTES = 30;
const TITLES: Record<string, string> = {
    HELD: "is on hold",
    COMPLETED: "was sent",
    CANCELLED: "was cancelled",
    BLOCKED: "was blocked",
    FAILED: "was not sent",
};

export default function PaymentStatus({ payment }: { payment: Payment }) {
    const router = useRouter();
    const [now, setNow] = useState<number | null>(null);
    const [error, setError] = useState("");
    const [cancelling, setCancelling] = useState(false);
    const held = payment.status === "HELD";

    useEffect(() => {
        const update = () => setNow(Date.now());
        update();
        if (!held) return;
        const timer = setInterval(() => {
            update();
            router.refresh();
        }, 10_000);
        return () => clearInterval(timer);
    }, [held, router]);

    const endsAt = new Date(payment.updated_at).getTime() + HOLD_MINUTES * 60_000;
    const minutes = now === null ? HOLD_MINUTES : Math.max(0, Math.ceil((endsAt - now) / 60_000));

    async function cancel() {
        setCancelling(true);
        setError("");
        try {
            const response = await fetch("/api/payments/cancel", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ payment_id: payment.id }),
            });
            if (response.status === 401) return router.push("/");
            if (!response.ok) setError((await response.json()).detail);
            router.refresh();
        } catch {
            setError("Something went wrong, try again");
        } finally {
            setCancelling(false);
        }
    }

    return (
        <div className="payment">
            <section className={`payment-banner ${payment.status.toLowerCase()}`} role="status">
                <div>
                    <h1>
                        {rupees(payment.amount)} to account {payment.to_account_id}{" "}
                        {TITLES[payment.status] ?? "is being processed"}
                    </h1>
                    {held && <p>It will be sent when the time ends, unless you cancel.</p>}
                    {payment.status === "CANCELLED" && <p>The money is back in your balance.</p>}
                </div>
                {held && (
                    <svg className="countdown" viewBox="0 0 120 120" role="img" aria-label={`${minutes} minutes left`}>
                        <circle cx="60" cy="60" r="50" className="countdown-track" />
                        <circle
                            cx="60"
                            cy="60"
                            r="50"
                            pathLength={1}
                            className="countdown-left"
                            strokeDasharray={`${minutes / HOLD_MINUTES} 1`}
                        />
                        <text x="60" y="64" fontSize="34">{minutes}</text>
                        <text x="60" y="83" fontSize="14">min left</text>
                    </svg>
                )}
            </section>

            <div className="payment-actions">
                {held && (
                    <button className="button danger" onClick={cancel} disabled={cancelling}>
                        {cancelling ? "Cancelling..." : "Cancel payment"}
                    </button>
                )}
                <Link href="/home" className="button send-link">Back to Home</Link>
            </div>
            <p className="error" role="alert">{error}</p>
            {held && <p>Did someone call and tell you to pay? Cancel it. A real bank will never rush you.</p>}
        </div>
    );
}