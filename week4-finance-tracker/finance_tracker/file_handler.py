"""
file_handler.py - Handles file operations for expense data
"""
import json
import csv
import os
from datetime import datetime
from typing import List
from .expense import Expense


class FileHandler:
    """Handles all file operations for the finance tracker."""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.expenses_file = os.path.join(data_dir, "expenses.json")
        self.backup_dir = os.path.join(data_dir, "backup")
        self.exports_dir = os.path.join(data_dir, "exports")
        
        # Create directories if they don't exist
        os.makedirs(data_dir, exist_ok=True)
        os.makedirs(self.backup_dir, exist_ok=True)
        os.makedirs(self.exports_dir, exist_ok=True)
    
    def save_expenses(self, expenses: List[Expense]) -> bool:
        """Save expenses to JSON file with backup."""
        try:
            # Create backup before saving
            self._create_backup()
            
            # Convert expenses to dictionaries
            expenses_data = []
            for expense in expenses:
                expenses_data.append(expense.to_dict())
            
            # Save to file
            with open(self.expenses_file, 'w', encoding='utf-8') as f:
                json.dump(expenses_data, f, indent=2)
            
            return True
        except Exception as e:
            print(f"Error saving expenses: {e}")
            # Try to restore from backup
            self._restore_from_backup()
            return False
    
    def load_expenses(self) -> List[Expense]:
        """Load expenses from JSON file."""
        try:
            with open(self.expenses_file, 'r', encoding='utf-8') as f:
                expenses_data = json.load(f)
            
            # Convert dictionaries back to Expense objects
            expenses = []
            for data in expenses_data:
                expense = Expense.from_dict(data)
                expenses.append(expense)
            
            # Find the maximum ID for next_id in expense manager
            if expenses:
                max_id = max(exp.id for exp in expenses if exp.id is not None)
                return expenses, max_id + 1
            
            return expenses, 1
        except FileNotFoundError:
            print("No expenses file found. Starting fresh.")
            return [], 1
        except json.JSONDecodeError as e:
            print(f"Error reading expenses file: {e}")
            return [], 1
        except Exception as e:
            print(f"Unexpected error loading expenses: {e}")
            return [], 1
    
    def export_to_csv(self, expenses: List[Expense], filename: str) -> bool:
        """Export expenses to CSV file."""
        try:
            if not filename.endswith('.csv'):
                filename += '.csv'
            
            filepath = os.path.join(self.exports_dir, filename)
            
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                # Write header
                writer.writerow(['ID', 'Date', 'Amount', 'Category', 'Description'])
                
                # Write expense data
                for expense in expenses:
                    writer.writerow([
                        expense.id,
                        expense.date,
                        expense.amount,
                        expense.category,
                        expense.description
                    ])
            
            print(f"Data exported to {filepath}")
            return True
        except Exception as e:
            print(f"Error exporting to CSV: {e}")
            return False
    
    def import_from_csv(self, filepath: str) -> List[Expense]:
        """Import expenses from CSV file."""
        expenses = []
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                
                for row in reader:
                    try:
                        expense = Expense(
                            date=row['Date'],
                            amount=float(row['Amount']),
                            category=row['Category'],
                            description=row['Description'],
                            id=int(row['ID']) if 'ID' in row and row['ID'] else None
                        )
                        expenses.append(expense)
                    except (ValueError, KeyError) as e:
                        print(f"Skipping invalid row: {row}. Error: {e}")
            
            return expenses
        except FileNotFoundError:
            print(f"File not found: {filepath}")
            return []
        except Exception as e:
            print(f"Error importing from CSV: {e}")
            return []
    
    def save_budget(self, month: str, amount: float) -> bool:
        """Save monthly budget to file."""
        try:
            budget_file = os.path.join(self.data_dir, "budgets.json")
            
            # Load existing budgets
            budgets = {}
            if os.path.exists(budget_file):
                with open(budget_file, 'r') as f:
                    budgets = json.load(f)
            
            # Update budget for month
            budgets[month] = amount
            
            # Save back to file
            with open(budget_file, 'w') as f:
                json.dump(budgets, f, indent=2)
            
            return True
        except Exception as e:
            print(f"Error saving budget: {e}")
            return False
    
    def load_budget(self, month: str) -> float:
        """Load monthly budget from file."""
        try:
            budget_file = os.path.join(self.data_dir, "budgets.json")
            
            if os.path.exists(budget_file):
                with open(budget_file, 'r') as f:
                    budgets = json.load(f)
                    return budgets.get(month, 0.0)
            return 0.0
        except Exception:
            return 0.0
    
    def _create_backup(self):
        """Create a backup of the expenses file."""
        try:
            if os.path.exists(self.expenses_file):
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_file = os.path.join(
                    self.backup_dir, 
                    f"expenses_backup_{timestamp}.json"
                )
                
                # Copy file
                import shutil
                shutil.copy2(self.expenses_file, backup_file)
                
                # Keep only last 5 backups
                self._cleanup_backups()
        except Exception as e:
            print(f"Error creating backup: {e}")
    
    def _restore_from_backup(self):
        """Restore expenses from latest backup."""
        try:
            # Find latest backup
            backup_files = []
            for file in os.listdir(self.backup_dir):
                if file.startswith("expenses_backup_") and file.endswith(".json"):
                    backup_files.append(file)
            
            if backup_files:
                latest_backup = sorted(backup_files)[-1]
                backup_path = os.path.join(self.backup_dir, latest_backup)
                
                # Restore from backup
                import shutil
                shutil.copy2(backup_path, self.expenses_file)
                print(f"Restored from backup: {latest_backup}")
        except Exception as e:
            print(f"Error restoring from backup: {e}")
    
    def _cleanup_backups(self):
        """Keep only the 5 most recent backups."""
        try:
            backup_files = []
            for file in os.listdir(self.backup_dir):
                if file.startswith("expenses_backup_") and file.endswith(".json"):
                    filepath = os.path.join(self.backup_dir, file)
                    backup_files.append((os.path.getmtime(filepath), filepath))
            
            # Sort by modification time (oldest first)
            backup_files.sort()
            
            # Delete oldest files if more than 5
            while len(backup_files) > 5:
                _, oldest_file = backup_files.pop(0)
                os.remove(oldest_file)
        except Exception:
            pass