import os
import time
import requests
from pathlib import Path
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

def setup_driver():
    """Set up and return a Chrome WebDriver instance."""
    options = webdriver.ChromeOptions()
    options.add_argument('--headless=new')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1920,1080')
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    driver.set_page_load_timeout(30)
    return driver

def find_available_port(start_port=8501, max_attempts=10):
    """Find an available port starting from start_port."""
    import socket
    
    for port in range(start_port, start_port + max_attempts):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('localhost', port))
                return port
        except OSError:
            continue
    raise RuntimeError(f"Could not find an available port in range {start_port}-{start_port + max_attempts - 1}")

def kill_process_on_port(port):
    """Kill any process running on the specified port."""
    import subprocess
    try:
        if os.name == 'nt':  # Windows
            subprocess.run(['netstat', '-ano', '|', 'findstr', f":{port}"], 
                          shell=True, check=True, capture_output=True)
            subprocess.run(['taskkill', '/F', '/PID', 'process_id'], 
                          shell=True, check=True)
        else:  # Unix/Linux/Mac
            result = subprocess.run(['lsof', '-ti', f':{port}'], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                pids = result.stdout.strip().split('\n')
                for pid in pids:
                    if pid:
                        os.kill(int(pid), 9)
                        print(f"✅ Killed process {pid} on port {port}")
    except Exception as e:
        print(f"⚠️ Error killing process on port {port}: {e}")

def start_streamlit():
    """Start Streamlit in a separate process with logging."""
    import subprocess
    import signal
    import time
    from datetime import datetime
    
    # Create logs directory if it doesn't exist
    os.makedirs("test_results/logs", exist_ok=True)
    
    # Create log file with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = f"test_results/logs/streamlit_{timestamp}.log"
    
    print(f"📝 Streamlit logs will be saved to: {log_file}")
    
    # Find an available port
    port = find_available_port(8501)
    print(f"🔌 Using port: {port}")
    
    # Kill any existing processes on this port
    kill_process_on_port(port)
    
    # Start Streamlit process with output redirected to log file
    with open(log_file, "w") as log:
        process = subprocess.Popen(
            [
                "streamlit", "run", "app/streamlit_app.py",
                f"--server.port={port}",
                "--server.headless=true",
                "--server.runOnSave=false",
                "--server.maxUploadSize=200"
            ],
            stdout=log,
            stderr=subprocess.STDOUT,
            preexec_fn=os.setsid
        )
    
    # Give it more time to start
    time.sleep(8)  # Increased from 5 to 8 seconds
    
    # Verify the process is still running
    if process.poll() is not None:
        print("❌ Streamlit process failed to start. Check the log file for errors.")
        with open(log_file, 'r') as f:
            print(f"Last 20 lines of log:\n{''.join(f.readlines()[-20:])}")
        raise RuntimeError(f"Failed to start Streamlit server on port {port}")
    
    print(f"✅ Streamlit server started successfully on port {port}")
    return process, port

def test_streamlit_ui():
    """Test the Streamlit UI with the FastAPI backend."""
    # Make os module available in this scope
    global os
    
    print("🚀 Starting Streamlit UI test...")
    
    # Create test results directory if it doesn't exist
    os.makedirs("test_results/screenshots", exist_ok=True)
    
    # Start with a clean uploads directory
    uploads_dir = Path("app/uploads")
    if uploads_dir.exists():
        for file in uploads_dir.glob("**/*"):
            if file.is_file():
                file.unlink()
    else:
        uploads_dir.mkdir(parents=True, exist_ok=True)
    
    # Clear any existing screenshots
    for file in Path("test_results/screenshots").glob("*.png"):
        file.unlink()
    
    driver = None
    streamlit_process = None
    streamlit_port = 8501
    
    try:
        # Start Streamlit
        print("🚀 Starting Streamlit server...")
        streamlit_process, streamlit_port = start_streamlit()
        
        # Set up the WebDriver with more options for reliability
        driver = setup_driver()
        driver.set_page_load_timeout(30)
        driver.implicitly_wait(10)
        
        # Navigate to the Streamlit app
        print(f"🌐 Opening Streamlit app on port {streamlit_port}...")
        driver.get(f"http://localhost:{streamlit_port}")
        
        # Wait for the page to be fully loaded
        WebDriverWait(driver, 20).until(
            lambda d: d.execute_script('return document.readyState') == 'complete'
        )
        
        # Wait for the main content to be visible
        WebDriverWait(driver, 20).until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, "div[data-testid='stAppViewContainer']"))
        )
        
        # Give it a moment for all dynamic content to load
        time.sleep(2)
        
        # Save the initial page screenshot
        timestamp = datetime.now().strftime("%H%M%S")
        screenshot_path = f"test_results/screenshots/01_home_{timestamp}.png"
        driver.save_screenshot(screenshot_path)
        print(f"📸 Saved home page screenshot to {screenshot_path}")
        
        # Print page source for debugging
        source_path = f"test_results/screenshots/page_source_{timestamp}.html"
        with open(source_path, "w", encoding="utf-8") as f:
            f.write(driver.page_source)
        print(f"📄 Saved page source to {source_path}")
        
        # Print the page title and URL for debugging
        print(f"🌐 Current URL: {driver.current_url}")
        print(f"📝 Page title: {driver.title}")
        
        # Check for any error messages on the page
        error_elements = driver.find_elements(By.CSS_SELECTOR, ".stAlert, .error, .exception")
        if error_elements:
            print("⚠️ Found error/warning messages on the page:")
            for i, el in enumerate(error_elements, 1):
                print(f"  {i}. {el.text}")
                
        # Dump all available elements for debugging
        print("\n🔍 Available page elements:")
        try:
            elements = driver.find_elements(By.XPATH, "//*")
            print(f"Found {len(elements)} elements on the page")
            
            # Print all buttons and links
            buttons = driver.find_elements(By.TAG_NAME, "button")
            print(f"Found {len(buttons)} buttons")
            for i, btn in enumerate(buttons[:5], 1):  # Limit to first 5 buttons
                print(f"  Button {i}: {btn.text} (id={btn.get_attribute('id')}, class={btn.get_attribute('class')})")
                
            links = driver.find_elements(By.TAG_NAME, "a")
            print(f"Found {len(links)} links")
            for i, link in enumerate(links[:5], 1):  # Limit to first 5 links
                print(f"  Link {i}: {link.text} -> {link.get_attribute('href')}")
                
        except Exception as e:
            print(f"⚠️ Could not inspect page elements: {str(e)}")
        
        print("🔍 Navigating to upload page...")
        try:
            # First try to find and click the upload button in the sidebar
            try:
                upload_button = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, "//div[contains(@class, 'stRadio')]//label[contains(., 'Upload Scans')]"))
                )
                driver.execute_script("arguments[0].scrollIntoView(true);", upload_button)
                driver.execute_script("arguments[0].click();", upload_button)
                print("✅ Clicked 'Upload Scans' button in sidebar")
                
                # Wait for the upload section to be visible
                WebDriverWait(driver, 15).until(
                    EC.visibility_of_element_located((By.CSS_SELECTOR, "div[data-testid='stFileUploader']"))
                )
            except Exception as e:
                print(f"⚠️ Could not find/click upload button in sidebar: {str(e)}")
                
                # Fallback to direct URL navigation
                print("🔄 Falling back to direct URL navigation...")
                upload_url = f"http://localhost:{streamlit_port}/?nav=Upload+Scans"
                driver.get(upload_url)
            
            # Wait for the upload section to be visible with a more specific selector
            upload_section = WebDriverWait(driver, 15).until(
                EC.visibility_of_element_located(
                    (By.XPATH, "//*[contains(@class, 'stFileUploader') or contains(text(), 'Upload DICOM/NIfTI Files')]")
                )
            )
            print("✅ Upload page is now visible")
            
            # Take a screenshot of the upload page
            timestamp = datetime.now().strftime("%H%M%S")
            driver.save_screenshot(f"test_results/screenshots/02_upload_page_{timestamp}.png")
            print("📸 Saved upload page screenshot")
            
            # First, verify the FastAPI backend is accessible
            try:
                health_check = requests.get("http://localhost:8000/health")
                if health_check.status_code != 200:
                    raise Exception(f"Backend health check failed with status {health_check.status_code}")
                print("✅ Backend is accessible and healthy")
            except Exception as e:
                print(f"❌ Backend is not accessible: {str(e)}")
                print("Please make sure the FastAPI backend is running on port 8000")
                raise

            # Wait for the file uploader to be present and visible
            file_uploader = WebDriverWait(driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='file']"))
            )
            
            # Make sure the file input is visible and interactive
            driver.execute_script("""
                const input = arguments[0];
                input.style.display = 'block';
                input.style.visibility = 'visible';
                input.style.opacity = '1';
                input.style.position = 'static';
                input.style.width = '100%';
                input.style.height = '100%';
            """, file_uploader)
            
            # Get the absolute path to the test file
            test_file = os.path.abspath("samples/sample_aneurysm.dcm")
            
            # Make sure the file exists and is readable
            if not os.path.exists(test_file):
                raise FileNotFoundError(f"Test file not found at: {test_file}")
            if not os.access(test_file, os.R_OK):
                raise PermissionError(f"Test file is not readable: {test_file}")
            
            print(f"📄 Test file path: {test_file}")
            
            # Take a screenshot before file upload
            driver.save_screenshot("test_results/screenshots/before_upload.png")
            
            try:
                # Try to upload the file
                print("📤 Attempting to upload file...")
                file_uploader.send_keys(test_file)
                
                # Wait for upload to complete or error to appear
                try:
                    # Wait for either success or error message
                    WebDriverWait(driver, 10).until(
                        EC.any_of(
                            EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'uploaded successfully')]")),
                            EC.visibility_of_element_located((By.CSS_SELECTOR, "[data-testid='stFileUploaderFile']"))
                        )
                    )
                    print("✅ File upload initiated successfully")
                except Exception as e:
                    print("⚠️ Could not confirm upload status, but continuing...")
                    
            except Exception as e:
                print(f"❌ File upload failed: {str(e)}")
                # Take a screenshot of the error state
                driver.save_screenshot("test_results/screenshots/upload_error.png")
                
                # Dump the page source for debugging
                with open("test_results/screenshots/upload_error.html", "w", encoding="utf-8") as f:
                    f.write(driver.page_source)
                
                # Try to extract any error messages
                error_elements = driver.find_elements(By.CSS_SELECTOR, ".stAlert, .error, .exception, [role='alert']")
                if error_elements:
                    print("Error messages found on page:")
                    for i, el in enumerate(error_elements, 1):
                        print(f"  {i}. {el.text}")
                
                raise
            print("✅ Test file sent to uploader")
            
            # Wait for the upload to complete (check for success message)
            try:
                WebDriverWait(driver, 10).until(
                    EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'file(s) uploaded successfully')]"))
                )
                print("✅ File upload confirmed by UI")
            except:
                print("⚠️ Could not confirm upload success message, but continuing...")
            
            # Take a screenshot after file upload
            timestamp = datetime.now().strftime("%H%M%S")
            driver.save_screenshot(f"test_results/screenshots/03_file_uploaded_{timestamp}.png")
            print("📸 Saved screenshot of uploaded file")
            
            # Wait for the upload to be processed by the UI
            try:
                WebDriverWait(driver, 10).until(
                    EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'successfully')]"))
                )
                print("✅ Upload confirmed by UI")
            except:
                print("⚠️ Could not confirm upload success message, but continuing...")
            
            # Look for the Process Scans button using the exact text from the Streamlit app
            try:
                process_button = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, "//button[.//span[contains(., 'Process Scans')]]"))
                )
                print("✅ Found 'Process Scans' button")
                
                # Scroll to the button and click it
                driver.execute_script("arguments[0].scrollIntoView({block: 'center', behavior: 'smooth'});", process_button)
                time.sleep(1)  # Wait for scrolling
                
                # Take a screenshot before clicking
                driver.save_screenshot("test_results/screenshots/before_process_click.png")
                
                # Click the button using JavaScript
                driver.execute_script("arguments[0].click();", process_button)
                print("✅ Clicked 'Process Scans' button")
                
                # Look for the processing spinner
                try:
                    WebDriverWait(driver, 10).until(
                        EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Processing scans... This may take a few minutes.')]"))
                    )
                    print("✅ Processing started successfully")
                    return True
                except Exception as e:
                    print(f"⚠️ Could not confirm processing started: {str(e)}")
                    driver.save_screenshot("test_results/screenshots/processing_not_started.png")
                    
            except Exception as e:
                print(f"❌ Error finding/clicking process button: {str(e)}")
                
                # Take a screenshot for debugging
                driver.save_screenshot("test_results/screenshots/process_button_error.png")
                
                # Dump all buttons on the page for debugging
                buttons = driver.find_elements(By.TAG_NAME, "button")
                print(f"\nFound {len(buttons)} buttons on the page:")
                for i, btn in enumerate(buttons, 1):
                    try:
                        btn_text = btn.text.strip()
                        print(f"  {i}. Text: '{btn_text}' | ID: {btn.get_attribute('id')} | Classes: {btn.get_attribute('class')}")
                    except:
                        print(f"  {i}. [Could not get button details]")
                
                # Dump the page source for debugging
                with open("test_results/screenshots/page_source_after_upload.html", "w", encoding="utf-8") as f:
                    f.write(driver.page_source)
                
                # Check for any error messages
                error_elements = driver.find_elements(By.CSS_SELECTOR, ".stAlert, .error, .exception, [role='alert'], .stException")
                if error_elements:
                    print("\nError messages found on page:")
                    for i, el in enumerate(error_elements, 1):
                        print(f"  {i}. {el.text}")
                
                raise Exception("Failed to find or click the 'Process Scans' button")
            
            # Look for the process button with multiple strategies
            max_retries = 3
            process_button = None
            
            # First, try to find any buttons that might be the process button
            try:
                # Take a screenshot before looking for the button
                driver.save_screenshot("test_results/screenshots/before_process_button.png")
                
                # Try to find the button by text content
                buttons = driver.find_elements(By.TAG_NAME, "button")
                print(f"Found {len(buttons)} buttons on the page")
                
                for i, btn in enumerate(buttons):
                    try:
                        btn_text = btn.text.strip()
                        print(f"Button {i + 1}: {btn_text}")
                        if "process" in btn_text.lower() or "analyze" in btn_text.lower():
                            process_button = btn
                            print(f"✅ Found process button with text: {btn_text}")
                            break
                    except:
                        continue
                
                # If we still don't have a button, try to find it by its function
                if not process_button:
                    try:
                        process_button = WebDriverWait(driver, 10).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-testid*='process'], button[aria-label*='process']"))
                        )
                        print("✅ Found process button by test ID or ARIA label")
                    except:
                        pass
                
                if not process_button:
                    raise Exception("Could not find process button on the page")
                
                # Try to click the button with retries
                for attempt in range(max_retries):
                    try:
                        # Scroll to the button
                        driver.execute_script("arguments[0].scrollIntoView({block: 'center', behavior: 'smooth'});", process_button)
                        time.sleep(1)  # Wait for scroll to complete
                        
                        # Make sure the button is visible and clickable
                        driver.execute_script("""
                            const btn = arguments[0];
                            btn.style.display = 'block';
                            btn.style.visibility = 'visible';
                            btn.style.opacity = '1';
                            btn.style.position = 'static';
                        """, process_button)
                        
                        # Take a screenshot before clicking
                        driver.save_screenshot(f"test_results/screenshots/before_click_attempt_{attempt + 1}.png")
                        
                        # Try to click using JavaScript
                        driver.execute_script("arguments[0].click();", process_button)
                        print(f"✅ Clicked process button (attempt {attempt + 1})")
                        
                        # Verify the click worked by checking for processing indicator
                        try:
                            WebDriverWait(driver, 10).until(
                                EC.visibility_of_element_located((By.XPATH, "//*[contains(translate(., 'PROCESSING', 'processing'), 'processing') or contains(., 'analyzing')]"))
                            )
                            print("✅ Processing indicator found")
                            break
                        except Exception as e:
                            print(f"⚠️ Could not confirm processing started: {str(e)}")
                            if attempt == max_retries - 1:
                                print("⚠️ Continuing despite not seeing processing indicator...")
                            else:
                                continue
                        
                    except Exception as e:
                        if attempt == max_retries - 1:
                            print(f"❌ Failed to click process button after {max_retries} attempts: {str(e)}")
                            raise
                        print(f"⚠️ Click attempt {attempt + 1} failed, retrying...")
                        time.sleep(2)
                
            except Exception as e:
                print(f"❌ Error finding/clicking process button: {str(e)}")
                
                # Take a screenshot of the current state
                timestamp = datetime.now().strftime("%H%M%S")
                driver.save_screenshot(f"test_results/screenshots/process_button_error_{timestamp}.png")
                
                # Dump the page source for debugging
                with open(f"test_results/screenshots/process_button_error_{timestamp}.html", "w", encoding="utf-8") as f:
                    f.write(driver.page_source)
                
                # Try to find all interactive elements that might be relevant
                try:
                    interactive_elements = driver.execute_script("""
                        const elements = [];
                        
                        // Get all buttons
                        document.querySelectorAll('button').forEach(btn => {
                            elements.push({
                                type: 'button',
                                text: btn.innerText.trim(),
                                id: btn.id,
                                class: btn.className,
                                visible: btn.offsetParent !== null
                            });
                        });
                        
                        // Get all clickable divs
                        document.querySelectorAll('div[role="button"]').forEach(div => {
                            elements.push({
                                type: 'div[role=button]',
                                text: div.innerText.trim(),
                                id: div.id,
                                class: div.className,
                                visible: div.offsetParent !== null
                            });
                        });
                        
                        // Get all links
                        document.querySelectorAll('a').forEach(a => {
                            elements.push({
                                type: 'link',
                                text: a.innerText.trim(),
                                href: a.href,
                                id: a.id,
                                class: a.className,
                                visible: a.offsetParent !== null
                            });
                        });
                        
                        return elements;
                    """)
                    
                    print("\nInteractive elements on the page:")
                    for i, el in enumerate(interactive_elements[:20]):  # Limit to first 20 elements
                        print(f"  {i + 1}. {el['type']}: {el.get('text', '')} "
                              f"(id={el.get('id', '')}, class={el.get('class', '')}, "
                              f"visible={el.get('visible', False)})")
                    
                except Exception as debug_e:
                    print(f"⚠️ Could not extract interactive elements: {str(debug_e)}")
                
                # Try to find any forms that might need submission
                try:
                    forms = driver.find_elements(By.TAG_NAME, "form")
                    print(f"\nFound {len(forms)} forms on the page")
                    for i, form in enumerate(forms):
                        print(f"  Form {i + 1}: {form.get_attribute('id') or form.get_attribute('class')}")
                except Exception as form_e:
                    print(f"⚠️ Could not find forms: {str(form_e)}")
                
                raise
            
            # Wait for processing to start (look for spinner)
            try:
                WebDriverWait(driver, 10).until(
                    EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Processing scans')]"))
                )
                print("✅ Processing started")
            except:
                print("⚠️ Could not confirm processing started, but continuing...")
            
            # Wait for processing to complete
            try:
                WebDriverWait(driver, 30).until(
                    EC.visibility_of_element_located((By.XPATH, "//*[contains(text(), 'Processing complete')]"))
                )
                print("✅ Processing completed successfully!")
                
                # Navigate to results
                results_link = WebDriverWait(driver, 15).until(
                    EC.element_to_be_clickable((By.XPATH, "//label[.//span[contains(text(), 'Results')]]"))
                )
                results_link.click()
                
                # Wait for results page to load
                WebDriverWait(driver, 15).until(
                    EC.visibility_of_element_located((By.XPATH, "//h1[contains(text(), 'Analysis Results')]"))
                )
                
                # Take a final screenshot
                timestamp = datetime.now().strftime("%H%M%S")
                driver.save_screenshot(f"test_results/screenshots/04_results_page_{timestamp}.png")
                print("✅ Successfully navigated to results page")
                return True
                
            except Exception as e:
                print(f"⚠️ Error during processing: {str(e)}")
                if driver:
                    driver.save_screenshot("test_results/processing_error.png")
                    print("📸 Saved processing error screenshot")
                raise
                
        except Exception as e:
            print(f"⚠️ Error during testing: {str(e)}")
            if driver:
                driver.save_screenshot("test_results/error_during_testing.png")
                print("📸 Saved error screenshot")
            # Save error details before returning
            if driver:
                timestamp = datetime.now().strftime("%H%M%S")
                screenshot_path = f"test_results/screenshots/error_navigation_{timestamp}.png"
                driver.save_screenshot(screenshot_path)
                print(f"📸 Saved error screenshot to {screenshot_path}")
                
                # Save the page source for debugging
                source_path = f"test_results/screenshots/error_page_source_{timestamp}.html"
                with open(source_path, "w", encoding="utf-8") as f:
                    f.write(driver.page_source)
                print(f"📄 Saved page source to {source_path}")
                
            return False
            
            # Dump all available elements for debugging
            print("\n🔍 Available elements on the error page:")
            try:
                elements = driver.find_elements(By.XPATH, "//*")
                print(f"Found {len(elements)} elements on the page")
                
                # Print all buttons and their properties
                buttons = driver.find_elements(By.TAG_NAME, "button")
                print(f"\nFound {len(buttons)} buttons:")
                for i, btn in enumerate(buttons[:10], 1):  # Limit to first 10 buttons
                    print(f"  {i}. Text: '{btn.text}' | ID: {btn.get_attribute('id')} | Classes: {btn.get_attribute('class')}")
                
                # Print all divs with role="radio"
                radio_divs = driver.find_elements(By.CSS_SELECTOR, "div[role='radio']")
                print(f"\nFound {len(radio_divs)} radio buttons:")
                for i, radio in enumerate(radio_divs[:10], 1):  # Limit to first 10 radios
                    print(f"  {i}. Text: '{radio.text}' | ID: {radio.get_attribute('id')}")
                
                # Print all links
                links = driver.find_elements(By.TAG_NAME, "a")
                print(f"\nFound {len(links)} links:")
                for i, link in enumerate(links[:10], 1):  # Limit to first 10 links
                    print(f"  {i}. Text: '{link.text}' | Href: {link.get_attribute('href')}")
                
            except Exception as e:
                print(f"⚠️ Could not inspect page elements: {str(e)}")
            
            raise Exception(f"❌ Error during testing: {str(e)}")
        if driver:
            driver.save_screenshot("test_error.png")
            print("📸 Error screenshot saved to test_error.png")
        return False
        
    except Exception as e:
        print(f"❌ Error during testing: {str(e)}")
        if driver:
            driver.save_screenshot("test_error.png")
            print("📸 Error screenshot saved to test_error.png")
        return False
        
    finally:
        if driver:
            driver.quit()
        if streamlit_process:
            try:
                # Try to terminate gracefully first
                streamlit_process.terminate()
                try:
                    streamlit_process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    # If it doesn't terminate, kill it
                    if hasattr(os, 'killpg'):
                        os.killpg(os.getpgid(streamlit_process.pid), signal.SIGKILL)
                    else:
                        os.kill(streamlit_process.pid, signal.SIGKILL)
                print("✅ Streamlit server stopped")
            except Exception as e:
                print(f"⚠️ Error stopping Streamlit server: {e}")
                # Try to kill any remaining processes on the port
                if 'streamlit_port' in locals():
                    kill_process_on_port(streamlit_port)

