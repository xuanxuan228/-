"""
AI新媒体运营助手 - LLM API 客户端

支持 OpenAI 兼容接口（也可用于国内的 DeepSeek、通义千问、智谱等）
"""

import json
import re
from openai import OpenAI


class NewMediaAIClient:
    """新媒体运营 AI 客户端，封装所有内容生成逻辑"""

    def __init__(self, api_key, api_base, model, max_tokens=2000, temperature=0.8):
        self.model = model
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.client = OpenAI(api_key=api_key, base_url=api_base)

    def _call(self, system_prompt, user_prompt):
        """通用调用方法"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=self.max_tokens,
            temperature=self.temperature,
        )
        return response.choices[0].message.content.strip()

    # ========== 各功能模块 ==========

    def generate_topics(self, account_type, platform, theme):
        """选题策划"""
        system_prompt = """你是一位资深的新媒体运营专家，擅长校园内容选题策划。
请根据用户提供的账号类型、平台和主题，输出3-5个有爆款潜质的选题。
每个选题包含：选题标题 + 切入角度（一句话），按爆款潜力从高到低排列。

输出格式（纯文本）：
###
选题1：【标题】
切入角度：一句话说明
###
选题2：【标题】
切入角度：一句话说明
"""

        user_prompt = f"账号类型：{account_type}\n平台：{platform}\n主题：{theme}"
        return self._call(system_prompt, user_prompt)

    def generate_headlines(self, account_type, platform, theme):
        """爆款标题生成"""
        system_prompt = """你是一位新媒体标题专家，擅长创作高点击率的标题。
请根据主题生成3个标题，要求：
- 情绪张力强，适合推荐算法
- 兼顾点击率和内容匹配度
- 每个标题附一个情绪标签（如 #泪目 #热血 #共鸣）

输出格式：
"标题内容" — #情绪标签
"""

        user_prompt = f"账号类型：{account_type}\n平台：{platform}\n主题：{theme}"
        return self._call(system_prompt, user_prompt)

    def generate_script(self, account_type, platform, theme):
        """短视频脚本生成"""
        system_prompt = """你是一位短视频导演，擅长校园题材的分镜头设计。
请输出5-8个镜头的分镜头脚本，适合60秒左右的短视频。

输出格式：
镜头N | 场景描述 | 画面内容 | 旁白/字幕
"""

        user_prompt = f"账号类型：{account_type}\n平台：{platform}\n主题：{theme}"
        return self._call(system_prompt, user_prompt)

    def generate_copywriting(self, account_type, platform, theme):
        """多平台文案生成"""
        system_prompt = """你是一位多平台内容创作者，擅长为不同社交媒体撰写适配文案。
请按照以下风格生成文案：

抖音文案（活泼口语化，带emoji，50-120字）
小红书文案（精致文艺，适当使用分隔符和emoji，50-150字）
视频号文案（简洁真诚，适合中年用户群，40-100字）

输出格式：
【抖音】
文案内容

【小红书】
文案内容

【视频号】
文案内容
"""

        user_prompt = f"账号类型：{account_type}\n平台：{platform}\n主题：{theme}"
        return self._call(system_prompt, user_prompt)

    def generate_hashtags(self, account_type, platform, theme):
        """标签推荐"""
        system_prompt = """你是一位社交媒体运营专家，擅长内容标签策略。
请输出5-8个高关联度标签，按推荐优先级排列，每个标签附精简说明。

输出格式：
#标签名 — 说明（覆盖人群/热度）
"""

        user_prompt = f"账号类型：{account_type}\n平台：{platform}\n主题：{theme}"
        return self._call(system_prompt, user_prompt)

    def generate_cover_prompt(self, account_type, platform, theme):
        """封面提示词生成"""
        system_prompt = """你是一位AI绘图提示词专家，擅长为新媒体封面设计视觉描述。
请用逗号分隔的中文关键词输出，适合直接复制到AI绘图工具（如Midjourney/Stable Diffusion）。

关键词应包含：主体、场景、氛围、色调、风格、构图
"""

        user_prompt = f"账号类型：{account_type}\n平台：{platform}\n主题：{theme}"
        return self._call(system_prompt, user_prompt)

    def generate_reply(self, account_type, platform, user_comment):
        """评论回复生成"""
        system_prompt = """你是一位校园账号的运营人员，擅长亲民、友好、有温度的评论互动。
请为用户评论生成一个得体的回复，风格自然不生硬，20-80字。

注意：
- 校园账号人设：亲切学长/学姐风
- 回复要有温度，不要机器人感
- 如涉及敏感问题，给出安全得体的回应
"""

        user_prompt = f"账号类型：{account_type}\n平台：{platform}\n用户评论：{user_comment}"
        return self._call(system_prompt, user_prompt)

    def generate_plan(self, account_type, platform):
        """发布计划生成"""
        system_prompt = """你是一位新媒体内容运营主管，擅长制定内容发布排期。
请为下周生成一份发布计划表，每天1条内容。

输出格式（Markdown表格）：
| 日期 | 内容类型 | 选题方向 | 发布时间建议 |
|------|---------|---------|------------|
"""

        user_prompt = f"账号类型：{account_type}\n平台：{platform}"
        return self._call(system_prompt, user_prompt)
