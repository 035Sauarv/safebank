import { startAuthentication, startRegistration } from "@simplewebauthn/browser";

async function send(url: string, body: object) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await response.json();
  if (response.status === 401 && url !== "/api/passkeys") window.location.href = "/";
  if (!response.ok) {
    throw new Error(typeof data.detail === "string" ? data.detail : "Something went wrong");
  }
  return data;
}

export async function addDevice() {
  const options = await send("/api/passkeys", { action: "register-start" });
  const credential = await startRegistration({ optionsJSON: options });
  await send("/api/passkeys", { action: "register-finish", credential });
}

export async function loginWithDevice() {
  const { login_id, options } = await send("/api/passkeys", { action: "login-start" });
  const credential = await startAuthentication({ optionsJSON: options });
  await send("/api/passkeys", { action: "login-finish", login_id, credential });
}

type NewPayment = { payment_id: string; to_account_id: number; amount: number };

export async function submitCompanyPayment(payment: NewPayment & { from_account_id: number }) {
  return send("/api/payments", payment);
}

export async function payWithDevice(payment: NewPayment) {
  const { sign_id, options } = await send("/api/payments", { ...payment, action: "start" });
  const credential = await startAuthentication({ optionsJSON: options });
  return send("/api/payments", { ...payment, sign_id, credential });
}

export async function approvePayment(payment_id: string): Promise<{ status: string }> {
  const { sign_id, options } = await send("/api/approvals", { payment_id, action: "start" });
  const credential = await startAuthentication({ optionsJSON: options });
  return send("/api/approvals", { payment_id, action: "approve", sign_id, credential });
}

export async function rejectPayment(payment_id: string): Promise<{ status: string }> {
  return send("/api/approvals", { payment_id, action: "reject" });
}

export function explain(error: unknown) {
  if (!(error instanceof Error)) return "Something went wrong, try again";
  if (error.name === "NotAllowedError") return "Cancelled, or it took too long. Try again.";
  if (error.name === "InvalidStateError") return "This device is already added.";
  return error.message;
}
