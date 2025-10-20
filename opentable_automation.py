"""
OpenTable Reservation Automation Tool
For use while waiting for official API approval
"""

import asyncio
from playwright.async_api import async_playwright
from typing import Dict, List, Optional
from datetime import datetime
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OpenTableBot:
    def __init__(self, restaurant_url: str, headless: bool = True):
        """
        Initialize the OpenTable bot for a specific restaurant
        
        Args:
            restaurant_url: Direct OpenTable URL for the restaurant
            headless: Whether to run browser in headless mode
        """
        self.restaurant_url = restaurant_url
        self.headless = headless
        
    async def check_availability(
        self, 
        date: str, 
        party_size: int, 
        time_preference: str = "19:00"
    ) -> Dict:
        """
        Check availability for a specific date and party size
        
        Args:
            date: Date in format YYYY-MM-DD
            party_size: Number of people
            time_preference: Preferred time in HH:MM format
            
        Returns:
            Dictionary with available time slots
        """
        async with async_playwright() as p:
            # Try different browser launch approaches
            try:
                # Method 1: Try with Firefox first (less detected)
                browser = await p.firefox.launch(
                    headless=self.headless,
                    args=['--no-sandbox', '--disable-dev-shm-usage']
                )
                context = await browser.new_context(
                    user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:120.0) Gecko/20100101 Firefox/120.0',
                    viewport={'width': 1920, 'height': 1080},
                    locale='en-US',
                    timezone_id='America/Los_Angeles'
                )
                logger.info("Using Firefox browser")
            except:
                try:
                    # Method 2: Try Chromium with different settings
                    browser = await p.chromium.launch(
                        headless=self.headless,
                        args=[
                            '--no-sandbox',
                            '--disable-dev-shm-usage',
                            '--disable-blink-features=AutomationControlled',
                            '--disable-web-security',
                            '--disable-features=VizDisplayCompositor',
                            '--disable-extensions',
                            '--no-first-run',
                            '--disable-default-apps',
                            '--disable-background-timer-throttling',
                            '--disable-backgrounding-occluded-windows',
                            '--disable-renderer-backgrounding',
                            '--disable-ipc-flooding-protection',
                            '--disable-hang-monitor',
                            '--disable-prompt-on-repost',
                            '--disable-sync',
                            '--disable-translate',
                            '--disable-windows10-custom-titlebar',
                            '--disable-client-side-phishing-detection',
                            '--disable-component-extensions-with-background-pages',
                            '--disable-default-apps',
                            '--disable-domain-reliability',
                            '--disable-features=TranslateUI',
                            '--disable-ipc-flooding-protection',
                            '--no-default-browser-check',
                            '--no-pings',
                            '--password-store=basic',
                            '--use-mock-keychain',
                            '--disable-background-networking',
                            '--disable-background-timer-throttling',
                            '--disable-renderer-backgrounding',
                            '--disable-backgrounding-occluded-windows',
                            '--disable-client-side-phishing-detection',
                            '--disable-sync',
                            '--metrics-recording-only',
                            '--no-first-run',
                            '--safebrowsing-disable-auto-update',
                            '--disable-default-apps',
                            '--disable-extensions',
                            '--disable-component-extensions-with-background-pages',
                            '--disable-background-networking',
                            '--disable-sync',
                            '--disable-translate',
                            '--hide-scrollbars',
                            '--mute-audio',
                            '--no-first-run',
                            '--disable-gpu',
                            '--disable-software-rasterizer',
                            '--disable-background-timer-throttling',
                            '--disable-backgrounding-occluded-windows',
                            '--disable-renderer-backgrounding',
                            '--disable-features=TranslateUI',
                            '--disable-ipc-flooding-protection',
                            '--disable-hang-monitor',
                            '--disable-prompt-on-repost',
                            '--disable-sync',
                            '--disable-translate',
                            '--disable-windows10-custom-titlebar',
                            '--disable-client-side-phishing-detection',
                            '--disable-component-extensions-with-background-pages',
                            '--disable-default-apps',
                            '--disable-domain-reliability',
                            '--disable-features=TranslateUI',
                            '--disable-ipc-flooding-protection',
                            '--no-default-browser-check',
                            '--no-pings',
                            '--password-store=basic',
                            '--use-mock-keychain'
                        ]
                    )
                    context = await browser.new_context(
                        user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                        viewport={'width': 1920, 'height': 1080},
                        locale='en-US',
                        timezone_id='America/Los_Angeles',
                        extra_http_headers={
                            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                            'Accept-Language': 'en-US,en;q=0.5',
                            'Accept-Encoding': 'gzip, deflate, br',
                            'DNT': '1',
                            'Connection': 'keep-alive',
                            'Upgrade-Insecure-Requests': '1',
                            'Sec-Fetch-Dest': 'document',
                            'Sec-Fetch-Mode': 'navigate',
                            'Sec-Fetch-Site': 'none',
                            'Sec-Fetch-User': '?1',
                            'Cache-Control': 'max-age=0'
                        }
                    )
                    logger.info("Using Chromium browser with enhanced stealth")
                except Exception as e:
                    logger.error(f"Failed to launch browser: {e}")
                    raise
            
            # Add stealth scripts
            await context.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined,
                });
                
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5],
                });
                
                window.chrome = {
                    runtime: {},
                };
            """)
            
            page = await context.new_page()
            
            try:
                logger.info(f"Loading restaurant page: {self.restaurant_url}")
                
                # Try different navigation approaches
                navigation_success = False
                for attempt in range(3):
                    try:
                        if attempt == 0:
                            # Method 1: Direct navigation
                            await page.goto(self.restaurant_url, wait_until='domcontentloaded', timeout=30000)
                        elif attempt == 1:
                            # Method 2: Navigate with networkidle
                            await page.goto(self.restaurant_url, wait_until='networkidle', timeout=30000)
                        else:
                            # Method 3: Navigate with load event
                            await page.goto(self.restaurant_url, wait_until='load', timeout=30000)
                        
                        navigation_success = True
                        logger.info(f"Successfully loaded page on attempt {attempt + 1}")
                        break
                    except Exception as e:
                        logger.warning(f"Navigation attempt {attempt + 1} failed: {e}")
                        if attempt < 2:
                            await page.wait_for_timeout(2000)
                        continue
                
                if not navigation_success:
                    raise Exception("All navigation attempts failed")
                
                await page.wait_for_timeout(3000)
                
                # Scroll to find the reservation widget
                logger.info("Scrolling to find reservation widget...")
                await page.evaluate("window.scrollTo(0, 800)")
                await page.wait_for_timeout(2000)
                
                # Step 1: Select party size using JavaScript directly
                logger.info(f"Selecting party size: {party_size}")
                
                # Use JavaScript to select party size directly
                party_selected = await page.evaluate(f"""
                    (function() {{
                        const selects = document.querySelectorAll('select[data-test="party-size-picker"]');
                        for (let select of selects) {{
                            select.style.display = 'block';
                            select.style.visibility = 'visible';
                            select.style.opacity = '1';
                            select.style.position = 'static';
                            select.style.zIndex = '9999';
                            
                            // Try to select the option
                            const option = select.querySelector('option[value="{party_size}"]');
                            if (option) {{
                                select.value = '{party_size}';
                                select.dispatchEvent(new Event('change', {{ bubbles: true }}));
                                return true;
                            }}
                        }}
                        return false;
                    }})();
                """)
                
                if party_selected:
                    logger.info(f"Successfully selected party size: {party_size}")
                else:
                    logger.warning(f"Could not select party size: {party_size}")
                
                await page.wait_for_timeout(1000)
                
                # Step 2: Select date using JavaScript
                logger.info(f"Selecting date: {date}")
                
                # Use JavaScript to click date picker
                date_clicked = await page.evaluate("""
                    (function() {
                        const datePickers = document.querySelectorAll('div[data-test="day-picker"]');
                        for (let picker of datePickers) {
                            picker.style.display = 'block';
                            picker.style.visibility = 'visible';
                            picker.style.opacity = '1';
                            picker.style.pointerEvents = 'auto';
                            
                            // Try to click it
                            picker.click();
                            return true;
                        }
                        return false;
                    })();
                """)
                
                if date_clicked:
                    logger.info("Successfully clicked date picker")
                else:
                    logger.warning("Could not click date picker")
                
                await page.wait_for_timeout(1000)
                
                # Step 3: Select time using JavaScript
                logger.info(f"Selecting time: {time_preference}")
                
                # Convert time preference to 12-hour format for OpenTable
                time_parts = time_preference.split(':')
                hour = int(time_parts[0])
                minute = int(time_parts[1]) if len(time_parts) > 1 else 0
                
                if hour == 0:
                    time_12h = f"12:{minute:02d} AM"
                elif hour < 12:
                    time_12h = f"{hour}:{minute:02d} AM"
                elif hour == 12:
                    time_12h = f"12:{minute:02d} PM"
                else:
                    time_12h = f"{hour-12}:{minute:02d} PM"
                
                # Use JavaScript to select time
                time_selected = await page.evaluate(f"""
                    (function() {{
                        const timePickers = document.querySelectorAll('select[data-test="time-picker"]');
                        for (let picker of timePickers) {{
                            picker.style.display = 'block';
                            picker.style.visibility = 'visible';
                            picker.style.opacity = '1';
                            picker.style.position = 'static';
                            picker.style.zIndex = '9999';
                            
                            // Try to find and select the time option
                            const options = picker.querySelectorAll('option');
                            for (let option of options) {{
                                if (option.textContent.includes('{time_12h}')) {{
                                    picker.value = option.value;
                                    picker.dispatchEvent(new Event('change', {{ bubbles: true }}));
                                    return true;
                                }}
                            }}
                        }}
                        return false;
                    }})();
                """)
                
                if time_selected:
                    logger.info(f"Successfully selected time: {time_12h}")
                else:
                    logger.warning(f"Could not select time: {time_12h}")
                
                await page.wait_for_timeout(2000)
                
                # Step 4: Look for available time slots using exact selectors
                logger.info("Looking for available time slots...")
                await page.wait_for_timeout(3000)
                
                available_times = []
                
                # Method 1: Look for time slot buttons using exact data-test selectors
                time_slot_buttons = await page.query_selector_all('div[data-test^="time-slot-"]')
                for button in time_slot_buttons:
                    try:
                        text = await button.inner_text()
                        if text and (':' in text or 'AM' in text or 'PM' in text):
                            available_times.append(text.strip())
                    except:
                        continue
                
                # Method 2: Look for buttons with role="button" in time slot lists
                if not available_times:
                    time_slot_containers = await page.query_selector_all('ul[data-test="time-slots"]')
                    for container in time_slot_containers:
                        buttons = await container.query_selector_all('div[role="button"]')
                        for button in buttons:
                            try:
                                text = await button.inner_text()
                                if text and (':' in text or 'AM' in text or 'PM' in text):
                                    available_times.append(text.strip())
                            except:
                                continue
                
                # Method 3: Fallback - look for any buttons with time-like text
                if not available_times:
                    all_buttons = await page.query_selector_all('button, div[role="button"]')
                    for button in all_buttons:
                        try:
                            text = await button.inner_text()
                            if text and (':' in text or 'AM' in text or 'PM' in text):
                                # Filter out non-time text
                                if len(text) < 20 and not any(word in text.lower() for word in ['menu', 'dish', 'food', 'review', 'rating']):
                                    available_times.append(text.strip())
                        except:
                            continue
                
                # Remove duplicates
                available_times = list(set(available_times))
                
                logger.info(f"Found {len(available_times)} available time slots")
                
                return {
                    "status": "success",
                    "date": date,
                    "party_size": party_size,
                    "available_times": available_times,
                    "url": page.url
                }
                
            except Exception as e:
                logger.error(f"Error checking availability: {e}")
                return {
                    "status": "error",
                    "error": str(e),
                    "date": date,
                    "party_size": party_size
                }
            finally:
                await browser.close()
    
    async def make_reservation(
        self,
        date: str,
        time: str,
        party_size: int,
        customer_info: Dict
    ) -> Dict:
        """
        Attempt to make a reservation by clicking on a time slot
        
        Args:
            date: Date in format YYYY-MM-DD
            time: Selected time slot (e.g., "5:00 PM")
            party_size: Number of people
            customer_info: Dictionary with customer details
            
        Returns:
            Status of the reservation attempt
        """
        async with async_playwright() as p:
            # Use same stealth settings as check_availability
            browser = await p.chromium.launch(
                headless=False,  # Show browser for user completion
                args=[
                    '--no-sandbox',
                    '--disable-dev-shm-usage',
                    '--disable-blink-features=AutomationControlled',
                    '--disable-web-security',
                    '--disable-features=VizDisplayCompositor',
                    '--disable-extensions',
                    '--no-first-run',
                    '--disable-default-apps'
                ]
            )
            context = await browser.new_context(
                user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                viewport={'width': 1920, 'height': 1080},
                locale='en-US',
                timezone_id='America/Los_Angeles'
            )
            
            # Add stealth scripts
            await context.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined,
                });
                
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5],
                });
                
                window.chrome = {
                    runtime: {},
                };
            """)
            
            page = await context.new_page()
            
            try:
                logger.info(f"Loading restaurant page for reservation: {self.restaurant_url}")
                await page.goto(self.restaurant_url, wait_until='domcontentloaded')
                await page.wait_for_timeout(3000)
                
                # Scroll to reservation widget
                await page.evaluate("window.scrollTo(0, 800)")
                await page.wait_for_timeout(2000)
                
                # Set up the reservation parameters
                logger.info(f"Setting up reservation for {party_size} people on {date} at {time}")
                
                # Select party size
                await page.select_option('select[data-test="party-size-picker"]', value=str(party_size))
                await page.wait_for_timeout(1000)
                
                # Select date
                await page.click('div[data-test="day-picker"]')
                await page.wait_for_timeout(1000)
                
                # Select time
                await page.select_option('select[data-test="time-picker"]', label=time)
                await page.wait_for_timeout(2000)
                
                # Look for and click the specific time slot using exact selectors
                logger.info(f"Looking for time slot: {time}")
                time_clicked = False
                
                # Try different selectors for the time slot
                time_selectors = [
                    f'div[data-test^="time-slot-"]:has-text("{time}")',
                    f'div[role="button"]:has-text("{time}")',
                    f'button:has-text("{time}")',
                    f'div:has-text("{time}")'
                ]
                
                for selector in time_selectors:
                    try:
                        await page.click(selector, timeout=5000)
                        logger.info(f"Successfully clicked time slot: {time}")
                        time_clicked = True
                        break
                    except:
                        continue
                
                if not time_clicked:
                    logger.warning(f"Could not automatically click time slot: {time}")
                    logger.info("Please manually select the time slot in the browser")
                
                # Wait for the reservation form to load
                await page.wait_for_timeout(3000)
                
                # Try to fill in customer information if form is available
                if customer_info:
                    logger.info("Attempting to fill customer information...")
                    
                    field_mappings = {
                        'firstName': customer_info.get('first_name', ''),
                        'lastName': customer_info.get('last_name', ''),
                        'email': customer_info.get('email', ''),
                        'phoneNumber': customer_info.get('phone', ''),
                        'phone': customer_info.get('phone', '')
                    }
                    
                    for field_name, value in field_mappings.items():
                        if value:
                            try:
                                await page.fill(f'input[name="{field_name}"]', value)
                                logger.info(f"Filled {field_name}")
                            except:
                                try:
                                    await page.fill(f'input[placeholder*="{field_name.lower()}"]', value)
                                except:
                                    pass
                
                # Keep browser open for user to complete
                logger.info("Reservation form opened. Please complete the booking manually.")
                logger.info("Browser will stay open for 60 seconds...")
                await page.wait_for_timeout(60000)
                
                return {
                    "status": "form_opened",
                    "message": "Reservation form opened. Please complete the booking manually.",
                    "url": page.url,
                    "time_selected": time_clicked
                }
                
            except Exception as e:
                logger.error(f"Error making reservation: {e}")
                return {
                    "status": "error",
                    "error": str(e)
                }
            finally:
                await browser.close()
    
    async def generate_booking_link(
        self,
        date: str,
        time: str,
        party_size: int
    ) -> str:
        """
        Generate a direct booking link with parameters
        
        Args:
            date: Date in format YYYY-MM-DD
            time: Time in format like "5:00 PM" or "17:00"
            party_size: Number of people
            
        Returns:
            Direct booking URL
        """
        # Handle different time formats
        if 'PM' in time or 'AM' in time:
            # Time is in 12-hour format like "5:00 PM"
            time_parts = time.replace(' PM', '').replace(' AM', '').split(':')
            hour = int(time_parts[0])
            minute = int(time_parts[1]) if len(time_parts) > 1 else 0
            
            # Convert to 24-hour format for URL
            if 'PM' in time and hour != 12:
                hour += 12
            elif 'AM' in time and hour == 12:
                hour = 0
        else:
            # Time is in 24-hour format like "17:00"
            time_parts = time.split(':')
            hour = int(time_parts[0])
            minute = int(time_parts[1]) if len(time_parts) > 1 else 0
        
        # Convert to OpenTable time format
        opentable_time = f"{hour:02d}{minute:02d}"
        
        return f"{self.restaurant_url}?date={date}&time={opentable_time}&partySize={party_size}"


