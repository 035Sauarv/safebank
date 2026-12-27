import { Suspense } from "react";
import Header from "@/components/Header";
import PaymentStatus, { Payment } from "@/components/PaymentStatus";
import { bankGet } from "@/lib/bank";
import "../home/home.css";
import "../send/send.css";
import "./payment.css";

type Props = { searchParams: Promise<{ id?: string }> };

export default function PaymentPage({ searchParams }: Props) {
    return (
        <>
            <Header />
            <main className="page">
                <Suspense fallback={<p>Loading payment...</p>}>
                    <PaymentDetails searchParams={searchParams} />
                </Suspense>
            </main>
        </>
    );
}

async function PaymentDetails({ searchParams }: Props) {
    const { id = "" } = await searchParams;
    const payment = await bankGet<Payment>(`/payments/${encodeURIComponent(id)}`);
    return <PaymentStatus payment={payment} />;
}