from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time
import json
import datetime
import schedule
import smtplib
import os

# Load config
with open("config.json") as f:
    config = json.load(f)

# Ensure screenshots directory exists
os.makedirs('screenshots', exist_ok=True)

def setup_driver_and_wait():
    service = Service(ChromeDriverManager().install())
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")  # run without opening browser
    driver = webdriver.Chrome(service=service, options=options)
    wait = WebDriverWait(driver, 15)
    return driver, wait

# Initial driver setup removed to avoid early exit


def check_seats():
    driver, wait = setup_driver_and_wait()

    try:
        driver.get(config["url"])
        print("Navigated to URL successfully.")
        # Navigate to select movie, date, time, and cinema
        # Note: Selectors may need adjustment based on actual site structure
        try:
            wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@href='/explore/movies-hyderabad?cat=MT']"))).click()
            print("Clicked Movies link.")
        except:
            print("Movies link not found, skipping.")
        try:
            wait.until(EC.element_to_be_clickable((By.XPATH, f"//span[text()='{config['movie']}']"))).click()
            print(f"Selected movie: {config['movie']}.")
        except:
            print(f"Movie '{config['movie']}' not found, skipping.")
        try:
            wait.until(EC.element_to_be_clickable((By.XPATH, f"//span[text()='{config['date']}']"))).click()
            print(f"Selected date: {config['date']}.")
        except:
            print(f"Date '{config['date']}' not found, skipping.")
        try:
            wait.until(EC.element_to_be_clickable((By.XPATH, f"//span[contains(text(), '{config['time']}')]"))).click()
            print(f"Selected time: {config['time']}.")
        except:
            print(f"Time '{config['time']}' not found, skipping.")
        # Add cinema selection 
        try:
            wait.until(EC.element_to_be_clickable((By.XPATH, f"//span[text()='{config['cinema']}']"))).click()
            print(f"Selected cinema: {config['cinema']}.")
        except:
            print(f"Cinema '{config['cinema']}' not found, skipping.")
        time.sleep(5)
        available_seats = driver.find_elements(By.CLASS_NAME, "available-seat")
        print(f"Found {len(available_seats)} available seats.")

        if available_seats:
            print(f"{len(available_seats)} seats available!")
            screenshot_path = f"screenshots/seats_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            driver.save_screenshot(screenshot_path)
            send_email_alert("Seats Available!", f"{len(available_seats)} seats found.\nScreenshot: {screenshot_path}")
        else:
            print("No seats available.")
    except Exception as e:
        print(f"Error checking seats: {e}")
    finally:
        driver.quit()


def send_email_alert(subject, body):
    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(config['email'], config['app_password'])
        message = f"Subject: {subject}\n\n{body}"
        server.sendmail(config['email'], config['email'], message)
        server.quit()
        print("Email sent successfully.")
    except Exception as e:
        print(f"Error sending email: {e}")


def main():
    schedule.every(5).minutes.do(check_seats)
    print("Seat checker started... Press Ctrl+C to stop.")
    while True:
        schedule.run_pending()
        time.sleep(1)

if __name__ == "__main__":
    main()
