import numpy as np
import pandas as pd


def generate_products(rng: np.random.Generator) -> dict[str, pd.DataFrame]:
    categories = pd.DataFrame(
        [
            {"ProductCategoryKey": 1, "ProductCategoryCode": "BAR", "ProductCategoryName": "Chocolate bars", "TranslationKey": "PRODUCT_CATEGORY_BAR"},
            {"ProductCategoryKey": 2, "ProductCategoryCode": "PRAL", "ProductCategoryName": "Pralines", "TranslationKey": "PRODUCT_CATEGORY_PRAL"},
            {"ProductCategoryKey": 3, "ProductCategoryCode": "COCOA", "ProductCategoryName": "Cocoa powder", "TranslationKey": "PRODUCT_CATEGORY_COCOA"},
            {"ProductCategoryKey": 4, "ProductCategoryCode": "SEAS", "ProductCategoryName": "Seasonal products", "TranslationKey": "PRODUCT_CATEGORY_SEAS"},
            {"ProductCategoryKey": 5, "ProductCategoryCode": "PREM", "ProductCategoryName": "Premium products", "TranslationKey": "PRODUCT_CATEGORY_PREM"},
        ]
    )
    names = {
        1: ["Classic Milk Bar", "Dark 70% Bar", "Hazelnut Crunch Bar", "Caramel Sea Salt Bar"],
        2: ["Velvet Praline Box", "Cherry Liqueur Pralines", "Assorted Truffles", "Nougat Pralines"],
        3: ["Baking Cocoa 200g", "Drinking Cocoa Mix", "Organic Cocoa Powder", "Professional Cocoa 1kg"],
        4: ["Easter Egg Collection", "Christmas Stars", "Valentine Hearts", "Winter Spice Bar"],
        5: ["Single Origin Ecuador", "Gold Label Pralines", "Artisan Dark Selection", "Luxury Gift Hamper"],
    }
    rows = []
    key = 1
    for category_key, product_names in names.items():
        for name in product_names:
            list_price = round(float(rng.uniform(4, 18) if category_key != 5 else rng.uniform(18, 55)), 2)
            rows.append(
                {
                    "ProductKey": key,
                    "ProductSKU": f"CHO-{category_key:02d}-{key:03d}",
                    "ProductName": name,
                    "ProductCategoryKey": category_key,
                    "StandardCost": round(list_price * float(rng.uniform(0.42, 0.62)), 2),
                    "ListPrice": list_price,
                }
            )
            key += 1
    return {"DimProductCategory": categories, "DimProduct": pd.DataFrame(rows)}
