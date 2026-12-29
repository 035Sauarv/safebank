import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { bankGet } from "./bank";

const AUTH_URL = process.env.AUTH_URL ?? "http://127.0.0.1:8400";

export type Company = { account_id: number; name: string };

export async function makerCompanies(): Promise<Company[]> {
  const token = (await cookies()).get("session")?.value;
  if (!token) redirect("/");

  const response = await fetch(`${AUTH_URL}/me`, {
    headers: { Authorization: `Bearer ${token}` },
    cache: "no-store",
  });
  if (response.status === 401) redirect("/");
  if (!response.ok) throw new Error("Login is not available");

  const user: { companies: { account_id: number; role: string }[] } = await response.json();
  const makerOf = user.companies.filter((item) => item.role === "maker");
  return Promise.all(
    makerOf.map(async ({ account_id }) => {
      const account = await bankGet<{ name: string }>(`/accounts/${account_id}/name`);
      return { account_id, name: account.name };
    }),
  );
}
