import sys
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QLabel, QGroupBox, QFormLayout,
    QLineEdit, QTextEdit, QTableWidget, QHeaderView, QPushButton,
    QHBoxLayout, QFileDialog, QMessageBox, QComboBox, QDateEdit,
    QMenuBar, QMenu, QDialog, QTextBrowser, QScrollArea
)
from PyQt6.QtGui import QFont, QAction
from PyQt6.QtCore import Qt, QDate
from src.pdf_exporter import PDFExporter
from src.invoice_data import InvoiceData
from src.utils import validate_float, validate_int, load_invoice, save_invoice
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class InvoiceGeneratorApp(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Advanced Invoice Generator")
        self.resize(1100, 850)

        self.invoice_data = InvoiceData()

        # ===== SCROLL AREA FIX =====
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self.setCentralWidget(scroll)

        content_widget = QWidget()
        scroll.setWidget(content_widget)

        self.main_layout = QVBoxLayout(content_widget)
        self.main_layout.setSpacing(16)
        self.main_layout.setContentsMargins(20, 20, 20, 20)

        self.create_menu_bar()
        self.add_header()
        self.add_invoice_info_group()
        self.add_party_groups()
        self.add_items_group()
        self.add_totals_group()
        self.add_notes_group()
        self.add_buttons_layout()

        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.status_label)

    # ================= MENU =================
    def create_menu_bar(self):
        menu_bar = QMenuBar(self)
        self.setMenuBar(menu_bar)

        file_menu = QMenu("File", self)
        menu_bar.addMenu(file_menu)

        file_menu.addAction(QAction("New", self, triggered=self.new_invoice))
        file_menu.addAction(QAction("Save", self, triggered=self.save_invoice))
        file_menu.addAction(QAction("Load", self, triggered=self.load_invoice))
        file_menu.addAction(QAction("Exit", self, triggered=self.close))
 
        help_menu = QMenu("Help", self)
        menu_bar.addMenu(help_menu)
        
        help_menu.addAction(QAction("About", self, triggered=self.show_about))
        help_menu.addAction(QAction("User Guide", self, triggered=self.show_help))

    # ================= HEADER =================
    def add_header(self):
        header = QLabel("Invoice Generator")
        header.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setContentsMargins(0, 10, 0, 20)
        self.main_layout.addWidget(header)

    # ================= INVOICE INFO =================
    def add_invoice_info_group(self):
        self.invoice_group = QGroupBox("Invoice Information")
        layout = QFormLayout()

        self.invoice_num = QLineEdit()
        self.invoice_date = QDateEdit(QDate.currentDate())
        self.due_date = QDateEdit(QDate.currentDate().addDays(30))
        self.payment_terms = QLineEdit("Net 30")
        self.currency = QComboBox()
        self.currency.addItems(["USD", "EUR", "GBP", "NGN"])

        layout.addRow("Invoice Number:", self.invoice_num)
        layout.addRow("Invoice Date:", self.invoice_date)
        layout.addRow("Due Date:", self.due_date)
        layout.addRow("Payment Terms:", self.payment_terms)
        layout.addRow("Currency:", self.currency)

        self.invoice_group.setLayout(layout)
        self.main_layout.addWidget(self.invoice_group)

    # ================= SENDER & RECEIVER =================
    def add_party_groups(self):
        container = QHBoxLayout()

        self.sender_group = QGroupBox("From (Sender)")
        sender_layout = QFormLayout()
        self.sender_name = QLineEdit()
        self.sender_address = QTextEdit()
        self.sender_address.setFixedHeight(80)
        self.sender_email = QLineEdit()
        self.sender_phone = QLineEdit()

        sender_layout.addRow("Name:", self.sender_name)
        sender_layout.addRow("Address:", self.sender_address)
        sender_layout.addRow("Email:", self.sender_email)
        sender_layout.addRow("Phone:", self.sender_phone)
        self.sender_group.setLayout(sender_layout)

        self.receiver_group = QGroupBox("To (Receiver)")
        receiver_layout = QFormLayout()
        self.receiver_name = QLineEdit()
        self.receiver_address = QTextEdit()
        self.receiver_address.setFixedHeight(80)
        self.receiver_email = QLineEdit()
        self.receiver_phone = QLineEdit()

        receiver_layout.addRow("Name:", self.receiver_name)
        receiver_layout.addRow("Address:", self.receiver_address)
        receiver_layout.addRow("Email:", self.receiver_email)
        receiver_layout.addRow("Phone:", self.receiver_phone)
        self.receiver_group.setLayout(receiver_layout)

        container.addWidget(self.sender_group)
        container.addWidget(self.receiver_group)

        self.main_layout.addLayout(container)

    # ================= ITEMS =================
    def add_items_group(self):
        self.items_group = QGroupBox("Items")
        layout = QVBoxLayout()

        self.items_table = QTableWidget(0, 5)
        self.items_table.setHorizontalHeaderLabels(
            ["Description", "Quantity", "Unit Price", "Discount (%)", "Total"]
        )
        self.items_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.items_table.setMinimumHeight(260)
        self.items_table.verticalHeader().setDefaultSectionSize(36)
        self.items_table.setAlternatingRowColors(True)

        btns = QHBoxLayout()
        btns.addWidget(QPushButton("Add Item", clicked=self.add_item))
        btns.addWidget(QPushButton("Remove Selected Item", clicked=self.remove_item))

        layout.addWidget(self.items_table)
        layout.addLayout(btns)
        self.items_group.setLayout(layout)
        self.main_layout.addWidget(self.items_group)

    # ================= TOTALS =================
    def add_totals_group(self):
        self.totals_group = QGroupBox("Totals")
        layout = QFormLayout()

        self.subtotal_label = QLabel("0.00")
        self.discount_label = QLabel("0.00")
        self.tax_rate = QLineEdit("0.00")
        self.tax_label = QLabel("0.00")
        self.shipping = QLineEdit("0.00")
        self.total_label = QLabel("0.00")

        layout.addRow("Subtotal:", self.subtotal_label)
        layout.addRow("Discount:", self.discount_label)
        layout.addRow("Tax Rate (%):", self.tax_rate)
        layout.addRow("Tax:", self.tax_label)
        layout.addRow("Shipping:", self.shipping)
        layout.addRow("Grand Total:", self.total_label)

        layout.addRow(QPushButton("Update Totals", clicked=self.update_totals))
        self.totals_group.setLayout(layout)
        self.main_layout.addWidget(self.totals_group)

    # ================= NOTES =================
    def add_notes_group(self):
        self.notes_group = QGroupBox("Notes")
        layout = QVBoxLayout()
        self.notes = QTextEdit()
        self.notes.setFixedHeight(120)
        layout.addWidget(self.notes)
        self.notes_group.setLayout(layout)
        self.main_layout.addWidget(self.notes_group)

    # ================= BUTTONS =================
    def add_buttons_layout(self):
        layout = QHBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(0, 20, 0, 10)

        layout.addWidget(QPushButton("Export to PDF", clicked=self.export_to_pdf))
        layout.addWidget(QPushButton("Preview Invoice", clicked=self.preview_invoice))

        self.main_layout.addLayout(layout)

    # ================= CORE LOGIC (UNCHANGED) =================
    # add_item, remove_item, update_totals, export_to_pdf,
    # preview_invoice, new_invoice, save_invoice, load_invoice,
    # show_about, show_help, show_message
    # 👉 keep all your existing implementations below
    def add_item(self):
        """
        Adds a new item row to the items table.
        """
        row = self.items_table.rowCount()
        self.items_table.insertRow(row)
        
        desc = QLineEdit()
        qty = QLineEdit("1")
        price = QLineEdit("0.00")
        discount = QLineEdit("0.00")
        total = QLabel("0.00")
        
        # Connect signals for auto-calculation
        qty.textChanged.connect(lambda: self.calculate_item_total(row))
        price.textChanged.connect(lambda: self.calculate_item_total(row))
        discount.textChanged.connect(lambda: self.calculate_item_total(row))
        
        self.items_table.setCellWidget(row, 0, desc)
        self.items_table.setCellWidget(row, 1, qty)
        self.items_table.setCellWidget(row, 2, price)
        self.items_table.setCellWidget(row, 3, discount)
        self.items_table.setCellWidget(row, 4, total)
        
        logger.info(f"Added new item at row {row}")

    def remove_item(self):
        """
        Removes the selected item from the table.
        """
        selected_rows = self.items_table.selectionModel().selectedRows()
        if not selected_rows:
            self.show_message("No item selected", "Please select an item to remove.")
            return
        for row in sorted([r.row() for r in selected_rows], reverse=True):
            self.items_table.removeRow(row)
        self.update_totals()
        logger.info("Removed selected item(s)")

    def calculate_item_total(self, row):
        """
        Calculates the total for a specific item row.
        """
        qty_widget = self.items_table.cellWidget(row, 1)
        price_widget = self.items_table.cellWidget(row, 2)
        discount_widget = self.items_table.cellWidget(row, 3)
        total_widget = self.items_table.cellWidget(row, 4)
        
        try:
            qty = validate_int(qty_widget.text())
            price = validate_float(price_widget.text())
            discount = validate_float(discount_widget.text()) / 100
            subtotal = qty * price
            discounted = subtotal * (1 - discount)
            total_widget.setText(f"{discounted:.2f}")
        except ValueError:
            total_widget.setText("0.00")

    def update_totals(self):
        """
        Updates all total calculations.
        """
        subtotal = 0.0
        total_discount = 0.0
        for row in range(self.items_table.rowCount()):
            total_widget = self.items_table.cellWidget(row, 4)
            try:
                item_total = float(total_widget.text())
                subtotal += item_total
            except ValueError:
                pass
            
            # Calculate discount for display
            qty = validate_float(self.items_table.cellWidget(row, 1).text())
            price = validate_float(self.items_table.cellWidget(row, 2).text())
            discount = validate_float(self.items_table.cellWidget(row, 3).text()) / 100
            item_subtotal = qty * price
            total_discount += item_subtotal * discount
        
        self.subtotal_label.setText(f"{subtotal + total_discount:.2f}")  # Gross subtotal
        self.discount_label.setText(f"{total_discount:.2f}")
        
        try:
            tax_rate = validate_float(self.tax_rate.text()) / 100
            tax_amount = subtotal * tax_rate
            self.tax_label.setText(f"{tax_amount:.2f}")
            
            shipping = validate_float(self.shipping.text())
            
            grand_total = subtotal + tax_amount + shipping
            self.total_label.setText(f"{grand_total:.2f}")
        except ValueError:
            self.tax_label.setText("0.00")
            self.total_label.setText(f"{subtotal:.2f}")
        
        logger.info("Totals updated")

    def collect_data(self):
        """
        Collects all data from UI into the data model.
        """
        self.invoice_data.invoice_num = self.invoice_num.text()
        self.invoice_data.invoice_date = self.invoice_date.date().toString("yyyy-MM-dd")
        self.invoice_data.due_date = self.due_date.date().toString("yyyy-MM-dd")
        self.invoice_data.payment_terms = self.payment_terms.text()
        self.invoice_data.currency = self.currency.currentText()
        
        self.invoice_data.sender_name = self.sender_name.text()
        self.invoice_data.sender_address = self.sender_address.toPlainText()
        self.invoice_data.sender_email = self.sender_email.text()
        self.invoice_data.sender_phone = self.sender_phone.text()
        
        self.invoice_data.receiver_name = self.receiver_name.text()
        self.invoice_data.receiver_address = self.receiver_address.toPlainText()
        self.invoice_data.receiver_email = self.receiver_email.text()
        self.invoice_data.receiver_phone = self.receiver_phone.text()
        
        self.invoice_data.items = []
        for row in range(self.items_table.rowCount()):
            item = {
                "description": self.items_table.cellWidget(row, 0).text(),
                "quantity": self.items_table.cellWidget(row, 1).text(),
                "price": self.items_table.cellWidget(row, 2).text(),
                "discount": self.items_table.cellWidget(row, 3).text(),
                "total": self.items_table.cellWidget(row, 4).text()
            }
            self.invoice_data.items.append(item)
        
        self.invoice_data.subtotal = self.subtotal_label.text()
        self.invoice_data.discount = self.discount_label.text()
        self.invoice_data.tax_rate = self.tax_rate.text()
        self.invoice_data.tax = self.tax_label.text()
        self.invoice_data.shipping = self.shipping.text()
        self.invoice_data.total = self.total_label.text()
        
        self.invoice_data.notes = self.notes.toPlainText()

    def export_to_pdf(self):
        """
        Exports the invoice to PDF.
        """
        file_path, _ = QFileDialog.getSaveFileName(self, "Save PDF", "", "PDF Files (*.pdf)")
        if not file_path:
            return
        
        self.collect_data()
        exporter = PDFExporter(self.invoice_data)
        try:
            exporter.export(file_path)
            self.show_message("Success", "PDF exported successfully!")
            logger.info(f"PDF exported to {file_path}")
        except Exception as e:
            self.show_message("Error", f"Failed to export PDF: {str(e)}")
            logger.error(f"PDF export failed: {str(e)}")

    def preview_invoice(self):
        """
        Previews the invoice data in a dialog.
        """
        self.collect_data()
        preview_dialog = QDialog(self)
        preview_dialog.setWindowTitle("Invoice Preview")
        preview_dialog.setGeometry(200, 200, 600, 400)
        
        layout = QVBoxLayout()
        text_browser = QTextBrowser()
        text_browser.setHtml(self.invoice_data.to_html())
        layout.addWidget(text_browser)
        
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(preview_dialog.close)
        layout.addWidget(close_btn)
        
        preview_dialog.setLayout(layout)
        preview_dialog.exec()
        logger.info("Invoice preview shown")

    def new_invoice(self):
        """
        Clears all fields for a new invoice.
        """
        self.invoice_num.clear()
        self.invoice_date.setDate(QDate.currentDate())
        self.due_date.setDate(QDate.currentDate().addDays(30))
        self.payment_terms.setText("Net 30")
        self.currency.setCurrentText("USD")
        
        self.sender_name.clear()
        self.sender_address.clear()
        self.sender_email.clear()
        self.sender_phone.clear()
        
        self.receiver_name.clear()
        self.receiver_address.clear()
        self.receiver_email.clear()
        self.receiver_phone.clear()
        
        self.items_table.setRowCount(0)
        
        self.subtotal_label.setText("0.00")
        self.discount_label.setText("0.00")
        self.tax_rate.setText("0.00")
        self.tax_label.setText("0.00")
        self.shipping.setText("0.00")
        self.total_label.setText("0.00")
        
        self.notes.clear()
        
        self.status_label.setText("New invoice created")
        logger.info("New invoice created")

    def save_invoice(self):
        """
        Saves the invoice to a JSON file.
        """
        file_path, _ = QFileDialog.getSaveFileName(self, "Save Invoice", "", "JSON Files (*.json)")
        if not file_path:
            return
        
        self.collect_data()
        try:
            save_invoice(self.invoice_data, file_path)
            self.show_message("Success", "Invoice saved successfully!")
            logger.info(f"Invoice saved to {file_path}")
        except Exception as e:
            self.show_message("Error", f"Failed to save invoice: {str(e)}")
            logger.error(f"Save failed: {str(e)}")

    def load_invoice(self):
        """
        Loads an invoice from a JSON file.
        """
        file_path, _ = QFileDialog.getOpenFileName(self, "Load Invoice", "", "JSON Files (*.json)")
        if not file_path:
            return
        
        try:
            data = load_invoice(file_path)
            self.invoice_data = data
            
            # Populate UI
            self.invoice_num.setText(data.invoice_num)
            self.invoice_date.setDate(QDate.fromString(data.invoice_date, "yyyy-MM-dd"))
            self.due_date.setDate(QDate.fromString(data.due_date, "yyyy-MM-dd"))
            self.payment_terms.setText(data.payment_terms)
            self.currency.setCurrentText(data.currency)
            
            self.sender_name.setText(data.sender_name)
            self.sender_address.setPlainText(data.sender_address)
            self.sender_email.setText(data.sender_email)
            self.sender_phone.setText(data.sender_phone)
            
            self.receiver_name.setText(data.receiver_name)
            self.receiver_address.setPlainText(data.receiver_address)
            self.receiver_email.setText(data.receiver_email)
            self.receiver_phone.setText(data.receiver_phone)
            
            self.items_table.setRowCount(0)
            for item in data.items:
                self.add_item()
                row = self.items_table.rowCount() - 1
                self.items_table.cellWidget(row, 0).setText(item["description"])
                self.items_table.cellWidget(row, 1).setText(item["quantity"])
                self.items_table.cellWidget(row, 2).setText(item["price"])
                self.items_table.cellWidget(row, 3).setText(item["discount"])
                self.calculate_item_total(row)
            
            self.tax_rate.setText(data.tax_rate)
            self.shipping.setText(data.shipping)
            self.update_totals()
            
            self.notes.setPlainText(data.notes)
            
            self.status_label.setText("Invoice loaded successfully")
            logger.info(f"Invoice loaded from {file_path}")
        except Exception as e:
            self.show_message("Error", f"Failed to load invoice: {str(e)}")
            logger.error(f"Load failed: {str(e)}")

    def show_about(self):
        """
        Shows the about dialog.
        """
        QMessageBox.about(self, "About", "Advanced Invoice Generator v1.0\nBuilt with PyQt6 and ReportLab\nBy xAI")

    def show_help(self):
        """
        Shows the user guide dialog.
        """
        help_dialog = QDialog(self)
        help_dialog.setWindowTitle("User Guide")
        help_dialog.setGeometry(200, 200, 600, 400)
        
        layout = QVBoxLayout()
        text_browser = QTextBrowser()
        text_browser.setHtml("""
            <h1>User Guide</h1>
            <p>Welcome to the Invoice Generator!</p>
            <h2>Steps to Create an Invoice:</h2>
            <ol>
                <li>Fill in the invoice information.</li>
                <li>Enter sender and receiver details.</li>
                <li>Add items using the 'Add Item' button.</li>
                <li>Update totals.</li>
                <li>Add notes if needed.</li>
                <li>Export to PDF or save as JSON.</li>
            </ol>
            <p>For support, contact support@example.com</p>
        """)
        layout.addWidget(text_browser)
        
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(help_dialog.close)
        layout.addWidget(close_btn)
        
        help_dialog.setLayout(layout)
        help_dialog.exec()

    def show_message(self, title, message):
        """
        Shows a message box.
        """
        QMessageBox.information(self, title, message)