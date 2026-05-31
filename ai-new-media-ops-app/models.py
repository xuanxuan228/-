"""
AI新媒体运营助手 - 数据模型
"""

from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db


class User(UserMixin, db.Model):
    """用户表"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 关系
    records = db.relationship('GenerationRecord', backref='user', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'


class GenerationRecord(db.Model):
    """生成记录表"""
    __tablename__ = 'generation_records'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    record_type = db.Column(db.String(32), nullable=False, index=True)
    # record_type: topic / headline / script / copywriting / hashtag / plan / reply
    platform = db.Column(db.String(32), nullable=False)
    account_type = db.Column(db.String(64), default='')
    theme = db.Column(db.String(128), nullable=False)
    input_data = db.Column(db.Text, default='')     # 用户输入 JSON
    output_data = db.Column(db.Text, nullable=False) # 生成结果 JSON
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def __repr__(self):
        return f'<GenerationRecord {self.record_type} - {self.theme}>'


class UsageStats(db.Model):
    """使用统计表"""
    __tablename__ = 'usage_stats'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow().date)
    generation_count = db.Column(db.Integer, default=0)
    topics_generated = db.Column(db.Integer, default=0)
    headlines_generated = db.Column(db.Integer, default=0)
    scripts_generated = db.Column(db.Integer, default=0)
    copywritings_generated = db.Column(db.Integer, default=0)
    hashtags_generated = db.Column(db.Integer, default=0)
    plans_generated = db.Column(db.Integer, default=0)
    replies_generated = db.Column(db.Integer, default=0)

    __table_args__ = (
        db.UniqueConstraint('user_id', 'date', name='uq_user_date'),
    )

    def __repr__(self):
        return f'<UsageStats {self.date} - {self.generation_count}>'
