import { Suspense } from "react";
import CancelButton from "@/components/CancelButton";
import Header from "@/components/Header";
import { bankGet } from "@/lib/bank";
import { dateTime, rupees, sendsAt } from "@/lib/format";
import "../home/home.css";
import "./company.css";

type Account = {
  id: number;
  owner_name: string;
  available: number;
  reserved: number;
  role: string;
};

type Payment = {
  id: string;
  to_account_id: number;
  amount: number;
  status: string;
  created_at: string;
  updated_at: string;
};

const STATUS: Record<string, string> = {
  PENDING: "Processing",
  WAITING_APPROVAL: "Waiting for approval",
  HELD: "On hold",
  APPROVED: "Processing",
  COMPLETED: "Completed",
  BLOCKED: "Blocked",
  CANCELLED: "Cancelled",
  REJECTED: "Rejected",
  FAILED: "Not sent",
};

export default function CompanyPage() {
  return (
    <>
      <Header />
      <main className="page">
        <Suspense fallback={<p>Loading company...</p>}>
          <Company />
        </Suspense>
      </main>
    </>
  );
}

async function Company() {
  const [accounts, payments] = await Promise.all([
    bankGet<Account[]>("/company/accounts"),
    bankGet<Payment[]>("/company/payments"),
  ]);
  if (accounts.length === 0) return <p>You are not part of a company.</p>;

  const receivers = [...new Set(payments.map((item) => item.to_account_id))];
  const names = new Map(
    await Promise.all(
      receivers.map(async (id) => {
        const account = await bankGet<{ name: string }>(`/accounts/${id}/name`);
        return [id, account.name] as const;
      }),
    ),
  );

  return (
    <>
      {accounts.map((account) => (
        <section className="balance company" key={account.id}>
          <h1>{account.owner_name} can spend</h1>
          <p className="balance-amount">{rupees(account.available)}</p>
          <div className="balance-info">
            <span>On hold {rupees(account.reserved)}</span>
            <span>Your role: {account.role}</span>
          </div>
        </section>
      ))}

      <h2>Company payments</h2>
      {payments.length === 0 ? (
        <p>No payments yet.</p>
      ) : (
        <ul className="transactions">
          {payments.map((item) => (
            <li key={item.id}>
              <div className="transaction-name">
                <strong>{names.get(item.to_account_id)}</strong>
                <span>{dateTime(item.created_at)}</span>
                {item.status === "HELD" && (
                  <span>New person. Sends after {sendsAt(item.updated_at)}</span>
                )}
              </div>
              <span className={`status ${item.status.toLowerCase()}`}>
                {STATUS[item.status] ?? item.status}
              </span>
              <strong className="company-amount">{rupees(item.amount)}</strong>
              {item.status === "HELD" && <CancelButton paymentId={item.id} company />}
            </li>
          ))}
        </ul>
      )}
    </>
  );
}
