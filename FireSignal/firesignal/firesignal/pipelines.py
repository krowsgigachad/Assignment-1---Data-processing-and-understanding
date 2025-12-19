import sqlite3

class SQLitePipeline:
    def open_spider(self, spider):
        self.conn = sqlite3.connect("firesignal.db")
        self.cur = self.conn.cursor()

        self.cur.execute("""
        CREATE TABLE IF NOT EXISTS competitors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            competitor_name TEXT,
            product_type TEXT,
            coverage TEXT,
            data_sources TEXT,
            update_frequency TEXT,
            access_model TEXT,
            api_available TEXT,
            key_features TEXT,
            url TEXT,
            scraped_at TEXT
        )""")

        self.cur.execute("""
        CREATE TABLE IF NOT EXISTS fire_alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            acq_date TEXT,
            acq_time TEXT,
            latitude REAL,
            longitude REAL,
            confidence TEXT,
            brightness REAL,
            satellite TEXT,
            frp REAL,
            source TEXT,
            url TEXT,
            scraped_at TEXT
        )""")

        self.conn.commit()

    def close_spider(self, spider):
        self.conn.commit()
        self.conn.close()

    def process_item(self, item, spider):
        d = dict(item)

        if spider.name == "competitors":
            self.cur.execute("""
            INSERT INTO competitors (
              competitor_name, product_type, coverage, data_sources,
              update_frequency, access_model, api_available, key_features,
              url, scraped_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                d.get("competitor_name"), d.get("product_type"), d.get("coverage"),
                d.get("data_sources"), d.get("update_frequency"), d.get("access_model"),
                d.get("api_available"), d.get("key_features"), d.get("url"),
                d.get("scraped_at")
            ))

        elif spider.name == "firms_kz":
            self.cur.execute("""
            INSERT INTO fire_alerts (
              acq_date, acq_time, latitude, longitude, confidence, brightness,
              satellite, frp, source, url, scraped_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                d.get("acq_date"), d.get("acq_time"), d.get("latitude"), d.get("longitude"),
                d.get("confidence"), d.get("brightness"), d.get("satellite"), d.get("frp"),
                d.get("source"), d.get("url"), d.get("scraped_at")
            ))

        self.conn.commit()
        return item
