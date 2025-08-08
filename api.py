import os
from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
import pandas as pd

from db import get_all_need_notes, get_raw_notes
from spider_controller import SpiderController
from need_judge import get_available_models
from config import DEFAULT_LLM_MODEL

app = Flask(__name__, static_folder='frontend', static_url_path='')
CORS(app)  # 启用CORS支持跨域请求

@app.route('/')
def index():
    """首页路由，返回启动页面"""
    return app.send_static_file('start.html')

@app.route('/index')
def need_page():
    """需求信号页面"""
    return app.send_static_file('index.html')

@app.route('/search')
def search_page():
    """原始素材搜索页面"""
    return app.send_static_file('search.html')

@app.route('/api/needs')
def get_needs():
    """获取所有需求数据的API接口"""
    try:
        # 获取分页参数
        page = request.args.get('page', default=1, type=int)
        page_size = request.args.get('page_size', default=50, type=int)
        
        # 获取搜索参数
        search = request.args.get('search', default='', type=str)
        
        # 从数据库获取需求数据
        needs = get_all_need_notes()
        
        # 如果有搜索条件，进行过滤
        if search:
            search = search.lower()
            filtered_needs = []
            for need in needs:
                if (search in str(need.get('title', '')).lower() or 
                    search in str(need.get('body', '')).lower() or
                    search in str(need.get('search_keyword', '')).lower() or
                    search in str(need.get('need_type', '')).lower() or
                    search in str(need.get('person_tag', '')).lower() or
                    search in str(need.get('time_tag', '')).lower() or
                    search in str(need.get('space_tag', '')).lower() or
                    search in str(need.get('event_tag', '')).lower() or
                    search in str(need.get('emotion_tag', '')).lower()):
                    filtered_needs.append(need)
            needs = filtered_needs
        
        # 计算总页数
        total_pages = (len(needs) + page_size - 1) // page_size
        
        # 分页
        start_idx = (page - 1) * page_size
        end_idx = min(start_idx + page_size, len(needs))
        paginated_needs = needs[start_idx:end_idx]
        
        # 格式化数据
        formatted_needs = []
        for need in paginated_needs:
            formatted_needs.append({
                'id': need['id'],
                'search_keyword': need['search_keyword'],
                'need_type': need['need_type'],
                'platform': need['platform'],
                'url': need['url'],
                'content': need.get('body', '')[:200] + ('...' if len(need.get('body', '')) > 200 else ''),
                'person_tag': need['person_tag'],
                'time_tag': need['time_tag'],
                'space_tag': need['space_tag'],
                'event_tag': need['event_tag'],
                'emotion_tag': need['emotion_tag'],
                'publish_time': need['publish_time'].strftime('%Y-%m-%d %H:%M:%S') if need.get('publish_time') else ''
            })
        
        return jsonify({
            'data': formatted_needs,
            'page': page,
            'page_size': page_size,
            'total': len(needs),
            'total_pages': total_pages
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/raw_materials')
def get_raw_materials():
    """获取原始素材的API接口"""
    try:
        # 获取查询参数
        keyword = request.args.get('keyword', default='', type=str)
        platform = request.args.get('platform', default='', type=str)
        limit = request.args.get('limit', default=20, type=int)
        sort = request.args.get('sort', default='newest', type=str)
        
        # 从数据库获取原始数据
        raw_notes = get_raw_notes(keyword=keyword, platform=platform, limit=limit)
        
        # 根据排序方式排序
        if sort == 'newest':
            raw_notes.sort(key=lambda x: x.get('publish_time', ''), reverse=True)
        elif sort == 'oldest':
            raw_notes.sort(key=lambda x: x.get('publish_time', ''))
        
        # 格式化数据
        formatted_notes = []
        for note in raw_notes:
            formatted_notes.append({
                'id': note['id'],
                'search_keyword': note['search_keyword'],
                'platform': note['platform'],
                'url': note['url'],
                'title': note.get('title', ''),
                'content': note.get('body', '')[:200] + ('...' if len(note.get('body', '')) > 200 else ''),
                'publish_time': note['publish_time'].strftime('%Y-%m-%d %H:%M:%S') if note.get('publish_time') else ''
            })
        
        return jsonify({
            'data': formatted_notes,
            'total': len(formatted_notes)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/models')
def get_models():
    """获取可用模型列表的API接口"""
    models = get_available_models()
    return jsonify({
        'models': [{'id': k, 'name': k, 'description': v} for k, v in models.items()],
        'default_model': DEFAULT_LLM_MODEL
    })

@app.route('/api/crawl', methods=['POST'])
def start_crawl():
    """启动爬虫的API接口"""
    try:
        data = request.json
        keywords = data.get('keywords', [])
        model = data.get('model', DEFAULT_LLM_MODEL)
        max_workers = data.get('max_workers', 3)
        
        # 如果没有提供关键词，则使用默认生成的关键词
        if not keywords:
            controller = SpiderController()
            results = controller.process_and_judge(model=model, max_workers=max_workers)
            return jsonify({
                'success': True,
                'message': f'爬虫任务已启动，共处理了{len(results)}条需求信号'
            })
        else:
            # 将提供的关键词转换为适当的格式
            keywords_list = []
            for kw in keywords:
                keywords_list.append({
                    'search_term': kw,
                    'dimensions': 'custom',
                    'codes': 'custom'
                })
            
            controller = SpiderController()
            results = controller.process_and_judge(keywords_list=keywords_list, model=model, max_workers=max_workers)
            return jsonify({
                'success': True,
                'message': f'爬虫任务已启动，共处理了{len(results)}条需求信号'
            })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/export', methods=['GET'])
def export_data():
    """导出数据为CSV的API接口"""
    try:
        needs = get_all_need_notes()
        
        # 转换为DataFrame
        df = pd.DataFrame(needs)
        
        # 创建导出目录
        os.makedirs('exports', exist_ok=True)
        
        # 导出为CSV
        export_path = 'exports/needs_export.csv'
        df.to_csv(export_path, index=False, encoding='utf-8-sig')
        
        return jsonify({
            'success': True,
            'message': f'数据已导出到 {export_path}',
            'path': export_path
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True) 