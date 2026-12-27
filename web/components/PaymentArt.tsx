export default function PaymentArt() {
    const text = { textAnchor: "middle" as const, fontWeight: 700 };

    return (
        <svg
            className="art"
            viewBox="0 0 460 120"
            role="img"
            aria-label="A coin travels from Ravi, waits in a yellow ring, then reaches Meena"
        >
            <path
                d="M74 60H190M270 60H386"
                stroke="#4f7f88"
                strokeWidth="3"
                strokeDasharray="2 10"
                strokeLinecap="round"
            />
            <circle cx="38" cy="60" r="34" fill="#8fd0d6" />
            <text x="38" y="69" fontSize="27" fill="#0b3b45" {...text}>R</text>
            <circle cx="422" cy="60" r="34" fill="#ffe09a" />
            <text x="422" y="69" fontSize="27" fill="#4d3800" {...text}>M</text>
            <circle cx="230" cy="60" r="36" fill="none" stroke="#2b5e68" strokeWidth="7" />
            <path
                className="ring"
                pathLength={1}
                d="M230 24a36 36 0 1 1 0 72a36 36 0 1 1 0-72"
                fill="none"
                stroke="#ffc53d"
                strokeWidth="7"
                strokeLinecap="round"
            />
            <g className="coin">
                <circle cx="90" cy="60" r="19" fill="#fff" />
                <text x="90" y="67.5" fontSize="21" fill="#0b3b45" {...text}>₹</text>
            </g>
        </svg>
    );
}