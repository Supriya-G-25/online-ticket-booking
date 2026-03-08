"""Utilities for PDF and QR code generation"""
import io
import qrcode
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from .models import Ticket
import os


def generate_qr_code(booking):
    """
    Generate QR code for a booking ticket.
    QR code contains the ticket ID and booking reference.
    """
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    
    # QR code data
    qr_data = f"TICKET-{booking.ticket_id}|{booking.route_schedule.route.source_city}-{booking.route_schedule.route.destination_city}|{booking.passenger_name}"
    qr.add_data(qr_data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Save to file
    img_buffer = io.BytesIO()
    img.save(img_buffer, format='PNG')
    img_buffer.seek(0)
    
    # Save to ticket
    if not booking.ticket:
        Ticket.objects.create(booking=booking)
    
    ticket = booking.ticket
    filename = f'qr_{booking.ticket_id}.png'
    ticket.qr_code.save(filename, ContentFile(img_buffer.getvalue()))
    ticket.save()
    
    return ticket


def generate_pdf_ticket(booking):
    """
    Generate PDF ticket for a booking.
    Contains all booking and passenger information.
    """
    # Create PDF buffer
    pdf_buffer = io.BytesIO()
    
    # Create PDF document
    doc = SimpleDocTemplate(
        pdf_buffer,
        pagesize=letter,
        rightMargin=0.5*inch,
        leftMargin=0.5*inch,
        topMargin=0.5*inch,
        bottomMargin=0.5*inch
    )
    
    # Container for PDF elements
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#B89FD9'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    header_style = ParagraphStyle(
        'CustomHeader',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#B89FD9'),
        spaceAfter=10,
        spaceBefore=10
    )
    
    # Title
    title = Paragraph("✦ TICKET BOOKING CONFIRMATION ✦", title_style)
    elements.append(title)
    elements.append(Spacer(1, 0.2*inch))
    
    # Ticket ID
    ticket_id_style = ParagraphStyle(
        'TicketID',
        parent=styles['Normal'],
        fontSize=14,
        textColor=colors.HexColor('#B89FD9'),
        alignment=TA_CENTER,
        spaceAfter=20
    )
    ticket_id = Paragraph(f"Ticket ID: <b>{booking.ticket_id}</b>", ticket_id_style)
    elements.append(ticket_id)
    
    # Passenger Information
    elements.append(Paragraph("PASSENGER INFORMATION", header_style))
    passenger_data = [
        ['Full Name', booking.passenger_name],
        ['Age', str(booking.passenger_age)],
        ['Email', booking.passenger_email],
        ['Phone', booking.passenger_phone],
    ]
    
    passenger_table = Table(passenger_data, colWidths=[2*inch, 3.5*inch])
    passenger_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E8DFF5')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    elements.append(passenger_table)
    elements.append(Spacer(1, 0.2*inch))
    
    # Journey Information
    elements.append(Paragraph("JOURNEY INFORMATION", header_style))
    journey_data = [
        ['Transport', booking.route_schedule.transport.name],
        ['Type', booking.route_schedule.transport.transport_type.get_name_display()],
        ['From', booking.route_schedule.route.source_city],
        ['To', booking.route_schedule.route.destination_city],
        ['Distance', f"{booking.route_schedule.route.distance} km"],
    ]
    
    journey_table = Table(journey_data, colWidths=[2*inch, 3.5*inch])
    journey_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E8DFF5')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    elements.append(journey_table)
    elements.append(Spacer(1, 0.2*inch))
    
    # Departure & Arrival
    elements.append(Paragraph("SCHEDULE", header_style))
    schedule_data = [
        ['Departure', booking.route_schedule.departure_time.strftime("%d %B %Y, %H:%M")],
        ['Arrival', booking.route_schedule.arrival_time.strftime("%d %B %Y, %H:%M")],
    ]
    
    schedule_table = Table(schedule_data, colWidths=[2*inch, 3.5*inch])
    schedule_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E8DFF5')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    elements.append(schedule_table)
    elements.append(Spacer(1, 0.2*inch))
    
    # Seat Information
    elements.append(Paragraph("SEAT INFORMATION", header_style))
    seat_data = [
        ['Seat Number', booking.seat.seat_number if booking.seat else "Not Assigned"],
        ['Status', booking.get_status_display()],
    ]
    
    seat_table = Table(seat_data, colWidths=[2*inch, 3.5*inch])
    seat_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E8DFF5')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    elements.append(seat_table)
    elements.append(Spacer(1, 0.2*inch))
    
    # Pricing
    elements.append(Paragraph("PRICING & PAYMENT", header_style))
    pricing_data = [
        ['Base Price', f"₹{booking.price}"],
        ['Payment Status', 'Paid' if booking.paid else 'Pending'],
        ['Total Amount', f"₹{booking.price}"],
    ]
    
    pricing_table = Table(pricing_data, colWidths=[2*inch, 3.5*inch])
    pricing_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E8DFF5')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    elements.append(pricing_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Important Notes
    elements.append(Paragraph("IMPORTANT NOTES", header_style))
    notes = """
    <bullet>•</bullet> Please arrive at least 30 minutes before departure<br/>
    <bullet>•</bullet> Carry a valid identification and this ticket<br/>
    <bullet>•</bullet> Ensure your name matches your ID<br/>
    <bullet>•</bullet> Check baggage policies before boarding<br/>
    <bullet>•</bullet> Cancellation must be done 24 hours before departure<br/>
    """
    elements.append(Paragraph(notes, styles['Normal']))
    elements.append(Spacer(1, 0.2*inch))
    
    # Footer
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=8,
        alignment=TA_CENTER,
        textColor=colors.grey
    )
    footer = Paragraph(
        "Thank you for booking with TicketHub | © 2026 All Rights Reserved",
        footer_style
    )
    elements.append(footer)
    
    # Build PDF
    doc.build(elements)
    
    # Save PDF
    pdf_buffer.seek(0)
    if not booking.ticket:
        Ticket.objects.create(booking=booking)
    
    ticket = booking.ticket
    filename = f'ticket_{booking.ticket_id}.pdf'
    ticket.pdf_file.save(filename, ContentFile(pdf_buffer.getvalue()))
    ticket.save()
    
    return ticket


def generate_all_booking_documents(booking):
    """
    Generate both QR code and PDF for a booking.
    """
    try:
        # Generate QR Code
        generate_qr_code(booking)
        # Generate PDF
        generate_pdf_ticket(booking)
        
        # Mark as generated
        booking.has_generated_qr = True
        booking.save()
        
        return True
    except Exception as e:
        print(f"Error generating documents: {str(e)}")
        return False
