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

class ZhihuSpider:
    def __init__(self):
        self.driver = get_webdriver()
        self.base_url = "https://www.zhihu.com"
        self.search_url = "https://www.zhihu.com/search?type=content&q={}"
        self.platform = "zhihu"
        
    def __del__(self):
        if self.driver:
            self.driver.quit()
    
    def search(self, keyword):
        """
        Search for questions/answers with the given keyword
        """
        if not self.driver:
            print("WebDriver not initialized")
            return []
        
        results = []
        url = self.search_url.format(keyword)
        
        try:
            print(f"Searching for '{keyword}' on Zhihu...")
            self.driver.get(url)
            
            # Wait for the search results to load
            WebDriverWait(self.driver, SCRAPING_CONFIG['timeout_seconds']).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".SearchResult-Card"))
            )
            
            # Handle any login popup if it appears
            try:
                close_button = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, ".Modal-closeButton"))
                )
                close_button.click()
            except:
                pass
            
            # Scroll to load more results
            for _ in range(SCRAPING_CONFIG['max_pages']):
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                random_sleep(2, 4)
            
            # Extract search result cards
            result_cards = self.driver.find_elements(By.CSS_SELECTOR, ".SearchResult-Card")
            
            for card in result_cards:
                try:
                    # Extract card information
                    title_elem = card.find_element(By.CSS_SELECTOR, ".ContentItem-title")
                    title = title_elem.text if title_elem else ""
                    
                    link_elem = card.find_element(By.CSS_SELECTOR, ".ContentItem-title a")
                    link = link_elem.get_attribute("href") if link_elem else ""
                    
                    # Try to get content
                    try:
                        content_elem = card.find_element(By.CSS_SELECTOR, ".RichContent-inner")
                        content = content_elem.text if content_elem else ""
                    except NoSuchElementException:
                        content = ""
                    
                    # Try to get publish time
                    try:
                        time_elem = card.find_element(By.CSS_SELECTOR, ".ContentItem-time")
                        publish_time = parse_date(time_elem.text)
                    except NoSuchElementException:
                        publish_time = datetime.now()
                    
                    # Save to database
                    note_id = save_raw_note(
                        platform=self.platform,
                        url=link,
                        title=title,
                        body=content,
                        publish_time=publish_time,
                        search_keyword=keyword
                    )
                    
                    if note_id:
                        results.append({
                            'id': note_id,
                            'platform': self.platform,
                            'url': link,
                            'title': title,
                            'body': content,
                            'publish_time': publish_time,
                            'search_keyword': keyword
                        })
                except Exception as e:
                    print(f"Error extracting card information: {e}")
                    continue
            
            print(f"Found {len(results)} results for keyword '{keyword}'")
            return results
        
        except Exception as e:
            print(f"Error searching for '{keyword}' on Zhihu: {e}")
            return []
    
    def get_answer_details(self, url):
        """
        Get detailed information for a specific answer
        """
        if not self.driver:
            print("WebDriver not initialized")
            return None
        
        try:
            self.driver.get(url)
            
            # Wait for the content to load
            WebDriverWait(self.driver, SCRAPING_CONFIG['timeout_seconds']).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".QuestionHeader-title"))
            )
            
            # Extract question title
            title_elem = self.driver.find_element(By.CSS_SELECTOR, ".QuestionHeader-title")
            title = title_elem.text if title_elem else ""
            
            # Extract answer content
            content_elem = self.driver.find_element(By.CSS_SELECTOR, ".RichContent-inner")
            content = content_elem.text if content_elem else ""
            
            # Try to get publish time
            try:
                time_elem = self.driver.find_element(By.CSS_SELECTOR, ".ContentItem-time")
                publish_time = parse_date(time_elem.text)
            except NoSuchElementException:
                publish_time = datetime.now()
            
            # Try to get comments
            comments = []
            try:
                # Click to expand comments if available
                try:
                    comment_button = self.driver.find_element(By.CSS_SELECTOR, ".Button.Button--plain.ContentItem-action.Button--withIcon.Button--withLabel")
                    if "评论" in comment_button.text:
                        comment_button.click()
                        random_sleep(1, 2)
                except:
                    pass
                
                comment_elements = self.driver.find_elements(By.CSS_SELECTOR, ".CommentItem")
                for comment_elem in comment_elements[:10]:  # Get first 10 comments
                    comment_text = comment_elem.find_element(By.CSS_SELECTOR, ".CommentContent").text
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
            print(f"Error getting answer details for '{url}': {e}")
            return None 