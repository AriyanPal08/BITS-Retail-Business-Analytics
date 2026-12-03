"""Independent reconciliation checks for the prepared transaction dataset."""
import pandas as pd

def validate(transactions, products, customers, integrated):
    checks = {
        "append_row_count_preserved": len(transactions) == len(integrated),
        "product_master_unique": products.Product_ID.is_unique,
        "customer_master_unique": customers.Customer_ID.is_unique,
        "order_ids_unique": integrated.Order_ID.is_unique,
        "net_sales_reconciles": ((integrated.Gross_Sales-integrated.Discount_Amount-integrated.Net_Sales).abs().fillna(0) < 1e-8).all(),
        "profit_reconciles": ((integrated.Net_Sales-integrated.Product_Cost-integrated.Shipping_Cost-integrated.Estimated_Contribution_Profit).abs().fillna(0) < 1e-8).all(),
        "all_products_matched": integrated.Product_Matched.all(),
        "all_customers_matched": integrated.Customer_Matched.all(),
        "dates_parse": integrated.Order_Date.notna().all(),
        "review_date_status_consistent": (integrated.Date_Status_at_Review.eq("Future-dated after review date") == integrated.Order_Date.gt(pd.Timestamp("2026-12-03"))).all(),
    }
    return checks
