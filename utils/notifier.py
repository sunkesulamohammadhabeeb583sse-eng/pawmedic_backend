import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import Config

def send_email(to_email, subject, body, is_html=False):
    """
    Send an email using SMTP settings from config.
    """
    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = Config.MAIL_DEFAULT_SENDER
        msg['To'] = to_email
        msg['Subject'] = subject

        mime_type = 'html' if is_html else 'plain'
        msg.attach(MIMEText(body, mime_type))

        # Connect to server
        server = smtplib.SMTP(Config.MAIL_SERVER, Config.MAIL_PORT)
        if Config.MAIL_USE_TLS:
            server.starttls()
        
        server.login(Config.MAIL_USERNAME, Config.MAIL_PASSWORD)
        server.send_message(msg)
        server.quit()
        
        print(f"✅ Email sent to {to_email}")
        return True
    except Exception as e:
        print(f"❌ Failed to send email to {to_email}: {e}")
        return False

def get_otp_template(otp):
    return f"""
    <html>
    <head>
        <style>
            .body-wrap {{ background-color: #f8fafc; padding: 40px 15px; font-family: 'Segoe UI', Tahoma, sans-serif; }}
            .container {{ max-width: 600px; margin: 0 auto; width: 100%; }}
            .content {{ background-color: #ffffff; padding: 45px; border: 1px solid #e2e8f0; border-radius: 16px; text-align: center; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); }}
            .header {{ color: #059669; font-size: 32px; font-weight: 800; margin-bottom: 25px; }}
            .otp-box {{ background-color: #f0fdf4; border: 2px solid #10b981; padding: 22px; font-size: 38px; font-weight: 800; color: #065f46; letter-spacing: 10px; margin: 35px 0; border-radius: 12px; display: inline-block; min-width: 260px; }}
            .text {{ color: #4b5563; font-size: 17px; line-height: 26px; }}
            .footer {{ font-size: 13px; color: #94a3b8; text-align: center; margin-top: 35px; line-height: 1.6; }}
        </style>
    </head>
    <body style="margin: 0; padding: 0;">
        <div class="body-wrap">
            <div class="container">
                <div class="content">
                    <div class="header">🐾 PawMedic</div>
                    <p style="font-weight: 700; font-size: 20px; color: #1e293b; margin-top: 0;">Verification Required</p>
                    <p class="text">Please use the verification code below to complete your request. This protects your account from unauthorized access.</p>
                    <div class="otp-box">{otp}</div>
                    <p style="color: #94a3b8; font-size: 14px; margin-bottom: 0;">Code valid for 10 minutes. If you didn't request this, no action is needed.</p>
                </div>
                <div class="footer">
                    &copy; 2026 PawMedic Platform<br>
                    Empowering pet parents with advanced healthcare technology.
                </div>
            </div>
        </div>
    </body>
    </html>
    """

