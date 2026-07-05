"""
Phase 3: Synthetic Data Generation
Enterprise Risk & Growth Intelligence Platform

Creates realistic synthetic marketplace data for:
- customers
- partners/vendors
- products
- locations
- transactions
- payments
- returns

All data is simulated for portfolio, GitHub, and interview use only.
It should not be represented as real company data.
"""

from pathlib import Path
import os
import numpy as np
import pandas as pd


# -----------------------------
# Configuration
# -----------------------------
RANDOM_SEED = 42

N_CUSTOMERS = int(os.getenv("N_CUSTOMERS", "12000"))
N_PARTNERS = int(os.getenv("N_PARTNERS", "800"))
N_PRODUCTS = int(os.getenv("N_PRODUCTS", "600"))
N_TRANSACTIONS = int(os.getenv("N_TRANSACTIONS", "100000"))

START_DATE = pd.Timestamp("2024-01-01")
END_DATE = pd.Timestamp("2025-12-31")

TARGET_COD_SHARE = 0.72
TARGET_FAILURE_RATE = 0.03
TARGET_RETURN_RATE = 0.18
TARGET_PARTNER_CHURN_RATE = 0.12


def get_project_root() -> Path:
    """Return project root assuming this script is inside src/."""
    return Path(__file__).resolve().parents[1]


def ensure_directories(root: Path) -> None:
    for folder in ["data/raw", "data/processed", "reports", "images", "logs"]:
        (root / folder).mkdir(parents=True, exist_ok=True)


def sigmoid(x: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-x))


def calibrate_probability(linear_score: np.ndarray, target_rate: float) -> np.ndarray:
    """Shift a linear score so the average predicted probability matches target_rate."""
    low, high = -20, 20
    for _ in range(80):
        mid = (low + high) / 2
        probs = sigmoid(linear_score + mid)
        if probs.mean() < target_rate:
            low = mid
        else:
            high = mid
    return sigmoid(linear_score + (low + high) / 2)


def calibrate_existing_probability(probability: np.ndarray, target_rate: float) -> np.ndarray:
    """Calibrate an existing probability array by shifting its logit values."""
    probability = np.clip(probability, 0.001, 0.999)
    logit = np.log(probability / (1 - probability))
    return calibrate_probability(logit, target_rate)


def weighted_choice(rng: np.random.Generator, values, size: int, weights):
    weights = np.asarray(weights, dtype=float)
    weights = weights / weights.sum()
    return rng.choice(values, size=size, replace=True, p=weights)


def generate_locations(rng: np.random.Generator) -> pd.DataFrame:
    city_config = [
        ("Delhi", "North", "Delhi", "Metro", 1.25, 0.58),
        ("Gurugram", "North", "Haryana", "Tier 1", 1.15, 0.60),
        ("Jaipur", "North", "Rajasthan", "Tier 2", 0.95, 0.74),
        ("Lucknow", "North", "Uttar Pradesh", "Tier 2", 0.98, 0.78),
        ("Chandigarh", "North", "Chandigarh", "Tier 2", 0.85, 0.68),
        ("Mumbai", "West", "Maharashtra", "Metro", 1.30, 0.56),
        ("Pune", "West", "Maharashtra", "Tier 1", 1.12, 0.62),
        ("Ahmedabad", "West", "Gujarat", "Tier 1", 1.05, 0.70),
        ("Surat", "West", "Gujarat", "Tier 2", 0.92, 0.76),
        ("Nagpur", "West", "Maharashtra", "Tier 2", 0.82, 0.78),
        ("Bengaluru", "South", "Karnataka", "Metro", 1.28, 0.55),
        ("Hyderabad", "South", "Telangana", "Metro", 1.20, 0.58),
        ("Chennai", "South", "Tamil Nadu", "Metro", 1.12, 0.61),
        ("Kochi", "South", "Kerala", "Tier 2", 0.78, 0.66),
        ("Coimbatore", "South", "Tamil Nadu", "Tier 2", 0.76, 0.72),
        ("Kolkata", "East", "West Bengal", "Metro", 1.05, 0.69),
        ("Bhubaneswar", "East", "Odisha", "Tier 2", 0.82, 0.78),
        ("Patna", "East", "Bihar", "Tier 2", 0.78, 0.84),
        ("Ranchi", "East", "Jharkhand", "Tier 2", 0.70, 0.82),
        ("Guwahati", "East", "Assam", "Tier 2", 0.68, 0.86),
    ]

    rows = []
    location_id = 1

    for city, region, state, tier, demand_base, cod_base in city_config:
        pin_count = int(rng.integers(3, 6))
        pincode_start = int(rng.integers(110000, 899000))

        for i in range(pin_count):
            tier_risk_add = {"Metro": 0.02, "Tier 1": 0.06, "Tier 2": 0.12}[tier]
            logistics_risk = np.clip(
                rng.beta(2.2, 7.5) + tier_risk_add + rng.normal(0, 0.025),
                0.05,
                0.85,
            )
            demand_index = np.clip(demand_base * rng.normal(1.0, 0.12), 0.45, 1.65)
            cod_preference = np.clip(cod_base + rng.normal(0, 0.04), 0.45, 0.92)
            avg_sla = np.clip(1.5 + logistics_risk * 4.2 + rng.normal(0, 0.25), 1.2, 6.5)

            rows.append(
                {
                    "location_id": f"LOC{location_id:04d}",
                    "city": city,
                    "region": region,
                    "state": state,
                    "pincode": str(pincode_start + i),
                    "market_tier": tier,
                    "demand_index": round(float(demand_index), 3),
                    "cod_preference": round(float(cod_preference), 3),
                    "logistics_risk_score": round(float(logistics_risk), 3),
                    "avg_delivery_sla_days": round(float(avg_sla), 2),
                    "expansion_potential_score": round(float(demand_index * (1.1 - logistics_risk)), 3),
                }
            )
            location_id += 1

    return pd.DataFrame(rows)


