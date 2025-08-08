import csv
import itertools
import pandas as pd
import os

def parse_keyword_file(file_path):
    """
    Parse the keyword file and extract categories and keywords
    """
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return None
    
    try:
        # Read the file content
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        # Initialize variables
        categories = {}
        current_category = None
        current_dimension = None
        
        # Parse the lines
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if this is a dimension line
            if line and not line.startswith('\t') and '维度' not in line and '分类' not in line:
                current_dimension = line
                continue
                
            # Check if this is a category line
            if line.startswith('\t') and '分类' not in line and '\t\t' not in line:
                parts = line.strip().split('\t')
                if len(parts) >= 2:
                    current_category = parts[0]
                    if current_dimension not in categories:
                        categories[current_dimension] = {}
                    categories[current_dimension][current_category] = []
                continue
                
            # Check if this is a keyword line
            if line.startswith('\t\t'):
                parts = line.strip().split('\t')
                if len(parts) >= 3 and current_dimension and current_category:
                    code = parts[0]
                    keyword = parts[1]
                    categories[current_dimension][current_category].append({
                        'code': code,
                        'keyword': keyword,
                        'description': parts[2] if len(parts) > 2 else ''
                    })
        
        return categories
    except Exception as e:
        print(f"Error parsing keyword file: {e}")
        return None

def generate_keywords(file_path='关键词.txt'):
    """
    Generate keyword combinations from the parsed categories
    """
    categories = parse_keyword_file(file_path)
    if not categories:
        return []
    
    # Extract keywords by dimension
    person_keywords = []
    time_keywords = []
    space_keywords = []
    event_keywords = []
    emotion_keywords = []
    
    # Process People dimension
    if '人' in categories:
        for category in categories['人'].values():
            for item in category:
                person_keywords.append({
                    'dimension': 'Person',
                    'code': item['code'],
                    'keyword': item['keyword'],
                    'description': item['description']
                })
    
    # Process Time dimension
    if '时间' in categories:
        for category in categories['时间'].values():
            for item in category:
                time_keywords.append({
                    'dimension': 'Time',
                    'code': item['code'],
                    'keyword': item['keyword'],
                    'description': item['description']
                })
    
    # Process Space dimension
    if '空间' in categories:
        for category in categories['空间'].values():
            for item in category:
                space_keywords.append({
                    'dimension': 'Space',
                    'code': item['code'],
                    'keyword': item['keyword'],
                    'description': item['description']
                })
    
    # Process Event dimension
    if '事件' in categories:
        for category in categories['事件'].values():
            for item in category:
                event_keywords.append({
                    'dimension': 'Event',
                    'code': item['code'],
                    'keyword': item['keyword'],
                    'description': item['description']
                })
    
    # Process Emotion keywords
    for line in range(92, 100):  # Based on the file structure
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                if line < len(lines):
                    parts = lines[line].strip().split('\t')
                    if len(parts) >= 3:
                        emotion_keywords.append({
                            'dimension': 'Emotion',
                            'code': parts[1] if len(parts) > 1 else '',
                            'keyword': parts[2] if len(parts) > 2 else '',
                            'description': parts[3] if len(parts) > 3 else ''
                        })
        except Exception as e:
            print(f"Error processing emotion keywords: {e}")
    
    # Generate combinations
    keyword_combinations = []
    
    # Generate all combinations of dimensions
    dimensions = [
        (person_keywords, 'Person'),
        (time_keywords, 'Time'),
        (space_keywords, 'Space'),
        (event_keywords, 'Event'),
        (emotion_keywords, 'Emotion')
    ]
    
    # Generate 2-dimension combinations
    for (dim1_keywords, dim1_name), (dim2_keywords, dim2_name) in itertools.combinations(dimensions, 2):
        for kw1 in dim1_keywords:
            for kw2 in dim2_keywords:
                if kw1['keyword'] and kw2['keyword']:
                    keyword_combinations.append({
                        'dimensions': f"{dim1_name}+{dim2_name}",
                        'search_term': f"{kw1['keyword']} {kw2['keyword']}",
                        'codes': f"{kw1['code']}+{kw2['code']}",
                        'person_tag': kw1['keyword'] if dim1_name == 'Person' else (kw2['keyword'] if dim2_name == 'Person' else ''),
                        'time_tag': kw1['keyword'] if dim1_name == 'Time' else (kw2['keyword'] if dim2_name == 'Time' else ''),
                        'space_tag': kw1['keyword'] if dim1_name == 'Space' else (kw2['keyword'] if dim2_name == 'Space' else ''),
                        'event_tag': kw1['keyword'] if dim1_name == 'Event' else (kw2['keyword'] if dim2_name == 'Event' else ''),
                        'emotion_tag': kw1['keyword'] if dim1_name == 'Emotion' else (kw2['keyword'] if dim2_name == 'Emotion' else '')
                    })
    
    # Save to CSV
    df = pd.DataFrame(keyword_combinations)
    df.to_csv('keywords.csv', index=False, encoding='utf-8-sig')
    
    print(f"Generated {len(keyword_combinations)} keyword combinations and saved to keywords.csv")
    return keyword_combinations

if __name__ == "__main__":
    generate_keywords() 