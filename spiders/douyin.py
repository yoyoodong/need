import time
import json
import random
from datetime import datetime
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from utils import get_webdriver, random_sleep, parse_date
from db import save_raw_note
from config import SCRAPING_CONFIG

class DouyinSpider:
    def __init__(self):
        self.driver = get_webdriver()
        self.base_url = "https://www.douyin.com"
        self.search_url = "https://www.douyin.com/search/{}"
        self.platform = "douyin"
        
    def __del__(self):
        if self.driver:
            self.driver.quit()
    
    def search(self, keyword):
        """
        Search for videos/notes with the given keyword
        """
        if not self.driver:
            print("WebDriver not initialized")
            return []
        
        results = []
        url = self.search_url.format(keyword)
        
        try:
            print(f"Searching for '{keyword}' on Douyin...")
            self.driver.get(url)
            
            # Wait for the search results to load
            WebDriverWait(self.driver, SCRAPING_CONFIG['timeout_seconds']).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".search-result-container"))
            )
            
            # Handle any login popup if it appears
            try:
                close_button = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, ".login-guide-close"))
                )
                close_button.click()
            except:
                pass
            
            # Scroll to load more results
            for _ in range(SCRAPING_CONFIG['max_pages']):
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                random_sleep(2, 4)
            
            # Extract video cards
            video_cards = self.driver.find_elements(By.CSS_SELECTOR, ".video-card")
            
            for card in video_cards:
                try:
                    # Extract video information
                    title_elem = card.find_element(By.CSS_SELECTOR, ".title")
                    title = title_elem.text if title_elem else ""
                    
                    link_elem = card.find_element(By.CSS_SELECTOR, "a")
                    link = link_elem.get_attribute("href") if link_elem else ""
                    
                    description_elem = card.find_element(By.CSS_SELECTOR, ".desc")
                    description = description_elem.text if description_elem else ""
                    
                    # Try to get publish time
                    try:
                        time_elem = card.find_element(By.CSS_SELECTOR, ".time")
                        publish_time = parse_date(time_elem.text)
                    except NoSuchElementException:
                        publish_time = datetime.now()
                    
                    # Save to database
                    note_id = save_raw_note(
                        platform=self.platform,
                        url=link,
                        title=title,
                        body=description,
                        publish_time=publish_time,
                        search_keyword=keyword
                    )
                    
                    if note_id:
                        results.append({
                            'id': note_id,
                            'platform': self.platform,
                            'url': link,
                            'title': title,
                            'body': description,
                            'publish_time': publish_time,
                            'search_keyword': keyword
                        })
                except Exception as e:
                    print(f"Error extracting video information: {e}")
                    continue
            
            print(f"Found {len(results)} videos for keyword '{keyword}'")
            return results
        
        except Exception as e:
            print(f"Error searching for '{keyword}' on Douyin: {e}")
            return []
    
    def get_video_details(self, url):
        """
        Get detailed information for a specific video
        """
        if not self.driver:
            print("WebDriver not initialized")
            return None
        
        try:
            self.driver.get(url)
            
            # Wait for the video content to load
            WebDriverWait(self.driver, SCRAPING_CONFIG['timeout_seconds']).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".video-info"))
            )
            
            # Extract video details
            title_elem = self.driver.find_element(By.CSS_SELECTOR, ".title")
            title = title_elem.text if title_elem else ""
            
            content_elem = self.driver.find_element(By.CSS_SELECTOR, ".desc")
            content = content_elem.text if content_elem else ""
            
            # Try to get publish time
            try:
                time_elem = self.driver.find_element(By.CSS_SELECTOR, ".publish-time")
                publish_time = parse_date(time_elem.text)
            except NoSuchElementException:
                publish_time = datetime.now()
            
            # Try to get comments
            comments = []
            try:
                comment_elements = self.driver.find_elements(By.CSS_SELECTOR, ".comment-item")
                for comment_elem in comment_elements[:10]:  # Get first 10 comments
                    comment_text = comment_elem.find_element(By.CSS_SELECTOR, ".comment-text").text
                    comments.append(comment_text)
            except:
                pass
            
            return {
                'title': title,
                'body': content,
                'publish_time': publish_time,
                'comments': comments
            }
        
        except Exception as e:
            print(f"Error getting video details for '{url}': {e}")
            return None 