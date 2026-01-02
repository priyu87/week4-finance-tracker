"""
expense_manager.py - Manages collection of expenses
"""
from typing import List, Optional
from datetime import datetime
from .expense import Expense


class ExpenseManager:
    """Manages a collection of expenses."""
    
    def __init__(self):
        self.expenses: List[Expense] = []
        self.next_id = 1
    
    def add_expense(self, date: str, amount: float, category: str, description: str) -> Expense:
        """Add a new expense."""
        expense = Expense(date, amount, category, description, self.next_id)
        self.expenses.append(expense)
        self.next_id += 1
        return expense
    
    def get_expense(self, expense_id: int) -> Optional[Expense]:
        """Get expense by ID."""
        for expense in self.expenses:
            if expense.id == expense_id:
                return expense
        return None
    
    def update_expense(self, expense_id: int, date: str, amount: float, 
                      category: str, description: str) -> bool:
        """Update an existing expense."""
        # First validate the new data
        try:
            # Create a test expense to validate
            test_expense = Expense(date, amount, category, description)
        except Exception as e:
            raise ValueError(f"Invalid expense data: {e}")
        
        # Find and update the expense
        for i, expense in enumerate(self.expenses):
            if expense.id == expense_id:
                # Create updated expense with same ID
                updated = Expense(date, amount, category, description, expense_id)
                self.expenses[i] = updated
                return True
        return False
    
    def delete_expense(self, expense_id: int) -> bool:
        """Delete an expense by ID."""
        for i, expense in enumerate(self.expenses):
            if expense.id == expense_id:
                del self.expenses[i]
                return True
        return False
    
    def get_all_expenses(self) -> List[Expense]:
        """Get all expenses sorted by date (newest first)."""
        try:
            return sorted(self.expenses, 
                         key=lambda x: datetime.strptime(x.date, "%Y-%m-%d"), 
                         reverse=True)
        except Exception:
            # If there's an error with date parsing, return unsorted
            return self.expenses.copy()
    
    def search_by_category(self, category: str) -> List[Expense]:
        """Search expenses by category."""
        return [exp for exp in self.expenses 
                if category.lower() in exp.category.lower()]
    
    def search_by_date_range(self, start_date: str, end_date: str) -> List[Expense]:
        """Search expenses within a date range."""
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d") if start_date else None
            end = datetime.strptime(end_date, "%Y-%m-%d") if end_date else None
            
            results = []
            for exp in self.expenses:
                exp_date = datetime.strptime(exp.date, "%Y-%m-%d")
                if start and exp_date < start:
                    continue
                if end and exp_date > end:
                    continue
                results.append(exp)
            return results
        except ValueError:
            return []
    
    def search_by_amount_range(self, min_amount: float, max_amount: float) -> List[Expense]:
        """Search expenses within an amount range."""
        return [exp for exp in self.expenses 
                if min_amount <= exp.amount <= max_amount]
    
    def search_by_description(self, keyword: str) -> List[Expense]:
        """Search expenses by keyword in description."""
        return [exp for exp in self.expenses 
                if keyword.lower() in exp.description.lower()]
    
    def get_total_expenses(self) -> float:
        """Calculate total of all expenses."""
        return sum(exp.amount for exp in self.expenses)
    
    def get_monthly_total(self, month_year: str) -> float:
        """Calculate total expenses for a specific month."""
        try:
            target_month = datetime.strptime(month_year, "%m-%Y")
            total = 0
            for exp in self.expenses:
                exp_date = datetime.strptime(exp.date, "%Y-%m-%d")
                if exp_date.month == target_month.month and \
                   exp_date.year == target_month.year:
                    total += exp.amount
            return total
        except ValueError:
            return 0.0