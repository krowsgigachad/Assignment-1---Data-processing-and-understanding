import scrapy
import re
from datetime import datetime, timezone

KEYWORDS = {
    "fire": ["пожар", "возгора", "горит", "пламя"],
    "smoke": ["дым", "задым", "смог", "гарь"],
    "heat": ["жара", "аномальн", "высокая температура", "зной"],
    "drought": ["засух", "сухов", "низкая влажность"],
    "wind": ["ветер", "шквал", "шторм", "ураган"],
    "restriction": ["запрет", "ограничен", "пожароопасный период", "посещение леса"],
    "incident": ["чс", "эвакуац", "мчс", "дчс", "тушен", "очаг"]
}

def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "")).strip().lower()

class ZakonSignalsSpider(scrapy.Spider):
    name = "zakon_signals"
    allowed_domains = ["www.zakon.kz", "zakon.kz"]

    custom_settings = {
        "ROBOTSTXT_OBEY": True,
        "DOWNLOAD_DELAY": 0.2,
        "AUTOTHROTTLE_ENABLED": True,
        "CONCURRENT_REQUESTS_PER_DOMAIN": 1,
        "USER_AGENT": "Mozilla/5.0 (compatible; FireSignalKZ-ResearchBot/1.0)"
    }

    start_urls = ["https://www.zakon.kz/sitemap/index.xml"]

    # ✅ ВАЖНО: метод parse ОБЯЗАТЕЛЕН
    def parse(self, response):
        sitemap_urls = response.xpath('//*[local-name()="sitemap"]/*[local-name()="loc"]/text()').getall()

        # если вдруг структура другая — логнем
        if not sitemap_urls:
            self.logger.warning("No sitemap URLs found in index.xml")
            return

        for sm_url in sitemap_urls[:40]:  # можно увеличить до 80-120 для очень больших выборок
            yield scrapy.Request(sm_url, callback=self.parse_sitemap)

    def parse_sitemap(self, response):
        urls = response.xpath('//*[local-name()="url"]/*[local-name()="loc"]/text()').getall()

        if not urls:
            self.logger.warning("No URLs found in sitemap: %s", response.url)
            return

        for url in urls:
            # берём статьи; если будет мало — уберите фильтр вообще
            if "zakon.kz/" in url:
                yield scrapy.Request(url, callback=self.parse_article)

    def parse_article(self, response):
        title = " ".join(response.css("h1::text").getall()).strip()

        published = (
            response.css("time::attr(datetime)").get()
            or response.xpath("//meta[@property='article:published_time']/@content").get()
            or response.xpath("//meta[@name='pubdate']/@content").get()
            or ""
        )

        text = " ".join(response.css("article *::text, .article *::text, .content *::text").getall())
        text_n = normalize(text)

        found = []
        hits = 0

        for stype, keys in KEYWORDS.items():
            local_hits = 0
            for k in keys:
                if k in text_n:
                    local_hits += text_n.count(k)
            if local_hits > 0:
                found.append((stype, local_hits))
                hits += local_hits

        signal_type = "none"
        score = 0
        if hits > 0:
            signal_type = max(found, key=lambda x: x[1])[0]
            score = min(100, 10 + hits * 5)

        yield {
            "source_site": "zakon.kz",
            "url": response.url,
            "published_at": published,
            "title": title,
            "section": response.xpath("//meta[@property='article:section']/@content").get() or "",
            "text_len": len(text_n),
            "keywords_found": ",".join([f"{t}:{c}" for t, c in found]),
            "keyword_hits": hits,
            "signal_type": signal_type,
            "risk_text_score": score,
            "language": "ru",
            "scraped_at": datetime.now(timezone.utc).isoformat(),
        }
