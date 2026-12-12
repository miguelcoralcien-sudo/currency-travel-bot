import os
import telebot
from dotenv import load_dotenv
import current_api
import database
import urllib3
import requests

# Отключаем проверку SSL (решает проблему SSLEOFError на Mac)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

load_dotenv()
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
bot = telebot.TeleBot(BOT_TOKEN)

user_states = {}

def set_state(user_id, state, data=None):
    user_states[user_id] = {"state": state, "data": data or {}}

def get_state(user_id):
    return user_states.get(user_id, {"state": None, "data": {}})

def clear_state(user_id):
    user_states.pop(user_id, None)

# === КЛАВИАТУРЫ ===

def main_menu():
    """Inline-меню (внутри сообщения)."""
    kb = telebot.types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        telebot.types.InlineKeyboardButton("🆕 Новое путешествие", callback_data="newtrip"),
        telebot.types.InlineKeyboardButton("💰 Баланс", callback_data="balance")
    )
    kb.add(
        telebot.types.InlineKeyboardButton("📜 История", callback_data="history"),
        telebot.types.InlineKeyboardButton("💱 Конвертер", callback_data="converter")
    )
    kb.add(
        telebot.types.InlineKeyboardButton("🔄 Изменить курс", callback_data="setrate"),
        telebot.types.InlineKeyboardButton("📚 Мои поездки", callback_data="all_trips")
    )
    kb.add(
        telebot.types.InlineKeyboardButton("🏁 Завершить путешествие", callback_data="close_trip")
    )
    return kb

def reply_keyboard():
    """Reply-клавиатура — всегда видна внизу чата."""
    kb = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    kb.add(
        telebot.types.KeyboardButton("🆕 Новое путешествие"),
        telebot.types.KeyboardButton("💰 Баланс")
    )
    kb.add(
        telebot.types.KeyboardButton("📜 История"),
        telebot.types.KeyboardButton("💱 Конвертер")
    )
    kb.add(
        telebot.types.KeyboardButton("🔄 Изменить курс"),
        telebot.types.KeyboardButton("📚 Мои поездки")
    )
    kb.add(
        telebot.types.KeyboardButton("➡️ Продолжить путешествие"),
        telebot.types.KeyboardButton("🏁 Завершить")
    )
    return kb

def yes_no_menu(prefix):
    kb = telebot.types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        telebot.types.InlineKeyboardButton("✅ Да", callback_data=f"{prefix}:yes"),
        telebot.types.InlineKeyboardButton("❌ Нет", callback_data=f"{prefix}:no")
    )
    return kb

def yes_no_save_menu():
    """Меню с тремя кнопками: Сохранить, Удалить, Отмена."""
    kb = telebot.types.InlineKeyboardMarkup(row_width=3)
    kb.add(
        telebot.types.InlineKeyboardButton("💾 Сохранить", callback_data="close:save"),
        telebot.types.InlineKeyboardButton("🗑 Удалить", callback_data="close:delete"),
        telebot.types.InlineKeyboardButton("↩️ Отмена", callback_data="close:cancel")
    )
    return kb

