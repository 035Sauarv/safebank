import { cookies } from "next/headers";
import { NextResponse } from "next/server";

const AUTH_URL = process.env.AUTH_URL ?? "http://127.0.0.1:8400";
const PATHS: Record<string, string> = {
  "register-start": "/passkeys/register/start",
  "register-finish": "/passkeys/register/finish",
  "login-start": "/passkeys/login/start",
  "login-finish": "/passkeys/login/finish",
};

export async function POST(request: Request) {
  const { action, ...body } = await request.json();
  const path = PATHS[action];
  if (!path) return NextResponse.json({ detail: "Unknown action" }, { status: 400 });

  const headers: Record<string, string> = { "Content-Type": "application/json" };
  if (action.startsWith("register")) {
    const token = (await cookies()).get("session")?.value;
    if (!token) return NextResponse.json({ detail: "Please log in" }, { status: 401 });
    headers.Authorization = `Bearer ${token}`;
  }

  let response: Response;
  try {
    response = await fetch(`${AUTH_URL}${path}`, {
      method: "POST",
      headers,
      body: JSON.stringify(body),
    });
  } catch {
    return NextResponse.json({ detail: "Login is not available" }, { status: 503 });
  }

  const data = await response.json().catch(() => ({ detail: "Something went wrong" }));
  if (!response.ok || action !== "login-finish") {
    return NextResponse.json(data, { status: response.status });
  }

  const reply = NextResponse.json({ status: "ok" });
  reply.cookies.set("session", data.token, {
    httpOnly: true,
    sameSite: "strict",
    secure: process.env.NODE_ENV === "production",
    maxAge: 15 * 60,
    path: "/",
  });
  return reply;
}
