"""
test_expense.py - Tests for expense module
"""
import unittest
from datetime import datetime
from finance_tracker.expense import Expense


class TestExpense(unittest.TestCase):
    
    def test_expense_creation_valid(self):
        """Test creating a valid expense."""
        expense = Expense(
            date="2024-01-15",
            amount=25.50,
            category="Food",
            description="Lunch at restaurant",
            id=1
        )
        
        self.assertEqual(expense.date, "2024-01-15")
        self.assertEqual(expense.amount, 25.50)
        self.assertEqual(expense.category, "Food")
        self.assertEqual(expense.description, "Lunch at restaurant")
        self.assertEqual(expense.id, 1)
    
    def test_expense_creation_invalid_date(self):
        """Test creating expense with invalid date."""
        with self.assertRaises(ValueError):
            Expense(
                date="2024/01/15",  # Invalid format
                amount=25.50,
                category="Food",
                description="Lunch"
            )
    
    def test_expense_creation_invalid_amount(self):
        """Test creating expense with invalid amount."""
        with self.assertRaises(ValueError):
            Expense(
                date="2024-01-15",
                amount=-10,  # Negative amount
                category="Food",
                description="Lunch"
            )
    
    def test_expense_creation_empty_category(self):
        """Test creating expense with empty category."""
        with self.assertRaises(ValueError):
            Expense(
                date="2024-01-15",
                amount=25.50,
                category="",  # Empty category
                description="Lunch"
            )
    
    def test_to_dict(self):
        """Test converting expense to dictionary."""
        expense = Expense(
            date="2024-01-15",
            amount=25.50,
            category="Food",
            description="Lunch",
            id=1
        )
        
        expected_dict = {
            'id': 1,
            'date': '2024-01-15',
            'amount': 25.50,
            'category': 'Food',
            'description': 'Lunch'
        }
        
        self.assertEqual(expense.to_dict(), expected_dict)
    
    def test_from_dict(self):
        """Test creating expense from dictionary."""
        data = {
            'id': 1,
            'date': '2024-01-15',
            'amount': 25.50,
            'category': 'Food',
            'description': 'Lunch'
        }
        
        expense = Expense.from_dict(data)
        
        self.assertEqual(expense.id, 1)
        self.assertEqual(expense.date, "2024-01-15")
        self.assertEqual(expense.amount, 25.50)
        self.assertEqual(expense.category, "Food")
        self.assertEqual(expense.description, "Lunch")
    
    def test_long_description(self):
        """Test expense with long description."""
        # Should work with description under 200 characters
        description = "A" * 199
        expense = Expense(
            date="2024-01-15",
            amount=25.50,
            category="Food",
            description=description
        )
        self.assertEqual(expense.description, description)
    
    def test_too_long_description(self):
        """Test expense with too long description."""
        with self.assertRaises(ValueError):
            Expense(
                date="2024-01-15",
                amount=25.50,
                category="Food",
                description="A" * 201  # Too long
            )
    
    def test_zero_amount(self):
        """Test expense with zero amount."""
        with self.assertRaises(ValueError):
            Expense(
                date="2024-01-15",
                amount=0,
                category="Food",
                description="Free lunch"
            )
    
    def test_large_amount(self):
        """Test expense with large amount."""
        expense = Expense(
            date="2024-01-15",
            amount=1000000.00,
            category="Car",
            description="New car purchase"
        )
        self.assertEqual(expense.amount, 1000000.00)


if __name__ == '__main__':
    unittest.main()