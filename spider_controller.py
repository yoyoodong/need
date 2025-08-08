import os
import csv
import time
import pandas as pd
from concurrent.futures import ThreadPoolExecutor, as_completed

from spiders.xhs import XHSSpider
from spiders.douyin import DouyinSpider
from spiders.zhihu import ZhihuSpider
from keyword_generator import generate_keywords
from config import SCRAPING_CONFIG, KEYWORD_FILE, DEFAULT_LLM_MODEL
from need_judge import judge_need
from db import save_need_note

class SpiderController:
    def __init__(self):
        self.platforms = {
            'xiaohongshu': XHSSpider,
            'douyin': DouyinSpider,
            'zhihu': ZhihuSpider
        }
        
    def run_spider(self, platform_name, keyword):
        """
        Run a specific spider for a given keyword
        """
        if platform_name not in self.platforms:
            print(f"Platform {platform_name} not supported")
            return []
        
        spider_class = self.platforms[platform_name]
        spider = spider_class()
        results = spider.search(keyword)
        return results
    
    def run_all_spiders(self, keyword):
        """
        Run all spiders for a given keyword
        """
        results = []
        for platform_name in self.platforms:
            platform_results = self.run_spider(platform_name, keyword)
            results.extend(platform_results)
        return results
    
    def process_keywords(self, keywords_list=None, max_workers=3):
        """
        Process all keywords using multiple threads
        """
        if not keywords_list:
            # Generate keywords if not provided
            if os.path.exists(KEYWORD_FILE):
                try:
                    df = pd.read_csv(KEYWORD_FILE)
                    keywords_list = df.to_dict('records')
                except Exception as e:
                    print(f"Error reading keywords file: {e}")
                    keywords_list = generate_keywords()
            else:
                keywords_list = generate_keywords()
        
        if not keywords_list:
            print("No keywords to process")
            return []
        
        all_results = []
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_keyword = {
                executor.submit(self.run_all_spiders, keyword_item['search_term']): keyword_item
                for keyword_item in keywords_list
            }
            
            for future in as_completed(future_to_keyword):
                keyword_item = future_to_keyword[future]
                try:
                    results = future.result()
                    all_results.extend(results)
                    print(f"Completed search for '{keyword_item['search_term']}', found {len(results)} results")
                except Exception as e:
                    print(f"Error processing keyword '{keyword_item['search_term']}': {e}")
        
        return all_results
    
    def process_and_judge(self, keywords_list=None, max_workers=3, model=None):
        """
        Process all keywords and judge if they are needs
        
        Args:
            keywords_list: 关键词列表，如果为None则自动生成
            max_workers: 最大线程数
            model: 使用的LLM模型名称，如果为None则使用默认模型
        """
        # 如果没有指定模型，使用默认模型
        if model is None:
            model = DEFAULT_LLM_MODEL
            
        print(f"Using LLM model: {model}")
        results = self.process_keywords(keywords_list, max_workers)
        
        need_results = []
        for result in results:
            need_info = judge_need(
                result['title'], 
                result['body'], 
                result['search_keyword'],
                model=model
            )
            
            if need_info and need_info['is_need']:
                # 保存到数据库
                need_id = save_need_note(
                    raw_note_id=result['id'],
                    platform=result['platform'],
                    url=result['url'],
                    title=result['title'],
                    body=result['body'],
                    publish_time=result['publish_time'],
                    search_keyword=result['search_keyword'],
                    need_type=need_info['need_type'],
                    person_tag=need_info['person_tag'],
                    time_tag=need_info['time_tag'],
                    space_tag=need_info['space_tag'],
                    event_tag=need_info['event_tag'],
                    emotion_tag=need_info['emotion_tag']
                )
                
                if need_id:
                    need_results.append({
                        'id': need_id,
                        'raw_note_id': result['id'],
                        'platform': result['platform'],
                        'url': result['url'],
                        'title': result['title'],
                        'body': result['body'],
                        'publish_time': result['publish_time'],
                        'search_keyword': result['search_keyword'],
                        'need_type': need_info['need_type'],
                        'person_tag': need_info['person_tag'],
                        'time_tag': need_info['time_tag'],
                        'space_tag': need_info['space_tag'],
                        'event_tag': need_info['event_tag'],
                        'emotion_tag': need_info['emotion_tag']
                    })
        
        return need_results

if __name__ == "__main__":
    controller = SpiderController()
    results = controller.process_and_judge()
    print(f"Found {len(results)} need signals") 