import AddDevice from "@/components/AddDevice";
import Header from "@/components/Header";
import "../home/home.css";
import "./security.css";

export default function SecurityPage() {
  return (
    <>
      <Header />
      <main className="page">
        <AddDevice />
      </main>
    </>
  );
}