def guess_currency(country):
    c = country.lower().strip()
    map_ = {
        # СНГ и Россия
        "россия": "RUB", "russia": "RUB", "rf": "RUB",
        "казахстан": "KZT", "kazakhstan": "KZT",
        "беларусь": "BYN", "belarus": "BYN", "белоруссия": "BYN",
        "украина": "UAH", "ukraine": "UAH",
        "узбекистан": "UZS", "uzbekistan": "UZS",
        "грузия": "GEL", "georgia": "GEL",
        "армения": "AMD", "armenia": "AMD",
        "азербайджан": "AZN", "azerbaijan": "AZN",
        "кыргызстан": "KGS", "kyrgyzstan": "KGS", "киргизия": "KGS",
        "молдова": "MDL", "moldova": "MDL",
        "таджикистан": "TJS", "tajikistan": "TJS",
        # Европа
        "европа": "EUR", "europe": "EUR", "ес": "EUR", "eu": "EUR",
        "германия": "EUR", "germany": "EUR",
        "франция": "EUR", "france": "EUR",
        "италия": "EUR", "italy": "EUR",
        "испания": "EUR", "spain": "EUR",
        "великобритания": "GBP", "uk": "GBP", "england": "GBP", "britain": "GBP",
        "швейцария": "CHF", "switzerland": "CHF",
        "турция": "TRY", "turkey": "TRY",
        # Азия
        "китай": "CNY", "china": "CNY", "prc": "CNY",
        "япония": "JPY", "japan": "JPY",
        "таиланд": "THB", "thailand": "THB",
        "вьетнам": "VND", "vietnam": "VND",
        "индия": "INR", "india": "INR",
        "южная корея": "KRW", "south korea": "KRW", "korea": "KRW",
        "сингапур": "SGD", "singapore": "SGD",
        "индонезия": "IDR", "indonesia": "IDR", "бали": "IDR",
        "шри-ланка": "LKR", "sri lanka": "LKR",
        "мальдивы": "MVR", "maldives": "MVR",
        "оаэ": "AED", "uae": "AED", "дубай": "AED", "emirates": "AED",
        "израиль": "ILS", "israel": "ILS",
        "египет": "EGP", "egypt": "EGP",
        # Америка
        "сша": "USD", "usa": "USD", "america": "USD", "америка": "USD",
        "канада": "CAD", "canada": "CAD",
        "мексика": "MXN", "mexico": "MXN",
        "бразилия": "BRL", "brazil": "BRL",
        "аргентина": "ARS", "argentina": "ARS",
        "колумбия": "COP", "colombia": "COP",
        "куба": "CUP", "cuba": "CUP",
        "доминикана": "DOP", "dominican republic": "DOP",
        # Океания
        "австралия": "AUD", "australia": "AUD",
        "новая зеландия": "NZD", "new zealand": "NZD"
    }
    return map_.get(c, "USD")

# === ХЕНДЛЕРЫ КОМАНД ===

@bot.message_handler(commands=["start"])
def cmd_start(message):
    bot.send_message(
        message.chat.id,
        "👋 Привет! Я финансовый помощник для путешествий.\n\n"
        "Используй кнопки ниже 👇",
        reply_markup=reply_keyboard()
    )
    bot.send_message(message.chat.id, "Главное меню:", reply_markup=main_menu())

@bot.message_handler(commands=["newtrip"])
def cmd_newtrip(message):
    set_state(message.chat.id, "ASK_FROM")
    bot.send_message(message.chat.id, "✈️ Из какой страны выезжаешь?")

@bot.message_handler(commands=["cancel"])
def cmd_cancel(message):
    clear_state(message.chat.id)
    bot.send_message(message.chat.id, "❌ Действие отменено.", reply_markup=reply_keyboard())

# === ОБРАБОТКА REPLY-КНОПОК ===

