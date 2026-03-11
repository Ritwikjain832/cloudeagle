CloudEagle QA Assignment: Amazon Cart Flow

This project uses:
- pytest
- Playwright (sync API)
- Page Object pattern

What it validates:
1. Open Amazon India
2. Search HP smart tank
3. Verify results exist
4. Open Smart Tank 589 product
5. Verify product page
6. Set quantity to 2
7. Add to cart
8. Verify subtotal appears and compare numerically when possible
9. Open cart
10. Verify item title and quantity

Setup:
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m playwright install chromium

Run:
pytest .\tests\test_amazon_cart.py -s -v
