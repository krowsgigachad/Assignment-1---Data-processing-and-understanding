import pandas as pd

# === 1. Загрузка исходного датасета ===
INPUT_FILE = "fire_risk_signals.csv"
OUTPUT_FILE = "fire_risk_signals_fire_only.csv"

df = pd.read_csv(INPUT_FILE)

print(f"Всего записей в исходном датасете: {len(df)}")

# === 2. Основные типы сигналов, относящиеся к пожарам ===
FIRE_SIGNAL_TYPES = [
    "fire",
    "smoke",
    "restriction",
    "incident"
]

# === 3. Ключевые слова (жёсткая тематическая фильтрация) ===
FIRE_KEYWORDS = [
    "пожар", "возгора", "горит", "очаг",
    "тушен", "огнеборц", "пламя",
    "дым", "задым", "смог", "гарь",
    "пожароопас", "лесной пожар",
    "сухая трава", "степной пожар"
]

def contains_fire_keywords(text: str) -> bool:
    if not isinstance(text, str):
        return False
    text = text.lower()
    return any(k in text for k in FIRE_KEYWORDS)

# === 4. Фильтрация (комбинированная логика) ===
fire_df = df[
    (df["signal_type"].isin(FIRE_SIGNAL_TYPES)) |
    (df["keyword_hits"] >= 2) |
    (df["risk_text_score"] >= 20) |
    (df["title"].apply(contains_fire_keywords))
]

print(f"Записей после фильтрации по пожарам: {len(fire_df)}")

# === 5. Сортировка по приоритету (самые значимые выше) ===
fire_df = fire_df.sort_values(
    by=["risk_text_score", "keyword_hits", "text_len"],
    ascending=False
)

# === 6. Сохранение результата ===
fire_df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")

print(f"Файл сохранён: {OUTPUT_FILE}")
