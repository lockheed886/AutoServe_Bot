# data_loader.py
import pandas as pd
import os
from config import DATA_PATH

def load_and_preprocess():
    """
    Load the Kaggle electronics CSV and convert each product
    into a rich text chunk for embedding.
    Returns a list of text strings.
    """
    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(
            f"Dataset not found at '{DATA_PATH}'.\n"
            "Please download from:\n"
            "https://www.kaggle.com/datasets/akeshkumarhp/electronics-products-amazon-10k-items\n"
            "and place the CSV file in the 'data/' folder as 'electronics.csv'"
        )

    df = pd.read_csv(DATA_PATH)

    # ── Normalize column names ────────────────────────────
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    print(f"✅ Loaded dataset: {len(df)} products | Columns: {list(df.columns)}")

    # ── Build text chunks from each product row ───────────
    documents = []
    for _, row in df.iterrows():
        chunk = _build_product_text(row, df.columns.tolist())
        if chunk.strip():
            documents.append(chunk)

    print(f"✅ Created {len(documents)} product text chunks")
    return documents


def _build_product_text(row, columns):
    """
    Convert a product row into a natural-language text chunk.
    Handles common Kaggle electronics dataset column names flexibly.
    """
    parts = []

    # Common column name mappings
    field_map = {
        "name":         ["product_name", "name", "title", "product_title"],
        "category":     ["category", "main_category", "sub_category", "product_category"],
        "price":        ["selling_price", "price", "actual_price", "discounted_price"],
        "rating":       ["ratings", "rating", "average_rating", "stars"],
        "reviews":      ["no_of_ratings", "reviews", "num_reviews", "review_count"],
        "description":  ["about_product", "description", "product_description", "details"],
        "brand":        ["brand", "manufacturer"],
        "asin":         ["asin", "product_id", "id"],
        "discount":     ["discount_percentage", "discount", "savings"],
        "image":        ["img_link", "image", "image_url"],
        "link":         ["product_link", "url", "link"],
    }

    def get_val(label, possible_cols):
        for col in possible_cols:
            if col in columns and pd.notna(row.get(col)):
                val = str(row[col]).strip()
                if val and val.lower() not in ["nan", "none", ""]:
                    return val
        return None

    name = get_val("name", field_map["name"])
    category = get_val("category", field_map["category"])
    price = get_val("price", field_map["price"])
    rating = get_val("rating", field_map["rating"])
    reviews = get_val("reviews", field_map["reviews"])
    description = get_val("description", field_map["description"])
    brand = get_val("brand", field_map["brand"])
    discount = get_val("discount", field_map["discount"])

    if name:
        parts.append(f"Product: {name}")
    if brand:
        parts.append(f"Brand: {brand}")
    if category:
        parts.append(f"Category: {category}")
    if price:
        parts.append(f"Price: {price}")
    if discount:
        parts.append(f"Discount: {discount}%")
    if rating:
        parts.append(f"Rating: {rating} stars")
    if reviews:
        parts.append(f"Number of Reviews: {reviews}")
    if description:
        # Trim very long descriptions
        desc = description[:600] + "..." if len(description) > 600 else description
        parts.append(f"Description: {desc}")

    return "\n".join(parts)


def get_dataset_stats():
    """Return basic stats about the loaded dataset."""
    if not os.path.exists(DATA_PATH):
        return None
    df = pd.read_csv(DATA_PATH)
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    stats = {
        "total_products": len(df),
        "columns": list(df.columns),
    }

    # Try to get category breakdown
    for col in ["category", "main_category", "product_category"]:
        if col in df.columns:
            stats["categories"] = df[col].value_counts().head(10).to_dict()
            break

    return stats