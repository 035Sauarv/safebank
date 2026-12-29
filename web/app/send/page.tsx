import { Suspense } from "react";
import Header from "@/components/Header";
import SendForm from "@/components/SendForm";
import { makerCompanies } from "@/lib/companies";
import "../home/home.css";
import "./send.css";

export default function SendPage() {
  return (
    <>
      <Header />
      <main className="page">
        <Suspense fallback={<p>Loading...</p>}>
          <SendMoney />
        </Suspense>
      </main>
    </>
  );
}

async function SendMoney() {
  return <SendForm companies={await makerCompanies()} />;
}
