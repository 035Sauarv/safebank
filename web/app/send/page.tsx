import Header from "@/components/Header";
import SendForm from "@/components/SendForm";
import "../home/home.css";
import "./send.css";

export default function SendPage() {
    return (
        <>
            <Header />
            <main className="page">
                <SendForm />
            </main>
        </>
    );
}