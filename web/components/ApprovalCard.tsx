"use client";

import { useState } from "react";
import { dateTime, rupees } from "@/lib/format";
import { approvePayment, explain, rejectPayment } from "@/lib/passkeys";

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
  const [result, setResult] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function decide(action: (id: string) => Promise<{ status: string }>) {
    setLoading(true);
    setError("");
    try {
      const { status } = await action(payment.id);
      setResult(RESULTS[status] ?? "Approved. We are still processing it. You do not need to approve it again.");
    } catch (problem) {
      setError(explain(problem));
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
          <button className="button" onClick={() => decide(approvePayment)} disabled={loading}>
            Approve with PIN
          </button>
          <button className="button danger" onClick={() => decide(rejectPayment)} disabled={loading}>
            Reject
          </button>
        </div>
      )}
      {error && <p className="error" role="alert">{error}</p>}
    </li>
  );
}
