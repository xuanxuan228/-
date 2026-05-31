"""
AI新媒体运营助手 - Flask 主应用
"""

import json
import os
from datetime import datetime, date
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from config import config
from extensions import db, login_manager
from models import User, GenerationRecord, UsageStats
from utils.ai_client import NewMediaAIClient


def create_app(config_name=None):
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # 初始化扩展
    db.init_app(app)
    login_manager.init_app(app)

    # 自动建表（生产环境首次部署用）
    with app.app_context():
        db.create_all()

    # 初始化 AI 客户端
    app.ai_client = NewMediaAIClient(
        api_key=app.config['LLM_API_KEY'],
        api_base=app.config['LLM_API_BASE'],
        model=app.config['LLM_MODEL'],
        max_tokens=app.config['LLM_MAX_TOKENS'],
        temperature=app.config['LLM_TEMPERATURE'],
    )

    return app


app = create_app()


# ==================== 用户加载器 ====================

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# ==================== 辅助函数 ====================

def save_record(record_type, platform, account_type, theme, input_json, output_json):
    """保存生成记录和更新统计"""
    record = GenerationRecord(
        user_id=current_user.id,
        record_type=record_type,
        platform=platform,
        account_type=account_type,
        theme=theme,
        input_data=input_json,
        output_data=output_json,
    )
    db.session.add(record)

    # 更新使用统计
    today = date.today()
    stats = UsageStats.query.filter_by(
        user_id=current_user.id, date=today
    ).first()
    if not stats:
        stats = UsageStats(user_id=current_user.id, date=today)
        db.session.add(stats)

    stats.generation_count += 1
    type_field_map = {
        'topic': 'topics_generated',
        'headline': 'headlines_generated',
        'script': 'scripts_generated',
        'copywriting': 'copywritings_generated',
        'hashtag': 'hashtags_generated',
        'plan': 'plans_generated',
        'reply': 'replies_generated',
    }
    field = type_field_map.get(record_type)
    if field:
        setattr(stats, field, getattr(stats, field, 0) + 1)

    db.session.commit()


