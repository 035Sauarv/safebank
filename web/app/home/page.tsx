import { Suspense } from "react";
import Header from "@/components/Header";
import TransactionList, { Transaction } from "@/components/TransactionList";
import { bankGet } from "@/lib/bank";
import { rupees } from "@/lib/format";
import "./home.css";

type Balance = {
  owner_name: string;
  balance: number;
  reserved: number;
  available: number;
};

export default function HomePage() {
  return (
    <>
      <Header />
      <main className="page">
        <Suspense fallback={<Loading />}>
          <MyMoney />
        </Suspense>
      </main>
    </>
  );
}

function Loading() {
  return (
    <section className="balance" role="status">
      <h1>Getting your balance...</h1>
      <p className="balance-amount">₹ --</p>
    </section>
  );
}

async function MyMoney() {
  const [me, transactions] = await Promise.all([
    bankGet<Balance>("/me/balance"),
    bankGet<Transaction[]>("/me/transactions"),
  ]);

  return (
    <>
      <section className="balance">
        <h1>Hi {me.owner_name}, you can spend</h1>
        <p className="balance-amount">{rupees(me.available)}</p>
        <div className="balance-bar" aria-hidden="true">
          {me.available > 0 && <span style={{ flexGrow: me.available }} />}
          {me.reserved > 0 && <span className="on-hold" style={{ flexGrow: me.reserved }} />}
        </div>
        <div className="balance-info">
          <span>Total balance {rupees(me.balance)}</span>
          <span><i className="dot" aria-hidden="true" />On hold {rupees(me.reserved)}</span>
        </div>
      </section>

      <h2>Recent payments</h2>
      <TransactionList items={transactions} />
    </>
  );
}