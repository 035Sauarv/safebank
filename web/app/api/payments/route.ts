import { cookies } from "next/headers";
import { NextResponse } from "next/server";

const PAYMENT_URL = process.env.PAYMENT_URL ?? "http://127.0.0.1:8300";

export async function POST(request: Request) {
  const token = (await cookies()).get("session")?.value;
  if (!token) return NextResponse.json({ detail: "Please log in" }, { status: 401 });

  const { action, ...body } = await request.json();
  let path = "/payments";
  if (body.from_account_id != null) path = "/company/payments";
  else if (action === "start") path = "/payments/start";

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
