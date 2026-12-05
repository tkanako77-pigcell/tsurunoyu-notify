
from playwright.sync_api import sync_playwright
from datetime import datetime
from zoneinfo import ZoneInfo

URL = (
    "https://www.hitou.or.jp/provider/hotel_plan"
    "?sourcePage=plalist&planId=293223"
)

PEOPLE = [2, 3]
MONTHS = 4

today = datetime.now(ZoneInfo("Asia/Tokyo")).date()

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)

    page = browser.new_page(
        locale="ja-JP",
        timezone_id="Asia/Tokyo"
    )

    for people in PEOPLE:

        page.goto(URL, wait_until="domcontentloaded")

        button = page.locator(
            f'.checkinDateSelectorButton'
            f'[data-params*="stayPeopleNum={people}&"]'
        ).first

        button.click()

        page.locator(
            'td.checkin-date-selecotor-td:visible'
        ).first.wait_for(timeout=30000)

        page.wait_for_timeout(3000)

        print(f"\n=== {people}名用カレンダー ===")

        for month in range(MONTHS):

            current = page.locator(
                "#current-month"
            ).inner_text()

            print(f"\n【{current}】")

            cells = page.locator(
                "td.checkin-date-selecotor-td.available:visible"
            ).evaluate_all("""
                elements => elements.map(el => ({
                    date: el.querySelector(
                        'input[name="selected-date"]'
                    )?.value,
                    rooms: el.querySelector(
                        '.room-count'
                    )?.innerText,
                    fee: el.querySelector(
                        '.fee'
                    )?.innerText,
                    html: el.outerHTML
                }))
            """)

            found = False
            uncertain = False

            for cell in cells:

                if not cell["date"]:
                    uncertain = True
                    print("日付取得不可:", cell["html"])
                    continue

                stay_date = datetime.strptime(
                    cell["date"], "%Y:%m:%d"
                ).date()

                if stay_date < today:
                    continue

                if not cell["rooms"]:

                    uncertain = True
                    print(f"表示形式要確認：{stay_date}")
                    print(cell["html"])
                    continue

                rooms = cell["rooms"]
                fee = cell["fee"] or "料金不明"

                print(
                    f"空室あり：{stay_date} "
                    f"{people}名 "
                    f"{rooms}部屋 "
                    f"{fee}"
                )

                found = True

            if not found:
                if uncertain:
                    print("空室状況の判定保留")
                else:
                    print("空室なし")

            if month < MONTHS - 1:

                next_button = page.locator("#nav-next")

                if not next_button.is_visible():
                    break

                next_button.click()

                page.wait_for_function(
                    """old => document.querySelector(
                        '#current-month'
                    ).innerText !== old""",
                    arg=current,
                    timeout=20000
                )

                page.wait_for_timeout(3000)

    page.screenshot(path="page.png", full_page=True)

    browser.close()
