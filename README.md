<div align="center">

# NFT Profile Scanner

**Сканер NFT-подарков в профилях Telegram**

![Python](https://img.shields.io/badge/Python%203.11+-3776AB?logo=python&logoColor=white)
![Telethon](https://img.shields.io/badge/Telethon-26A5E4?logo=telegram&logoColor=white)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

</div>

## О проекте

Скрипт работает без списка групп и username-кандидатов. Он получает типы подарков из Telegram, подбирает slug вида `Название-номер`, случайно проверяет номера через Telegram API и сохраняет только те collectible gifts, которые действительно закреплены в профиле. Найденные строки выводятся в консоль и добавляются в `found_nfts.csv`.

Telegram считает slug отдельным идентификатором, поэтому формат `Название-номер` используется здесь как генератор кандидатов: скрипт проверяет slug через API и пропускает несуществующие ссылки. Каталог API включает доступные типы подарков и некоторые подарки, распроданные ранее; полного каталога всех когда-либо выпущенных коллекций Telegram не обещает. Поэтому старые коллекции без доступных подарков или перепродаж могут не попасть в автоматический список.

## Запуск

1. Получи `api_id` и `api_hash` на [my.telegram.org](https://my.telegram.org).
2. Установи зависимость:

   ```bash
   pip install -r requirements.txt
   ```

3. Задай ключи окружения:

   ```bash
   export TG_API_ID="твой_api_id"
   export TG_API_HASH="твой_api_hash"
   ```

4. Запусти сканер:

   ```bash
   python profile_gifts.py
   ```

При первом запуске Telegram попросит войти в аккаунт. Сессия сохранится локально в `.tg_profile_gifts.session`; не передавай этот файл никому.

По умолчанию сканер за запуск проверяет 1000 случайных номеров и сохраняет позицию в `slug_scan_state.json`, чтобы при следующем запуске продолжить. Проверить все номера из найденных диапазонов можно командой:

```bash
python profile_gifts.py --checks 0
```

Скорость регулируется параметром `--delay` (пауза в секундах между ссылками). Результаты лежат в `found_nfts.csv`.

---

<p align="center">Автор: <b>severom</b> · нужен похожий бот? Пишите в Telegram <a href="https://t.me/cunemu"><b>@cunemu</b></a></p>
