
from playwright.sync_api import sync_playwright

URL = (
    "https://www.hitou.or.jp/provider/hotel_plan"
    "?sourcePage=plalist&planId=293223"
)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)

    page = browser.new_page(
        locale="ja-JP",
        timezone_id="Asia/Tokyo"
    )

    page.goto(URL, wait_until="domcontentloaded")
    page.wait_for_timeout(5000)

    print("=== ページタイトル ===")
    print(page.title())

    button = page.locator(
        '.checkinDateSelectorButton[data-params*="stayPeopleNum=3&"]'
    ).first

    print("=== 3名用カレンダーを開く ===")
    button.click()
    page.wait_for_timeout(5000)

    print("=== カレンダーの表示内容 ===")
    print(page.locator("body").inner_text())

    print("=== カレンダーのHTML ===")
    for table in page.locator("table:visible").all():
        print(table.evaluate("(el) => el.outerHTML"))

    page.screenshot(path="page.png", full_page=True)

    browser.close()
