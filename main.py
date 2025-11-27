import functions as fn
import pandas as pd 

REGISTERED_USERS = [
    ("admin", "900101015001"), 
    ("testuser", "851225075050")
]

def get_valid_input(prompt: str, data_type: type, error_msg: str, validation_func=None):
    while True:
        try:
            user_input = input(prompt).strip()
            
            if validation_func and not validation_func(user_input):
                print(error_msg)
                continue
                
            value = data_type(user_input)
            
            if data_type in (int, float) and value < 0:
                print("Error: Input value cannot be negative.")
                continue
                
            return value
            
        except ValueError:
            print(error_msg)
        except Exception as e:
            print(f"An unexpected error occurred: {e}")

def get_ic_input(prompt: str) -> str:
    return get_valid_input(
        prompt, 
        str, 
        "Error: IC Number must be 12 digits.",
        lambda x: len(x) == 12 and x.isdigit()
    )

def get_password_input(prompt: str) -> str:
    return get_valid_input(
        prompt, 
        str, 
        "Error: Password must be 4 digits.",
        lambda x: len(x) == 4 and x.isdigit()
    )


def handle_registration():
    print("\n--- New User Registration ---")
    while True:
        user_id = input("Enter new User ID: ").strip()
        existing_ids = {user[0] for user in REGISTERED_USERS} 
        if user_id in existing_ids:
            print("Error: User ID already exists. Please choose another.")
            continue
        if not user_id:
            print("Error: User ID cannot be empty.")
            continue
        break
        
    ic_number = get_ic_input("Enter your 12-digit IC Number (Full IC): ")
    password_check = get_password_input("Enter your password (Last 4 digits of IC) to confirm: ")
    
    if fn.verify_user(ic_number, password_check): 
        REGISTERED_USERS.append((user_id, ic_number))
        print("Registration successful! Attempting auto-login...")
        return handle_login(user_id, ic_number, password_check) 
    else:
        print("Error: Registration failed. IC and password do not match.")
        return False, None, None

def handle_login(user_id_input=None, ic_number_input=None, password_input=None):
    print("\n--- User Login ---")
    
    if user_id_input:
        user_id, ic_number, password = user_id_input, ic_number_input, password_input
    else:
        user_id = input("Enter User ID: ").strip()
        ic_number = get_ic_input("Enter your 12-digit IC Number (Full IC): ")
        password = get_password_input("Enter password (Last 4 digits of IC): ")
        
    auth_ic = next(((ic) for uid, ic in REGISTERED_USERS if uid == user_id), None)
    
    if auth_ic is None or auth_ic != ic_number:
        print("Error: User ID or IC Number is not registered or does not match.")
        return False, None, None
    
    if fn.verify_user(ic_number, password): 
        print(f"\nWelcome back, {user_id}! Login successful.")
        return True, user_id, ic_number
    else:
        print("Error: Login failed. Incorrect password.")
        return False, None, None


def main_menu():
    logged_in_user = None
    logged_in_ic = None
    
    while True:
        print("\n" + "="*40)
        print(" Malaysian Tax Input Program")
        print("="*40)
        
        if not logged_in_user:
            print("1. Login")
            print("2. Register New User")
            print("3. Exit")
            choice = get_valid_input("Enter your choice (1-3): ", str, "Error: Invalid choice.", lambda x: x in ('1', '2', '3'))
            
            if choice == '1':
                logged_in, logged_in_user, logged_in_ic = handle_login()
            elif choice == '2':
                logged_in, logged_in_user, logged_in_ic = handle_registration()
            elif choice == '3':
                print("Program terminated. Thank you!")
                break
        
        else:
            print("\n--- User Dashboard ---")
            print(f"Current User: {logged_in_user}")
            print("1. Enter Tax Data and Calculate")
            print("2. View Historical Tax Records")
            print("3. Logout")
            
            sub_choice = get_valid_input("Enter your choice (1-3): ", str, "Error: Invalid choice.", lambda x: x in ('1', '2', '3'))
            
            if sub_choice == '1':
                annual_income = get_valid_input(
                    "Enter Annual Employment Income (RM): ", float, "Error: Invalid input. Please use a number format (e.g., 65000.00)."
                )
                tax_relief = get_valid_input(
                    "Enter Total Tax Relief Amount (RM): ", float, "Error: Invalid input. Please use a number format."
                )
                
                tax_payable = fn.calculate_tax(annual_income, tax_relief)
                
                print("\n" + "~"*40)
                print("         TAX CALCULATION SUMMARY")
                print("~"*40)
                print(f"Annual Income:           RM {annual_income:,.2f}")
                print(f"Total Tax Relief:        RM {tax_relief:,.2f}")
                print(f"Chargeable Income:       RM {max(0, annual_income - tax_relief):,.2f}")
                print(f"---")
                print(f"Tax Payable:             RM {max(0, tax_payable):,.2f}")
                print("~"*40)
                
                user_data = {
                    'ID': logged_in_user,
                    'IC_Number': logged_in_ic,
                    'Annual_Income': f"{annual_income:,.2f}",
                    'Tax_Relief': f"{tax_relief:,.2f}",
                    'Tax_Payable': f"{max(0, tax_payable):,.2f}"
                }
                fn.save_to_csv(user_data) 
                
            elif sub_choice == '2':
                print("\n--- Tax Records ---")
                df_records = fn.read_from_csv() 
                
                if df_records is not None:
                    user_records = df_records[df_records['ID'] == logged_in_user]
                    
                    if not user_records.empty:
                        print(user_records.to_string(index=False)) 
                    else:
                        print(f"User {logged_in_user} has no tax records yet.")
                else:
                    print("No tax record file found.")

            elif sub_choice == '3':
                logged_in_user = None
                logged_in_ic = None
                print("You have successfully logged out.")

if __name__ == "__main__":
    main_menu()