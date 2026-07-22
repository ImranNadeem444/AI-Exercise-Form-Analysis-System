from email.message import EmailMessage

import aiosmtplib

from app.core.config import settings


class EmailService:
    """
    Reusable email service for sending emails via Gmail SMTP.
    """

    @staticmethod
    async def send_email(
        recipient: str,
        subject: str,
        body: str,
        html: bool = False,
    ) -> None:
        """
        Send an email.

        Args:
            recipient: Recipient email address
            subject: Email subject
            body: Email body
            html: Whether the body is HTML
        """

        message = EmailMessage()

        message["From"] = settings.MAIL_FROM
        message["To"] = recipient
        message["Subject"] = subject

        if html:
            message.add_alternative(body, subtype="html")
        else:
            message.set_content(body)

        try:
            await aiosmtplib.send(
                message,
                hostname=settings.MAIL_SERVER,
                port=settings.MAIL_PORT,
                username=settings.MAIL_USERNAME,
                password=settings.MAIL_PASSWORD,
                start_tls=settings.MAIL_STARTTLS,
            )

        except Exception as e:
            raise RuntimeError(
                f"Failed to send email: {str(e)}"
            )