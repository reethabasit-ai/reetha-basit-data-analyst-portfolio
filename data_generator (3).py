"""Generate clean, reproducible sample datasets for a data analyst portfolio."""

import numpy as np
import pandas as pd


def get_sales_data(n_rows: int = 1000, seed: int = 42) -> pd.DataFrame:
    """Return sample sales transactions with revenue and profit metrics."""
    rng = np.random.default_rng(seed)

    products = {
        "Laptop": ("Electronics", 950.00, 0.22),
        "Headphones": ("Electronics", 120.00, 0.35),
        "Desk": ("Furniture", 280.00, 0.28),
        "Office Chair": ("Furniture", 210.00, 0.30),
        "Notebook": ("Stationery", 8.00, 0.45),
        "Pen Set": ("Stationery", 15.00, 0.40),
    }
    product_names = np.array(list(products))
    selected_products = rng.choice(product_names, size=n_rows)

    units = rng.integers(1, 13, size=n_rows)
    unit_prices = np.array(
        [products[product][1] for product in selected_products]
    )
    margins = np.array([products[product][2] for product in selected_products])
    revenue = units * unit_prices
    profit = revenue * margins * rng.uniform(0.85, 1.15, size=n_rows)

    data = pd.DataFrame(
        {
            "Date": rng.choice(
                pd.date_range("2024-01-01", "2025-12-31", freq="D"),
                size=n_rows,
            ),
            "Product": selected_products,
            "Category": [products[product][0] for product in selected_products],
            "Region": rng.choice(
                ["North", "South", "East", "West"], size=n_rows
            ),
            "Units Sold": units,
            "Unit Price": unit_prices,
            "Revenue": revenue,
            "Profit": profit,
        }
    )

    data["Date"] = pd.to_datetime(data["Date"])
    return data.sort_values("Date").reset_index(drop=True).round(
        {"Unit Price": 2, "Revenue": 2, "Profit": 2}
    )


def get_churn_data(n_rows: int = 1000, seed: int = 43) -> pd.DataFrame:
    """Return sample customer records with realistic churn patterns."""
    rng = np.random.default_rng(seed)

    tenure = rng.integers(1, 73, size=n_rows)
    contract = rng.choice(
        ["Month-to-month", "One year", "Two year"],
        size=n_rows,
        p=[0.55, 0.27, 0.18],
    )
    internet_service = rng.choice(
        ["Fiber optic", "DSL", "No internet"],
        size=n_rows,
        p=[0.48, 0.38, 0.14],
    )
    support_tickets = rng.poisson(lam=1.4, size=n_rows)
    monthly_charges = np.select(
        [internet_service == "Fiber optic", internet_service == "DSL"],
        [
            rng.uniform(75, 120, size=n_rows),
            rng.uniform(45, 80, size=n_rows),
        ],
        default=rng.uniform(20, 45, size=n_rows),
    )

    # Longer contracts and tenure reduce churn risk; frequent support tickets
    # and higher charges increase it.
    churn_score = (
        -1.05
        + (contract == "Month-to-month") * 1.15
        + (contract == "One year") * 0.25
        - (contract == "Two year") * 0.55
        - (tenure / 72) * 0.8
        + support_tickets * 0.22
        + (monthly_charges > 90) * 0.28
    )
    churn_probability = 1 / (1 + np.exp(-churn_score))
    churned = rng.random(n_rows) < churn_probability

    data = pd.DataFrame(
        {
            "Customer ID": [
                f"CUST-{number:05d}" for number in range(1, n_rows + 1)
            ],
            "Tenure Months": tenure,
            "Contract": contract,
            "Internet Service": internet_service,
            "Monthly Charges": monthly_charges,
            "Support Tickets": support_tickets,
            "Churn": np.where(churned, "Yes", "No"),
        }
    )
    data["Total Charges"] = data["Tenure Months"] * data["Monthly Charges"]

    return data.round(
        {"Monthly Charges": 2, "Total Charges": 2}
    ).reset_index(drop=True)


def get_inventory_data(n_rows: int = 300, seed: int = 44) -> pd.DataFrame:
    """Return sample inventory records with stock and reorder indicators."""
    rng = np.random.default_rng(seed)

    categories = rng.choice(
        ["Electronics", "Furniture", "Stationery", "Accessories"],
        size=n_rows,
        p=[0.30, 0.22, 0.28, 0.20],
    )
    stock_level = rng.integers(0, 251, size=n_rows)
    reorder_point = rng.integers(25, 76, size=n_rows)
    unit_cost = np.select(
        [
            categories == "Electronics",
            categories == "Furniture",
            categories == "Stationery",
        ],
        [
            rng.uniform(35, 500, size=n_rows),
            rng.uniform(20, 300, size=n_rows),
            rng.uniform(1, 25, size=n_rows),
        ],
        default=rng.uniform(5, 90, size=n_rows),
    )

    stock_status = np.where(
        stock_level <= reorder_point,
        "Reorder",
        np.where(stock_level <= reorder_point * 1.5, "Low", "Healthy"),
    )

    data = pd.DataFrame(
        {
            "SKU": [f"SKU-{number:04d}" for number in range(1, n_rows + 1)],
            "Product": [
                f"{category} Item {number:03d}"
                for number, category in enumerate(categories, start=1)
            ],
            "Category": categories,
            "Stock Level": stock_level,
            "Reorder Point": reorder_point,
            "Unit Cost": unit_cost,
            "Supplier": rng.choice(
                ["Northstar Supply", "BluePeak Goods", "Evergreen Wholesale"],
                size=n_rows,
            ),
            "Last Restock Date": rng.choice(
                pd.date_range("2024-01-01", "2025-12-31", freq="D"),
                size=n_rows,
            ),
            "Stock Status": stock_status,
        }
    )
    data["Inventory Value"] = data["Stock Level"] * data["Unit Cost"]
    data["Last Restock Date"] = pd.to_datetime(data["Last Restock Date"])

    return data.sort_values("SKU").reset_index(drop=True).round(
        {"Unit Cost": 2, "Inventory Value": 2}
    )