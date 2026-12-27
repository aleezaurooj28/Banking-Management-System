from abc import ABC, abstractmethod
from datetime import datetime
import json
import os


# ==========================================
# 1. ABSTRACTION & 2. ENCAPSULATION
# ==========================================
class BankAccount(ABC):

    def __init__(
        self, account_number: str, account_holder: str, initial_balance: float
    ):
        self.account_number = account_number
        self.account_holder = account_holder
        self.__balance = 0.0  # Private attribute (Encapsulation)
        self.transactions = []  # Bonus: Transaction history

        if initial_balance >= 0:
            self.__balance = float(initial_balance)
            self._record_transaction(
                "Account Opened", initial_balance, "Initial deposit"
            )
        else:
            raise ValueError("Initial balance cannot be negative.")

    # Controlled access to private __balance
    def get_balance(self) -> float:
        return self.__balance

    # Protected helper to modify balance safely inside child classes
    def _set_balance(self, new_balance: float):
        self.__balance = float(new_balance)

    def _record_transaction(self, tx_type: str, amount: float, note: str = ""):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.transactions.append({
            "timestamp": timestamp,
            "type": tx_type,
            "amount": amount,
            "balance_after": self.__balance,
            "note": note,
        })

    def deposit(self, amount: float) -> bool:
        if amount <= 0:
            print("Error: Deposit amount must be greater than PKR 0.")
            return False
        self.__balance += amount
        self._record_transaction("Deposit", amount)
        print(
            f"Successfully deposited PKR {amount:,.2f}. New Balance: PKR"
            f" {self.__balance:,.2f}"
        )
        return True

    def display_details(self):
        print("-" * 50)
        print(f"Account Type   : {self.__class__.__name__}")
        print(f"Account Number : {self.account_number}")
        print(f"Account Holder : {self.account_holder}")
        print(f"Current Balance: PKR {self.__balance:,.2f}")
        print("Recent Transactions:")
        if not self.transactions:
            print("  No transactions yet.")
        else:
            for tx in self.transactions[-3:]:  # Show last 3 transactions
                print(
                    f"  [{tx['timestamp']}] {tx['type']}: PKR"
                    f" {tx['amount']:,.2f} (Bal: PKR {tx['balance_after']:,.2f})"
                )
        print("-" * 50)

    @abstractmethod
    def withdraw(self, amount: float) -> bool:
        pass

    @abstractmethod
    def calculate_interest(self) -> float:
        pass

    # Bonus: Serialization helper for JSON
    def to_dict(self) -> dict:
        return {
            "account_type": self.__class__.__name__,
            "account_number": self.account_number,
            "account_holder": self.account_holder,
            "balance": self.__balance,
            "transactions": self.transactions,
        }


# ==========================================
# 3. INHERITANCE (Child Classes)
# ==========================================
class SavingsAccount(BankAccount):
    INTEREST_RATE = 0.05  # 5%
    MIN_BALANCE = 1000.0  # PKR 1,000 minimum balance

    def __init__(
        self, account_number: str, account_holder: str, initial_balance: float
    ):
        if initial_balance < self.MIN_BALANCE:
            raise ValueError(
                f"SavingsAccount requires a minimum initial balance of PKR"
                f" {self.MIN_BALANCE:,.2f}."
            )
        super().__init__(account_number, account_holder, initial_balance)

    def withdraw(self, amount: float) -> bool:
        if amount <= 0:
            print("Error: Withdrawal amount must be positive.")
            return False
        if (self.get_balance() - amount) < self.MIN_BALANCE:
            print(
                f"Withdrawal Denied: Must maintain minimum balance of PKR"
                f" {self.MIN_BALANCE:,.2f}."
            )
            return False
        self._set_balance(self.get_balance() - amount)
        self._record_transaction("Withdrawal", amount)
        print(
            f"Withdrew PKR {amount:,.2f}. Remaining Balance: PKR"
            f" {self.get_balance():,.2f}"
        )
        return True

    def calculate_interest(self) -> float:
        interest = self.get_balance() * self.INTEREST_RATE
        print(
            f"[{self.account_number}] Savings Interest (5%): PKR"
            f" {interest:,.2f}"
        )
        return interest


