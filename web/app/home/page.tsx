import { Suspense } from "react";
import CancelButton from "@/components/CancelButton";
import Header from "@/components/Header";
import TransactionList, { Transaction } from "@/components/TransactionList";
import { bankGet } from "@/lib/bank";
import { rupees, sendsAt } from "@/lib/format";
import "./home.css";

type Balance = {
  owner_name: string;
  balance: number;
  reserved: number;
  available: number;
};

type NotSent = {
  id: string;
  to_account_id: number;
  amount: number;
  status: string;
  updated_at: string;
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
      <p className="balance-amount">--</p>
    </section>
  );
}

async function MyMoney() {
  const [me, transactions, notSent] = await Promise.all([
    bankGet<Balance>("/me/balance"),
    bankGet<Transaction[]>("/me/transactions"),
    bankGet<NotSent[]>("/me/not-sent"),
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

      {notSent.length > 0 && (
        <>
          <h2>Not sent yet</h2>
          <ul className="transactions">
            {notSent.map((payment) => (
              <NotSentPayment key={payment.id} payment={payment} />
            ))}
          </ul>
        </>
      )}

      <h2>Recent payments</h2>
      <TransactionList items={transactions} />
    </>
  );
}

async function NotSentPayment({ payment }: { payment: NotSent }) {
  const { name } = await bankGet<{ name: string }>(`/accounts/${payment.to_account_id}/name`);
  const held = payment.status === "HELD";

  return (
    <li>
      <div className="transaction-name">
        <strong>{name}</strong>
        <span>
          {held
            ? `On hold, because this person is new. Sends after ${sendsAt(payment.updated_at)}`
            : "Processing. You do not need to send it again."}
        </span>
      </div>
      <strong>{rupees(payment.amount)}</strong>
      {held && <CancelButton paymentId={payment.id} />}
    </li>
  );
}
