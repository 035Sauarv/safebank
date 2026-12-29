import { cookies } from "next/headers";
import { NextResponse } from "next/server";

const PAYMENT_URL = process.env.PAYMENT_URL ?? "http://127.0.0.1:8300";

export async function POST(request: Request) {
  const token = (await cookies()).get("session")?.value;
  if (!token) return NextResponse.json({ detail: "Please log in" }, { status: 401 });

  const { payment_id, from_account_id, to_account_id, amount } = await request.json();
  const fromCompany = from_account_id != null;
  const path = fromCompany ? "/company/payments" : "/payments";
  const body = fromCompany
    ? { payment_id, from_account_id, to_account_id, amount }
    : { payment_id, to_account_id, amount };

  try {
    const response = await fetch(`${PAYMENT_URL}${path}`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(body),
    });
    return NextResponse.json(await response.json(), { status: response.status });
  } catch {
    return NextResponse.json({ detail: "The bank is not available" }, { status: 503 });
  }
}
