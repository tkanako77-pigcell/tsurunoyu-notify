
from playwright.sync_api import sync_playwright
from datetime import datetime, date
from zoneinfo import ZoneInfo

BASE_URL = "https://www.hitou.or.jp/provider/hotel_plan?planId="

PLANS = [
    ("本陣・冬季", "293229", [11, 12, 1, 2, 3]),
    ("本陣・夏季", "293324", [4, 5, 6, 7, 8, 9, 10]),
    ("一号館・冬季", "293223", [11, 12, 1, 2, 3]),
    ("一号館・夏季", "293327", [4, 5, 6, 7, 8, 9, 10]),
]

PEOPLE = [2, 3]
MONTHS = 4

today = datetime.now(ZoneInfo("Asia/Tokyo")).date()

target_months = [
    (today.month - 1 + i) % 12 + 1
    for i in range(MONTHS)
]

results = {}
errors = []

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)

    page = browser.new_page(
        locale="ja-JP",
        timezone_id="Asia/Tokyo"
    )

    for name, plan_id, season in PLANS:

        if not any(m in season for m in target_months):
            print(f"\n{name}：対象期間外")
            continue

        for people in PEOPLE:

            print(f"\n=== {name} {people}名 ===")

            try:
                page.goto(
                    BASE_URL + plan_id,
                    wait_until="domcontentloaded"
                )

                button = page.locator(
                    f'.checkinDateSelectorButton'
                    f'[data-params*="stayPeopleNum={people}&"]'
                ).first

                button.click(timeout=20000)

                page.locator(
                    'td.checkin-date-selecotor-td:visible'
                ).first.wait_for(timeout=30000)

                page.wait_for_timeout(3000)

                for month in range(MONTHS):

                    current = page.locator(
                        "#current-month"
                    ).inner_text()

                    print(f"【{current}】")

                    cells = page.locator(
                        "td.checkin-date-selecotor-td:visible"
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
                            text: el.innerText
                        }))
                    """)

                    if not cells:
                        raise RuntimeError(
                            "カレンダー取得失敗"
                        )

                    found = False
                    uncertain = False

                    for cell in cells:

                        if not cell["date"]:
                            continue

                        stay_date = date(
                            *map(int, cell["date"].split(":"))
                        )

                        if stay_date < today:
                            continue

                        if stay_date.month not in season:
                            continue

                        rooms = cell["rooms"]

                        if rooms and rooms.strip().isdigit():

                            if int(rooms.strip()) < 1:
                                continue

                            fee = cell["fee"] or "料金不明"

                            key = (
                                name,
                                str(stay_date),
                                people
                            )

                            if key not in results:
                                results[key] = (rooms, fee)

                                print(
                                    f"空室あり：{stay_date} "
                                    f"{people}名 "
                                    f"{rooms}部屋 {fee}"
                                )

                            found = True

                        elif "---" not in cell["text"]:
                            uncertain = True
                            print(
                                f"判定保留：{stay_date}",
                                cell["text"]
                            )
                    if uncertain:
                        errors.append(
                            f"{name} {people}名 {current}: 判定保留あり"
    )
                    if not found:
                        if uncertain:
                            print("判定保留あり")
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

            except Exception as e:
                errors.append(f"{name} {people}名: {e}")
                print(f"取得エラー：{e}")

    page.screenshot(path="page.png", full_page=True)
    browser.close()

print("\n=== 全プランの空室一覧 ===")

for (name, stay_date, people), (rooms, fee) in sorted(
    results.items(),
    key=lambda item: item[0][1]
):
    print(
        f"{stay_date} {name} "
        f"{people}名 {rooms}部屋 {fee}"
    )

if not results:
    print("空室検出なし")

if errors:
    print("\n=== 取得エラー一覧 ===")
    for error in errors:
        print(error)
    raise SystemExit(1)
    from notify import notify

from notify import notify
notify(results)