@bot.message_handler(func=lambda m: m.text in [
    "🆕 Новое путешествие", "💰 Баланс", "📜 История",
    "💱 Конвертер", "📚 Мои поездки", "🔄 Изменить курс",
    "🏁 Завершить", "➡️ Продолжить путешествие"
])
def handle_reply_buttons(m):
    text = m.text

    if text == "🆕 Новое путешествие":
        set_state(m.chat.id, "ASK_FROM")
        bot.send_message(m.chat.id, "✈️ Из какой страны выезжаешь?")
        return

    if text == "💰 Баланс":
        t = database.get_active_travel(m.chat.id)
        if not t:
            bot.send_message(m.chat.id, "⚠️ Нет активного путешествия. Создай новое!")
            return
        txt = (
            f"💰 Баланс: {t['from_country']} → {t['to_country']}\n"
            f"🏠 {t['balance_home']:.2f} {t['from_currency']}\n"
            f"🌍 {t['balance_foreign']:.2f} {t['to_currency']}\n"
            f"📊 Курс: 1 {t['from_currency']} = {t['rate']:.4f} {t['to_currency']}"
        )
        bot.send_message(m.chat.id, txt)
        return

    if text == "📜 История":
        t = database.get_active_travel(m.chat.id)
        if not t:
            bot.send_message(m.chat.id, "⚠️ Нет активного путешествия.")
            return
        hist = database.get_history(t["id"])
        if not hist:
            bot.send_message(m.chat.id, "📜 История пуста.")
            return
        lines = ["📜 История расходов:"]
        for h in hist:
            lines.append(f"• {h['amount_foreign']:.2f} {t['to_currency']} = {h['amount_home']:.2f} {t['from_currency']} ({h['created_at'][:10]})")
        bot.send_message(m.chat.id, "\n".join(lines))
        return

    if text == "💱 Конвертер":
        t = database.get_active_travel(m.chat.id)
        if t:
            kb = telebot.types.InlineKeyboardMarkup(row_width=1)
            kb.add(
                telebot.types.InlineKeyboardButton(
                    f"{t['from_currency']} → {t['to_currency']}",
                    callback_data=f"conv:{t['from_currency']}:{t['to_currency']}:{t['rate']}"
                ),
                telebot.types.InlineKeyboardButton(
                    f"{t['to_currency']} → {t['from_currency']}",
                    callback_data=f"conv:{t['to_currency']}:{t['from_currency']}:{1/t['rate']}"
                )
            )
            bot.send_message(
                m.chat.id,
                f"💱 Конвертер для поездки {t['from_country']} → {t['to_country']}\n\n"
                f"Текущий курс: 1 {t['from_currency']} = {t['rate']:.4f} {t['to_currency']}\n\n"
                f"Выбери направление:",
                reply_markup=kb
            )
        else:
            set_state(m.chat.id, "CONVERTER_FROM")
            bot.send_message(m.chat.id, "💱 Конвертер валют\n\n✈️ Из какой валюты конвертируем? (например, Россия)")
        return

    if text == "📚 Мои поездки":
        trips = database.get_all_travels(m.chat.id)
        if not trips:
            bot.send_message(m.chat.id, "📚 У тебя пока нет поездок.")
            return
        lines = ["📚 *Все твои поездки:*"]
        for t in trips:
            status = "🟢 активна" if t["is_active"] else "✅ завершена"
            lines.append(f"\n• {t['from_country']} → {t['to_country']} ({status})")
            lines.append(f"  💰 {t['balance_home']:.2f} {t['from_currency']} / {t['balance_foreign']:.2f} {t['to_currency']}")
            lines.append(f"  📅 {t['created_at'][:10]}")
        bot.send_message(m.chat.id, "\n".join(lines), parse_mode="Markdown")
        return

    if text == "🔄 Изменить курс":
        t = database.get_active_travel(m.chat.id)
        if not t:
            bot.send_message(m.chat.id, "⚠️ Сначала создай путешествие!")
            return
        set_state(m.chat.id, "SET_RATE_MANUAL", {
            "from_currency": t["from_currency"],
            "to_currency": t["to_currency"],
            "travel_id": t["id"]
        })
        bot.send_message(
            m.chat.id,
            f"🔄 Текущий курс: 1 {t['from_currency']} = {t['rate']:.4f} {t['to_currency']}\n\n"
            f"Введи новый курс вручную:"
        )
        return

    if text == "🏁 Завершить":
        t = database.get_active_travel(m.chat.id)
        if not t:
            bot.send_message(m.chat.id, "⚠️ Нет активного путешествия.")
            return
        set_state(m.chat.id, "CONFIRM_CLOSE", {"travel_id": t["id"]})
        bot.send_message(
            m.chat.id,
            f"🏁 Завершить путешествие {t['from_country']} → {t['to_country']}?\n\n"
            f"💾 *Сохранить* — поездка останется в истории\n"
            f"🗑 *Удалить* — удалить поездку и все траты\n"
            f"↩️ *Отмена* — продолжить путешествие",
            reply_markup=yes_no_save_menu()
        )
        return

    if text == "➡️ Продолжить путешествие":
        t = database.get_active_travel(m.chat.id)
        if not t:
            bot.send_message(m.chat.id, "⚠️ Сначала создай путешествие через кнопку 🆕 Новое путешествие!")
            return
        clear_state(m.chat.id)
        bot.send_message(
            m.chat.id,
            f"➡️ Отлично, продолжаем путешествие {t['from_country']} → {t['to_country']}!\n\n"
            f"📊 Текущий курс: 1 {t['from_currency']} = {t['rate']:.4f} {t['to_currency']}\n"
            f"💰 Остаток: {t['balance_foreign']:.2f} {t['to_currency']}\n\n"
            f"Просто напиши число — я учту это как расход в {t['to_currency']}:",
            reply_markup=reply_keyboard()
        )
        return