def get_vaccine_template(pet_name, vaccine_name, due_date, is_overdue=False):
    title = "⚠️ Overdue Vaccination" if is_overdue else "📅 Vaccination Reminder"
    header_bg = "#EF4444" if is_overdue else "#10B981"
    icon = "🚨" if is_overdue else "🔔"
    
    return f"""
    <html>
    <head>
        <style>
            .body-wrap {{ background-color: #F3F4F6; padding: 40px 15px; font-family: 'Inter', system-ui, -apple-system, sans-serif; }}
            .container {{ max-width: 600px; margin: 0 auto; width: 100%; }}
            .content {{ background-color: #ffffff; border-radius: 24px; overflow: hidden; box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 8px 10px -6px rgba(0, 0, 0, 0.1); border: 1px solid #E5E7EB; }}
            .header-bar {{ background-color: {header_bg}; padding: 40px; text-align: center; color: #ffffff; }}
            .inner-content {{ padding: 48px 40px; }}
            .card {{ background-color: #F9FAFB; border: 1px solid #F1F5F9; padding: 32px; border-radius: 20px; margin-bottom: 32px; border-left: 6px solid #10B981; }}
            .pet-name {{ color: #111827; font-size: 24px; font-weight: 800; margin: 0 0 24px 0; }}
            .vaccine-name {{ color: #065F46; font-size: 20px; font-weight: 700; margin-bottom: 4px; }}
            .due-date {{ color: #10B981; font-weight: 700; font-size: 14px; text-transform: uppercase; letter-spacing: 0.05em; }}
            .text {{ color: #4B5563; font-size: 16px; line-height: 1.6; margin-bottom: 32px; }}
            .button-container {{ text-align: center; }}
            .button {{ display: inline-block; background-color: #10B981; color: #ffffff !important; padding: 16px 40px; border-radius: 12px; text-decoration: none; font-weight: 700; font-size: 16px; box-shadow: 0 10px 15px -3px rgba(16, 185, 129, 0.2); }}
            .footer {{ font-size: 13px; color: #9CA3AF; text-align: center; margin-top: 40px; font-weight: 500; }}
        </style>
    </head>
    <body style="margin: 0; padding: 0;">
        <div class="body-wrap">
            <div class="container">
                <div class="content">
                    <div class="header-bar">
                        <span style="font-size: 52px;">{icon}</span>
                        <h1 style="margin: 16px 0 0 0; font-size: 24px; font-weight: 800; letter-spacing: -0.025em;">{title}</h1>
                    </div>
                    <div class="inner-content">
                        <h2 class="pet-name">Update for {pet_name}</h2>
                        <div class="card">
                            <div class="vaccine-name">{vaccine_name}</div>
                            <div class="due-date">SCHEDULED: {due_date}</div>
                        </div>
                        <p class="text">
                            {"<strong>Attention Required:</strong> {pet_name}'s vaccination is now overdue. Please consult your vet as soon as possible to ensure your pet stays protected against common diseases." if is_overdue else "This is a friendly reminder that {pet_name} has a vaccination coming up soon. Keeping up with boosters is the best way to ensure a long, healthy life."}
                        </p>
                        <div class="button-container">
                            <a href="https://pawmedic.app/dashboard" class="button">MANAGE HEALTH PLAN</a>
                        </div>
                    </div>
                </div>
                <div class="footer">
                    Sent via PawMedic Health Monitoring System<br>
                    &copy; 2026 Simats PawMedic. All rights reserved.
                </div>
            </div>
        </div>
    </body>
    </html>
    """

def send_otp_email(to_email, otp):
    subject = "PawMedic - Your Verification Code"
    body = get_otp_template(otp)
    return send_email(to_email, subject, body, is_html=True)

def send_vaccination_reminder(user_email, pet_name, vaccine_name, due_date, is_overdue=False):
    """
    Send a specific vaccination reminder email with HTML template.
    """
    subject = f"⚠️ MISSED ALERT: {pet_name}'s Vaccination is Overdue!" if is_overdue else f"🔔 REMINDER: {pet_name}'s Vaccination Due"
    body = get_vaccine_template(pet_name, vaccine_name, due_date, is_overdue)
    return send_email(user_email, subject, body, is_html=True)

