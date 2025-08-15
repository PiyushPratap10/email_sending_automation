import smtplib
import base64
from PyPDF2 import PdfReader
import re
import os
import time

# ---- CONFIG ----
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
EMAIL = "pratappiyush638@gmail.com" # Your email address goes here
PASSWORD = "your_app_password_here_if_2FA_enabled_in_your_account_else_password(email)"
SUBJECT = "your_subject_here"
RESUME_PATH = "piyush_resume.pdf" # your resume goes here
EMAILS_FILE = "hr.pdf" # your hr pdf file goes here
SENT_LOG = "sent_emails.txt" # Stores the email addresses where email has been sent.
DAILY_LIMIT = 30   # number of emails per  and Keep the number less than 50-60 so that your account doesn't get banned


reader = PdfReader(EMAILS_FILE)
text = ""
for page in reader.pages:
    text += page.extract_text() + "\n"

all_emails = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)

# ---- Load already sent emails ----
if os.path.exists(SENT_LOG):
    with open(SENT_LOG, "r") as f:
        sent_emails = set(f.read().splitlines())
else:
    sent_emails = set()

pending_emails = [e for e in all_emails if e not in sent_emails]

if not pending_emails:
    print("🎉 All emails have already been sent!")
    exit()

batch = pending_emails[:DAILY_LIMIT]

server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
server.starttls()
server.login(EMAIL, PASSWORD)

with open(RESUME_PATH, "rb") as f:
    file_data = f.read()
encoded_file = base64.b64encode(file_data).decode()

# ---- Send Emails ----
for recipient in batch:
    msg = f"""\
From: {EMAIL}
To: {recipient}
Subject: {SUBJECT}
MIME-Version: 1.0
Content-Type: multipart/mixed; boundary=BOUNDARY

--BOUNDARY
Content-Type: text/plain; charset="utf-8"

Dear Hiring Manager,

I hope this message finds you well.

I am reaching out to express my interest in IT job or internship opportunities at your organization. I have recently graduated in Bachelor of Technology in Computer Science and Engineering (CGPA: 8.35) from Chaibasa Engineering College, Jharkhand, and have developed a strong foundation in computer science concepts, software development, and real-world applications.

My experience includes building scalable backend systems and AI-powered applications using Python, FastAPI, SQL, and Flutter. I am proficient in database management with PostgreSQL, MongoDB, and NeonDB, and skilled in API design, WebSocket-based real-time communication, and JWT authentication. I have also worked with AI/ML tools like Google Gemini, Mistral, and Qwen, applying them to practical projects including an AI tutoring platform and an AI-based emotional support app. Additionally, my internship at Ultra Max Technology gave me hands-on exposure to AI/ML-driven applications, API integration, and voice-controlled systems.

I bring with me strong problem-solving skills, proficiency in data structures and algorithms, and practical knowledge of DevOps tools such as Docker, AWS EC2, and Git-driven CI/CD pipelines. I am eager to apply these skills to contribute effectively to your team while continuing to learn and grow as an IT professional.

Please find my resume attached for your review. I would be grateful for the opportunity to discuss how my background, skills, and enthusiasm align with potential opportunities at your organization.

Thank you for your time and consideration.

Best regards,  
Mike (Piyush Pratap)  
Email: {EMAIL}  
Phone: +91 8340796475  
LinkedIn: https://www.linkedin.com/in/piyush-pratap-17bbab237

--BOUNDARY
Content-Type: application/pdf; name="{RESUME_PATH}"
Content-Transfer-Encoding: base64
Content-Disposition: attachment; filename="{RESUME_PATH}"

{encoded_file}
--BOUNDARY--
"""
    try:
        server.sendmail(EMAIL, recipient, msg)
        print(f"✅ Sent to {recipient}")
        # Log success
        with open(SENT_LOG, "a") as f:
            f.write(recipient + "\n")
        time.sleep(5) # For evading account banning or Email Spam Marking
    except Exception as e:
        print(f"❌ Failed to {recipient}: {e}")

server.quit()

print(f"\n📩 Finished sending {len(batch)} emails today. {len(pending_emails) - len(batch)} remaining.")