# === ОБРАБОТКА ТЕКСТА ===

@bot.message_handler(func=lambda m: True)
def handle_text(m):
    state = get_state(m.chat.id)["state"]
    text = m.text.strip()
    # Заменяем запятую на точку для чисел (0,055 → 0.055)
    text = text.replace(",", ".")

    # Умная обработка "start" и "меню"
    if text.lower() in ["start", "меню", "menu", "главное меню"]:
        clear_state(m.chat.id)
        bot.send_message(m.chat.id, "👋 Главное меню:", reply_markup=reply_keyboard())
        return

    # Конвертер - ввод страны отправления
    if state == "CONVERTER_FROM":
        from_c = guess_currency(text)
        set_state(m.chat.id, "CONVERTER_TO", {"from_country": text, "from_currency": from_c})
        bot.send_message(m.chat.id, f"🌍 В какую валюту конвертируем? (например, Китай)")
        return

    # Конвертер - ввод страны назначения
    if state == "CONVERTER_TO":
        data = get_state(m.chat.id)["data"]
        data["to_country"] = text
        to_c = guess_currency(text)
        data["to_currency"] = to_c

        try:
            rates = current_api.get_current_rate(data["from_currency"], [to_c])
            rate = rates.get(to_c)
            if not rate:
                raise Exception("Валюта не найдена")
        except Exception as e:
            bot.send_message(m.chat.id, f"⚠️ Ошибка API: {e}")
            clear_state(m.chat.id)
            return

        data["rate"] = rate
        set_state(m.chat.id, "CONVERTER_AMOUNT", data)
        bot.send_message(
            m.chat.id,
            f"💱 Курс: 1 {data['from_currency']} = {rate:.4f} {to_c}\n\n"
            f"Введи сумму в {data['from_currency']}:"
        )
        return

    # Конвертер - ввод суммы
    if state == "CONVERTER_AMOUNT":
        try:
            amount = float(text)
        except ValueError:
            bot.send_message(m.chat.id, "❌ Введи число.")
            return

        data = get_state(m.chat.id)["data"]
        result = round(amount * data["rate"], 2)

        clear_state(m.chat.id)
        bot.send_message(
            m.chat.id,
            f"💱 Результат конвертации:\n\n"
            f"{amount:.2f} {data['from_currency']} = {result:.2f} {data['to_currency']}\n\n"
            f"Курс: 1 {data['from_currency']} = {data['rate']:.4f} {data['to_currency']}",
            reply_markup=reply_keyboard()
        )
        return

    if state == "ASK_FROM":
        set_state(m.chat.id, "ASK_TO", {"from_country": text})
        bot.send_message(m.chat.id, "🌍 Куда летишь?")
        return

    if state == "ASK_TO":
        data = get_state(m.chat.id)["data"]
        data["to_country"] = text
        from_c = guess_currency(data["from_country"])
        to_c = guess_currency(data["to_country"])
        data["from_currency"] = from_c
        data["to_currency"] = to_c

        try:
            rates = current_api.get_current_rate(from_c, [to_c])
            rate = rates.get(to_c)
            if not rate:
                raise Exception("Валюта не найдена")
        except Exception as e:
            bot.send_message(m.chat.id, f"⚠️ Ошибка API: {e}")
            clear_state(m.chat.id)
            return

        data["rate"] = rate
        set_state(m.chat.id, "CONFIRM_RATE", data)
        bot.send_message(
            m.chat.id,
            f"📊 Курс: 1 {from_c} = {rate:.4f} {to_c}\nПодтверждаешь?",
            reply_markup=yes_no_menu("rate")
        )
        return

    if state == "ASK_AMOUNT":
        try:
            amount = float(text)
        except ValueError:
            bot.send_message(m.chat.id, "❌ Введи число.")
            return
        data = get_state(m.chat.id)["data"]
        bal_f = round(amount * data["rate"], 2)
        database.create_travel(
            m.chat.id, data["from_country"], data["from_currency"],
            data["to_country"], data["to_currency"], data["rate"], amount, bal_f
        )
        clear_state(m.chat.id)
        bot.send_message(
            m.chat.id,
            f"✅ Создано!\n🏠 {amount:.2f} {data['from_currency']}\n🌍 {bal_f:.2f} {data['to_currency']}\n\n"
            f"Теперь просто пиши числа — я буду считать их расходами.",
            reply_markup=reply_keyboard()
        )
        return

    if state == "SET_RATE_MANUAL":
        try:
            new_rate = float(text)
        except ValueError:
            bot.send_message(m.chat.id, "❌ Введи число.")
            return

        data = get_state(m.chat.id)["data"]

        if "travel_id" in data:
            # Изменение курса для существующего путешествия
            database.update_rate(data["travel_id"], new_rate)
            clear_state(m.chat.id)
            bot.send_message(
                m.chat.id,
                f"✅ Курс обновлён!\n\n"
                f"Новый курс: 1 {data['from_currency']} = {new_rate:.4f} {data['to_currency']}\n\n"
                f"Нажми ➡️ Продолжить путешествие, чтобы вводить расходы.",
                reply_markup=reply_keyboard()
            )
            return

        # Новый курс для нового путешествия
        data["rate"] = new_rate
        set_state(m.chat.id, "ASK_AMOUNT", data)
        bot.send_message(m.chat.id, f"📊 Новый курс: {new_rate}\n💵 Введи начальную сумму в {data['from_currency']}:")
        return

    # Обработка расходов (если есть активное путешествие)
    t = database.get_active_travel(m.chat.id)
    if t:
        try:
            amount = float(text)
        except ValueError:
            bot.send_message(m.chat.id, "🤔 Не понял. Используй кнопки внизу 👇")
            return
        amount_home = round(amount / t["rate"], 2)
        set_state(m.chat.id, "CONFIRM_EXPENSE", {"amount": amount, "amount_home": amount_home})
        bot.send_message(
            m.chat.id,
            f"💳 Расход: {amount:.2f} {t['to_currency']} = {amount_home:.2f} {t['from_currency']}\nУчесть?",
            reply_markup=yes_no_menu("expense")
        )
        return

    bot.send_message(m.chat.id, "🤔 Не понял. Используй кнопки 👇", reply_markup=reply_keyboard())