def get_pet_welcome_template(user_name, pet_name, breed, schedule):
    schedule_html = ""
    for item in schedule:
        schedule_html += f"""
        <div style="padding: 15px; border-bottom: 1px solid #f1f5f9; display: flex; justify-content: space-between; align-items: center;">
            <div style="flex: 1;">
                <div style="font-weight: 700; color: #1e293b; font-size: 16px;">{item['name']}</div>
                <div style="font-size: 13px; color: #64748b; margin-top: 2px;">{item['description']}</div>
            </div>
            <div style="background-color: #f0fdf4; color: #10b981; padding: 6px 12px; border-radius: 8px; font-weight: 700; font-size: 14px; min-width: 100px; text-align: center;">
                {item['due_date']}
            </div>
        </div>
        """

    return f"""
    <html>
    <head>
        <style>
            .body-wrap {{ background-color: #f8fafc; padding: 40px 15px; font-family: 'Segoe UI', Tahoma, sans-serif; }}
            .container {{ max-width: 650px; margin: 0 auto; width: 100%; }}
            .content {{ background-color: #ffffff; border-radius: 20px; overflow: hidden; box-shadow: 0 10px 15px -3px rgba(0,0,0,0.1); border: 1px solid #e2e8f0; }}
            .header {{ background: linear-gradient(135deg, #10b981 0%, #059669 100%); padding: 50px 40px; text-align: center; color: white; }}
            .inner-content {{ padding: 40px; }}
            .pet-info {{ background-color: #f0fdf4; border: 1px dashed #10b981; padding: 25px; border-radius: 16px; margin-bottom: 35px; display: flex; align-items: center; gap: 20px; }}
            .title {{ font-size: 28px; font-weight: 800; margin-bottom: 10px; }}
            .schedule-container {{ border: 1px solid #e2e8f0; border-radius: 16px; overflow: hidden; }}
            .schedule-header {{ background-color: #f8fafc; padding: 15px 20px; font-weight: 700; color: #475569; border-bottom: 1px solid #e2e8f0; }}
            .footer {{ text-align: center; margin-top: 30px; color: #94a3b8; font-size: 14px; line-height: 1.6; }}
            .btn {{ display: inline-block; background-color: #10b981; color: white !important; padding: 16px 35px; border-radius: 12px; text-decoration: none; font-weight: 700; margin-top: 30px; transition: all 0.2s; }}
        </style>
    </head>
    <body style="margin: 0; padding: 0;">
        <div class="body-wrap">
            <div class="container">
                <div class="content">
                    <div class="header">
                        <div style="font-size: 48px; margin-bottom: 15px;">🐾</div>
                        <h1 class="title">Welcome to PawMedic, {pet_name}!</h1>
                        <p style="font-size: 18px; opacity: 0.9;">Registration Successful & Health Plan Activated</p>
                    </div>
                    <div class="inner-content">
                        <p style="color: #475569; font-size: 16px; margin-bottom: 25px;">Hi {user_name}, we're excited to help you care for <strong>{pet_name}</strong>. We've automatically generated a personalized vaccination schedule based on their breed and date of birth.</p>
                        
                        <div class="pet-info">
                            <div style="flex: 1;">
                                <div style="font-size: 14px; color: #059669; font-weight: 700; text-transform: uppercase;">New Pet Profile</div>
                                <div style="font-size: 24px; font-weight: 800; color: #1e293b;">{pet_name}</div>
                                <div style="color: #64748b; font-weight: 500;">{breed}</div>
                            </div>
                        </div>

                        <h3 style="color: #1e293b; font-size: 20px; font-weight: 800; margin-bottom: 20px;">Initial Vaccination Schedule</h3>
                        <div class="schedule-container">
                            <div class="schedule-header">Upcoming Milestones</div>
                            {schedule_html}
                        </div>

                        <p style="color: #64748b; font-size: 14px; margin-top: 25px; line-height: 1.6;">
                            * These dates are estimates based on standard veterinary practices. Please consult with your local veterinarian to finalize {pet_name}'s specific healthcare plan.
                        </p>

                        <div style="text-align: center;">
                            <a href="https://pawmedic.app/dashboard" class="btn">View Full Health Profile</a>
                        </div>
                    </div>
                </div>
                <div class="footer">
                    Sent with ❤️ from PawMedic Platform<br>
                    Empowering pet parents to provide the best care possible.
                </div>
            </div>
        </div>
    </body>
    </html>
    """

def send_pet_welcome_email(user_email, user_name, pet_name, breed, schedule):
    subject = f"🐾 Welcome to PawMedic, {pet_name}! Health Plan Activated"
    body = get_pet_welcome_template(user_name, pet_name, breed, schedule)
    return send_email(user_email, subject, body, is_html=True)
