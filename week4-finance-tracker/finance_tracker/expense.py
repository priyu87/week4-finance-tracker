"""
expense.py - Expense data model and validation
"""
import re
from datetime import datetime
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class Expense:
    """Represents a single expense entry."""
    date: str
    amount: float
    category: str
    description: str
    id: Optional[int] = None
    
    def __post_init__(self):
        """Validate data after initialization."""
        self.validate()
    
    def validate(self):
        """Validate all expense fields."""
        # Validate date format (YYYY-MM-DD)
        try:
            datetime.strptime(self.date, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Date must be in YYYY-MM-DD format")
        
        # Validate amount
        if not isinstance(self.amount, (int, float)):
            raise TypeError("Amount must be a number")
        if self.amount <= 0:
            raise ValueError("Amount must be greater than 0")
        
        # Validate category
        if not self.category or not isinstance(self.category, str):
            raise ValueError("Category must be a non-empty string")
        if len(self.category) > 50:
            raise ValueError("Category cannot exceed 50 characters")
        
        # Validate description
        if not isinstance(self.description, str):
            raise TypeError("Description must be a string")
        if len(self.description) > 200:
            raise ValueError("Description cannot exceed 200 characters")
    
    def to_dict(self):
        """Convert expense to dictionary."""
        return {
            'id': self.id,
            'date': self.date,
            'amount': self.amount,
            'category': self.category,
            'description': self.description
        }
    
    @classmethod
    def from_dict(cls, data: dict):
        """Create expense from dictionary."""
        return cls(
            id=data.get('id'),
            date=data['date'],
            amount=data['amount'],
            category=data['category'],
            description=data['description']
        )