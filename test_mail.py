
import os
import smtplib
from email.message import EmailMessage

sender = os.environ["GMAIL_ADDRESS"]
password = os.environ["GMAIL_APP_PASSWORD"]
recipient = os.environ["MAIL_TO"]

msg = EmailMessage()
msg["Subject"] = "鶴の湯温泉：通知テスト"
msg["From"] = sender
msg["To"] = recipient

msg.set_content(
    "鶴の湯温泉の空室通知システムです。\n"
    "メール送信テストに成功しました！\n"
    "今後、空室が出たらお知らせします。"
)

with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as smtp:
    smtp.login(sender, password)
    smtp.send_message(msg)

print("メール送信成功！")