def generate_products(rng: np.random.Generator) -> pd.DataFrame:
    categories = {
        "Fashion": (0.24, (250, 1800), 0.28, ["Ethnic Wear", "Casual Wear", "Winter Wear", "Accessories"]),
        "Electronics": (0.12, (600, 2500), 0.16, ["Audio", "Small Appliances", "Smart Devices", "Cables"]),
        "Home & Kitchen": (0.13, (300, 2200), 0.14, ["Cookware", "Storage", "Decor", "Cleaning"]),
        "Beauty": (0.09, (180, 1500), 0.10, ["Makeup", "Skincare", "Fragrance", "Haircare"]),
        "Grocery": (0.10, (120, 1200), 0.06, ["Staples", "Snacks", "Beverages", "Packaged Food"]),
        "Mobile Accessories": (0.10, (150, 1600), 0.15, ["Cases", "Chargers", "Power Banks", "Earphones"]),
        "Footwear": (0.08, (350, 2200), 0.25, ["Sneakers", "Sandals", "Formal", "Sports Shoes"]),
        "Personal Care": (0.06, (150, 1300), 0.08, ["Grooming", "Wellness", "Oral Care", "Bath"]),
        "Books & Stationery": (0.04, (100, 900), 0.05, ["Books", "Office Supplies", "Art Supplies", "School"]),
        "Sports": (0.04, (250, 2000), 0.13, ["Fitness", "Outdoor", "Team Sports", "Yoga"]),
    }

    category_names = list(categories.keys())
    category_weights = [categories[c][0] for c in category_names]
    sampled_categories = weighted_choice(rng, category_names, N_PRODUCTS, category_weights)

    rows = []
    for i, category in enumerate(sampled_categories, start=1):
        weight, price_range, return_risk, subcategories = categories[category]
        low, high = price_range
        price = np.clip(rng.lognormal(mean=np.log((low + high) / 2), sigma=0.45), low, high)
        return_proneness = np.clip(return_risk + rng.normal(0, 0.04), 0.02, 0.45)
        product_risk = np.clip(return_proneness * 0.6 + rng.beta(2, 10) * 0.4, 0.02, 0.7)

        rows.append(
            {
                "product_id": f"PRD{i:05d}",
                "category": category,
                "sub_category": rng.choice(subcategories),
                "base_price": round(float(price), 2),
                "product_return_proneness": round(float(return_proneness), 3),
                "product_risk_score": round(float(product_risk), 3),
                "category_demand_weight": weight,
                "is_fragile_or_fit_sensitive": int(category in ["Fashion", "Footwear", "Electronics", "Home & Kitchen"]),
            }
        )

    return pd.DataFrame(rows)