# === INLINE-КНОПКИ ===

@bot.callback_query_handler(func=lambda c: c.data == "newtrip")
def cb_newtrip(call):
    set_state(call.message.chat.id, "ASK_FROM")
    bot.edit_message_text("✈️ Из какой страны выезжаешь?", call.message.chat.id, call.message.message_id)

@bot.callback_query_handler(func=lambda c: c.data == "balance")
def cb_balance(call):
    t = database.get_active_travel(call.message.chat.id)
    if not t:
        bot.answer_callback_query(call.id, "Нет активного путешествия!")
        return
    txt = (
        f"💰 Баланс: {t['from_country']} → {t['to_country']}\n"
        f"🏠 {t['balance_home']:.2f} {t['from_currency']}\n"
        f"🌍 {t['balance_foreign']:.2f} {t['to_currency']}\n"
        f"📊 Курс: 1 {t['from_currency']} = {t['rate']:.4f} {t['to_currency']}"
    )
    bot.edit_message_text(txt, call.message.chat.id, call.message.message_id)

@bot.callback_query_handler(func=lambda c: c.data == "history")
def cb_history(call):
    t = database.get_active_travel(call.message.chat.id)
    if not t:
        bot.answer_callback_query(call.id, "Нет активного путешествия!")
        return
    hist = database.get_history(t["id"])
    if not hist:
        bot.edit_message_text("📜 История пуста.", call.message.chat.id, call.message.message_id)
        return
    lines = ["📜 История:"]
    for h in hist:
        lines.append(f"- {h['amount_foreign']:.2f} {t['to_currency']} ({h['created_at'][:10]})")
    txt = "\n".join(lines)
    bot.edit_message_text(txt, call.message.chat.id, call.message.message_id)