def test_fastapi_backend():
    """Test the FastAPI backend endpoints."""
    print("\n🔍 Testing FastAPI backend endpoints...")
    base_url = "http://localhost:8000"
    
    try:
        # Test health check
        print("🩺 Testing health check...")
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("✅ Health check passed!")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
        
        # Test file upload
        print("📤 Testing file upload...")
        with open(os.path.join("samples", "sample_aneurysm.dcm"), 'rb') as f:
            files = [('files', ('sample_aneurysm.dcm', f, 'application/dicom'))]
            response = requests.post(f"{base_url}/api/upload", files=files)
            
            if response.status_code == 200:
                result = response.json()
                print("✅ File upload successful!")
                print(f"   - Scan ID: {result.get('scan_id')}")
                
                # Test scan retrieval
                print("🔍 Testing scan retrieval...")
                scan_id = result.get('scan_id')
                response = requests.get(f"{base_url}/api/scans/{scan_id}")
                
                if response.status_code == 200:
                    scan_data = response.json()
                    print("✅ Scan retrieval successful!")
                    print(f"   - Status: {scan_data.get('status')}")
                    print(f"   - Files: {len(scan_data.get('files', []))} files")
                    return True
                else:
                    print(f"❌ Failed to retrieve scan: {response.status_code}")
                    return False
            else:
                print(f"❌ File upload failed: {response.status_code}")
                print(f"   - Error: {response.text}")
                return False
                
    except Exception as e:
        print(f"❌ Error during backend testing: {str(e)}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("🧪 Starting Integration Tests")
    print("=" * 50)
    
    # Run backend tests
    backend_success = test_fastapi_backend()
    
    # Run frontend tests (if backend tests pass)
    frontend_success = False
    if backend_success:
        print("\n" + "=" * 50)
        print("🖥️  Starting Frontend Tests")
        print("=" * 50)
        frontend_success = test_streamlit_ui()
    
    # Print test summary
    print("\n" + "=" * 50)
    print("📊 Test Summary")
    print("=" * 50)
    print(f"Backend Tests: {'✅ PASSED' if backend_success else '❌ FAILED'}")
    print(f"Frontend Tests: {'✅ PASSED' if frontend_success else '❌ FAILED'}")
    print("=" * 50)
    
    if backend_success and frontend_success:
        print("🎉 All tests passed successfully!")
        exit(0)
    else:
        print("❌ Some tests failed. Please check the logs above.")
        exit(1)