# Function tools for Papi integration
class OpenTableTools:
    """
    Function tools that can be called by your Papi voice agent
    """
    
    def __init__(self, restaurant_config: Dict):
        """
        Initialize with restaurant configuration
        
        Args:
            restaurant_config: Dictionary with restaurant details
                - opentable_url: Direct OpenTable URL for the restaurant
                - restaurant_name: Name of the restaurant
        """
        self.bot = OpenTableBot(
            restaurant_url=restaurant_config['opentable_url'],
            headless=True
        )
        self.restaurant_name = restaurant_config.get('restaurant_name', 'Restaurant')
    
    async def check_availability_tool(self, params: Dict) -> Dict:
        """
        Tool: Check available reservation times
        
        Expected params:
            - date: YYYY-MM-DD format
            - party_size: Number of guests
            - time_preference: Optional preferred time (HH:MM)
        """
        date = params.get('date')
        party_size = params.get('party_size', 2)
        time_preference = params.get('time_preference', '19:00')
        
        result = await self.bot.check_availability(
            date=date,
            party_size=party_size,
            time_preference=time_preference
        )
        
        if result['status'] == 'success':
            if result['available_times']:
                return {
                    "success": True,
                    "message": f"Available times for {party_size} people on {date}",
                    "times": result['available_times'],
                    "booking_url": result['url']
                }
            else:
                return {
                    "success": False,
                    "message": f"No availability for {party_size} people on {date}",
                    "times": []
                }
        else:
            return {
                "success": False,
                "error": result.get('error', 'Unknown error'),
                "message": "Could not check availability"
            }
    
    async def create_booking_link_tool(self, params: Dict) -> Dict:
        """
        Tool: Create a pre-filled booking link
        
        Expected params:
            - date: YYYY-MM-DD format
            - time: Selected time
            - party_size: Number of guests
        """
        booking_url = await self.bot.generate_booking_link(
            date=params.get('date'),
            time=params.get('time'),
            party_size=params.get('party_size', 2)
        )
        
        return {
            "success": True,
            "booking_url": booking_url,
            "message": f"Booking link created for {self.restaurant_name}",
            "instructions": "Customer can complete reservation at this link"
        }


# Example usage
async def main():
    # Configure for Locanda Sorrento
    restaurant_config = {
        'opentable_url': 'https://www.opentable.com/r/locanda-sorrento-campbell',
        'restaurant_name': 'Locanda Sorrento'
    }
    
    # Initialize tools for your voice agent
    tools = OpenTableTools(restaurant_config)
    
    # Example: Check availability
    availability = await tools.check_availability_tool({
        'date': '2025-10-28',  # Use the date from your screenshot
        'party_size': 4,
        'time_preference': '17:00'  # 5:00 PM
    })
    print(json.dumps(availability, indent=2))
    
    # Example: Create booking link
    if availability.get('success') and availability.get('times'):
        selected_time = availability['times'][0]  # Select first available
        booking_link = await tools.create_booking_link_tool({
            'date': '2025-10-28',
            'time': selected_time,
            'party_size': 4
        })
        print(json.dumps(booking_link, indent=2))


if __name__ == "__main__":
    asyncio.run(main())