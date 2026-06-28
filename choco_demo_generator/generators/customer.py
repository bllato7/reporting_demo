import numpy as np
import pandas as pd
from faker import Faker


CHANNELS = [
    {"SalesChannelKey": 1, "SalesChannelCode": "RETAIL", "SalesChannelName": "Retail chains", "TranslationKey": "CHANNEL_RETAIL"},
    {"SalesChannelKey": 2, "SalesChannelCode": "WHOLESALE", "SalesChannelName": "Wholesale distributors", "TranslationKey": "CHANNEL_WHOLESALE"},
    {"SalesChannelKey": 3, "SalesChannelCode": "ONLINE", "SalesChannelName": "Online customers", "TranslationKey": "CHANNEL_ONLINE"},
    {"SalesChannelKey": 4, "SalesChannelCode": "B2B", "SalesChannelName": "B2B customers", "TranslationKey": "CHANNEL_B2B"},
]


def generate_customers(seed: int, rng: np.random.Generator) -> dict[str, pd.DataFrame]:
    fake_pl = Faker("pl_PL")
    fake_de = Faker("de_DE")
    Faker.seed(seed)
    rows = []
    key = 1
    for country_key, country_code, fake, count in [(1, "PL", fake_pl, 42), (2, "DE", fake_de, 38)]:
        for _ in range(count):
            channel = int(rng.choice([1, 2, 3, 4], p=[0.34, 0.26, 0.25, 0.15]))
            rows.append(
                {
                    "CustomerKey": key,
                    "CustomerCode": f"{country_code}C{key:04d}",
                    "CustomerName": fake.company(),
                    "CountryKey": country_key,
                    "SalesChannelKey": channel,
                    "City": fake.city(),
                    "CreditDays": int(rng.choice([14, 30, 45, 60], p=[0.2, 0.45, 0.25, 0.1])),
                }
            )
            key += 1
    return {"DimSalesChannel": pd.DataFrame(CHANNELS), "DimCustomer": pd.DataFrame(rows)}
