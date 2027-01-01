import { cookies } from "next/headers";
import { NextResponse } from "next/server";

const PAYMENT_URL = process.env.PAYMENT_URL ?? "http://127.0.0.1:8300";

export async function POST(request: Request) {
  const token = (await cookies()).get("session")?.value;
  if (!token) return NextResponse.json({ detail: "Please log in" }, { status: 401 });

  const { payment_id, company } = await request.json();
  if (!/^[A-Za-z0-9_-]{1,64}$/.test(payment_id)) {
    return NextResponse.json({ detail: "Payment not found" }, { status: 404 });
  }

  const path = company ? "/company/payments" : "/payments";
  try {
    const response = await fetch(`${PAYMENT_URL}${path}/${payment_id}/cancel`, {
      method: "POST",
      headers: { Authorization: `Bearer ${token}` },
    });
    return NextResponse.json(await response.json(), { status: response.status });
  } catch {
    return NextResponse.json({ detail: "The bank is not available" }, { status: 503 });
  }
}