class CurrentAccount(BankAccount):
    INTEREST_RATE = 0.00  # 0%
    OVERDRAFT_LIMIT = 10000.0  # PKR 10,000 overdraft limit

    def __init__(
        self, account_number: str, account_holder: str, initial_balance: float
    ):
        super().__init__(account_number, account_holder, initial_balance)

    def withdraw(self, amount: float) -> bool:
        if amount <= 0:
            print("Error: Withdrawal amount must be positive.")
            return False
        if (self.get_balance() - amount) < -self.OVERDRAFT_LIMIT:
            print(
                f"Withdrawal Denied: Exceeds overdraft limit of PKR"
                f" {self.OVERDRAFT_LIMIT:,.2f}."
            )
            return False
        self._set_balance(self.get_balance() - amount)
        self._record_transaction("Withdrawal", amount)
        print(
            f"Withdrew PKR {amount:,.2f}. Remaining Balance: PKR"
            f" {self.get_balance():,.2f}"
        )
        return True

    def calculate_interest(self) -> float:
        print(
            f"[{self.account_number}] Current Account Interest (0%): PKR 0.00"
        )
        return 0.0


class FixedDepositAccount(BankAccount):
    INTEREST_RATE = 0.10  # 10%

    def __init__(
        self,
        account_number: str,
        account_holder: str,
        initial_balance: float,
        is_matured: bool = False,
    ):
        super().__init__(account_number, account_holder, initial_balance)
        self.is_matured = is_matured

    def withdraw(self, amount: float) -> bool:
        if not self.is_matured:
            print(
                f"Withdrawal Denied [{self.account_number}]: Fixed Deposit has"
                " not matured yet."
            )
            return False
        if amount <= 0 or amount > self.get_balance():
            print("Error: Invalid withdrawal amount.")
            return False
        self._set_balance(self.get_balance() - amount)
        self._record_transaction("Withdrawal", amount, "Matured FD withdrawal")
        print(
            f"Withdrew PKR {amount:,.2f}. Remaining Balance: PKR"
            f" {self.get_balance():,.2f}"
        )
        return True

    def calculate_interest(self) -> float:
        interest = self.get_balance() * self.INTEREST_RATE
        print(
            f"[{self.account_number}] Fixed Deposit Interest (10%): PKR"
            f" {interest:,.2f}"
        )
        return interest

    def to_dict(self) -> dict:
        data = super().to_dict()
        data["is_matured"] = self.is_matured
        return data


# ==========================================
# BONUS: JSON FILE HANDLING
# ==========================================
DATA_FILE = "accounts_data.json"


def save_accounts(accounts: list):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump([acc.to_dict() for acc in accounts], f, indent=4)


def load_accounts() -> list:
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        raw_list = json.load(f)

    accounts = []
    for item in raw_list:
        acc_type = item["account_type"]
        num = item["account_number"]
        holder = item["account_holder"]
        bal = item["balance"]

        if acc_type == "SavingsAccount":
            acc = SavingsAccount(num, holder, bal)
        elif acc_type == "CurrentAccount":
            acc = CurrentAccount(num, holder, bal)
        elif acc_type == "FixedDepositAccount":
            acc = FixedDepositAccount(
                num, holder, bal, item.get("is_matured", False)
            )
        else:
            continue

        acc.transactions = item.get("transactions", [])
        accounts.append(acc)
    return accounts


# ==========================================
# 4. POLYMORPHISM DEMONSTRATION
# ==========================================
def run_polymorphism_demo():
    print("\n" + "=" * 50)
    print("4. POLYMORPHISM DEMONSTRATION")
    print("=" * 50)

    # Create at least two objects of each child class in a single list
    demo_accounts = [
        SavingsAccount("SAV-101", "Ali Raza", 5000),
        SavingsAccount("SAV-102", "Sara Khan", 1500),
        CurrentAccount("CUR-201", "Bilal Ahmed", 2000),
        CurrentAccount("CUR-202", "Zainab Tariq", 500),
        FixedDepositAccount("FD-301", "Usman Malik", 50000, is_matured=False),
        FixedDepositAccount("FD-302", "Ayesha Noor", 30000, is_matured=True),
    ]

    # Single loop without conditional checks on account type
    for account in demo_accounts:
        account.display_details()
        account.calculate_interest()
        account.withdraw(1000)
        print()


