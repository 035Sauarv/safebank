"use client";

import { useState } from "react";
import { addDevice, explain } from "@/lib/passkeys";

export default function AddDevice() {
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function add() {
    setLoading(true);
    setMessage("");
    setError("");
    try {
      await addDevice();
      setMessage("Done! Next time, log in with your fingerprint or PIN.");
    } catch (problem) {
      setError(explain(problem));
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="security-card">
      <h1>Log in without a password</h1>
      <p>
        Add this device, then use your fingerprint, face or Windows PIN to log in and pay.
        SafeBank never sees them. They stay on your device.
      </p>
      <button className="button" onClick={add} disabled={loading}>
        {loading ? "Waiting for your device..." : "Add this device"}
      </button>
      {message && <p className="security-done" role="status">{message}</p>}
      {error && <p className="error" role="alert">{error}</p>}
    </section>
  );
}
