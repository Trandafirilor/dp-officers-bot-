# DP Officers Telegram Bot

Бот присылает в личные сообщения Telegram **горячие вакансии DP Officers** с сайтов:
- maritime-zone.com
- maritime-union.com
- crewchange.ru

Фильтр: `DP Officer`, `DPO`, `Dynamic Positioning Officer`.

## Быстрый старт локально
1. Установи зависимости:
   ```bash
   pip install -r requirements.txt
   ```
2. Задай переменные окружения и запусти:
   ```bash
   export TOKEN=ТВОЙ_ТОКЕН_БОТА
   export CHAT_ID=ТВОЙ_CHAT_ID
   # не обязательно, интервал в секундах (по умолчанию 1800 = 30 минут)
   export CHECK_INTERVAL=1800
   python dp_bot.py
   ```

## Развёртывание на Render (рекомендуется как Background Worker)
1. Создай новый сервис типа **Background Worker**.
2. Загрузите файлы из архива.
3. В разделе **Environment** добавь переменные:
   - `TOKEN` — токен бота от BotFather
   - `CHAT_ID` — твой Telegram chat_id
   - `CHECK_INTERVAL` — (необязательно) интервал проверки в секундах
4. Укажи **Start Command**:
   ```
   python dp_bot.py
   ```
5. Нажми **Deploy**. Бот будет работать 24/7.

## Примечания по безопасности
- Не храни токен в коде. Используй переменные окружения.
- Если токен когда-либо публиковался — **перегенерируй** его через BotFather.