# ==========================================
# 5. MENU-DRIVEN APPLICATION
# ==========================================
def find_account(accounts: list, acc_num: str):
    for acc in accounts:
        if acc.account_number == acc_num:
            return acc
    return None


def main():
    accounts = load_accounts()

    while True:
        print("\n=== BANKING MANAGEMENT SYSTEM ===")
        print("1. Create Account")
        print("2. Deposit Money")
        print("3. Withdraw Money")
        print("4. Check Balance")
        print("5. Calculate Interest")
        print("6. Display All Accounts")
        print("7. Exit")
        print("8. Run Polymorphism Demo (Task 4)")

        choice = input("Select an option (1-8): ").strip()

        if choice == "1":
            print("\nAccount Types: [1] Savings  [2] Current  [3] Fixed Deposit")
            t_choice = input("Choose account type: ").strip()
            acc_num = input("Enter Account Number: ").strip()

            if find_account(accounts, acc_num):
                print("Error: Account number already exists.")
                continue

            holder = input("Enter Account Holder Name: ").strip()
            try:
                balance = float(input("Enter Initial Balance (PKR): "))
                if t_choice == "1":
                    acc = SavingsAccount(acc_num, holder, balance)
                elif t_choice == "2":
                    acc = CurrentAccount(acc_num, holder, balance)
                elif t_choice == "3":
                    matured_input = (
                        input("Is the Fixed Deposit matured? (y/n): ")
                        .strip()
                        .lower()
                    )
                    acc = FixedDepositAccount(
                        acc_num, holder, balance, is_matured=(matured_input == "y")
                    )
                else:
                    print("Invalid account type selected.")
                    continue

                accounts.append(acc)
                save_accounts(accounts)
                print("Account created and saved successfully!")
            except ValueError as e:
                print(f"Error: {e}")

        elif choice == "2":
            acc_num = input("Enter Account Number: ").strip()
            acc = find_account(accounts, acc_num)
            if acc:
                try:
                    amount = float(input("Enter Deposit Amount (PKR): "))
                    if acc.deposit(amount):
                        save_accounts(accounts)
                except ValueError:
                    print("Error: Please enter a valid numeric amount.")
            else:
                print("Account not found.")

        elif choice == "3":
            acc_num = input("Enter Account Number: ").strip()
            acc = find_account(accounts, acc_num)
            if acc:
                try:
                    amount = float(input("Enter Withdrawal Amount (PKR): "))
                    if acc.withdraw(amount):
                        save_accounts(accounts)
                except ValueError:
                    print("Error: Please enter a valid numeric amount.")
            else:
                print("Account not found.")

        elif choice == "4":
            acc_num = input("Enter Account Number: ").strip()
            acc = find_account(accounts, acc_num)
            if acc:
                print(
                    f"Account Holder: {acc.account_holder} | Current Balance:"
                    f" PKR {acc.get_balance():,.2f}"
                )
            else:
                print("Account not found.")

        elif choice == "5":
            acc_num = input("Enter Account Number: ").strip()
            acc = find_account(accounts, acc_num)
            if acc:
                acc.calculate_interest()
            else:
                print("Account not found.")

        elif choice == "6":
            if not accounts:
                print("No accounts found in the system.")
            else:
                for acc in accounts:
                    acc.display_details()

        elif choice == "7":
            save_accounts(accounts)
            print("All data saved to JSON. Exiting system. Goodbye!")
            break

        elif choice == "8":
            run_polymorphism_demo()

        else:
            print("Invalid option. Please choose between 1 and 8.")


if __name__ == "__main__":
    main()
