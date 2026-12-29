CREATE TABLE company_members (
    user_id    BIGINT NOT NULL REFERENCES users(id),
    account_id BIGINT NOT NULL,
    role       TEXT NOT NULL CHECK (role IN ('maker', 'checker')),
    PRIMARY KEY (user_id, account_id)
);
