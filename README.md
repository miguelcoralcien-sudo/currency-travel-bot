# 💱 Currency Travel Bot — Финансовый помощник для путешествий

Telegram-бот, который помогает путешественникам отслеживать расходы в иностранной валюте, конвертировать валюты по актуальному курсу и вести историю поездок.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Telegram Bot API](https://img.shields.io/badge/Telegram-Bot_API-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 🤖 Как создать своего бота и получить токен (Инструкция)

1. Открой Telegram и найди в поиске бота **@BotFather** (это официальный бот Telegram с синей галочкой).
2. Напиши ему команду `/newbot`.
3. Придумай имя для бота (например, `Мой Финансовый Бот`).
4. Придумай username для бота (должен обязательно заканчиваться на `bot`, например `my_finance_helper_bot`).
5. BotFather пришлет тебе длинный **токен** (набор букв и цифр). Скопируй его!
6. Открой файл `.env` в этом проекте и вставь токен после знака `=`.

---

## 📸 Скриншоты работы бота

### Приветствие и главное меню
![Старт](screenshots/01-start-command.png)

### Создание нового путешествия
![Новое путешествие](screenshots/02-new-trip-button.png)
![Выбор страны](screenshots/03-country-destination.png)
![Подтверждение курса](screenshots/04-api-rate-confirm.png)
![Ввод суммы](screenshots/05-amount-input.png)

### Основные функции
![Баланс](screenshots/06-balance-button.png)
![Внесение расхода](screenshots/07-expense-input.png)
![История трат](screenshots/08-history-button.png)

### Дополнительные возможности
![Конвертер валют](screenshots/09-converter-button.png)
![Изменение курса](screenshots/10-change-rate-button.png)
![Продолжить путешествие](screenshots/11-continue-trip-button.png)
![Завершение поездки](screenshots/12-close-trip-button.png)
![Все поездки](screenshots/13-all-trips-button.png)

---

## ✨ Возможности

- 🌍 **Автоматическое определение валюты** по названию страны (50+ стран)
- 💱 **Конвертация валют в обе стороны** по актуальному курсу ЦБ РФ
- 💰 **Отслеживание баланса** в двух валютах одновременно
- 📜 **История расходов** с датами и суммами
- 🔄 **Ручное изменение курса** (для реальных обменников с комиссией)
- 📚 **Архив поездок** — можно посмотреть завершённые путешествия
- ➡️ **Кнопка "Продолжить путешествие"** — всегда видна для быстрого возврата к тратам
- 🏁 **Завершение поездки** с выбором: сохранить в историю или удалить

---

## 🚀 Установка и запуск

### 1. Клонируйте репозиторий
```bash
git clone https://github.com/miguelcoralcien-sudo/currency-travel-bot.git
cd currency-travel-bot