"""
AI新媒体运营助手 - 配置文件
"""

import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """基础配置"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'ai-new-media-ops-dev-key'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # MySQL 配置（根据实际情况修改）
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'mysql+pymysql://root:password@localhost/ai_new_media_ops?charset=utf8mb4'

    # LLM API 配置
    LLM_API_KEY = os.environ.get('LLM_API_KEY') or ''
    LLM_API_BASE = os.environ.get('LLM_API_BASE') or 'https://api.openai.com/v1'
    LLM_MODEL = os.environ.get('LLM_MODEL') or 'gpt-3.5-turbo'
    LLM_MAX_TOKENS = int(os.environ.get('LLM_MAX_TOKENS', 2000))
    LLM_TEMPERATURE = float(os.environ.get('LLM_TEMPERATURE', 0.8))

    # 分页
    ITEMS_PER_PAGE = 10


class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, 'data.db')


class ProductionConfig(Config):
    DEBUG = False
    # 生产环境优先用环境变量，fallback 到 SQLite
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(BASE_DIR, 'data.db')
    # Render 提供的 DATABASE_URL 是 postgres:// 格式，需适配
    if SQLALCHEMY_DATABASE_URI and SQLALCHEMY_DATABASE_URI.startswith('postgres://'):
        SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace('postgres://', 'postgresql://', 1)


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
