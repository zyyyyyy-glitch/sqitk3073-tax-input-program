import pandas as pd
import os

TAX_SCHEDULE = (
    (5000, 0, 0),
    (20000, 0.01, 0),
    (35000, 0.03, 150),
    (50000, 0.06, 600),
    (70000, 0.11, 1500),
    (100000, 0.19, 3700),
    (400000, 0.25, 9400),
    (600000, 0.26, 84400),
    (2000000, 0.28, 136400),
    (float('inf'), 0.30, 528400)
)

def verify_user(ic_number: str, password: str) -> bool:
    if len(ic_number) != 12 or not ic_number.isdigit():
        return False
    expected_password = ic_number[-4:]
    return password == expected_password

def calculate_tax(income: float, tax_relief: float) -> float:
    chargeable_income = max(0, income - tax_relief)
    
    if chargeable_income <= 0:
        return 0.0

    tax_payable = 0.0
    previous_income_limit = 0
    
    for upper_limit, rate, tax_on_previous in TAX_SCHEDULE:
        if chargeable_income > upper_limit:
            tax_payable = tax_on_previous
            previous_income_limit = upper_limit
        else:
            taxable_portion = chargeable_income - previous_income_limit
            tax_in_bracket = taxable_portion * rate
            tax_payable = tax_on_previous + tax_in_bracket
            break
            
    REBATE = 400.00
    if chargeable_income <= 35000:
        tax_payable = max(0, tax_payable - REBATE)
        
    return max(0, tax_payable)

def save_to_csv(data: dict, filename: str = 'tax_records.csv'):
    df_new = pd.DataFrame([data])
    file_exists = os.path.isfile(filename)
    
    try:
        df_new.to_csv(filename, mode='a', index=False, header=not file_exists)
        print(f"\nData successfully saved to {filename}")
    except Exception as e:
        print(f"\nError saving data to CSV: {e}")

def read_from_csv(filename: str = 'tax_records.csv') -> pd.DataFrame | None:
    if not os.path.isfile(filename):
        return None
    
    try:
        df = pd.read_csv(filename)
        return df
    except Exception as e:
        print(f"Error reading CSV file: {e}")
        return None