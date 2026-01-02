"""
reports.py - Generates reports and analytics
"""
from datetime import datetime
from typing import List, Dict
from .expense import Expense


class Reports:
    """Generates various reports and analytics for expenses."""
    
    def generate_monthly_report(self, expenses: List[Expense], month_year: str) -> str:
        """Generate a detailed monthly report."""
        try:
            # Parse month and year
            report_month = datetime.strptime(month_year, "%m-%Y")
            
            # Filter expenses for the month
            monthly_expenses = []
            total_amount = 0.0
            
            for expense in expenses:
                exp_date = datetime.strptime(expense.date, "%Y-%m-%d")
                if exp_date.month == report_month.month and \
                   exp_date.year == report_month.year:
                    monthly_expenses.append(expense)
                    total_amount += expense.amount
            
            # Sort by date
            monthly_expenses.sort(key=lambda x: x.date)
            
            # Generate report
            report = []
            report.append("=" * 60)
            report.append(f"MONTHLY EXPENSE REPORT - {report_month.strftime('%B %Y')}")
            report.append("=" * 60)
            report.append(f"\nTotal Expenses: {len(monthly_expenses)}")
            report.append(f"Total Amount: ${total_amount:.2f}")
            report.append("\n" + "-" * 60)
            
            # Daily breakdown
            daily_totals = {}
            for expense in monthly_expenses:
                day = expense.date
                daily_totals[day] = daily_totals.get(day, 0) + expense.amount
            
            report.append("\nDAILY BREAKDOWN:")
            report.append("-" * 40)
            for day, amount in sorted(daily_totals.items()):
                report.append(f"{day}: ${amount:.2f}")
            
            # Category breakdown
            category_totals = {}
            for expense in monthly_expenses:
                category_totals[expense.category] = \
                    category_totals.get(expense.category, 0) + expense.amount
            
            report.append("\nCATEGORY BREAKDOWN:")
            report.append("-" * 40)
            for category, amount in sorted(category_totals.items(), 
                                          key=lambda x: x[1], reverse=True):
                percentage = (amount / total_amount * 100) if total_amount > 0 else 0
                bar = "█" * int(percentage / 2)  # Each █ represents 2%
                report.append(f"{category:20}: ${amount:8.2f} ({percentage:5.1f}%) {bar}")
            
            # Top 5 expenses
            if monthly_expenses:
                report.append("\nTOP 5 EXPENSES:")
                report.append("-" * 40)
                top_expenses = sorted(monthly_expenses, 
                                     key=lambda x: x.amount, 
                                     reverse=True)[:5]
                for i, expense in enumerate(top_expenses, 1):
                    report.append(f"{i}. ${expense.amount:8.2f} - {expense.category:15} "
                                 f"({expense.date}) - {expense.description}")
            
            report.append("\n" + "=" * 60)
            
            return "\n".join(report)
        except ValueError as e:
            return f"Error: Invalid month format. Use MM-YYYY format. Details: {e}"
        except Exception as e:
            return f"Error generating report: {e}"
    
    def generate_category_breakdown(self, expenses: List[Expense]) -> Dict[str, float]:
        """Generate expense breakdown by category."""
        category_totals = {}
        
        for expense in expenses:
            category_totals[expense.category] = \
                category_totals.get(expense.category, 0) + expense.amount
        
        return dict(sorted(category_totals.items(), 
                          key=lambda x: x[1], 
                          reverse=True))
    
    def generate_yearly_summary(self, expenses: List[Expense], year: int) -> str:
        """Generate yearly expense summary."""
        try:
            yearly_expenses = []
            for expense in expenses:
                exp_year = datetime.strptime(expense.date, "%Y-%m-%d").year
                if exp_year == year:
                    yearly_expenses.append(expense)
            
            if not yearly_expenses:
                return f"No expenses found for year {year}"
            
            total_amount = sum(exp.amount for exp in yearly_expenses)
            
            # Monthly breakdown
            monthly_totals = {}
            for expense in yearly_expenses:
                exp_date = datetime.strptime(expense.date, "%Y-%m-%d")
                month_key = exp_date.strftime("%B")
                monthly_totals[month_key] = \
                    monthly_totals.get(month_key, 0) + expense.amount
            
            # Generate report
            report = []
            report.append("=" * 60)
            report.append(f"YEARLY SUMMARY - {year}")
            report.append("=" * 60)
            report.append(f"\nTotal Expenses: {len(yearly_expenses)}")
            report.append(f"Total Amount: ${total_amount:.2f}")
            report.append(f"Average Monthly: ${total_amount/12:.2f}")
            
            report.append("\nMONTHLY BREAKDOWN:")
            report.append("-" * 40)
            for month in ["January", "February", "March", "April", "May", "June",
                         "July", "August", "September", "October", "November", "December"]:
                if month in monthly_totals:
                    amount = monthly_totals[month]
                    percentage = (amount / total_amount * 100) if total_amount > 0 else 0
                    report.append(f"{month:15}: ${amount:10.2f} ({percentage:5.1f}%)")
            
            report.append("\n" + "=" * 60)
            
            return "\n".join(report)
        except Exception as e:
            return f"Error generating yearly summary: {e}"
    
    def get_expense_trend(self, expenses: List[Expense], months: int = 6) -> str:
        """Generate expense trend for last N months."""
        try:
            from collections import defaultdict
            
            # Get current date
            now = datetime.now()
            
            # Calculate last N months
            trend_data = defaultdict(float)
            
            for expense in expenses:
                exp_date = datetime.strptime(expense.date, "%Y-%m-%d")
                
                # Check if expense is within last N months
                months_diff = (now.year - exp_date.year) * 12 + (now.month - exp_date.month)
                if 0 <= months_diff < months:
                    month_key = exp_date.strftime("%b %Y")
                    trend_data[month_key] += expense.amount
            
            # Sort by date
            sorted_months = sorted(trend_data.keys(), 
                                  key=lambda x: datetime.strptime(x, "%b %Y"))
            
            # Generate trend report
            if not sorted_months:
                return "No expense data available for trend analysis."
            
            report = []
            report.append("=" * 50)
            report.append(f"EXPENSE TREND (Last {months} Months)")
            report.append("=" * 50)
            
            max_amount = max(trend_data.values()) if trend_data else 1
            
            for month in sorted_months:
                amount = trend_data[month]
                bar_length = int((amount / max_amount) * 40)
                bar = "█" * bar_length
                report.append(f"{month:10}: ${amount:8.2f} {bar}")
            
            # Calculate average
            total = sum(trend_data.values())
            average = total / len(trend_data) if trend_data else 0
            report.append(f"\nAverage monthly expense: ${average:.2f}")
            
            report.append("=" * 50)
            
            return "\n".join(report)
        except Exception as e:
            return f"Error generating trend: {e}"