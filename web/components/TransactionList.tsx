import { dateTime, rupees } from "@/lib/format";

export type Transaction = {
    id: number;
    amount: number;
    other_person: string | null;
    created_at: string;
};

const COLORS = ["teal", "yellow", "purple"];

function colorFor(name: string) {
    return COLORS[(name.charCodeAt(0) + name.length) % COLORS.length];
}

export default function TransactionList({ items }: { items: Transaction[] }) {
    if (items.length === 0) return <p>No payments yet.</p>;

    return (
        <ul className="transactions">
            {items.map((item) => {
                const name = item.other_person ?? "Opening deposit";

                return (
                    <li key={item.id}>
                        <span className={`avatar ${colorFor(name)}`} aria-hidden="true">{name[0]}</span>
                        <div className="transaction-name">
                            <strong>{name}</strong>
                            <span>{dateTime(item.created_at)}</span>
                        </div>
                        <strong className={item.amount > 0 ? "money-in" : ""}>
                            {item.amount > 0 ? "+" : ""}
                            {rupees(item.amount)}
                        </strong>
                    </li>
                );
            })}
        </ul>
    );
}