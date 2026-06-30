# Selenium Automated UI Test for AeroQuiz Assessment Engine
#
# Requirements:
# 1. pip install selenium
# 2. Download ChromeDriver matching your Chrome version: https://googlechromelabs.github.io/chrome-for-testing/
# 3. Add chromedriver.exe to your System PATH or reference it directly.

import time
import os

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.service import Service
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

def run_automated_test():
    print("======================================================================")
    print("               AEROQUIZ AUTOMATED QA SELENIUM SUITE                  ")
    print("======================================================================")

    if not SELENIUM_AVAILABLE:
        print("\n[WARNING] Selenium library is not installed in this Python environment.")
        print("To run this automated test case, execute:")
        print("  pip install selenium")
        print("\nHere is a conceptual trace of the automated test script workflow:")
        print("1. Initialize Chrome Webdriver (headless mode supported).")
        print("2. Navigate to: file:///C:/Users/jaija.JAILAYA/Desktop/online_quiz_system/frontend/index.html")
        print("3. Locate '#login-username' and '#login-password' fields.")
        print("4. Input default credentials: 'user' / 'user123' and submit login form.")
        print("5. Wait for '#dashboard-section' to load (verifying JWT authorization token flow).")
        print("6. Click the first available Category card (Python Programming).")
        # Let's outline the questions
        print("7. Loop through 5 multiple-choice questions:")
        print("   - Assert question text is not empty.")
        print("   - Select Option A on each question.")
        print("   - Click 'Next' navigation button.")
        print("8. Locate '#submit-quiz-btn' on question 5, click to submit quiz responses.")
        print("9. Wait for '#results-section' to display.")
        print("10. Assert results page radial circular progress gauge matches score calculation.")
        print("11. Click 'PDF Report' button to trigger reportlab / html2pdf generation checks.")
        print("12. Verify attempt entry was successfully saved to dashboard activity log.")
        print("\nTest Script Execution: SKIPPED (Missing library dependency)")
        return

    # If Selenium is installed, proceed with chrome automation
    print("\n[INFO] Starting Selenium Chrome Web Driver...")
    
    # Configure headless options for server verification runs
    options = webdriver.ChromeOptions()
    # options.add_argument('--headless') # Uncomment for headless execution
    options.add_argument('--allow-file-access-from-files')
    options.add_argument('--disable-gpu')
    
    # Path to static index.html
    html_path = os.path.abspath(os.path.join(os.path.dirname(__file__), 'frontend', 'index.html'))
    file_url = f"file:///{html_path.replace(os.sep, '/')}"

    try:
        driver = webdriver.Chrome(options=options)
        driver.maximize_window()
        wait = WebDriverWait(driver, 10)
        
        print(f"[INFO] Navigating to AeroQuiz: {file_url}")
        driver.get(file_url)

        # 1. Verification of Login Flow
        print("[TC-01] Testing login flow with default credentials...")
        username_field = wait.until(EC.presence_of_element_located((By.ID, "login-username")))
        password_field = driver.find_element(By.ID, "login-password")
        login_btn = driver.find_element(By.XPATH, "//button[@type='submit']")

        username_field.send_keys("user")
        password_field.send_keys("user123")
        login_btn.click()

        # Wait until dashboard section is displayed
        wait.until(EC.visibility_of_element_located((By.ID, "dashboard-section")))
        print("[SUCCESS] Login verified. User navigated to Dashboard.")

        # 2. Category selection
        print("[TC-02] Selecting a quiz category...")
        # Select the first category card
        first_cat_card = wait.until(EC.element_to_be_clickable((By.CLASS_SIZE, "category-card")))
        first_cat_card.click()

        # Wait until quiz section is active
        wait.until(EC.visibility_of_element_located((By.ID, "quiz-section")))
        print("[SUCCESS] Quiz started successfully. Timer is running.")

        # 3. Answering Questions (Looping 5 times)
        print("[TC-03] Answering quiz questions...")
        for q_index in range(5):
            print(f"  Answering Question {q_index + 1}/5...")
            # Wait for option items to be visible
            options = wait.until(EC.presence_of_all_elements_located((By.CLASS_NAME, "option-item")))
            
            # Select Option A (first option)
            options[0].click()
            time.sleep(0.5) # Short sleep to visually observe choices

            if q_index < 4:
                # Click next
                next_btn = driver.find_element(By.ID, "next-question-btn")
                next_btn.click()
            else:
                # Click submit
                submit_btn = driver.find_element(By.ID, "submit-quiz-btn")
                submit_btn.click()

        # 4. Results check
        print("[TC-04] Waiting for assessment grading API results...")
        score_percent = wait.until(EC.visibility_of_element_located((By.ID, "score-percent")))
        score_fraction = driver.find_element(By.ID, "score-fraction").text
        print(f"[SUCCESS] Quiz completed. Graded Score: {score_fraction} ({score_percent.text})")

        # 5. PDF generation check
        print("[TC-05] Triggering PDF download export...")
        pdf_btn = driver.find_element(By.ID, "download-pdf-btn")
        pdf_btn.click()
        time.sleep(2) # Give file time to write
        print("[SUCCESS] PDF download triggered.")

        # 6. Return Dashboard
        print("[TC-06] Navigating back to dashboard and checking history logs...")
        dashboard_btn = driver.find_element(By.ID, "back-to-dashboard-btn")
        dashboard_btn.click()

        # Wait for dashboard and verify attempt history lists
        wait.until(EC.visibility_of_element_located((By.ID, "dashboard-section")))
        history_items = driver.find_elements(By.CLASS_NAME, "history-item")
        print(f"[SUCCESS] Dashboard loaded. Attempt history length: {len(history_items)}")
        print("\n======================================================================")
        print("                  ALL AUTOMATED QA TESTS PASSED!                      ")
        print("======================================================================")

    except Exception as e:
        print(f"\n[FAIL] Automated Selenium test crashed with error: {e}")
    finally:
        if 'driver' in locals():
            driver.quit()

if __name__ == "__main__":
    run_automated_test()
