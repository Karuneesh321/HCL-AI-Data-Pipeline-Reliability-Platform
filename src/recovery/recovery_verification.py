
class RecoveryVerifier:
    """Verify the results of a simulated data recovery."""

    def verify_deduplication(self, result):
        required = [
            "records_before",
            "records_after",
            "duplicates_removed",
            "remaining_duplicates",
        ]

        for field in required:
            if field not in result:
                raise ValueError(f"Missing verification field: {field}")

        before = result["records_before"]
        after = result["records_after"]
        removed = result["duplicates_removed"]
        remaining = result["remaining_duplicates"]

        if min(before, after, removed, remaining) < 0:
            raise ValueError("Record counts cannot be negative.")

        checks = {
            "record_count_consistent": before == after + removed,
            "duplicates_removed": removed > 0,
            "no_remaining_duplicates": remaining == 0,
        }

        return {
            "verification_type": "DEDUPLICATION",
            "checks": checks,
            "status": "PASSED" if all(checks.values()) else "FAILED",
        }

    def verify_quarantine(self, result):
        required = [
            "records_before",
            "records_after",
            "records_quarantined",
            "invalid_records_remaining",
        ]

        for field in required:
            if field not in result:
                raise ValueError(f"Missing verification field: {field}")

        before = result["records_before"]
        after = result["records_after"]
        quarantined = result["records_quarantined"]
        remaining = result["invalid_records_remaining"]

        if min(before, after, quarantined, remaining) < 0:
            raise ValueError("Record counts cannot be negative.")

        checks = {
            "record_count_consistent": before == after + quarantined,
            "invalid_records_quarantined": quarantined > 0,
            "no_invalid_records_remaining": remaining == 0,
        }

        return {
            "verification_type": "QUARANTINE",
            "checks": checks,
            "status": "PASSED" if all(checks.values()) else "FAILED",
        }
