import requests
import urllib3

# Отключаем проверку SSL и предупреждения (решает проблему SSLEOFError на Mac)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Используем API ЦБ РФ (cbr-xml-daily.ru) — стабильный, бесплатный, без ключа
BASE_URL = "https://www.cbr-xml-daily.ru/daily_json.js"

def get_all_rates():
    """Получает все курсы валют от ЦБ РФ."""
    response = requests.get(BASE_URL, timeout=10, verify=False)
    data = response.json()
    return data.get("Valute", {})

def get_current_rate(base: str, symbols: list) -> dict:
    """Получает курсы валют относительно base валюты."""
    all_rates = get_all_rates()
    
    result = {}
    
    for symbol in symbols:
        if symbol == "RUB":
            if base == "RUB":
                result[symbol] = 1.0
            else:
                base_data = all_rates.get(base, {})
                if base_data:
                    result[symbol] = 1.0 / base_data.get("Value", 1)
                else:
                    result[symbol] = 0.0
        else:
            target_data = all_rates.get(symbol, {})
            if target_data:
                target_rate = target_data.get("Value", 0)
                if base == "RUB":
                    result[symbol] = target_rate
                else:
                    base_data = all_rates.get(base, {})
                    if base_data:
                        base_rate = base_data.get("Value", 1)
                        result[symbol] = target_rate / base_rate
                    else:
                        result[symbol] = target_rate
            else:
                result[symbol] = 0.0
    
    return result

def convert_currency(amount: float, from_currency: str, to_currency: str) -> float:
    """Конвертирует сумму между валютами."""
    rates = get_current_rate(from_currency, [to_currency])
    rate = rates.get(to_currency, 0)
    return round(amount * rate, 2)

if __name__ == "__main__":
    print("Тест 1: курсы валют")
    try:
        rates = get_current_rate("RUB", ["USD", "EUR", "CNY", "BRL", "COP"])
        print(rates)
    except Exception as e:
        print(f"Ошибка: {e}")
    
    print("\nТест 2: конвертация")
    try:
        result = convert_currency(1000, "RUB", "CNY")
        print(f"1000 RUB = {result} CNY")
    except Exception as e:
        print(f"Ошибка: {e}")
    
    print("\nТест 3: обратная конвертация")
    try:
        result = convert_currency(100, "USD", "RUB")
        print(f"100 USD = {result} RUB")
    except Exception as e:
        print(f"Ошибка: {e}")