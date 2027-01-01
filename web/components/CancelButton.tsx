"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

type Props = { paymentId: string; company?: boolean };

export default function CancelButton({ paymentId, company = false }: Props) {
  const router = useRouter();
  const [text, setText] = useState("Cancel");
  const [loading, setLoading] = useState(false);

  async function cancel() {
    setLoading(true);
    setText("Cancelling...");
    try {
      const response = await fetch("/api/payments/cancel", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ payment_id: paymentId, company }),
      });
      if (response.status === 401) return router.push("/");
      setText(response.ok ? "Cancelled" : "Could not cancel");
      router.refresh();
    } catch {
      setText("Try again");
    } finally {
      setLoading(false);
    }
  }

  return (
    <button className="cancel" onClick={cancel} disabled={loading}>
      {text}
    </button>
  );
}
