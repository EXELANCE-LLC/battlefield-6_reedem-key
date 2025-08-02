import time
import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Import the key generation function from our other file
from code_generator import generate_key

# --- SECURITY CREDENTIALS & CONSTANTS ---
USER_EMAIL = "your email"
USER_PASSWORD = "your password"

# URLs
REDEEM_URL = "https://www.ea.com/games/battlefield/battlefield-6/redeem"
LOGIN_URL_PREFIX = "https://signin.ea.com/p/juno/login"

def log_message(message):
    """
    Logs a message with a high-precision timestamp.
    """
    timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
    print(f"[{timestamp}] {message}")

def handle_login(driver, wait):
    """
    Detects the navigation to the login URL and fills in the credentials.
    """
    try:
        log_message("Waiting for login page to load (URL change)...")
        wait.until(EC.url_contains(LOGIN_URL_PREFIX))
        log_message(f"Navigated to login page: {driver.current_url}")
        
        log_message("Filling out login form...")

        email_input = wait.until(EC.visibility_of_element_located((By.ID, "email")))
        email_input.send_keys(USER_EMAIL)
        log_message("Email has been entered.")
        
        wait.until(EC.element_to_be_clickable((By.ID, "logInBtn"))).click()
        log_message("'NEXT' button clicked.")

        password_input = wait.until(EC.visibility_of_element_located((By.ID, "password")))
        password_input.send_keys(USER_PASSWORD)
        log_message("Password has been entered.")
        
        wait.until(EC.element_to_be_clickable((By.ID, "logInBtn"))).click()
        log_message("'Sign in' button clicked.")

        log_message("Waiting for redirect back to redeem page...")
        WebDriverWait(driver, 10).until(lambda d: LOGIN_URL_PREFIX not in d.current_url)
        log_message("Login successful, returned to main application.")
        return True
    except Exception as e:
        log_message(f"An error occurred during the login process: {e}")
        return False

def redeem_automation():
    """
    The main automation function.
    """
    driver = None
    try:
        log_message("Configuring Chrome browser options...")
        chrome_options = Options()
        chrome_options.add_argument("start-maximized")
        chrome_options.add_experimental_option('excludeSwitches', ['enable-logging'])
        
        log_message("Setting up Chrome driver for Selenium...")
        driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=chrome_options)
        wait = WebDriverWait(driver, 15)

        log_message(f"Navigating to target page: '{REDEEM_URL}'")
        driver.get(REDEEM_URL)
        
        try:
            login_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[.//span[text()='Login to Redeem Code']]")))
            log_message("Session is not active. Initiating login process.")
            login_button.click()
            if not handle_login(driver, wait):
                raise Exception("Login failed. Halting automation.")
        except TimeoutException:
            log_message("Login button not found. Assuming session is already active.")
        
        log_message("Proceeding to code redemption stage. Waiting for 'Redeem' button.")
        wait.until(EC.element_to_be_clickable((By.XPATH, "//button[.//span[text()='Redeem']]"))).click()
        log_message("Main 'Redeem' button clicked.")
        
        log_message("Waiting for the code entry iframe...")
        wait.until(EC.frame_to_be_available_and_switch_to_it((By.CSS_SELECTOR, "iframe.LockboxIframe_lockbox__p_WMH")))
        log_message("Successfully switched to the redeem code iframe.")
        
        while True:
            new_key = generate_key()
            log_message(f"Generated new key: {new_key}")
            
            try:
                input_field = wait.until(EC.visibility_of_element_located((By.ID, "code-redemption-input")))
                input_field.clear()
                input_field.send_keys(new_key)
                
                next_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//a[contains(@class, 'otkbtn-primary') and not(contains(@class, 'otkbtn-disabled'))]")))
                next_button.click()
                log_message(f"'Next' button clicked for key: {new_key}")

                # OPTIMIZED: Wait intelligently for either the success or error element to appear.
                wait.until(
                    EC.any_of(
                        EC.presence_of_element_located((By.XPATH, "//a[text()='Confirm']")),
                        EC.visibility_of_element_located((By.CSS_SELECTOR, "p.otkinput-errormsg:not(.ng-hide)"))
                    )
                )
                
                # Check which element appeared
                try:
                    confirm_button = driver.find_element(By.XPATH, "//a[text()='Confirm']")
                    log_message(f"SUCCESS! Key accepted: {new_key}.")
                    confirm_button.click()
                    log_message("Confirmation button clicked. Process complete.")
                    break
                except NoSuchElementException:
                    error_message = driver.find_element(By.CSS_SELECTOR, "p.otkinput-errormsg").text
                    log_message(f"ERROR: '{error_message}'. Trying next key.")

            except Exception as e:
                log_message(f"An unexpected error occurred in the loop: {e}.")
                break
    except Exception as e:
        log_message(f"A critical error occurred in the main program: {e}")
    finally:
        log_message("Automation finished or ended with an error. Browser will close in 20 seconds.")
        time.sleep(20)
        if driver:
            driver.quit()

if __name__ == "__main__":
    redeem_automation()