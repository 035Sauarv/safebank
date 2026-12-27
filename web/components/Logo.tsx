export default function Logo({ shield = "#0b3b45", size = 38 }) {
    return (
        <svg aria-hidden="true" width={size} height={size} viewBox="0 0 40 40">
            <path
                fill={shield}
                d="M20 2.5L35.5 8v11c0 9.5-6.5 15.8-15.5 19C11 34.8 4.5 28.5 4.5 19V8z"
            />
            <circle className="logo-left" cx="16" cy="19" r="6.5" fill="#8fd0d6" />
            <circle className="logo-right" cx="24" cy="19" r="6.5" fill="#ffc53d" />
            <path
                fill="#0b3b45"
                d="M20 13.88A6.5 6.5 0 0 1 20 24.12A6.5 6.5 0 0 1 20 13.88"
            />
        </svg>
    );
}