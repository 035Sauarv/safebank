import { cookies } from "next/headers";
import { NextResponse } from "next/server";

const PAYMENT_URL = process.env.PAYMENT_URL ?? "http://127.0.0.1:8300";
const PATHS: Record<string, string> = {
  start: "approve/start",
  approve: "approve",
  reject: "reject",
};

export async function POST(request: Request) {
  const token = (await cookies()).get("session")?.value;
  if (!token) return NextResponse.json({ detail: "Please log in" }, { status: 401 });

  const { payment_id, action, sign_id, credential } = await request.json();
  const path = PATHS[action];
  if (!path || !/^[A-Za-z0-9_-]{1,64}$/.test(payment_id)) {
    return NextResponse.json({ detail: "Payment not found" }, { status: 404 });
  }

  try {
    const response = await fetch(`${PAYMENT_URL}/company/payments/${payment_id}/${path}`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ sign_id, credential }),
    });
    return NextResponse.json(await response.json(), { status: response.status });
  } catch {
    return NextResponse.json({ detail: "The bank is not available" }, { status: 503 });
  }
}
