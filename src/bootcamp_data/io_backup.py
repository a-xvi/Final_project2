import pandas as pd

def read_orders_csv(path):
    # Read CSV, convert errors in numeric columns to NaN
    df = pd.read_csv(path, converters={
        "order_amount": lambda x: float(x) if x.replace('.', '', 1).isdigit() else None,
        "quantity": lambda x: float(x) if x.replace('.', '', 1).isdigit() else None
        # Add other numeric columns if needed
    })
    return df
