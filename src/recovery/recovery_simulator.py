
from pathlib import Path
import pandas as pd


class RecoverySimulator:
    """
    Safely simulate recovery operations using separate output files.
    Original input files are never modified.
    """

    def __init__(self, output_dir="recovery_output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _require_approval(self, approval):
        if not isinstance(approval, dict):
            raise PermissionError("Valid approval record is required.")

        if approval.get("status") != "APPROVED":
            raise PermissionError(
                "Recovery cannot run without human approval."
            )

        if not approval.get("approved_by"):
            raise PermissionError(
                "Approval must include the approver's identity."
            )

    def deduplicate_orders(
        self,
        input_file,
        approval,
        business_key="order_id"
    ):
        """Remove duplicate orders in a separate staging output."""

        self._require_approval(approval)

        df = pd.read_csv(input_file)

        if business_key not in df.columns:
            raise ValueError(
                f"Business key '{business_key}' not found in input."
            )

        if df[business_key].isna().any():
            raise ValueError(
                f"Null values found in business key '{business_key}'."
            )

        records_before = len(df)

        duplicate_mask = df.duplicated(
            subset=[business_key],
            keep="first"
        )

        duplicates_df = df[duplicate_mask].copy()
        clean_df = df[~duplicate_mask].copy()

        duplicates_removed = len(duplicates_df)
        records_after = len(clean_df)

        clean_path = self.output_dir / "deduplicated_orders.csv"
        duplicates_path = self.output_dir / "duplicate_orders.csv"

        clean_df.to_csv(clean_path, index=False)
        duplicates_df.to_csv(duplicates_path, index=False)

        remaining_duplicates = int(
            clean_df.duplicated(
                subset=[business_key]
            ).sum()
        )

        return {
            "operation": "DEDUPLICATE_ORDERS",
            "records_before": records_before,
            "records_after": records_after,
            "duplicates_removed": duplicates_removed,
            "remaining_duplicates": remaining_duplicates,
            "status": "COMPLETED",
            "clean_output": str(clean_path),
            "duplicate_output": str(duplicates_path),
        }

    def quarantine_invalid_orders(self, input_file, approval):
        """Separate invalid orders into a quarantine output."""

        self._require_approval(approval)

        df = pd.read_csv(input_file)

        required_columns = [
            "order_id",
            "customer_id",
            "product_id",
            "order_date",
            "quantity",
            "unit_price",
        ]

        missing_columns = [
            col for col in required_columns
            if col not in df.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Missing required columns: {missing_columns}"
            )

        records_before = len(df)

        invalid_mask = (
            df["order_id"].isna()
            | df["customer_id"].isna()
            | df["product_id"].isna()
            | pd.to_numeric(
                df["quantity"], errors="coerce"
            ).isna()
            | (
                pd.to_numeric(
                    df["quantity"], errors="coerce"
                ) <= 0
            )
            | pd.to_numeric(
                df["unit_price"], errors="coerce"
            ).isna()
            | (
                pd.to_numeric(
                    df["unit_price"], errors="coerce"
                ) < 0
            )
            | pd.to_datetime(
                df["order_date"], errors="coerce"
            ).isna()
        )

        clean_df = df[~invalid_mask].copy()
        quarantined_df = df[invalid_mask].copy()

        records_after = len(clean_df)
        records_quarantined = len(quarantined_df)

        clean_path = self.output_dir / "clean_orders.csv"
        quarantine_path = (
            self.output_dir / "quarantined_orders.csv"
        )

        clean_df.to_csv(clean_path, index=False)
        quarantined_df.to_csv(
            quarantine_path,
            index=False
        )

        # Re-read and validate the generated artifact independently. Reusing
        # the source mask here would miss errors in the clean-output selection
        # or serialization step.
        clean_output = pd.read_csv(clean_path)
        clean_quantities = pd.to_numeric(
            clean_output["quantity"], errors="coerce"
        )
        clean_prices = pd.to_numeric(
            clean_output["unit_price"], errors="coerce"
        )
        clean_dates = pd.to_datetime(
            clean_output["order_date"], errors="coerce", utc=True
        )
        clean_invalid_mask = (
            clean_output["order_id"].isna()
            | clean_output["customer_id"].isna()
            | clean_output["product_id"].isna()
            | clean_quantities.isna()
            | (clean_quantities <= 0)
            | clean_prices.isna()
            | (clean_prices < 0)
            | clean_dates.isna()
        )
        invalid_records_remaining = int(clean_invalid_mask.sum())

        return {
    "operation": "QUARANTINE_INVALID_ORDERS",
    "records_before": records_before,
    "records_after": records_after,
    "records_quarantined": records_quarantined,
    "quarantined_records": records_quarantined,
    "invalid_records_remaining": invalid_records_remaining,
    "status": "COMPLETED",
    "clean_output": str(clean_path),
    "quarantine_output": str(quarantine_path),
}
