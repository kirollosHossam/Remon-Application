from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from datetime import datetime
import io
import arabic_reshaper
from bidi.algorithm import get_display


def process_arabic_text(text):
    """
    Process Arabic text for proper display in PDF
    
    Args:
        text: String that may contain Arabic characters
    
    Returns:
        Processed string suitable for PDF rendering
    """
    if not text:
        return text
    
    # Reshape Arabic text
    reshaped_text = arabic_reshaper.reshape(text)
    # Apply bidirectional algorithm
    bidi_text = get_display(reshaped_text)
    return bidi_text


def generate_invoice_pdf(invoice_data):
    """
    Generate a professional invoice PDF
    
    Args:
        invoice_data: Dictionary containing invoice information
            - invoice_id
            - customer_name
            - customer_contact
            - invoice_date
            - previous_balance
            - items (list of dicts with: name, quantity_kg, price_per_kg, total_price)
            - items_total
            - payment_amount
            - new_balance
    
    Returns:
        BytesIO buffer containing the PDF
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=50, leftMargin=50,
                            topMargin=50, bottomMargin=50)
    
    # Container for PDF elements
    elements = []
    
    # Register Arabic-supporting font (Arial)
    try:
        pdfmetrics.registerFont(TTFont('ArabicFont', 'C:\\Windows\\Fonts\\arial.ttf'))
        font_name = 'ArabicFont'
    except:
        font_name = 'Helvetica'  # Fallback if Arial not found
    
    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#1a237e'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName=font_name + '-Bold' if font_name == 'Helvetica' else font_name
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#283593'),
        spaceAfter=12,
        fontName=font_name + '-Bold' if font_name == 'Helvetica' else font_name
    )
    
    normal_style = styles['Normal']
    normal_style.fontName = font_name
    
    branding_style = ParagraphStyle(
        'Branding',
        parent=styles['Normal'],
        fontSize=12,
        textColor=colors.HexColor('#666666'),
        alignment=TA_CENTER,
        spaceAfter=20,
        fontName=font_name
    )
    
    # Title
    title = Paragraph(process_arabic_text("فاتورة مبيعات"), title_style)
    branding = Paragraph(process_arabic_text("الطاحونة - بلاستيك"), branding_style) # Branding
    
    elements.append(title)
    elements.append(branding)
    elements.append(Spacer(1, 12))
    
    # Invoice Info
    # Note: ReportLab tables populate LTR, so column 0 is left. For Arabic we might want labels on Right.
    # But standard English key-value is Key: Value. Arabic is Key: Value (reading RTL).
    # Since ReportLab is LTR compliant, we'll just put Arabic text.
    
    invoice_num = process_arabic_text(f"رقم الفاتورة: {invoice_data['invoice_id']:05d}")
    invoice_date = process_arabic_text(f"التاريخ: {datetime.fromisoformat(invoice_data['invoice_date']).strftime('%Y/%m/%d %H:%M')}")
    customer_name = process_arabic_text(f"العميل: {invoice_data['customer_name']}")

    # We can use Paragraphs for info to handle direction better or just proper strings in table
    # Let's try table with RTL text processed
    
    invoice_info_data = [
        [Paragraph(invoice_num, normal_style), Paragraph(invoice_date, normal_style)],
        [Paragraph(customer_name, normal_style), '']
    ]
    
    if invoice_data.get('customer_contact'):
        contact = process_arabic_text(f"تليفون: {invoice_data['customer_contact']}")
        invoice_info_data[1][1] = Paragraph(contact, normal_style)
    
    invoice_info_table = Table(invoice_info_data, colWidths=[3*inch, 3*inch])
    invoice_info_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
    ]))
    
    elements.append(invoice_info_table)
    elements.append(Spacer(1, 20))
    
    # Customer Balance Section (Previous)
    if invoice_data['previous_balance'] != 0:
        balance_label = process_arabic_text("الرصيد السابق")
        balance_val = f"{invoice_data['previous_balance']:.2f}"
        
        balance_data = [[Paragraph(f"{balance_label}: {balance_val} ج.م", normal_style)]]
        balance_table = Table(balance_data, colWidths=[6*inch])
        balance_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#ffebee')),
            ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
            ('PADDING', (0, 0), (-1, -1), 10),
        ]))
        elements.append(balance_table)
        elements.append(Spacer(1, 12))
    
    # Items Table
    # Headers in Arabic
    headers = [
        process_arabic_text("الإجمالي"),
        process_arabic_text("السعر"),
        process_arabic_text("الكمية"),
        process_arabic_text("الصنف")
    ]
    
    items_data = [headers]
    
    # Add items
    for item in invoice_data['items']:
        items_data.append([
            f"{item['total_price']:.2f}",
            f"{item['price_per_kg']:.2f}",
            f"{item['quantity_kg']:.2f}",
            process_arabic_text(item['item_name'])
        ])
        
    items_table = Table(items_data, colWidths=[1.5*inch, 1.5*inch, 1.5*inch, 2.5*inch])
    items_table.setStyle(TableStyle([
        # Header styling
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a237e')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, 0), font_name if font_name != 'Helvetica' else 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'), # Center align numbers looks better usually
        ('VALIGN', (0, 0), (-1, 0), 'MIDDLE'),
        ('PADDING', (8, 10), (8, 10), 12),
        
        # Data rows styling
        ('FONTNAME', (0, 1), (-1, -1), font_name),
        ('FONTSIZE', (0, 1), (-1, -1), 11),
        ('ALIGN', (0, 1), (-1, -1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#eeeeee')),
    ]))
    
    elements.append(items_table)
    elements.append(Spacer(1, 20))
    
    # Financial Summary
    summary_data = []
    
    if invoice_data['previous_balance'] > 0:
        summary_data.append([
            f"{invoice_data['previous_balance']:.2f} ج.م",
            Paragraph(process_arabic_text("الرصيد السابق:"), normal_style)
        ])
    
    summary_data.extend([
        [f"{invoice_data['items_total']:.2f} ج.م", Paragraph(process_arabic_text("إجمالي الأصناف:"), normal_style)],
        ['', ''],  # Spacer
        [f"{invoice_data['previous_balance'] + invoice_data['items_total']:.2f} ج.م", Paragraph(process_arabic_text("الإجمالي الكلي:"), normal_style)],
        [f"{invoice_data['payment_amount']:.2f} ج.م", Paragraph(process_arabic_text("المبلغ المدفوع:"), normal_style)],
        ['', ''],  # Spacer
        [f"{invoice_data['new_balance']:.2f} ج.م", Paragraph(process_arabic_text("الرصيد الجديد:"), normal_style)]
    ])
    
    # Column 0 = value (left), Column 1 = label (right) for RTL reading
    summary_table = Table(summary_data, colWidths=[2*inch, 4.5*inch])
    
    # Determine row indices based on whether previous balance is shown
    has_prev = invoice_data['previous_balance'] > 0
    grand_total_row = 3 if has_prev else 2
    payment_row = grand_total_row + 1
    new_balance_row = grand_total_row + 3
    
    summary_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), font_name if font_name != 'Helvetica' else 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('TEXTCOLOR', (0, 0), (-1, 1), colors.HexColor('#424242')),
        
        # Grand Total styling
        ('FONTSIZE', (0, grand_total_row), (-1, grand_total_row), 13),
        ('TEXTCOLOR', (0, grand_total_row), (-1, grand_total_row), colors.HexColor('#1a237e')),
        ('LINEABOVE', (0, grand_total_row), (-1, grand_total_row), 1, colors.grey),
        
        # Payment styling
        ('TEXTCOLOR', (0, payment_row), (-1, payment_row), colors.HexColor('#2e7d32')),
        
        # New Balance styling
        ('FONTSIZE', (0, new_balance_row), (-1, new_balance_row), 14),
        ('TEXTCOLOR', (0, new_balance_row), (-1, new_balance_row), colors.HexColor('#d32f2f')),
        ('BACKGROUND', (0, new_balance_row), (-1, new_balance_row), colors.HexColor('#ffebee')),
        ('LINEABOVE', (0, new_balance_row), (-1, new_balance_row), 2, colors.HexColor('#d32f2f')),
        ('PADDING', (10, 10), (10, 10), 12),
    ]))
    
    elements.append(summary_table)
    elements.append(Spacer(1, 30))
    
    # Footer
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=9,
        textColor=colors.grey,
        alignment=TA_CENTER,
        spaceAfter=6,
        fontName=font_name
    )
    
    footer_text = Paragraph(process_arabic_text("شكراً لتعاملكم معنا!"), footer_style)
    elements.append(footer_text)
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    return buffer
