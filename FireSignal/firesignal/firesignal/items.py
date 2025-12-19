import scrapy

class CompetitorItem(scrapy.Item):
    competitor_name = scrapy.Field()
    product_type = scrapy.Field()
    coverage = scrapy.Field()
    data_sources = scrapy.Field()
    update_frequency = scrapy.Field()
    access_model = scrapy.Field()
    api_available = scrapy.Field()
    key_features = scrapy.Field()
    url = scrapy.Field()
    scraped_at = scrapy.Field()

class FireAlertItem(scrapy.Item):
    acq_date = scrapy.Field()
    acq_time = scrapy.Field()
    latitude = scrapy.Field()
    longitude = scrapy.Field()
    confidence = scrapy.Field()
    brightness = scrapy.Field()
    satellite = scrapy.Field()
    frp = scrapy.Field()
    source = scrapy.Field()
    url = scrapy.Field()
    scraped_at = scrapy.Field()
