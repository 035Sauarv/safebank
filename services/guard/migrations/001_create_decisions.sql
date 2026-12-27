CREATE TABLE decisions (
    payment_id      TEXT PRIMARY KEY,
    from_account_id BIGINT NOT NULL,
    to_account_id   BIGINT NOT NULL,
    amount          BIGINT NOT NULL,
    decision        TEXT NOT NULL CHECK (decision IN ('ALLOW', 'HOLD', 'BLOCK')),
    reason          TEXT NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);