ALTER TABLE payments
    ADD COLUMN needs_approval BOOLEAN NOT NULL DEFAULT false,
    ADD COLUMN created_by BIGINT,
    ADD COLUMN approved_by BIGINT,
    ADD CHECK (NOT needs_approval OR created_by IS NOT NULL),
    ADD CHECK (approved_by <> created_by),
    DROP CONSTRAINT payments_status_check,
    ADD CONSTRAINT payments_status_check
        CHECK (status IN ('PENDING', 'WAITING_APPROVAL', 'HELD', 'APPROVED', 'COMPLETED',
                          'BLOCKED', 'CANCELLED', 'REJECTED', 'FAILED'));
