import pandas as pd


def generate_plants() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"PlantKey": 1, "PlantCode": "POZ", "PlantName": "Poznan", "City": "Poznan", "CountryKey": 1, "CompanyKey": 1},
            {"PlantKey": 2, "PlantCode": "GDN", "PlantName": "Gdansk", "City": "Gdansk", "CountryKey": 1, "CompanyKey": 1},
            {"PlantKey": 3, "PlantCode": "DRS", "PlantName": "Dresden", "City": "Dresden", "CountryKey": 2, "CompanyKey": 2},
        ]
    )
