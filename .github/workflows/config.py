import os

# ==================== 新闻源配置 ====================
NEWS_SOURCES = [
    {
        "name": "OpenAI Blog",
        "url": "https://openai.com/blog/rss.xml",
        "type": "rss"
    },
    {
        "name": "Google AI Blog",
        "url": "https://ai.googleblog.com/feeds/posts/default",
        "type": "rss"
    },
    {
        "name": "DeepMind",
        "url": "https://deepmind.com/blog/feed/basic/",
        "type": "rss"
    },
    {
        "name": "MIT Technology Review - AI",
        "url": "https://www.technologyreview.com/feed/ai/",
        "type": "rss"
    },
    {
        "name": "Hugging Face Blog",
        "url": "https://huggingface.co/blog/feed.xml",
        "type": "rss"
    },
    {
        "name": "机器之心",
        "url": "https://www.jiqizhixin.com/",
        "type": "web"
    },
    {
        "name": "36氪 - AI",
        "url": "https://36kr.com/information/ai",
        "type": "web"
    },
    {
        "name": "Hacker News AI",
        "url": "https://hn.algolia.com/api/v1/search?query=artificial%20intelligence&tags=story&hitsPerPage=15",
        "type": "api"
    }
]

# ==================== 推送配置 ====================
DINGTALK_WEBHOOK = os.getenv("DINGTALK_WEBHOOK", "")
FEISHU_WEBHOOK = os.getenv("FEISHU_WEBHOOK", "")
WECOM_WEBHOOK = os.getenv("WECOM_WEBHOOK", "")

# ==================== AI摘要配置（可选） ====================
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
USE_AI_SUMMARY = bool(os.getenv("USE_AI_SUMMARY", "false").lower() == "true")

# ==================== 过滤配置 ====================
AI_KEYWORDS = [
    "AI", "人工智能", "机器学习", "深度学习", "大模型", "LLM", "GPT",
    "OpenAI", "Google AI", "Gemini", "Claude", "Anthropic", "Meta AI",
    "Microsoft AI", "NVIDIA", "英伟达", "智能体", "Agent", "多模态",
    "生成式AI", "AIGC", "自动驾驶", "Transformer", "机器人", "芯片",
    "Sora", "Stable Diffusion", "ChatGPT", "Llama", "Mistral", "DeepSeek"
]

BLACKLIST_KEYWORDS = [
    "比特币", "加密货币", "Crypto", "Blockchain", "区块链"
]