def generate_customers(rng: np.random.Generator, locations: pd.DataFrame) -> pd.DataFrame:
    location_ids = weighted_choice(rng, locations["location_id"].to_numpy(), N_CUSTOMERS, locations["demand_index"].to_numpy())

    segment_values = ["New", "Regular", "Power", "Bargain"]
    segment_weights = [0.28, 0.43, 0.14, 0.15]
    segments = weighted_choice(rng, segment_values, N_CUSTOMERS, segment_weights)

    signup_dates = rng.choice(
        pd.date_range(START_DATE - pd.DateOffset(months=12), END_DATE, freq="D"),
        size=N_CUSTOMERS,
        replace=True,
    )

    loc_risk_map = locations.set_index("location_id")["logistics_risk_score"].to_dict()
    rows = []

    for i in range(N_CUSTOMERS):
        segment = segments[i]
        segment_order_rate = {
            "New": rng.uniform(0.2, 0.8),
            "Regular": rng.uniform(0.8, 2.0),
            "Power": rng.uniform(2.0, 5.0),
            "Bargain": rng.uniform(0.7, 2.4),
        }[segment]

        base_risk = {"New": 0.045, "Regular": 0.025, "Power": 0.018, "Bargain": 0.040}[segment]
        loc_risk = loc_risk_map[location_ids[i]]
        customer_risk = np.clip(base_risk + loc_risk * 0.04 + rng.normal(0, 0.01), 0.005, 0.14)
        return_propensity = np.clip(
            {"New": 0.16, "Regular": 0.17, "Power": 0.14, "Bargain": 0.22}[segment] + rng.normal(0, 0.04),
            0.03,
            0.45,
        )

        rows.append(
            {
                "customer_id": f"CUS{i + 1:06d}",
                "signup_date": pd.Timestamp(signup_dates[i]).date(),
                "home_location_id": location_ids[i],
                "customer_segment": segment,
                "acquisition_channel": rng.choice(["Organic", "Paid Ads", "Referral", "Social", "Affiliate"], p=[0.32, 0.28, 0.16, 0.18, 0.06]),
                "avg_monthly_orders": round(float(segment_order_rate), 2),
                "customer_risk_profile": round(float(customer_risk), 4),
                "customer_return_propensity": round(float(return_propensity), 4),
                "loyalty_tier": rng.choice(["Bronze", "Silver", "Gold", "Platinum"], p=[0.50, 0.30, 0.15, 0.05]),
            }
        )

    return pd.DataFrame(rows)


