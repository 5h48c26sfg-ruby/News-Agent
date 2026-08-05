#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import feedparser
from bs4 import BeautifulSoup
import re
from datetime import datetime
import time
import config

class NewsCollector:
    def __init__(self):
        self.news_items = []
        self.seen_titles = set()
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        })

    def fetch_rss(self, source):
        try:
            feed = feedparser.parse(source["url"])
            items = []
            for entry in feed.entries[:8]:
                title = entry.get("title", "").strip()
                if not title or self._is_duplicate(title):
                    continue
                items.append({
                    "title": title,
                    "summary": self._clean_html(entry.get("summary", "")[:200]),
                    "link": entry.get("link", ""),
                    "published": entry.get("published", ""),
                    "source": source["name"]
                })
            return items
        except Exception as e:
            print(f"⚠️ RSS获取失败 {source['name']}: {e}")
            return []

    def fetch_web(self, source):
        try:
            response = self.session.get(source["url"], timeout=15)
            response.encoding = 'utf-8'
            soup = BeautifulSoup(response.text, "html.parser")
            items = []
            selectors = ["article a", ".article-title a", ".title a", "h2 a", "h3 a"]
            articles = []
            for selector in selectors:
                articles = soup.select(selector)
                if articles:
                    break
            for article in articles[:12]:
                title = article.get_text().strip()
                link = article.get("href", "")
                if not title or len(title) < 5 or self._is_duplicate(title):
                    continue
                if link and not link.startswith(("http://", "https://")):
                    from urllib.parse import urlparse
                    parsed = urlparse(source["url"])
                    base = f"{parsed.scheme}://{parsed.netloc}"
                    link = base + link if link.startswith("/") else base + "/" + link
                items.append({
                    "title": title,
                    "summary": "",
                    "link": link,
                    "published": datetime.now().strftime("%Y-%m-%d"),
                    "source": source["name"]
                })
            return items[:8]
        except Exception as e:
            print(f"⚠️ 网页获取失败 {source['name']}: {e}")
            return []

    def fetch_api(self, source):
        try:
            response = self.session.get(source["url"], timeout=10)
            data = response.json()
            items = []
            for hit in data.get("hits", [])[:10]:
                title = hit.get("title", "").strip()
                if not title or self._is_duplicate(title):
                    continue
                items.append({
                    "title": title,
                    "summary": self._clean_html(hit.get("comment_text", "")[:150]),
                    "link": f"https://news.ycombinator.com/item?id={hit.get('objectID', '')}",
                    "published": datetime.fromtimestamp(
                        int(hit.get("created_at_i", time.time()))
                    ).strftime("%Y-%m-%d %H:%M"),
                    "source": source["name"]
                })
            return items
        except Exception as e:
            print(f"⚠️ API获取失败 {source['name']}: {e}")
            return []

    def _is_duplicate(self, title):
        key = title[:30].strip()
        if key in self.seen_titles:
            return True
        self.seen_titles.add(key)
        return False

    def _clean_html(self, text):
        if not text:
            return ""
        text = re.sub(r'<[^>]+>', '', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def collect_all(self):
        print(f"📡 开始采集新闻... ({datetime.now().strftime('%Y-%m-%d %H:%M')})")
        for source in config.NEWS_SOURCES:
            print(f"  → 采集: {source['name']}")
            if source["type"] == "rss":
                items = self.fetch_rss(source)
            elif source["type"] == "web":
                items = self.fetch_web(source)
            elif source["type"] == "api":
                items = self.fetch_api(source)
            else:
                continue
            self.news_items.extend(items)
            print(f"    获取 {len(items)} 条")
            time.sleep(0.3)
        print(f"📊 共采集 {len(self.news_items)} 条新闻")
        return self.news_items

    def filter_by_keywords(self, items):
        filtered = []
        keywords_lower = [k.lower() for k in config.AI_KEYWORDS]
        blacklist_lower = [k.lower() for k in config.BLACKLIST_KEYWORDS]
        for item in items:
            text = (item.get("title", "") + " " + item.get("summary", "")).lower()
            if any(b in text for b in blacklist_lower):
                continue
            if any(k in text for k in keywords_lower):
                filtered.append(item)
        print(f"🎯 过滤后保留 {len(filtered)} 条AI相关新闻")
        return filtered[:12]

    def generate_summary(self, items):
        if not items:
            return "📭 今日暂无AI行业重要新闻。"
        return self._format_news(items)

    def _format_news(self, items):
        lines = [
            f"## 🤖 AI行业每日早报",
            f"📅 {datetime.now().strftime('%Y年%m月%d日 %A')}",
            f"📊 今日精选 {len(items)} 条AI相关新闻\n",
            "---\n"
        ]
        for i, item in enumerate(items[:10], 1):
            lines.append(f"### {i}. {item['title']}")
            if item.get('summary'):
                lines.append(f"💡 {item['summary'][:100]}...")
            if item.get('link'):
                lines.append(f"🔗 [阅读全文]({item['link']})")
            lines.append(f"📍 来源：{item['source']}")
            lines.append("")
        return "\n".join(lines)


def push_to_dingtalk(content, webhook):
    if not webhook:
        return
    try:
        data = {
            "msgtype": "markdown",
            "markdown": {
                "title": f"AI行业早报 {datetime.now().strftime('%m-%d')}",
                "text": content
            }
        }
        requests.post(webhook, json=data, timeout=10)
        print("✅ 钉钉推送成功")
    except Exception as e:
        print(f"⚠️ 钉钉推送异常: {e}")

def push_to_feishu(content, webhook):
    if not webhook:
        return
    try:
        data = {
            "msg_type": "post",
            "content": {
                "post": {
                    "zh_cn": {
                        "title": f"AI行业早报 {datetime.now().strftime('%m-%d')}",
                        "content": [[{"tag": "text", "text": content}]]
                    }
                }
            }
        }
        requests.post(webhook, json=data, timeout=10)
        print("✅ 飞书推送成功")
    except Exception as e:
        print(f"⚠️ 飞书推送异常: {e}")

def push_to_wecom(content, webhook):
    if not webhook:
        return
    try:
        data = {
            "msgtype": "markdown",
            "markdown": {"content": content}
        }
        requests.post(webhook, json=data, timeout=10)
        print("✅ 企业微信推送成功")
    except Exception as e:
        print(f"⚠️ 企业微信推送异常: {e}")

def main():
    print("=" * 50)
    print("🤖 AI行业新闻Agent启动")
    print("=" * 50)
    collector = NewsCollector()
    all_items = collector.collect_all()
    if not all_items:
        print("⚠️ 未获取到任何新闻")
        return
    ai_news = collector.filter_by_keywords(all_items)
    if not ai_news:
        content = "📭 今日暂无AI行业重要新闻。"
    else:
        content = collector.generate_summary(ai_news)
    if config.DINGTALK_WEBHOOK:
        push_to_dingtalk(content, config.DINGTALK_WEBHOOK)
    if config.FEISHU_WEBHOOK:
        push_to_feishu(content, config.FEISHU_WEBHOOK)
    if config.WECOM_WEBHOOK:
        push_to_wecom(content, config.WECOM_WEBHOOK)
    print("\n✅ 所有推送任务完成！")

if __name__ == "__main__":
    main()