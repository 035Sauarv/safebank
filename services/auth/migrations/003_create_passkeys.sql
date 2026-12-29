CREATE TABLE passkeys (
    credential_id TEXT PRIMARY KEY,
    user_id       BIGINT NOT NULL REFERENCES users(id),
    public_key    BYTEA NOT NULL,
    sign_count    BIGINT NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
