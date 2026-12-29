"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { dateTime, rupees } from "@/lib/format";

export type WaitingPayment = {
  id: string;
  to_account_id: number;
  amount: number;
  created_at: string;
  receiver: string;
};

const RESULTS: Record<string, string> = {
  COMPLETED: "Approved. The money was sent.",
  HELD: "Approved. It will be sent in 30 minutes, because this person is new.",
  BLOCKED: "Approved, but our safety check stopped it. The money is safe.",
  REJECTED: "Rejected. The money is back in the company account.",
  CANCELLED: "This payment was already cancelled.",
};

export default function ApprovalCard({ payment }: { payment: WaitingPayment }) {
  const router = useRouter();
  const [result, setResult] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function decide(action: "approve" | "reject") {
    setLoading(true);
    setError("");
    try {
      const response = await fetch("/api/approvals", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ payment_id: payment.id, action }),
      });
      const data = await response.json();
      if (response.status === 401) return router.push("/");
      if (response.ok) setResult(RESULTS[data.status] ?? `Status: ${data.status}`);
      else setError(typeof data.detail === "string" ? data.detail : "Try again");
    } catch {
      setError("Something went wrong, try again");
    } finally {
      setLoading(false);
    }
  }

  return (
    <li className="approval">
      <div className="approval-info">
        <strong className="approval-amount">{rupees(payment.amount)}</strong>
        <span>
          to <strong>{payment.receiver}</strong>, account {payment.to_account_id}
        </span>
        <span className="hint">Created {dateTime(payment.created_at)}</span>
      </div>
      {result ? (
        <p role="status">{result}</p>
      ) : (
        <div className="approval-buttons">
          <button className="button" onClick={() => decide("approve")} disabled={loading}>
            Approve
          </button>
          <button className="button danger" onClick={() => decide("reject")} disabled={loading}>
            Reject
          </button>
        </div>
      )}
      {error && <p className="error" role="alert">{error}</p>}
    </li>
  );
}
