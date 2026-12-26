
import pandas as pd


def detect_duplicate_orders(orders):
    """
    Identify duplicate order IDs without modifying the input DataFrame.

    Parameters:
        orders: Pandas DataFrame containing order records.

    Returns:
        Dictionary containing duplicate counts, IDs and records.
    """

    if not isinstance(orders, pd.DataFrame):
        raise TypeError("orders must be a pandas DataFrame")

    if "order_id" not in orders.columns:
        raise ValueError("Required column 'order_id' is missing")

    # Identify rows belonging to duplicate order IDs.
    duplicate_mask = orders.duplicated(
        subset=["order_id"],
        keep=False
    )

    duplicate_records = orders.loc[duplicate_mask].copy()

    # Count occurrences for each duplicated order ID.
    duplicate_counts = (
        duplicate_records["order_id"]
        .value_counts()
        .sort_index()
    )

    duplicate_ids = duplicate_counts.index.tolist()

    # Extra occurrences beyond the first occurrence.
    extra_duplicate_records = int(
        (duplicate_counts - 1).sum()
    )

    return {
        "total_duplicate_order_ids": len(duplicate_ids),
        "total_rows_involved": len(duplicate_records),
        "extra_duplicate_records": extra_duplicate_records,
        "duplicate_order_ids": duplicate_ids,
        "duplicate_records": duplicate_records
    }
