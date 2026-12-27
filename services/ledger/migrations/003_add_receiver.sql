ALTER TABLE reservations
    ADD COLUMN to_account_id BIGINT REFERENCES accounts(id);

UPDATE reservations SET to_account_id = 2;

ALTER TABLE reservations
    ALTER COLUMN to_account_id SET NOT NULL,
    ADD CHECK (to_account_id <> account_id);