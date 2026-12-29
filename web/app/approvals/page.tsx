import { Suspense } from "react";
import ApprovalCard, { WaitingPayment } from "@/components/ApprovalCard";
import Header from "@/components/Header";
import { bankGet } from "@/lib/bank";
import "../home/home.css";
import "./approvals.css";

export default function ApprovalsPage() {
  return (
    <>
      <Header />
      <main className="page">
        <h1>Waiting for your approval</h1>
        <Suspense fallback={<p>Loading payments...</p>}>
          <WaitingList />
        </Suspense>
      </main>
    </>
  );
}

async function WaitingList() {
  const waiting = await bankGet<Omit<WaitingPayment, "receiver">[]>("/company/approvals");
  if (waiting.length === 0) return <p>Nothing is waiting for you.</p>;

  const payments = await Promise.all(
    waiting.map(async (item) => {
      const account = await bankGet<{ name: string }>(`/accounts/${item.to_account_id}/name`);
      return { ...item, receiver: account.name };
    }),
  );

  return (
    <ul className="approvals">
      {payments.map((payment) => (
        <ApprovalCard key={payment.id} payment={payment} />
      ))}
    </ul>
  );
}
