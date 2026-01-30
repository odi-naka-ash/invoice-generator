# src/invoice_data.py
class InvoiceData:
    """
    Data model for storing invoice information.
    """
    
    def __init__(self):
        self.invoice_num = ""
        self.invoice_date = ""
        self.due_date = ""
        self.payment_terms = ""
        self.currency = "USD"
        
        self.sender_name = ""
        self.sender_address = ""
        self.sender_email = ""
        self.sender_phone = ""
        
        self.receiver_name = ""
        self.receiver_address = ""
        self.receiver_email = ""
        self.receiver_phone = ""
        
        self.items = []
        
        self.subtotal = "0.00"
        self.discount = "0.00"
        self.tax_rate = "0.00"
        self.tax = "0.00"
        self.shipping = "0.00"
        self.total = "0.00"
        
        self.notes = ""

    def to_dict(self):
        """
        Converts the data to a dictionary for serialization.
        """
        return {
            "invoice_num": self.invoice_num,
            "invoice_date": self.invoice_date,
            "due_date": self.due_date,
            "payment_terms": self.payment_terms,
            "currency": self.currency,
            "sender_name": self.sender_name,
            "sender_address": self.sender_address,
            "sender_email": self.sender_email,
            "sender_phone": self.sender_phone,
            "receiver_name": self.receiver_name,
            "receiver_address": self.receiver_address,
            "receiver_email": self.receiver_email,
            "receiver_phone": self.receiver_phone,
            "items": self.items,
            "subtotal": self.subtotal,
            "discount": self.discount,
            "tax_rate": self.tax_rate,
            "tax": self.tax,
            "shipping": self.shipping,
            "total": self.total,
            "notes": self.notes
        }

    def from_dict(self, data_dict):
        """
        Loads data from a dictionary.
        """
        for key, value in data_dict.items():
            setattr(self, key, value)

    def to_html(self):
        """
        Generates an HTML representation for preview.
        """
        html = "<h1>Invoice Preview</h1>"
        html += f"<p>Invoice Number: {self.invoice_num}</p>"
        html += f"<p>Date: {self.invoice_date}</p>"
        html += f"<p>Due Date: {self.due_date}</p>"
        # Add more fields...
        html += "<h2>Items</h2><table border='1'>"
        html += "<tr><th>Description</th><th>Qty</th><th>Price</th><th>Discount</th><th>Total</th></tr>"
        for item in self.items:
            html += f"<tr><td>{item['description']}</td><td>{item['quantity']}</td><td>{item['price']}</td><td>{item['discount']}</td><td>{item['total']}</td></tr>"
        html += "</table>"
        html += f"<p>Grand Total: {self.total}</p>"
        return html