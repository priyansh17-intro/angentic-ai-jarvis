import pypdf
import smtplib
from email.message import EmailMessage
import os
import time

def extract_text_from_pdf(pdf_file) -> str:
    """Extract text from an uploaded PDF file."""
    try:
        reader = pypdf.PdfReader(pdf_file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() + "\n"
        return text.strip()
    except Exception as e:
        raise ValueError(f"Failed to read PDF: {str(e)}")

def send_email(sender_email: str, app_password: str, recipient_email: str, subject: str, body: str, attachment=None, attachment_name="resume.pdf") -> tuple:
    """
    Send an email using Gmail's SMTP server with robust error handling.
    Returns (Success: bool, Message: str).
    """
    try:
        msg = EmailMessage()
        msg['Subject'] = subject
        msg['From'] = sender_email
        msg['To'] = recipient_email
        msg.set_content(body)

        if attachment:
            # We assume attachment is bytes from streamlit's uploaded_file.getvalue()
            msg.add_attachment(attachment, maintype='application', subtype='pdf', filename=attachment_name)

        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login(sender_email, app_password)
            smtp.send_message(msg)
            
        return True, "Email sent successfully via SMTP"
    except smtplib.SMTPAuthenticationError:
        return False, "SMTPAuthenticationError: Check App Password."
    except Exception as e:
        return False, f"Failed to send email: {str(e)}"

def enforce_rate_limit(seconds=20):
    """Implement rate limiting for email outreach cycles."""
    time.sleep(seconds)
