"""
test_file_handler.py - Tests for file handler module
"""
import unittest
import os
import json
import tempfile
import shutil
from finance_tracker.file_handler import FileHandler
from finance_tracker.expense import Expense


class TestFileHandler(unittest.TestCase):
    
    def setUp(self):
        """Set up temporary directory for tests."""
        self.test_dir = tempfile.mkdtemp()
        self.file_handler = FileHandler(data_dir=self.test_dir)
    
    def tearDown(self):
        """Clean up temporary directory."""
        shutil.rmtree(self.test_dir)
    
    def test_save_and_load_expenses(self):
        """Test saving and loading expenses."""
        # Create test expenses
        expenses = [
            Expense("2024-01-15", 25.50, "Food", "Lunch", 1),
            Expense("2024-01-16", 45.00, "Transport", "Bus pass", 2),
            Expense("2024-01-17", 100.00, "Entertainment", "Concert tickets", 3)
        ]
        
        # Save expenses
        result = self.file_handler.save_expenses(expenses)
        self.assertTrue(result)
        
        # Load expenses
        loaded_expenses, next_id = self.file_handler.load_expenses()
        
        # Verify loaded data
        self.assertEqual(len(loaded_expenses), 3)
        self.assertEqual(next_id, 4)  # Next ID should be 4
        
        # Verify each expense
        for original, loaded in zip(expenses, loaded_expenses):
            self.assertEqual(original.id, loaded.id)
            self.assertEqual(original.date, loaded.date)
            self.assertEqual(original.amount, loaded.amount)
            self.assertEqual(original.category, loaded.category)
            self.assertEqual(original.description, loaded.description)
    
    def test_load_nonexistent_file(self):
        """Test loading from non-existent file."""
        # Use a different directory without the file
        empty_dir = tempfile.mkdtemp()
        handler = FileHandler(data_dir=empty_dir)
        
        expenses, next_id = handler.load_expenses()
        
        self.assertEqual(len(expenses), 0)
        self.assertEqual(next_id, 1)
        
        shutil.rmtree(empty_dir)
    
    def test_export_to_csv(self):
        """Test exporting expenses to CSV."""
        # Create test expenses
        expenses = [
            Expense("2024-01-15", 25.50, "Food", "Lunch", 1),
            Expense("2024-01-16", 45.00, "Transport", "Bus pass", 2)
        ]
        
        # Export to CSV
        result = self.file_handler.export_to_csv(expenses, "test_export")
        self.assertTrue(result)
        
        # Verify file was created
        csv_path = os.path.join(self.test_dir, "exports", "test_export.csv")
        self.assertTrue(os.path.exists(csv_path))
        
        # Read and verify CSV content
        with open(csv_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            self.assertEqual(len(lines), 3)  # Header + 2 rows
            self.assertIn("ID,Date,Amount,Category,Description", lines[0])
    
    def test_save_and_load_budget(self):
        """Test saving and loading budget."""
        # Save budget
        result = self.file_handler.save_budget("01-2024", 1000.00)
        self.assertTrue(result)
        
        # Load budget
        budget = self.file_handler.load_budget("01-2024")
        self.assertEqual(budget, 1000.00)
        
        # Test non-existent budget
        budget = self.file_handler.load_budget("02-2024")
        self.assertEqual(budget, 0.0)
    
    def test_backup_creation(self):
        """Test that backups are created."""
        # Create and save some expenses
        expenses = [Expense("2024-01-15", 25.50, "Food", "Lunch", 1)]
        self.file_handler.save_expenses(expenses)
        
        # Check backup directory
        backup_dir = os.path.join(self.test_dir, "backup")
        backup_files = os.listdir(backup_dir)
        
        # Should have at least one backup
        self.assertTrue(len(backup_files) >= 1)
        self.assertTrue(any(f.startswith("expenses_backup_") for f in backup_files))
    
    def test_corrupted_json_file(self):
        """Test handling of corrupted JSON file."""
        # Create a corrupted JSON file
        corrupted_file = os.path.join(self.test_dir, "expenses.json")
        with open(corrupted_file, 'w') as f:
            f.write("{ invalid json }")
        
        # Try to load - should handle gracefully
        expenses, next_id = self.file_handler.load_expenses()
        self.assertEqual(len(expenses), 0)
        self.assertEqual(next_id, 1)
    
    def test_file_permission_error(self):
        """Test handling of file permission errors."""
        if os.name == 'nt':
            self.skipTest("Permission tests not reliable on Windows")
        
        # Create a read-only file
        read_only_file = os.path.join(self.test_dir, "expenses.json")
        with open(read_only_file, 'w') as f:
            json.dump([], f)
        
        os.chmod(read_only_file, 0o444)  # Read-only
        
        # Try to save - should handle gracefully
        expenses = [Expense("2024-01-15", 25.50, "Food", "Lunch", 1)]
        result = self.file_handler.save_expenses(expenses)
        
        # Restore permissions for cleanup
        os.chmod(read_only_file, 0o666)
        
        # Should return False due to permission error
        self.assertFalse(result)


if __name__ == '__main__':
    unittest.main()