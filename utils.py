import time
import random
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from fake_useragent import UserAgent

def get_webdriver():
    """
    Initialize and return a Chrome webdriver with appropriate options
    """
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    
    # Use random user agent
    ua = UserAgent()
    user_agent = ua.random
    chrome_options.add_argument(f'user-agent={user_agent}')
    
    # Initialize webdriver
    try:
        driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=chrome_options
        )
        return driver
    except Exception as e:
        print(f"Error initializing webdriver: {e}")
        # Fallback to direct path for Docker environment
        try:
            driver = webdriver.Chrome(
                service=Service('/usr/local/bin/chromedriver'),
                options=chrome_options
            )
            return driver
        except Exception as e:
            print(f"Error initializing webdriver with direct path: {e}")
            return None

def random_sleep(min_seconds=1, max_seconds=3):
    """
    Sleep for a random amount of time to avoid detection
    """
    time_to_sleep = random.uniform(min_seconds, max_seconds)
    time.sleep(time_to_sleep)

def parse_date(date_str):
    """
    Parse date string into datetime object
    Handles various date formats from different platforms
    """
    try:
        # Try common formats
        formats = [
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d',
            '%Y/%m/%d %H:%M:%S',
            '%Y/%m/%d',
            '%Y年%m月%d日 %H:%M',
            '%Y年%m月%d日',
            '%m-%d %H:%M'
        ]
        
        for fmt in formats:
            try:
                dt = datetime.strptime(date_str, fmt)
                # Handle partial dates (missing year)
                if fmt == '%m-%d %H:%M':
                    current_year = datetime.now().year
                    dt = dt.replace(year=current_year)
                return dt
            except ValueError:
                continue
        
        # Handle relative time descriptions
        if '分钟前' in date_str:
            minutes = int(date_str.replace('分钟前', '').strip())
            return datetime.now().replace(microsecond=0) - timedelta(minutes=minutes)
        elif '小时前' in date_str:
            hours = int(date_str.replace('小时前', '').strip())
            return datetime.now().replace(microsecond=0) - timedelta(hours=hours)
        elif '天前' in date_str:
            days = int(date_str.replace('天前', '').strip())
            return datetime.now().replace(microsecond=0) - timedelta(days=days)
        
        # Default to current time if parsing fails
        return datetime.now().replace(microsecond=0)
    except Exception as e:
        print(f"Error parsing date: {e}")
        return datetime.now().replace(microsecond=0) 