@bot.callback_query_handler(func=lambda c: c.data == "converter")
def cb_converter(call):
    t = database.get_active_travel(call.message.chat.id)
    if t:
        kb = telebot.types.InlineKeyboardMarkup(row_width=1)
        kb.add(
            telebot.types.InlineKeyboardButton(
                f"{t['from_currency']} → {t['to_currency']}",
                callback_data=f"conv:{t['from_currency']}:{t['to_currency']}:{t['rate']}"
            ),
            telebot.types.InlineKeyboardButton(
                f"{t['to_currency']} → {t['from_currency']}",
                callback_data=f"conv:{t['to_currency']}:{t['from_currency']}:{1/t['rate']}"
            )
        )
        bot.edit_message_text(
            f"💱 Конвертер для поездки {t['from_country']} → {t['to_country']}\n\n"
            f"Текущий курс: 1 {t['from_currency']} = {t['rate']:.4f} {t['to_currency']}\n\n"
            f"Выбери направление:",
            call.message.chat.id, call.message.message_id,
            reply_markup=kb
        )
    else:
        set_state(call.message.chat.id, "CONVERTER_FROM")
        bot.edit_message_text("💱 Конвертер валют\n\n✈️ Из какой валюты конвертируем?", call.message.chat.id, call.message.message_id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("conv:"))
def cb_conv_direction(call):
    """Обработка выбора направления конвертации."""
    parts = call.data.split(":")
    from_c = parts[1]
    to_c = parts[2]
    rate = float(parts[3])

    set_state(call.message.chat.id, "CONVERTER_AMOUNT", {
        "from_currency": from_c,
        "to_currency": to_c,
        "rate": rate
    })
    bot.edit_message_text(
        f"💱 Конвертер: {from_c} → {to_c}\n"
        f"Курс: 1 {from_c} = {rate:.4f} {to_c}\n\n"
        f"Введи сумму в {from_c}:",
        call.message.chat.id, call.message.message_id
    )

@bot.callback_query_handler(func=lambda c: c.data == "setrate")
def cb_setrate(call):
    t = database.get_active_travel(call.message.chat.id)
    if not t:
        bot.answer_callback_query(call.id, "Сначала создайте путешествие!", show_alert=True)
        return
    set_state(call.message.chat.id, "SET_RATE_MANUAL", {
        "from_currency": t["from_currency"],
        "to_currency": t["to_currency"],
        "travel_id": t["id"]
    })
    bot.edit_message_text(
        f"🔄 Текущий курс: 1 {t['from_currency']} = {t['rate']:.4f} {t['to_currency']}\n\nВведи новый курс:",
        call.message.chat.id, call.message.message_id
    )

@bot.callback_query_handler(func=lambda c: c.data == "close_trip")
def cb_close_trip(call):
    t = database.get_active_travel(call.message.chat.id)
    if not t:
        bot.answer_callback_query(call.id, "Нет активного путешествия!")
        return
    set_state(call.message.chat.id, "CONFIRM_CLOSE", {"travel_id": t["id"]})
    bot.edit_message_text(
        f"🏁 Завершить {t['from_country']} → {t['to_country']}?",
        call.message.chat.id, call.message.message_id,
        reply_markup=yes_no_save_menu()
    )

