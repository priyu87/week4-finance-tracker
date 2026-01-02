"""
main.py - Main application module
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from finance_tracker.expense_manager import ExpenseManager
from finance_tracker.file_handler import FileHandler
from finance_tracker.reports import Reports
from finance_tracker.utils import display_menu, get_valid_input


class FinanceTracker:
    def __init__(self):
        self.expense_manager = ExpenseManager()
        self.file_handler = FileHandler()
        self.reports = Reports()
        self.load_data()
    
    def load_data(self):
        """Load expenses from file and set next_id in expense manager."""
        try:
            # Load returns a tuple: (expenses_list, next_id)
            expenses, next_id = self.file_handler.load_expenses()
            self.expense_manager.expenses = expenses
            self.expense_manager.next_id = next_id
            print("✓ Data loaded successfully!")
            print(f"Loaded {len(expenses)} expense(s)")
        except FileNotFoundError:
            print("No existing data found. Starting fresh...")
        except Exception as e:
            print(f"Error loading data: {e}")
    
    def save_data(self):
        """Save expenses to file."""
        try:
            success = self.file_handler.save_expenses(self.expense_manager.expenses)
            if success:
                print("✓ Data saved successfully!")
            else:
                print("✗ Failed to save data")
        except Exception as e:
            print(f"Error saving data: {e}")
    
    def run(self):
        """Main application loop."""
        print("=" * 60)
        print("          PERSONAL FINANCE TRACKER")
        print("=" * 60)
        print(f"Version 1.0 | Expenses: {len(self.expense_manager.expenses)}")
        
        while True:
            display_menu()
            choice = get_valid_input("\nEnter your choice (0-9): ", 
                                   validation_func=lambda x: x in [str(i) for i in range(10)])
            
            if choice == '1':
                self.add_expense()
            elif choice == '2':
                self.view_expenses()
            elif choice == '3':
                self.edit_expense()
            elif choice == '4':
                self.delete_expense()
            elif choice == '5':
                self.search_expenses()
            elif choice == '6':
                self.generate_monthly_report()
            elif choice == '7':
                self.view_category_breakdown()
            elif choice == '8':
                self.set_budget()
            elif choice == '9':
                self.export_data()
            elif choice == '0':
                self.exit_application()
                break
    
    def add_expense(self):
        """Add a new expense."""
        print("\n" + "=" * 40)
        print("           ADD NEW EXPENSE")
        print("=" * 40)
        
        try:
            date = get_valid_input("Date (YYYY-MM-DD): ", 
                                 validation_func=self._validate_date)
            amount = float(get_valid_input("Amount: ", 
                                         validation_func=self._validate_amount))
            category = get_valid_input("Category: ", 
                                     validation_func=self._validate_category)
            description = input("Description: ").strip()
            
            expense = self.expense_manager.add_expense(date, amount, category, description)
            self.save_data()
            print(f"\n✓ Expense added successfully (ID: {expense.id})!")
        except ValueError as e:
            print(f"\n✗ Error: Invalid input - {e}")
        except Exception as e:
            print(f"\n✗ Error: {e}")
    
    def view_expenses(self):
        """View all expenses."""
        print("\n" + "=" * 40)
        print("           ALL EXPENSES")
        print("=" * 40)
        
        if not self.expense_manager.expenses:
            print("No expenses found.")
            return
        
        print(f"\nTotal Expenses: {len(self.expense_manager.expenses)}")
        print(f"Total Amount: ${self.expense_manager.get_total_expenses():.2f}")
        print("-" * 80)
        
        expenses = self.expense_manager.get_all_expenses()
        for expense in expenses:
            print(f"ID: {expense.id:3} | Date: {expense.date} | "
                  f"Amount: ${expense.amount:8.2f} | "
                  f"Category: {expense.category:15} | "
                  f"Description: {expense.description[:30]}...")
        
        print("-" * 80)
    
    def edit_expense(self):
        """Edit an existing expense."""
        print("\n" + "=" * 40)
        print("            EDIT EXPENSE")
        print("=" * 40)
        
        if not self.expense_manager.expenses:
            print("No expenses to edit.")
            return
        
        expense_id = get_valid_input("Enter expense ID to edit: ",
                                   validation_func=lambda x: x.isdigit())
        
        try:
            expense_id = int(expense_id)
        except ValueError:
            print("Invalid ID. Please enter a number.")
            return
        
        expense = self.expense_manager.get_expense(expense_id)
        if not expense:
            print(f"\n✗ No expense found with ID {expense_id}")
            return
        
        print(f"\nEditing Expense ID {expense_id}:")
        print(f"Current: Date={expense.date}, Amount=${expense.amount:.2f}, "
              f"Category={expense.category}, Description={expense.description}")
        
        print("\nLeave blank to keep current value:")
        date = input(f"New Date [{expense.date}]: ").strip()
        amount_input = input(f"New Amount [${expense.amount:.2f}]: ").strip()
        category = input(f"New Category [{expense.category}]: ").strip()
        description = input(f"New Description [{expense.description}]: ").strip()
        
        # Use current values if new ones are empty
        new_date = date if date else expense.date
        new_amount = expense.amount
        if amount_input:
            try:
                # Remove $ sign if present
                amount_clean = amount_input.replace('$', '').strip()
                new_amount = float(amount_clean)
            except ValueError:
                print("Invalid amount. Keeping current value.")
        
        new_category = category if category else expense.category
        new_description = description if description else expense.description
        
        try:
            updated = self.expense_manager.update_expense(
                expense_id,
                new_date,
                new_amount,
                new_category,
                new_description
            )
            
            if updated:
                self.save_data()
                print("\n✓ Expense updated successfully!")
            else:
                print("\n✗ Failed to update expense")
        except Exception as e:
            print(f"\n✗ Error: {e}")
    
    def delete_expense(self):
        """Delete an expense."""
        print("\n" + "=" * 40)
        print("           DELETE EXPENSE")
        print("=" * 40)
        
        if not self.expense_manager.expenses:
            print("No expenses to delete.")
            return
        
        expense_id = get_valid_input("Enter expense ID to delete: ",
                                   validation_func=lambda x: x.isdigit())
        
        try:
            expense_id = int(expense_id)
        except ValueError:
            print("Invalid ID. Please enter a number.")
            return
        
        expense = self.expense_manager.get_expense(expense_id)
        if not expense:
            print(f"\n✗ No expense found with ID {expense_id}")
            return
        
        confirm = input(f"Are you sure you want to delete expense {expense_id}? (y/n): ").lower()
        if confirm == 'y':
            if self.expense_manager.delete_expense(expense_id):
                self.save_data()
                print(f"\n✓ Expense {expense_id} deleted successfully!")
            else:
                print(f"\n✗ Failed to delete expense {expense_id}")
    
    def search_expenses(self):
        """Search expenses by criteria."""
        print("\n" + "=" * 40)
        print("           SEARCH EXPENSES")
        print("=" * 40)
        
        if not self.expense_manager.expenses:
            print("No expenses to search.")
            return
        
        print("\nSearch by:")
        print("1. Category")
        print("2. Date Range")
        print("3. Amount Range")
        print("4. Keyword in Description")
        
        choice = get_valid_input("\nChoose search type (1-4): ",
                               validation_func=lambda x: x in ['1', '2', '3', '4'])
        
        results = []
        if choice == '1':
            category = input("Enter category to search: ").strip()
            if category:
                results = self.expense_manager.search_by_category(category)
            else:
                print("Please enter a category to search.")
                return
        elif choice == '2':
            start_date = input("Start date (YYYY-MM-DD): ").strip()
            end_date = input("End date (YYYY-MM-DD): ").strip()
            results = self.expense_manager.search_by_date_range(start_date, end_date)
        elif choice == '3':
            min_amount = input("Minimum amount: ").strip()
            max_amount = input("Maximum amount: ").strip()
            try:
                min_val = float(min_amount) if min_amount else 0
                max_val = float(max_amount) if max_amount else float('inf')
                results = self.expense_manager.search_by_amount_range(min_val, max_val)
            except ValueError:
                print("Invalid amount. Please enter numbers only.")
                return
        elif choice == '4':
            keyword = input("Search keyword: ").strip()
            if keyword:
                results = self.expense_manager.search_by_description(keyword)
            else:
                print("Please enter a keyword to search.")
                return
        
        if results:
            print(f"\nFound {len(results)} expense(s):")
            print("-" * 80)
            for expense in results:
                print(f"ID: {expense.id:3} | Date: {expense.date} | "
                      f"Amount: ${expense.amount:8.2f} | "
                      f"Category: {expense.category:15} | "
                      f"Description: {expense.description}")
            print("-" * 80)
        else:
            print("\nNo expenses found matching your criteria.")
    
    def generate_monthly_report(self):
        """Generate monthly expense report."""
        print("\n" + "=" * 40)
        print("         MONTHLY EXPENSE REPORT")
        print("=" * 40)
        
        if not self.expense_manager.expenses:
            print("No expenses to generate report.")
            return
        
        month = input("Enter month and year (MM-YYYY): ").strip()
        
        try:
            report = self.reports.generate_monthly_report(
                self.expense_manager.expenses, month
            )
            print(f"\nMonthly Report for {month}:")
            print(report)
        except Exception as e:
            print(f"\n✗ Error: {e}")
    
    def view_category_breakdown(self):
        """View expense breakdown by category."""
        print("\n" + "=" * 40)
        print("       CATEGORY BREAKDOWN")
        print("=" * 40)
        
        if not self.expense_manager.expenses:
            print("No expenses to show breakdown.")
            return
        
        breakdown = self.reports.generate_category_breakdown(
            self.expense_manager.expenses
        )
        
        total = self.expense_manager.get_total_expenses()
        print(f"\nTotal Expenses: ${total:.2f}")
        print("-" * 50)
        
        for category, amount in breakdown.items():
            percentage = (amount / total * 100) if total > 0 else 0
            bar = "█" * int(percentage / 2)
            print(f"{category:15}: ${amount:8.2f} ({percentage:5.1f}%) {bar}")
        
        print("-" * 50)
    
    def set_budget(self):
        """Set monthly budget."""
        print("\n" + "=" * 40)
        print("           SET MONTHLY BUDGET")
        print("=" * 40)
        
        try:
            month = input("Enter month (MM-YYYY): ").strip()
            if not month:
                print("Month is required.")
                return
            
            budget_input = input("Enter budget amount: $").strip()
            if not budget_input:
                print("Budget amount is required.")
                return
            
            budget = float(budget_input)
            
            # Save budget to file
            success = self.file_handler.save_budget(month, budget)
            if success:
                print(f"\n✓ Budget for {month} set to ${budget:.2f}")
            else:
                print(f"\n✗ Failed to save budget")
        except ValueError:
            print("Invalid amount. Please enter a number.")
        except Exception as e:
            print(f"\n✗ Error: {e}")
    
    def export_data(self):
        """Export data to CSV."""
        print("\n" + "=" * 40)
        print("           EXPORT DATA")
        print("=" * 40)
        
        if not self.expense_manager.expenses:
            print("No expenses to export.")
            return
        
        filename = input("Enter filename for export (without extension): ").strip()
        if not filename:
            filename = "expenses_export"
        
        try:
            success = self.file_handler.export_to_csv(self.expense_manager.expenses, filename)
            if success:
                print(f"\n✓ Data exported to {filename}.csv successfully!")
            else:
                print(f"\n✗ Failed to export data")
        except Exception as e:
            print(f"\n✗ Error: {e}")
    
    def exit_application(self):
        """Exit the application with confirmation."""
        print("\n" + "=" * 40)
        print("            EXIT APPLICATION")
        print("=" * 40)
        
        save = input("\nSave data before exiting? (y/n): ").lower()
        if save == 'y':
            self.save_data()
        
        print("\n" + "=" * 60)
        print("Thank you for using Personal Finance Tracker!")
        print("=" * 60)
    
    # Validation helper methods
    def _validate_date(self, date_str):
        from datetime import datetime
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False
    
    def _validate_amount(self, amount_str):
        try:
            amount = float(amount_str)
            return amount > 0
        except ValueError:
            return False
    
    def _validate_category(self, category_str):
        return len(category_str.strip()) > 0


def main():
    """Main entry point."""
    tracker = FinanceTracker()
    tracker.run()


if __name__ == "__main__":
    main()