# ==================== 认证路由 ====================

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        if not username or not password:
            flash('用户名和密码不能为空', 'danger')
            return render_template('register.html')
        if User.query.filter_by(username=username).first():
            flash('用户名已存在', 'danger')
            return render_template('register.html')
        user = User(username=username)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash('注册成功，请登录', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            flash(f'欢迎回来，{username}！', 'success')
            return redirect(url_for('index'))
        flash('用户名或密码错误', 'danger')
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('已退出登录', 'info')
    return redirect(url_for('login'))


# ==================== 主页面 ====================

@app.route('/')
@login_required
def index():
    # 获取今日统计
    today = date.today()
    stats = UsageStats.query.filter_by(
        user_id=current_user.id, date=today
    ).first()
    today_count = stats.generation_count if stats else 0

    # 获取最近记录
    recent = GenerationRecord.query.filter_by(
        user_id=current_user.id
    ).order_by(GenerationRecord.created_at.desc()).limit(5).all()

    return render_template('index.html', today_count=today_count, recent=recent)


# ==================== 内容生成路由 ====================

@app.route('/generate', methods=['GET', 'POST'])
@login_required
def generate():
    """统一生成入口"""
    return render_template('generate.html')


@app.route('/api/generate', methods=['POST'])
@login_required
def api_generate():
    """统一生成 API"""
    data = request.get_json()
    gen_type = data.get('type', '')
    account_type = data.get('account_type', '校园账号')
    platform = data.get('platform', '抖音')
    theme = data.get('theme', '')

    if gen_type in ('topic', 'headline', 'script', 'copywriting', 'hashtag', 'cover',
                    'plan') and not theme:
        return jsonify({'error': '请输入主题'}), 400

    try:
        if gen_type == 'topic':
            result = app.ai_client.generate_topics(account_type, platform, theme)
            record_type = 'topic'
        elif gen_type == 'headline':
            result = app.ai_client.generate_headlines(account_type, platform, theme)
            record_type = 'headline'
        elif gen_type == 'script':
            result = app.ai_client.generate_script(account_type, platform, theme)
            record_type = 'script'
        elif gen_type == 'copywriting':
            result = app.ai_client.generate_copywriting(account_type, platform, theme)
            record_type = 'copywriting'
        elif gen_type == 'hashtag':
            result = app.ai_client.generate_hashtags(account_type, platform, theme)
            record_type = 'hashtag'
        elif gen_type == 'cover':
            result = app.ai_client.generate_cover_prompt(account_type, platform, theme)
            record_type = 'hashtag'  # 封面归入标签统计
        elif gen_type == 'plan':
            result = app.ai_client.generate_plan(account_type, platform)
            record_type = 'plan'
        elif gen_type == 'reply':
            comment = data.get('comment', '')
            if not comment:
                return jsonify({'error': '请输入评论内容'}), 400
            result = app.ai_client.generate_reply(account_type, platform, comment)
            record_type = 'reply'
            theme = f'评论回复: {comment[:50]}'
        else:
            return jsonify({'error': '不支持的生成类型'}), 400

        # 保存记录
        save_record(
            record_type=record_type,
            platform=platform,
            account_type=account_type,
            theme=theme,
            input_json=json.dumps(data, ensure_ascii=False),
            output_json=json.dumps({'result': result}, ensure_ascii=False),
        )

        return jsonify({'result': result})

    except Exception as e:
        return jsonify({'error': f'生成失败：{str(e)}'}), 500


# ==================== 历史记录 ====================

@app.route('/history')
@login_required
def history():
    page = request.args.get('page', 1, type=int)
    records = GenerationRecord.query.filter_by(
        user_id=current_user.id
    ).order_by(GenerationRecord.created_at.desc()).paginate(
        page=page, per_page=app.config['ITEMS_PER_PAGE'], error_out=False
    )
    return render_template('history.html', records=records)


@app.route('/api/record/<int:record_id>')
@login_required
def api_record_detail(record_id):
    """获取单条记录详情"""
    record = GenerationRecord.query.get_or_404(record_id)
    if record.user_id != current_user.id:
        return jsonify({'error': '无权访问'}), 403
    return jsonify({
        'id': record.id,
        'record_type': record.record_type,
        'platform': record.platform,
        'account_type': record.account_type,
        'theme': record.theme,
        'input_data': record.input_data,
        'output_data': json.loads(record.output_data) if record.output_data else {},
        'created_at': record.created_at.strftime('%Y-%m-%d %H:%M'),
    })


# ==================== 数据统计 ====================

@app.route('/stats')
@login_required
def stats():
    # 最近30天统计
    from datetime import timedelta
    thirty_days_ago = date.today() - timedelta(days=30)
    stats_list = UsageStats.query.filter(
        UsageStats.user_id == current_user.id,
        UsageStats.date >= thirty_days_ago,
    ).order_by(UsageStats.date.asc()).all()

    # 整理为图表数据
    dates = [s.date.strftime('%m-%d') for s in stats_list]
    counts = [s.generation_count for s in stats_list]

    # 汇总
    total_generations = sum(c for c in counts)
    total_topics = sum(s.topics_generated for s in stats_list)
    total_headlines = sum(s.headlines_generated for s in stats_list)
    total_scripts = sum(s.scripts_generated for s in stats_list)
    total_copys = sum(s.copywritings_generated for s in stats_list)
    total_hashtags = sum(s.hashtags_generated for s in stats_list)

    return render_template(
        'stats.html',
        dates=json.dumps(dates, ensure_ascii=False),
        counts=json.dumps(counts),
        total_generations=total_generations,
        total_topics=total_topics,
        total_headlines=total_headlines,
        total_scripts=total_scripts,
        total_copys=total_copys,
        total_hashtags=total_hashtags,
    )


# ==================== 初始化数据库 ====================

@app.cli.command('init-db')
def init_db_command():
    """初始化数据库表"""
    with app.app_context():
        db.create_all()
    print('数据库表已创建。')


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
