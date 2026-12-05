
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

    print("=== ページの内容 ===")
    print(page.locator("body").inner_text())

    print("=== カレンダーボタンの調査 ===")
    buttons = page.get_by_text("カレンダー", exact=True)

    for i in range(buttons.count()):
        print(i, buttons.nth(i).evaluate(
            "(el) => el.parentElement.outerHTML"
        ))

    page.screenshot(path="page.png", full_page=True)

    browser.close()
