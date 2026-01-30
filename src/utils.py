# src/utils.py
import json
from src.invoice_data import InvoiceData

def validate_float(value):
    """
    Validates and returns a float, or 0.0 on error.
    """
    try:
        return float(value)
    except ValueError:
        return 0.0

def validate_int(value):
    """
    Validates and returns an int, or 0 on error.
    """
    try:
        return int(value)
    except ValueError:
        return 0

def save_invoice(data, file_path):
    """
    Saves invoice data to JSON.
    """
    with open(file_path, 'w') as f:
        json.dump(data.to_dict(), f, indent=4)

def load_invoice(file_path):
    """
    Loads invoice data from JSON.
    """
    with open(file_path, 'r') as f:
        data_dict = json.load(f)
    data = InvoiceData()
    data.from_dict(data_dict)
    return data