def generate_partners(rng: np.random.Generator, locations: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    category_values = products["category"].value_counts(normalize=True)
    categories = category_values.index.to_numpy()
    category_weights = category_values.values
    location_ids = weighted_choice(rng, locations["location_id"].to_numpy(), N_PARTNERS, locations["demand_index"].to_numpy())

    rows = []
    raw_churn_scores = []

    for i in range(N_PARTNERS):
        category_focus = weighted_choice(rng, categories, 1, category_weights)[0]
        onboarding_date = rng.choice(pd.date_range(START_DATE - pd.DateOffset(months=24), END_DATE, freq="D"))

        rating = np.clip(rng.normal(4.1, 0.45), 2.2, 5.0)
        sla_adherence = np.clip(rng.beta(8, 2), 0.45, 0.995)
        cancellation_rate = np.clip(rng.beta(2.0, 25), 0.005, 0.35)
        partner_failure_rate = np.clip(rng.beta(1.8, 35), 0.003, 0.18)
        monthly_order_growth = np.clip(rng.normal(0.06, 0.14), -0.35, 0.55)
        inactive_days = int(np.clip(rng.exponential(12), 0, 180))
        revenue_factor = np.clip(rng.lognormal(mean=0, sigma=0.75), 0.2, 6.0)

        churn_score = (
            0.30 * (1 - sla_adherence)
            + 0.22 * partner_failure_rate
            + 0.20 * cancellation_rate
            + 0.18 * max(0, -monthly_order_growth)
            + 0.07 * (inactive_days / 180)
            + 0.03 * max(0, (4.0 - rating) / 2)
        )
        raw_churn_scores.append(churn_score)

        rows.append(
            {
                "partner_id": f"PAR{i + 1:05d}",
                "onboarding_date": pd.Timestamp(onboarding_date).date(),
                "primary_location_id": location_ids[i],
                "category_focus": category_focus,
                "avg_rating": round(float(rating), 2),
                "sla_adherence_rate": round(float(sla_adherence), 4),
                "cancellation_rate": round(float(cancellation_rate), 4),
                "partner_failure_rate": round(float(partner_failure_rate), 4),
                "monthly_order_growth_rate": round(float(monthly_order_growth), 4),
                "inactive_days": inactive_days,
                "monthly_capacity": int(np.clip(rng.normal(600 * revenue_factor, 180), 80, 6000)),
                "revenue_contribution_factor": round(float(revenue_factor), 3),
            }
        )

    partners = pd.DataFrame(rows)
    churn_cutoff = np.quantile(raw_churn_scores, 1 - TARGET_PARTNER_CHURN_RATE)
    partners["is_churned"] = (np.asarray(raw_churn_scores) >= churn_cutoff).astype(int)
    partners["partner_status"] = np.where(partners["is_churned"].eq(1), "Churned", np.where(partners["inactive_days"].ge(45), "Watchlist", "Active"))

    return partners


def generate_transaction_dates(rng: np.random.Generator, n: int) -> np.ndarray:
    dates = pd.date_range(START_DATE, END_DATE, freq="D")
    month = dates.month.to_numpy()
    day_of_week = dates.dayofweek.to_numpy()
    trend = np.linspace(0.85, 1.25, len(dates))

    seasonality = np.where(np.isin(month, [10, 11]), 1.35, 1.0)
    seasonality = np.where(np.isin(month, [12]), 1.20, seasonality)
    seasonality = np.where(np.isin(month, [1, 8]), 1.10, seasonality)
    weekend_boost = np.where(day_of_week >= 5, 1.12, 1.0)

    weights = trend * seasonality * weekend_boost
    weights = weights / weights.sum()
    return rng.choice(dates.to_numpy(), size=n, replace=True, p=weights)


def generate_transactions_payments_returns(rng, customers, partners, products, locations):
    customer_prob = customers["avg_monthly_orders"].to_numpy()
    customer_prob = customer_prob / customer_prob.sum()
    customer_idx = rng.choice(customers.index.to_numpy(), size=N_TRANSACTIONS, replace=True, p=customer_prob)

    customer_ids = customers.loc[customer_idx, "customer_id"].to_numpy()
    home_location_ids = customers.loc[customer_idx, "home_location_id"].to_numpy()
    random_location_ids = weighted_choice(rng, locations["location_id"].to_numpy(), N_TRANSACTIONS, locations["demand_index"].to_numpy())
    location_ids = np.where(rng.random(N_TRANSACTIONS) < 0.88, home_location_ids, random_location_ids)

    product_weights = products["category_demand_weight"].to_numpy() * rng.uniform(0.8, 1.2, size=len(products))
    product_weights = product_weights / product_weights.sum()
    product_idx = rng.choice(products.index.to_numpy(), size=N_TRANSACTIONS, replace=True, p=product_weights)
    product_ids = products.loc[product_idx, "product_id"].to_numpy()
    product_categories = products.loc[product_idx, "category"].to_numpy()

    partner_ids = np.empty(N_TRANSACTIONS, dtype=object)
    partner_weight_base = partners["revenue_contribution_factor"].to_numpy() * np.where(partners["is_churned"].eq(1), 0.25, 1.0)

    for category in np.unique(product_categories):
        txn_mask = product_categories == category
        eligible = partners.index[partners["category_focus"].eq(category)].to_numpy()
        if len(eligible) == 0:
            eligible = partners.index.to_numpy()
        weights = partner_weight_base[eligible]
        weights = weights / weights.sum()
        chosen = rng.choice(eligible, size=txn_mask.sum(), replace=True, p=weights)
        partner_ids[txn_mask] = partners.loc[chosen, "partner_id"].to_numpy()

    transaction_dates = generate_transaction_dates(rng, N_TRANSACTIONS)
    quantity = rng.choice([1, 2, 3, 4], size=N_TRANSACTIONS, p=[0.78, 0.16, 0.045, 0.015])
    base_price = products.loc[product_idx, "base_price"].to_numpy()
    transaction_value = np.clip(base_price * quantity * rng.uniform(0.82, 1.05, size=N_TRANSACTIONS), 100, 6000)

    customer_risk = customers.set_index("customer_id")["customer_risk_profile"]
    customer_return_prop = customers.set_index("customer_id")["customer_return_propensity"]
    customer_segment = customers.set_index("customer_id")["customer_segment"]
    loc_risk = locations.set_index("location_id")["logistics_risk_score"]
    loc_cod = locations.set_index("location_id")["cod_preference"]
    loc_sla = locations.set_index("location_id")["avg_delivery_sla_days"]
    partner_failure = partners.set_index("partner_id")["partner_failure_rate"]
    partner_sla = partners.set_index("partner_id")["sla_adherence_rate"]
    partner_rating = partners.set_index("partner_id")["avg_rating"]
    product_risk = products.set_index("product_id")["product_risk_score"]
    product_return = products.set_index("product_id")["product_return_proneness"]

    customer_risk_arr = customer_risk.loc[customer_ids].to_numpy()
    customer_return_arr = customer_return_prop.loc[customer_ids].to_numpy()
    customer_segment_arr = customer_segment.loc[customer_ids].to_numpy()
    loc_risk_arr = loc_risk.loc[location_ids].to_numpy()
    loc_cod_arr = loc_cod.loc[location_ids].to_numpy()
    loc_sla_arr = loc_sla.loc[location_ids].to_numpy()
    partner_failure_arr = partner_failure.loc[partner_ids].to_numpy()
    partner_sla_arr = partner_sla.loc[partner_ids].to_numpy()
    partner_rating_arr = partner_rating.loc[partner_ids].to_numpy()
    product_risk_arr = product_risk.loc[product_ids].to_numpy()
    product_return_arr = product_return.loc[product_ids].to_numpy()

    raw_cod_prob = (
        loc_cod_arr
        + np.where(customer_segment_arr == "Bargain", 0.08, 0)
        + np.where(customer_segment_arr == "Power", -0.08, 0)
        + np.where(transaction_value > 1500, 0.05, 0)
        + rng.normal(0, 0.025, N_TRANSACTIONS)
    )
    cod_prob = calibrate_existing_probability(np.clip(raw_cod_prob, 0.25, 0.95), TARGET_COD_SHARE)
    is_cod = rng.random(N_TRANSACTIONS) < cod_prob

    non_cod_methods = np.array(["UPI", "Credit Card", "Debit Card", "Wallet", "Net Banking"])
    non_cod_weights = np.array([0.48, 0.20, 0.16, 0.11, 0.05])
    payment_methods = np.where(is_cod, "COD", rng.choice(non_cod_methods, size=N_TRANSACTIONS, replace=True, p=non_cod_weights))

    high_value_signal = np.clip((transaction_value - 700) / 2500, 0, 1)
    festival_signal = pd.DatetimeIndex(transaction_dates).month.isin([10, 11, 12]).astype(int)

    failure_linear = (
        0.80 * is_cod.astype(float)
        + 1.35 * loc_risk_arr
        + 11.0 * customer_risk_arr
        + 4.5 * partner_failure_arr
        + 1.20 * (1 - partner_sla_arr)
        + 0.75 * product_risk_arr
        + 0.38 * high_value_signal
        + 0.22 * (quantity > 1).astype(float)
        + 0.15 * festival_signal
        + rng.normal(0, 0.25, N_TRANSACTIONS)
    )
    failure_prob = calibrate_probability(failure_linear, TARGET_FAILURE_RATE)
    is_failed = (rng.random(N_TRANSACTIONS) < failure_prob).astype(int)

    transactions = pd.DataFrame(
        {
            "transaction_id": [f"TXN{i + 1:08d}" for i in range(N_TRANSACTIONS)],
            "transaction_date": pd.DatetimeIndex(transaction_dates).date,
            "customer_id": customer_ids,
            "partner_id": partner_ids,
            "product_id": product_ids,
            "location_id": location_ids,
            "quantity": quantity,
            "transaction_value": np.round(transaction_value, 2),
            "order_status": np.where(is_failed == 1, "Failed", "Delivered"),
            "is_failed": is_failed,
            "failure_probability_simulated": np.round(failure_prob, 5),
            "delivery_sla_days": np.round(loc_sla_arr + rng.normal(0, 0.4, N_TRANSACTIONS), 2),
        }
    )

    payment_status = np.where(
        payment_methods == "COD",
        np.where(is_failed == 1, "Not Collected", "Collected"),
        np.where(is_failed == 1, rng.choice(["Refunded", "Pending Refund"], size=N_TRANSACTIONS, p=[0.75, 0.25]), "Paid"),
    )
    payments = pd.DataFrame(
        {
            "payment_id": [f"PAY{i + 1:08d}" for i in range(N_TRANSACTIONS)],
            "transaction_id": transactions["transaction_id"],
            "payment_method": payment_methods,
            "payment_status": payment_status,
            "payment_value": transactions["transaction_value"],
            "is_cod": (payment_methods == "COD").astype(int),
        }
    )

    delivered_mask = is_failed == 0
    return_linear = (
        2.2 * product_return_arr
        + 0.9 * customer_return_arr
        + 0.35 * is_cod.astype(float)
        + 0.20 * high_value_signal
        + 0.12 * (partner_rating_arr < 3.7).astype(float)
        + rng.normal(0, 0.20, N_TRANSACTIONS)
    )
    return_prob = np.zeros(N_TRANSACTIONS)
    return_prob[delivered_mask] = calibrate_probability(return_linear[delivered_mask], TARGET_RETURN_RATE)
    is_returned = (rng.random(N_TRANSACTIONS) < return_prob).astype(int)

    return_reasons = np.array(["Size/Fit Issue", "Damaged Product", "Wrong Item", "Quality Issue", "Changed Mind", "Late Delivery", "Other"])
    return_reason_weights = np.array([0.28, 0.16, 0.12, 0.20, 0.10, 0.09, 0.05])
    selected_return_reasons = rng.choice(return_reasons, size=N_TRANSACTIONS, replace=True, p=return_reason_weights)

    raw_return_dates = pd.DatetimeIndex(transaction_dates) + pd.to_timedelta(rng.integers(2, 15, size=N_TRANSACTIONS), unit="D")
    return_dates_as_text = pd.Series(raw_return_dates.date).astype(str).to_numpy()

    returns = pd.DataFrame(
        {
            "return_id": np.where(is_returned == 1, [f"RET{i + 1:08d}" for i in range(N_TRANSACTIONS)], ""),
            "transaction_id": transactions["transaction_id"],
            "is_returned": is_returned,
            "return_reason": np.where(is_returned == 1, selected_return_reasons, ""),
            "return_date": np.where(is_returned == 1, return_dates_as_text, ""),
            "refund_amount": np.where(is_returned == 1, np.round(transaction_value * rng.uniform(0.75, 1.0, N_TRANSACTIONS), 2), 0.0),
            "reverse_logistics_cost": np.where(is_returned == 1, np.round(rng.uniform(45, 120, N_TRANSACTIONS), 2), 0.0),
        }
    )

    return transactions, payments, returns


def create_data_dictionary() -> pd.DataFrame:
    rows = [
        ("customers", "customer_id", "Unique customer identifier."),
        ("customers", "signup_date", "Customer registration date."),
        ("customers", "home_location_id", "Primary customer location linked to locations table."),
        ("customers", "customer_segment", "Synthetic segment: New, Regular, Power, Bargain."),
        ("customers", "acquisition_channel", "Customer acquisition source."),
        ("customers", "avg_monthly_orders", "Expected monthly order frequency."),
        ("customers", "customer_risk_profile", "Simulated customer reliability signal."),
        ("customers", "customer_return_propensity", "Simulated tendency to return products."),
        ("customers", "loyalty_tier", "Synthetic loyalty tier."),
        ("partners", "partner_id", "Unique partner/vendor identifier."),
        ("partners", "onboarding_date", "Partner onboarding date."),
        ("partners", "primary_location_id", "Primary partner operating location."),
        ("partners", "category_focus", "Main product category handled by the partner."),
        ("partners", "avg_rating", "Average customer rating for partner."),
        ("partners", "sla_adherence_rate", "Percentage of orders meeting SLA expectation."),
        ("partners", "cancellation_rate", "Historical partner cancellation percentage."),
        ("partners", "partner_failure_rate", "Historical partner-linked failure percentage."),
        ("partners", "monthly_order_growth_rate", "Recent monthly order growth rate."),
        ("partners", "inactive_days", "Days since last meaningful activity."),
        ("partners", "monthly_capacity", "Approximate monthly order handling capacity."),
        ("partners", "revenue_contribution_factor", "Relative revenue contribution factor."),
        ("partners", "is_churned", "Simulated partner churn label."),
        ("partners", "partner_status", "Active, Watchlist, or Churned."),
        ("products", "product_id", "Unique product identifier."),
        ("products", "category", "Product category."),
        ("products", "sub_category", "Product sub-category."),
        ("products", "base_price", "Base product price in INR."),
        ("products", "product_return_proneness", "Product-level return tendency."),
        ("products", "product_risk_score", "Product-level operational risk score."),
        ("products", "category_demand_weight", "Demand weight used during synthetic sampling."),
        ("products", "is_fragile_or_fit_sensitive", "Flag for categories sensitive to damage, fit, or quality issues."),
        ("locations", "location_id", "Unique location identifier."),
        ("locations", "city", "City name."),
        ("locations", "region", "Business region."),
        ("locations", "state", "State name."),
        ("locations", "pincode", "Synthetic pincode."),
        ("locations", "market_tier", "Metro, Tier 1, or Tier 2."),
        ("locations", "demand_index", "Relative demand potential index."),
        ("locations", "cod_preference", "Expected COD preference in location."),
        ("locations", "logistics_risk_score", "Operational/logistics risk score."),
        ("locations", "avg_delivery_sla_days", "Average expected delivery SLA."),
        ("locations", "expansion_potential_score", "Demand-adjusted expansion opportunity signal."),
        ("transactions", "transaction_id", "Unique transaction/order identifier."),
        ("transactions", "transaction_date", "Transaction date."),
        ("transactions", "customer_id", "Foreign key to customers table."),
        ("transactions", "partner_id", "Foreign key to partners table."),
        ("transactions", "product_id", "Foreign key to products table."),
        ("transactions", "location_id", "Foreign key to locations table."),
        ("transactions", "quantity", "Units purchased."),
        ("transactions", "transaction_value", "Order value in INR."),
        ("transactions", "order_status", "Delivered or Failed."),
        ("transactions", "is_failed", "Failure label used for classification."),
        ("transactions", "failure_probability_simulated", "Synthetic probability used to generate failure label."),
        ("transactions", "delivery_sla_days", "Expected delivery SLA for transaction."),
        ("payments", "payment_id", "Unique payment identifier."),
        ("payments", "transaction_id", "Foreign key to transactions table."),
        ("payments", "payment_method", "COD, UPI, Credit Card, Debit Card, Wallet, or Net Banking."),
        ("payments", "payment_status", "Paid, Collected, Not Collected, Refunded, or Pending Refund."),
        ("payments", "payment_value", "Payment amount in INR."),
        ("payments", "is_cod", "COD flag."),
        ("returns", "return_id", "Return identifier when a return occurs."),
        ("returns", "transaction_id", "Foreign key to transactions table."),
        ("returns", "is_returned", "Return label."),
        ("returns", "return_reason", "Reason for return."),
        ("returns", "return_date", "Date of return."),
        ("returns", "refund_amount", "Refund amount in INR."),
        ("returns", "reverse_logistics_cost", "Return logistics cost in INR."),
    ]
    return pd.DataFrame(rows, columns=["table_name", "column_name", "description"])


def create_validation_summary(customers, partners, products, locations, transactions, payments, returns) -> pd.DataFrame:
    delivered_orders = transactions["is_failed"].eq(0).sum()
    metrics = [
        ("customers_count", len(customers), "Number of customers generated."),
        ("partners_count", len(partners), "Number of partners generated."),
        ("products_count", len(products), "Number of products generated."),
        ("locations_count", len(locations), "Number of pincode-level locations generated."),
        ("transactions_count", len(transactions), "Number of transactions generated."),
        ("date_min", str(transactions["transaction_date"].min()), "Earliest transaction date."),
        ("date_max", str(transactions["transaction_date"].max()), "Latest transaction date."),
        ("cod_share", round(float(payments["is_cod"].mean()), 4), "Target is around 0.72."),
        ("failure_rate", round(float(transactions["is_failed"].mean()), 4), "Target is around 0.03."),
        ("return_rate_among_delivered", round(float(returns["is_returned"].sum() / delivered_orders), 4), "Target is around 0.18."),
        ("partner_churn_rate", round(float(partners["is_churned"].mean()), 4), "Target is around 0.12."),
        ("avg_transaction_value", round(float(transactions["transaction_value"].mean()), 2), "Average order value in INR."),
        ("median_transaction_value", round(float(transactions["transaction_value"].median()), 2), "Median order value in INR."),
        ("total_transaction_value", round(float(transactions["transaction_value"].sum()), 2), "Synthetic total transaction value."),
    ]
    return pd.DataFrame(metrics, columns=["metric", "value", "notes"])


def write_summary_report(root: Path, validation_summary: pd.DataFrame) -> None:
    metric = validation_summary.set_index("metric")["value"].to_dict()
    summary = f"""# Phase 3 Data Generation Summary

## Status

Phase 3 synthetic data generation completed successfully.

## Data Generated

| Dataset | Description |
|---|---|
| customers.csv | Customer profiles, segments, risk profile, return propensity |
| partners.csv | Partner/vendor performance, SLA, churn label, category focus |
| products.csv | Product catalog, categories, price, product risk |
| locations.csv | City, region, pincode, demand index, COD preference, logistics risk |
| transactions.csv | Main fact table with transaction records and failure label |
| payments.csv | Payment method and payment status for each transaction |
| returns.csv | Return label, return reason, refund, and reverse logistics cost |

## Validation Metrics

| Metric | Value |
|---|---:|
| Customers | {metric.get('customers_count')} |
| Partners | {metric.get('partners_count')} |
| Products | {metric.get('products_count')} |
| Locations | {metric.get('locations_count')} |
| Transactions | {metric.get('transactions_count')} |
| Date Range | {metric.get('date_min')} to {metric.get('date_max')} |
| COD Share | {metric.get('cod_share')} |
| Failure Rate | {metric.get('failure_rate')} |
| Return Rate Among Delivered Orders | {metric.get('return_rate_among_delivered')} |
| Partner Churn Rate | {metric.get('partner_churn_rate')} |
| Average Transaction Value | ₹{metric.get('avg_transaction_value')} |
| Median Transaction Value | ₹{metric.get('median_transaction_value')} |

## Business Assumption Check

The generated data is calibrated to match the project assumptions:

- COD share around 72%
- Base transaction failure rate around 3%
- Return rate around 18%
- Partner churn rate around 12%
- Transaction value mostly within a realistic marketplace range

## Important Note

This dataset is synthetic and created for portfolio, learning, GitHub, and interview demonstration purposes. It should not be represented as real company data.
"""
    (root / "reports" / "data_generation_summary.md").write_text(summary, encoding="utf-8")


def save_outputs(root, customers, partners, products, locations, transactions, payments, returns, data_dictionary, validation_summary):
    customers.to_csv(root / "data/raw/customers.csv", index=False)
    partners.to_csv(root / "data/raw/partners.csv", index=False)
    products.to_csv(root / "data/raw/products.csv", index=False)
    locations.to_csv(root / "data/raw/locations.csv", index=False)
    transactions.to_csv(root / "data/raw/transactions.csv", index=False)
    payments.to_csv(root / "data/raw/payments.csv", index=False)
    returns.to_csv(root / "data/raw/returns.csv", index=False)
    data_dictionary.to_csv(root / "data/processed/data_dictionary.csv", index=False)
    validation_summary.to_csv(root / "data/processed/data_validation_summary.csv", index=False)
    write_summary_report(root, validation_summary)


def main():
    rng = np.random.default_rng(RANDOM_SEED)
    root = get_project_root()
    ensure_directories(root)

    print("Generating locations...")
    locations = generate_locations(rng)

    print("Generating products...")
    products = generate_products(rng)

    print("Generating customers...")
    customers = generate_customers(rng, locations)

    print("Generating partners...")
    partners = generate_partners(rng, locations, products)

    print("Generating transactions, payments, and returns...")
    transactions, payments, returns = generate_transactions_payments_returns(rng, customers, partners, products, locations)

    print("Creating data dictionary and validation summary...")
    data_dictionary = create_data_dictionary()
    validation_summary = create_validation_summary(customers, partners, products, locations, transactions, payments, returns)

    print("Saving files...")
    save_outputs(root, customers, partners, products, locations, transactions, payments, returns, data_dictionary, validation_summary)

    print("\nPhase 3 data generation completed successfully.\n")
    print(validation_summary.to_string(index=False))
    print("\nFiles saved to:")
    print(f"- {root / 'data/raw'}")
    print(f"- {root / 'data/processed'}")
    print(f"- {root / 'reports/data_generation_summary.md'}")


if __name__ == "__main__":
    main()