@bot.callback_query_handler(func=lambda c: c.data == "all_trips")
def cb_all_trips(call):
    trips = database.get_all_travels(call.message.chat.id)
    if not trips:
        bot.edit_message_text("📚 У тебя пока нет поездок.", call.message.chat.id, call.message.message_id)
        return
    lines = ["📚 *Все твои поездки:*"]
    for t in trips:
        status = "🟢 активна" if t["is_active"] else "✅ завершена"
        lines.append(f"\n• {t['from_country']} → {t['to_country']} ({status})")
        lines.append(f"  💰 {t['balance_home']:.2f} {t['from_currency']} / {t['balance_foreign']:.2f} {t['to_currency']}")
        lines.append(f"  📅 {t['created_at'][:10]}")
    bot.edit_message_text("\n".join(lines), call.message.chat.id, call.message.message_id, parse_mode="Markdown")

@bot.callback_query_handler(func=lambda c: c.data.startswith("rate:"))
def cb_rate(call):
    choice = call.data.split(":")[1]
    data = get_state(call.message.chat.id)["data"]
    if choice == "yes":
        set_state(call.message.chat.id, "ASK_AMOUNT", data)
        bot.edit_message_text(f"💵 Введи сумму в {data['from_currency']}:", call.message.chat.id, call.message.message_id)
    else:
        set_state(call.message.chat.id, "SET_RATE_MANUAL", data)
        bot.edit_message_text("🔢 Введи свой курс:", call.message.chat.id, call.message.message_id)

@bot.callback_query_handler(func=lambda c: c.data.startswith("expense:"))
def cb_expense(call):
    """Безопасная обработка расходов — не падает при нажатии на старые кнопки."""
    choice = call.data.split(":")[1]
    state = get_state(call.message.chat.id)
    data = state.get("data", {})

    # Проверяем, есть ли данные о расходе
    if "amount" not in data:
        bot.answer_callback_query(call.id, "⚠️ Расход уже учтён или отменён!", show_alert=True)
        bot.edit_message_text(
            "⚠️ Это действие уже выполнено. Используй кнопки ниже 👇",
            call.message.chat.id, call.message.message_id,
            reply_markup=reply_keyboard()
        )
        return

    t = database.get_active_travel(call.message.chat.id)
    if not t:
        bot.answer_callback_query(call.id, "Нет активного путешествия!")
        return

    if choice == "yes":
        new_f = round(t["balance_foreign"] - data["amount"], 2)
        new_h = round(t["balance_home"] - data["amount_home"], 2)
        database.update_balance(t["id"], new_h, new_f)
        database.add_expense(t["id"], data["amount"], data["amount_home"])
        clear_state(call.message.chat.id)
        bot.edit_message_text(
            f"✅ Учтено!\n🏠 {new_h:.2f} {t['from_currency']}\n🌍 {new_f:.2f} {t['to_currency']}",
            call.message.chat.id, call.message.message_id, reply_markup=reply_keyboard()
        )
    else:
        clear_state(call.message.chat.id)
        bot.edit_message_text("❌ Отмена.", call.message.chat.id, call.message.message_id, reply_markup=reply_keyboard())

@bot.callback_query_handler(func=lambda c: c.data.startswith("close:"))
def cb_close_confirm(call):
    choice = call.data.split(":")[1]
    data = get_state(call.message.chat.id)["data"]
    travel_id = data.get("travel_id")

    if not travel_id:
        bot.answer_callback_query(call.id, "Путешествие не найдено")
        return

    if choice == "save":
        database.deactivate_travel(travel_id)
        clear_state(call.message.chat.id)
        bot.edit_message_text(
            "✅ Путешествие завершено и сохранено в истории!\n\n"
            "Ты всегда можешь посмотреть его через кнопку 📚 Мои поездки",
            call.message.chat.id, call.message.message_id, reply_markup=reply_keyboard()
        )
    elif choice == "delete":
        database.delete_travel(travel_id)
        clear_state(call.message.chat.id)
        bot.edit_message_text(
            "🗑 Путешествие удалено.",
            call.message.chat.id, call.message.message_id, reply_markup=reply_keyboard()
        )
    else:  # cancel
        clear_state(call.message.chat.id)
        bot.edit_message_text(
            "↩️ Путешествие продолжается!",
            call.message.chat.id, call.message.message_id, reply_markup=reply_keyboard()
        )

if __name__ == "__main__":
    database.init_db()
    print("🤖 Бот запущен...")
    bot.polling(none_stop=True)