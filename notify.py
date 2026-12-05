
import os
import json
import smtplib
from pathlib import Path
from email.message import EmailMessage
from datetime import datetime
from zoneinfo import ZoneInfo

STATE_FILE = Path("state.json")

PLAN_IDS = {
    "本陣・冬季": "293229",
    "本陣・夏季": "293324",
    "一号館・冬季": "293223",
    "一号館・夏季": "293327",
}


def notify(results):

    current = {
        f"{name}|{day}|{people}": {
            "rooms": rooms,
            "fee": fee
        }
        for (name, day, people), (rooms, fee)
        in results.items()
    }

    if STATE_FILE.exists():
        previous = json.loads(
            STATE_FILE.read_text(encoding="utf-8")
        )
    else:
        previous = {}

    new_rooms = {
        key: value
        for key, value in current.items()
        if key not in previous
    }

    if new_rooms:

        now = datetime.now(
            ZoneInfo("Asia/Tokyo")
        )

        lines = [
            "鶴の湯温泉に空室が見つかりました！",
            "",
            f"確認日時：{now:%Y/%m/%d %H:%M}",
            ""
        ]

        weekdays = "月火水木金土日"

        for key, info in sorted(
            new_rooms.items(),
            key=lambda item: item[0].split("|")[1]
        ):

            name, day, people = key.split("|")

            d = datetime.strptime(day, "%Y-%m-%d")
            weekday = weekdays[d.weekday()]

            lines.extend([
                f"宿泊日：{day}（{weekday}）",
                f"客室：{name}",
                f"人数：{people}名",
                f"空室：{info['rooms']}部屋",
                f"合計料金：{info['fee']}",
                "https://www.hitou.or.jp/provider/"
                f"hotel_plan?planId={PLAN_IDS[name]}",
                ""
            ])

        lines.extend([
            "予約電話：0187-46-2139",
            "最新の空室状況をご確認ください。"
        ])

        sender = os.environ["GMAIL_ADDRESS"]
        password = os.environ["GMAIL_APP_PASSWORD"]
        recipient = os.environ["MAIL_TO"]

        msg = EmailMessage()
        msg["Subject"] = "【空室あり】鶴の湯温泉"
        msg["From"] = sender
        msg["To"] = recipient
        msg.set_content("\n".join(lines))

        with smtplib.SMTP_SSL(
            "smtp.gmail.com", 465, timeout=30
        ) as smtp:
            smtp.login(sender, password)
            smtp.send_message(msg)

        print(f"新規空室 {len(new_rooms)} 件：メール送信成功")

    else:
        print("新規空室なし：メール送信不要")

    STATE_FILE.write_text(
        json.dumps(
            current,
            ensure_ascii=False,
            indent=2,
            sort_keys=True
        ),
        encoding="utf-8"
    )

    print("空室状況を保存しました")
