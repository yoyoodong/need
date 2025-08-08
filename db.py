import pymysql
from config import DB_CONFIG

def get_connection():
    """
    Create and return a database connection
    """
    try:
        connection = pymysql.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            db=DB_CONFIG['db'],
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        return connection
    except Exception as e:
        print(f"Error connecting to database: {e}")
        return None

def save_raw_note(platform, url, title, body, publish_time, search_keyword):
    """
    Save a raw note to the database
    """
    conn = get_connection()
    if not conn:
        return None
    
    try:
        with conn.cursor() as cursor:
            sql = """
            INSERT INTO raw_notes (platform, url, title, body, publish_time, search_keyword)
            VALUES (%s, %s, %s, %s, %s, %s)
            """
            cursor.execute(sql, (platform, url, title, body, publish_time, search_keyword))
            conn.commit()
            return cursor.lastrowid
    except Exception as e:
        print(f"Error saving raw note: {e}")
        return None
    finally:
        conn.close()

def save_need_note(raw_note_id, platform, url, title, body, publish_time, search_keyword, 
                  need_type, person_tag, time_tag, space_tag, event_tag, emotion_tag):
    """
    Save a need note to the database
    """
    conn = get_connection()
    if not conn:
        return None
    
    try:
        with conn.cursor() as cursor:
            sql = """
            INSERT INTO need_notes (raw_note_id, platform, url, title, body, publish_time, 
                                   search_keyword, need_type, person_tag, time_tag, space_tag, 
                                   event_tag, emotion_tag)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(sql, (raw_note_id, platform, url, title, body, publish_time, 
                                search_keyword, need_type, person_tag, time_tag, space_tag, 
                                event_tag, emotion_tag))
            conn.commit()
            return cursor.lastrowid
    except Exception as e:
        print(f"Error saving need note: {e}")
        return None
    finally:
        conn.close()

def get_all_need_notes():
    """
    Get all need notes from the database
    """
    conn = get_connection()
    if not conn:
        return []
    
    try:
        with conn.cursor() as cursor:
            sql = """
            SELECT id, platform, url, title, body, publish_time, search_keyword,
                   need_type, person_tag, time_tag, space_tag, event_tag, emotion_tag
            FROM need_notes
            ORDER BY created_at DESC
            """
            cursor.execute(sql)
            return cursor.fetchall()
    except Exception as e:
        print(f"Error getting need notes: {e}")
        return []
    finally:
        conn.close()

def get_raw_notes(keyword='', platform='', limit=20):
    """
    获取原始素材数据
    
    Args:
        keyword (str): 搜索关键词
        platform (str): 平台名称，为空则不限制平台
        limit (int): 返回结果数量限制
        
    Returns:
        list: 原始素材列表
    """
    conn = get_connection()
    if not conn:
        return []
    
    try:
        with conn.cursor() as cursor:
            # 构建SQL查询
            sql = """
            SELECT id, platform, url, title, body, publish_time, search_keyword
            FROM raw_notes
            WHERE 1=1
            """
            params = []
            
            # 添加关键词过滤
            if keyword:
                sql += " AND (search_keyword LIKE %s OR title LIKE %s OR body LIKE %s)"
                keyword_param = f"%{keyword}%"
                params.extend([keyword_param, keyword_param, keyword_param])
            
            # 添加平台过滤
            if platform:
                sql += " AND platform = %s"
                params.append(platform)
            
            # 添加排序和限制
            sql += " ORDER BY publish_time DESC LIMIT %s"
            params.append(limit)
            
            # 执行查询
            cursor.execute(sql, params)
            return cursor.fetchall()
    except Exception as e:
        print(f"Error getting raw notes: {e}")
        return []
    finally:
        conn.close()

def get_raw_note_by_id(note_id):
    """
    根据ID获取原始素材详情
    
    Args:
        note_id (int): 素材ID
        
    Returns:
        dict: 原始素材详情，如果不存在则返回None
    """
    conn = get_connection()
    if not conn:
        return None
    
    try:
        with conn.cursor() as cursor:
            sql = """
            SELECT id, platform, url, title, body, publish_time, search_keyword
            FROM raw_notes
            WHERE id = %s
            """
            cursor.execute(sql, (note_id,))
            return cursor.fetchone()
    except Exception as e:
        print(f"Error getting raw note by ID: {e}")
        return None
    finally:
        conn.close() 