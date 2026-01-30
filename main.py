# main.py
import sys
from PyQt6.QtWidgets import QApplication
from src.invoice_app import InvoiceGeneratorApp

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = InvoiceGeneratorApp()
    window.show()
    sys.exit(app.exec())  