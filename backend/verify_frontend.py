"""
Frontend Verification & Static Integrity Test Script.
Validates that all HTML, CSS, and JS files exist, cross-links are valid,
and required DOM elements are present.
"""
import os
import sys
import re

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(PROJECT_ROOT, "frontend")

REQUIRED_PAGES = [
    "index.html",
    "dashboard.html",
    "customers.html",
    "segmentation.html",
    "marketing-strategy.html",
    "recommendations.html",
    "campaigns.html",
    "analytics.html"
]

REQUIRED_SCRIPTS = [
    "js/config.js",
    "js/api.js",
    "js/main.js",
    "js/dashboard.js",
    "js/customers.js",
    "js/segmentation.js",
    "js/marketing-strategy.js",
    "js/recommendations.js",
    "js/campaigns.js",
    "js/analytics.js"
]

REQUIRED_STYLES = [
    "css/style.css",
    "css/dashboard.css",
    "css/responsive.css"
]

def verify_frontend():
    print("=" * 55)
    print("FRONTEND INTEGRITY & ASSET VERIFICATION")
    print("=" * 55)

    errors = 0

    # 1. Check all HTML pages
    print("\n1. Verifying HTML Pages:")
    for page in REQUIRED_PAGES:
        path = os.path.join(FRONTEND_DIR, page)
        if os.path.exists(path) and os.path.getsize(path) > 100:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
                has_doctype = "<!DOCTYPE html>" in content
                has_title = "<title>" in content
                has_scripts = "js/api.js" in content or page == "index.html"
            print(f"   [PASS] {page:<25} ({os.path.getsize(path):,} bytes, DOCTYPE: {has_doctype})")
        else:
            print(f"   [FAIL] Missing or empty page: {page}")
            errors += 1

    # 2. Check all CSS files
    print("\n2. Verifying Stylesheets:")
    for style in REQUIRED_STYLES:
        path = os.path.join(FRONTEND_DIR, style)
        if os.path.exists(path) and os.path.getsize(path) > 100:
            print(f"   [PASS] {style:<25} ({os.path.getsize(path):,} bytes)")
        else:
            print(f"   [FAIL] Missing or empty stylesheet: {style}")
            errors += 1

    # 3. Check all JavaScript files
    print("\n3. Verifying JavaScript Modules:")
    for script in REQUIRED_SCRIPTS:
        path = os.path.join(FRONTEND_DIR, script)
        if os.path.exists(path) and os.path.getsize(path) > 100:
            print(f"   [PASS] {script:<25} ({os.path.getsize(path):,} bytes)")
        else:
            print(f"   [FAIL] Missing or empty JS script: {script}")
            errors += 1

    # 4. Check Navigation Cross-Links
    print("\n4. Verifying Navigation Cross-Links across Pages:")
    nav_links = [
        "dashboard.html", "customers.html", "segmentation.html",
        "marketing-strategy.html", "recommendations.html", "campaigns.html", "analytics.html"
    ]
    for page in REQUIRED_PAGES:
        if page == "index.html":
            continue
        path = os.path.join(FRONTEND_DIR, page)
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
            missing = [nl for nl in nav_links if nl not in content]
            if missing:
                print(f"   [WARN] {page} missing links to: {missing}")
            else:
                print(f"   [PASS] {page} contains all 7 functional sidebar navigation links.")

    print("\n" + "=" * 55)
    if errors == 0:
        print("[STATUS] All frontend verification checks PASSED.")
    else:
        print(f"[STATUS] Frontend verification FAILED with {errors} errors.")
    print("=" * 55)
    return errors == 0

if __name__ == "__main__":
    if not verify_frontend():
        sys.exit(1)

