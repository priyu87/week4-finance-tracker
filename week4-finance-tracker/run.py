#!/usr/bin/env python3
"""
run.py - Main entry point for the Personal Finance Tracker
"""
import sys
import os

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from finance_tracker.main import main

if __name__ == "__main__":
    main()