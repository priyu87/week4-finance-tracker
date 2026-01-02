"""
utils.py - Utility functions for the finance tracker
"""
import os
import sys
from datetime import datetime
from typing import Callable, Any


def clear_screen():
    """Clear the terminal screen."""
    os.system('cls' if os.name == 'nt' else 'clear')


def display_menu():
    """Display the main menu."""
    print("\n" + "=" * 40)
    print("          MAIN MENU")
    print("=" * 40)
    print("1. Add New Expense")
    print("2. View All Expenses")
    print("3. Edit Expense")
    print("4. Delete Expense")
    print("5. Search Expenses")
    print("6. Generate Monthly Report")
    print("7. View Category Breakdown")
    print("8. Set Monthly Budget")
    print("9. Export Data to CSV")
    print("0. Exit")
    print("=" * 40)


def get_valid_input(prompt: str, 
                   validation_func: Callable[[str], bool] = None,
                   error_msg: str = "Invalid input. Please try again.") -> str:
    """
    Get validated input from user.
    
    Args:
        prompt: The prompt to display
        validation_func: Function that returns True for valid input
        error_msg: Error message to display for invalid input
    
    Returns:
        Validated input string
    """
    while True:
        user_input = input(prompt).strip()
        
        if validation_func is None or validation_func(user_input):
            return user_input
        else:
            print(error_msg)


def format_currency(amount: float) -> str:
    """Format amount as currency."""
    return f"${amount:,.2f}"


def format_date(date_str: str, input_format: str = "%Y-%m-%d", 
               output_format: str = "%d %b %Y") -> str:
    """Format date string to a more readable format."""
    try:
        date_obj = datetime.strptime(date_str, input_format)
        return date_obj.strftime(output_format)
    except ValueError:
        return date_str


def calculate_percentage(part: float, whole: float) -> float:
    """Calculate percentage."""
    if whole == 0:
        return 0.0
    return (part / whole) * 100


def create_progress_bar(percentage: float, width: int = 20) -> str:
    """Create a text-based progress bar."""
    filled = int(percentage * width / 100)
    bar = "█" * filled + "░" * (width - filled)
    return f"[{bar}]"


def display_table(headers: list, rows: list, column_widths: list = None):
    """Display data in a formatted table."""
    if not rows:
        print("No data to display.")
        return
    
    # Calculate column widths if not provided
    if column_widths is None:
        column_widths = []
        for i in range(len(headers)):
            max_len = len(str(headers[i]))
            for row in rows:
                max_len = max(max_len, len(str(row[i])))
            column_widths.append(max_len + 2)
    
    # Create format string
    format_str = " | ".join([f"{{:<{w}}}" for w in column_widths])
    
    # Display header
    print("\n" + "-" * (sum(column_widths) + 3 * (len(headers) - 1)))
    print(format_str.format(*headers))
    print("-" * (sum(column_widths) + 3 * (len(headers) - 1)))
    
    # Display rows
    for row in rows:
        print(format_str.format(*row))
    
    print("-" * (sum(column_widths) + 3 * (len(headers) - 1)))


def get_month_name(month_num: int) -> str:
    """Get month name from month number."""
    months = [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December"
    ]
    return months[month_num - 1] if 1 <= month_num <= 12 else "Invalid Month"


def validate_date_range(start_date: str, end_date: str) -> bool:
    """Validate that start date is before end date."""
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
        return start <= end
    except ValueError:
        return False


def confirm_action(prompt: str) -> bool:
    """Ask for confirmation before performing an action."""
    response = input(f"{prompt} (y/n): ").lower().strip()
    return response in ['y', 'yes']