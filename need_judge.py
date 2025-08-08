import os
import json
import openai
from config import OPENAI_API_KEY
from db import save_need_note

# Set OpenAI API key
openai.api_key = OPENAI_API_KEY

# 默认使用的模型
DEFAULT_MODEL = "gpt-4-turbo"

def judge_need_v1(title, content, search_keyword, model=DEFAULT_MODEL):
    """
    使用旧版OpenAI客户端API判断内容是否包含需求信号
    
    Args:
        title (str): 笔记标题
        content (str): 笔记内容
        search_keyword (str): 搜索关键词
        model (str): 使用的模型名称
    
    Returns:
        dict: 包含需求信息的字典或None（如出错）
    """
    if not OPENAI_API_KEY:
        print("OpenAI API key not set")
        return None
    
    # 合并标题和内容
    full_text = f"标题: {title}\n\n内容: {content}"
    
    # 如果太长则截断
    if len(full_text) > 4000:
        full_text = full_text[:4000] + "..."
    
    # 准备提示词
    prompt = f"""
    请分析以下社交媒体内容，判断其是否包含用户需求信号。搜索关键词为：{search_keyword}

    {full_text}

    请按照以下JSON格式回答：
    {{
        "is_need": true/false,  // 是否包含需求信号
        "need_type": "痛点/经验/讨论/建议/其他",  // 需求类型
        "person_tag": "",  // 人物标签，如"独居青年"、"新手爸妈"等
        "time_tag": "",  // 时间标签，如"清晨"、"白天在家"等
        "space_tag": "",  // 空间标签，如"客厅"、"厨房"等
        "event_tag": "",  // 事件标签，如"做饭"、"洗澡"等
        "emotion_tag": "",  // 情绪标签，如"焦虑"、"惊喜"等
        "explanation": ""  // 简短解释为什么判断为需求或非需求
    }}
    
    仅返回JSON格式，不要有其他内容。
    """
    
    try:
        # 调用OpenAI API
        response = openai.ChatCompletion.create(
            model=model,
            messages=[
                {"role": "system", "content": "你是一个专业的用户需求分析师，擅长从社交媒体内容中识别用户需求信号。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=500
        )
        
        # 提取响应
        result_text = response.choices[0].message.content.strip()
        
        # 解析JSON
        try:
            result = json.loads(result_text)
            
            # 如果是需求则返回结果
            if result.get('is_need', False):
                return {
                    'is_need': True,
                    'need_type': result.get('need_type', ''),
                    'person_tag': result.get('person_tag', ''),
                    'time_tag': result.get('time_tag', ''),
                    'space_tag': result.get('space_tag', ''),
                    'event_tag': result.get('event_tag', ''),
                    'emotion_tag': result.get('emotion_tag', ''),
                    'explanation': result.get('explanation', '')
                }
            else:
                return {
                    'is_need': False,
                    'explanation': result.get('explanation', '')
                }
        except json.JSONDecodeError:
            print(f"Error parsing JSON response: {result_text}")
            return None
    
    except Exception as e:
        print(f"Error calling OpenAI API: {e}")
        return None

def judge_need_v2(title, content, search_keyword, model=DEFAULT_MODEL):
    """
    使用新版OpenAI客户端API判断内容是否包含需求信号
    """
    if not OPENAI_API_KEY:
        print("OpenAI API key not set")
        return None
    
    # 合并标题和内容
    full_text = f"标题: {title}\n\n内容: {content}"
    
    # 如果太长则截断
    if len(full_text) > 4000:
        full_text = full_text[:4000] + "..."
    
    # 准备提示词
    prompt = f"""
    请分析以下社交媒体内容，判断其是否包含用户需求信号。搜索关键词为：{search_keyword}

    {full_text}

    请按照以下JSON格式回答：
    {{
        "is_need": true/false,  // 是否包含需求信号
        "need_type": "痛点/经验/讨论/建议/其他",  // 需求类型
        "person_tag": "",  // 人物标签，如"独居青年"、"新手爸妈"等
        "time_tag": "",  // 时间标签，如"清晨"、"白天在家"等
        "space_tag": "",  // 空间标签，如"客厅"、"厨房"等
        "event_tag": "",  // 事件标签，如"做饭"、"洗澡"等
        "emotion_tag": "",  // 情绪标签，如"焦虑"、"惊喜"等
        "explanation": ""  // 简短解释为什么判断为需求或非需求
    }}
    
    仅返回JSON格式，不要有其他内容。
    """
    
    try:
        # 创建新的OpenAI客户端
        client = openai.OpenAI(api_key=OPENAI_API_KEY)
        
        # 调用OpenAI API
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "你是一个专业的用户需求分析师，擅长从社交媒体内容中识别用户需求信号。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=500
        )
        
        # 提取响应
        result_text = response.choices[0].message.content.strip()
        
        # 解析JSON
        try:
            result = json.loads(result_text)
            
            # 返回结果
            if result.get('is_need', False):
                return {
                    'is_need': True,
                    'need_type': result.get('need_type', ''),
                    'person_tag': result.get('person_tag', ''),
                    'time_tag': result.get('time_tag', ''),
                    'space_tag': result.get('space_tag', ''),
                    'event_tag': result.get('event_tag', ''),
                    'emotion_tag': result.get('emotion_tag', ''),
                    'explanation': result.get('explanation', '')
                }
            else:
                return {
                    'is_need': False,
                    'explanation': result.get('explanation', '')
                }
        except json.JSONDecodeError:
            print(f"Error parsing JSON response: {result_text}")
            return None
    
    except Exception as e:
        print(f"Error calling OpenAI API: {e}")
        return None

def judge_need(title, content, search_keyword, model=None):
    """
    根据OpenAI包版本调用适当的judge_need函数
    
    Args:
        title (str): 笔记标题
        content (str): 笔记内容
        search_keyword (str): 搜索关键词
        model (str, optional): 使用的模型名称。如不提供，则使用默认模型
    
    Returns:
        dict: 包含需求信息的字典或None（如出错）
    """
    # 如果没有指定模型，使用默认模型
    if model is None:
        model = DEFAULT_MODEL
        
    try:
        # 检查是否使用新客户端
        if hasattr(openai, 'OpenAI'):
            return judge_need_v2(title, content, search_keyword, model)
        else:
            return judge_need_v1(title, content, search_keyword, model)
    except Exception as e:
        print(f"Error in judge_need: {e}")
        return None

# 可用模型列表
AVAILABLE_MODELS = {
    "gpt-4-turbo": "最新的GPT-4模型，效果最好但成本较高",
    "gpt-4": "标准GPT-4模型，效果好但成本较高",
    "gpt-3.5-turbo": "GPT-3.5模型，效果一般但成本低",
    "claude-3-opus": "Claude 3 Opus模型，效果接近GPT-4",
    "claude-3-sonnet": "Claude 3 Sonnet模型，效果与成本平衡",
    "claude-3-haiku": "Claude 3 Haiku模型，速度快但效果较弱"
}

def get_available_models():
    """
    获取可用的模型列表
    
    Returns:
        dict: 模型名称和描述的字典
    """
    return AVAILABLE_MODELS 