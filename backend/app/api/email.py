from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from typing import List, Optional
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os

router = APIRouter()

# Pydantic models
class EmailRequest(BaseModel):
    to: List[EmailStr]
    subject: str
    body: str
    cc: Optional[List[EmailStr]] = None
    bcc: Optional[List[EmailStr]] = None

class EmailResponse(BaseModel):
    message: str
    status: str

class EmailTemplate(BaseModel):
    name: str
    subject: str
    body: str

# Mock email sending function
async def send_email_mock(email_data: EmailRequest) -> bool:
    """Mock email sending function"""
    # In a real implementation, you would configure SMTP settings
    # and actually send the email
    print(f"Mock sending email to: {email_data.to}")
    print(f"Subject: {email_data.subject}")
    print(f"Body: {email_data.body}")
    return True

@router.post("/send", response_model=EmailResponse)
async def send_email(email_data: EmailRequest):
    """Send an email"""
    try:
        # Mock email sending
        success = await send_email_mock(email_data)
        
        if success:
            return EmailResponse(
                message=f"Email sent successfully to {', '.join(email_data.to)}",
                status="success"
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to send email")
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Email sending failed: {str(e)}")

@router.get("/templates", response_model=List[EmailTemplate])
async def get_email_templates():
    """Get predefined email templates"""
    templates = [
        EmailTemplate(
            name="Welcome",
            subject="Welcome to MyChat!",
            body="Thank you for joining MyChat. We're excited to have you on board!"
        ),
        EmailTemplate(
            name="Meeting Invitation",
            subject="Meeting Invitation",
            body="You're invited to join our meeting. Please find the details below:\n\nDate: [DATE]\nTime: [TIME]\nLocation: [LOCATION]\n\nBest regards"
        ),
        EmailTemplate(
            name="Follow Up",
            subject="Following up on our conversation",
            body="Hi there,\n\nI wanted to follow up on our recent conversation. Please let me know if you have any questions.\n\nBest regards"
        ),
        EmailTemplate(
            name="Thank You",
            subject="Thank you!",
            body="Thank you for your time and consideration. I look forward to hearing from you soon.\n\nBest regards"
        )
    ]
    return templates

@router.post("/validate")
async def validate_email_addresses(emails: List[EmailStr]):
    """Validate email addresses"""
    valid_emails = []
    invalid_emails = []
    
    for email in emails:
        try:
            # Basic validation is already done by EmailStr
            valid_emails.append(str(email))
        except Exception:
            invalid_emails.append(str(email))
    
    return {
        "valid": valid_emails,
        "invalid": invalid_emails,
        "total_valid": len(valid_emails),
        "total_invalid": len(invalid_emails)
    }
