# src/pdf_exporter.py
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
import logging

logger = logging.getLogger(__name__)

class PDFExporter:
    """
    Handles PDF export of invoice data using ReportLab.
    """
    
    def __init__(self, data):
        self.data = data
        self.styles = getSampleStyleSheet()

    def export(self, file_path):
        """
        Exports the invoice to a PDF file with improved layout.
        """
        doc = SimpleDocTemplate(file_path, pagesize=letter)
        elements = []
        
        # Title
        elements.append(Paragraph("Invoice", self.styles['Title']))
        elements.append(Spacer(1, 0.2 * inch))
        
        # Invoice Info
        elements.append(Paragraph(f"Invoice Number: {self.data.invoice_num}", self.styles['Normal']))
        elements.append(Paragraph(f"Date: {self.data.invoice_date}", self.styles['Normal']))
        elements.append(Paragraph(f"Due Date: {self.data.due_date}", self.styles['Normal']))
        elements.append(Paragraph(f"Payment Terms: {self.data.payment_terms}", self.styles['Normal']))
        elements.append(Paragraph(f"Currency: {self.data.currency}", self.styles['Normal']))
        elements.append(Spacer(1, 0.3 * inch))
        
        # Sender
        elements.append(Paragraph("From:", self.styles['Heading2']))
        elements.append(Paragraph(self.data.sender_name, self.styles['Normal']))
        elements.append(Paragraph(self.data.sender_address, self.styles['Normal']))
        elements.append(Paragraph(f"Email: {self.data.sender_email}", self.styles['Normal']))
        elements.append(Paragraph(f"Phone: {self.data.sender_phone}", self.styles['Normal']))
        elements.append(Spacer(1, 0.2 * inch))
        
        # Receiver
        elements.append(Paragraph("To:", self.styles['Heading2']))
        elements.append(Paragraph(self.data.receiver_name, self.styles['Normal']))
        elements.append(Paragraph(self.data.receiver_address, self.styles['Normal']))
        elements.append(Paragraph(f"Email: {self.data.receiver_email}", self.styles['Normal']))
        elements.append(Paragraph(f"Phone: {self.data.receiver_phone}", self.styles['Normal']))
        elements.append(Spacer(1, 0.3 * inch))
        
        # Items Table
        elements.append(Paragraph("Items:", self.styles['Heading2']))
        table_data = [["Description", "Quantity", "Price", "Discount (%)", "Total"]]
        for item in self.data.items:
            table_data.append([
                item["description"],
                item["quantity"],
                item["price"],
                item["discount"],
                item["total"]
            ])
        
        table = Table(table_data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(table)
        elements.append(Spacer(1, 0.3 * inch))
        
        # Totals
        elements.append(Paragraph(f"Subtotal: {self.data.subtotal}", self.styles['Normal']))
        elements.append(Paragraph(f"Discount: {self.data.discount}", self.styles['Normal']))
        elements.append(Paragraph(f"Tax ({self.data.tax_rate}%): {self.data.tax}", self.styles['Normal']))
        elements.append(Paragraph(f"Shipping: {self.data.shipping}", self.styles['Normal']))
        elements.append(Paragraph(f"Grand Total: {self.data.total}", self.styles['Normal']))
        elements.append(Spacer(1, 0.3 * inch))
        
        # Notes
        elements.append(Paragraph("Notes:", self.styles['Heading2']))
        elements.append(Paragraph(self.data.notes, self.styles['Normal']))
        
        doc.build(elements)
        logger.info("PDF generated successfully")