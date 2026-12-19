<p align="center">
  <a id="top"></a>
  <picture>
    <source media="(max-width: 576px) and (prefers-color-scheme: light)" srcset="docs/readme/compact-light.svg">
    <source media="(max-width: 576px)" srcset="docs/readme/compact.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/readme/cover-light.svg">
    <img src="docs/readme/cover.svg" alt="NFT Profile Scanner — Подарки в профилях" width="100%">
  </picture>
</p>

<p align="center">
  <a href="#start"><img src="docs/readme/start-sky.svg" alt="Запуск" width="112"></a> &nbsp;
  <a href="https://github.com/rnsnwk-afk/nft-profile-scanner/archive/refs/heads/main.zip"><img src="docs/readme/zip.svg" alt="Скачать ZIP" width="147"></a> &nbsp;
  <a href="https://rnsnwk-afk.github.io/nft-profile-scanner/"><img src="docs/showcase/site.svg" alt="Обзор" width="115"></a>
</p>

<p align="center"><strong>Сканер NFT-подарков в профилях Telegram</strong></p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Telethon-26A5E4?logo=telegram&logoColor=white" alt="Telethon">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-View_and_Reference-lightgrey" alt="View and Reference License"></a>
</p>

<p align="center">
  <a href="#stats">Статистика</a> · <a href="https://github.com/rnsnwk-afk/nft-profile-scanner/discussions">Обсуждения</a> · <a href="https://github.com/rnsnwk-afk/nft-profile-scanner/releases">Релизы</a>
</p>

<p align="center">
  <a href="https://rnsnwk-afk.github.io/nft-profile-scanner/#flow"><picture><source media="(prefers-color-scheme: light)" srcset="docs/showcase/demo-light.svg"><img src="docs/showcase/demo.svg" alt="Профиль → Проверка → Подарки" width="100%"></picture></a>
</p>

## <a><img src="docs/readme/scan.svg" width="35" alt="" align="absmiddle"></a>О проекте

Скрипт работает без списка групп и username-кандидатов. Он получает типы подарков из Telegram, подбирает slug вида `Название-номер`, случайно проверяет номера через Telegram API и сохраняет только те collectible gifts, которые действительно закреплены в профиле. Найденные строки выводятся в консоль и добавляются в `found_nfts.csv`.

Telegram считает slug отдельным идентификатором, поэтому формат `Название-номер` используется здесь как генератор кандидатов: скрипт проверяет slug через API и пропускает несуществующие ссылки. Каталог API включает доступные типы подарков и некоторые подарки, распроданные ранее; полного каталога всех когда-либо выпущенных коллекций Telegram не обещает. Поэтому старые коллекции без доступных подарков или перепродаж могут не попасть в автоматический список.

<a id="start"></a>

## <a><img src="docs/readme/terminal.svg" width="35" alt="" align="absmiddle"></a>Запуск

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

<p align="center">
  <a href="https://t.me/cunemu"><img src="docs/readme/dm-sky.svg" alt="Написать в Telegram" width="222"></a>
</p>

<p align="center">
  <img src="docs/showcase/line.svg" alt="" width="100%">
</p>

<a id="stats"></a>

<details>
<summary><strong>Статистика проекта · языки, коммиты и календарь</strong></summary>

<p align="center">
  <a href="https://github.com/rnsnwk-afk/nft-profile-scanner/stargazers"><img src="https://img.shields.io/github/stars/rnsnwk-afk/nft-profile-scanner?style=flat&amp;label=%D0%B7%D0%B2%D1%91%D0%B7%D0%B4%D1%8B&amp;labelColor=202E3D&amp;color=68dbfa" alt="Звёзды GitHub"></a>
  <a href="https://github.com/rnsnwk-afk/nft-profile-scanner/forks"><img src="https://img.shields.io/github/forks/rnsnwk-afk/nft-profile-scanner?style=flat&amp;label=%D1%84%D0%BE%D1%80%D0%BA%D0%B8&amp;labelColor=202E3D&amp;color=68dbfa" alt="Форки GitHub"></a>
  <a href="https://github.com/rnsnwk-afk/nft-profile-scanner/commits/main/"><img src="https://img.shields.io/github/last-commit/rnsnwk-afk/nft-profile-scanner/main?style=flat&amp;label=%D0%BA%D0%BE%D0%BC%D0%BC%D0%B8%D1%82&amp;labelColor=202E3D&amp;color=68dbfa" alt="Последнее изменение в main"></a>
  <a href="https://github.com/rnsnwk-afk/nft-profile-scanner/tree/main"><img src="https://img.shields.io/github/repo-size/rnsnwk-afk/nft-profile-scanner?style=flat&amp;label=%D1%80%D0%B0%D0%B7%D0%BC%D0%B5%D1%80&amp;labelColor=202E3D&amp;color=68dbfa" alt="Размер репозитория"></a>
  <a href="https://github.com/rnsnwk-afk/nft-profile-scanner/releases"><img src="https://img.shields.io/github/downloads/rnsnwk-afk/nft-profile-scanner/total?style=flat&amp;label=%D0%B7%D0%B0%D0%B3%D1%80%D1%83%D0%B7%D0%BA%D0%B8&amp;labelColor=202E3D&amp;color=68dbfa" alt="Загрузки вложений релизов"></a>
  <a href="https://github.com/rnsnwk-afk/nft-profile-scanner/actions"><img src="https://github.com/rnsnwk-afk/nft-profile-scanner/actions/workflows/pages/pages-build-deployment/badge.svg" alt="Публикация сайта"></a>
</p>

<p align="center">
  <a href="https://rnsnwk-afk.github.io/nft-profile-scanner/#stats"><picture><source media="(prefers-color-scheme: light)" srcset="docs/showcase/chart-light.svg"><img src="docs/showcase/chart.svg" alt="5 коммитов в main. Языки проекта — Python" width="100%"></picture></a>
</p>

<p align="center">
  <a href="https://rnsnwk-afk.github.io/nft-profile-scanner/#stats"><picture><source media="(prefers-color-scheme: light)" srcset="docs/showcase/grid-light.svg"><img src="docs/showcase/grid.svg" alt="Календарь активности. Активных дней — 2, рекорд подряд — 1" width="100%"></picture></a>
</p>

<p align="center">
  <a href="https://rnsnwk-afk.github.io/nft-profile-scanner/#stats"><picture><source media="(prefers-color-scheme: light)" srcset="docs/showcase/events-light.svg"><img src="docs/showcase/events.svg" alt="Коммиты за последние 30 дней — 5" width="100%"></picture></a>
</p>

<p align="center">
  <a href="https://github.com/rnsnwk-afk/nft-profile-scanner/tree/main"><picture><source media="(prefers-color-scheme: light)" srcset="docs/showcase/terminal-light.svg"><img src="docs/showcase/terminal.svg" alt="Клонировать nft-profile-scanner через Git" width="100%"></picture></a>
</p>

Данные на 19 декабря 2026 г. Учтены коммиты в [основной ветке](https://github.com/rnsnwk-afk/nft-profile-scanner/commits/main/). Доли языков рассчитаны по объёму кода в GitHub Linguist.

<p align="center">
  <a href="https://rnsnwk-afk.github.io/nft-profile-scanner/#stats">Статистика на сайте</a> · <a href="https://github.com/rnsnwk-afk/nft-profile-scanner/activity">Активность</a> · <a href="https://github.com/rnsnwk-afk/nft-profile-scanner/actions">Сборки</a> · <a href="https://github.com/rnsnwk-afk/nft-profile-scanner/releases">Релизы</a>
</p>

</details>

<p align="center">
  <a href="https://rnsnwk-afk.github.io/rnsnwk-afk/"><picture><source media="(prefers-color-scheme: light)" srcset="docs/showcase/chase-light.svg"><img src="docs/showcase/chase.svg" alt="Все проекты severom" width="100%"></picture></a>
</p>

<p align="center">
  <a href="https://github.com/rnsnwk-afk/nft-profile-scanner/discussions"><img src="docs/showcase/discuss.svg" alt="Обсудить" width="133"></a> &nbsp; <a href="https://github.com/rnsnwk-afk/nft-profile-scanner/releases/tag/showcase-2026.12"><img src="docs/showcase/assets.svg" alt="Оформление" width="161"></a>
</p>

<p align="center">
  <a href="https://rnsnwk-afk.github.io/rnsnwk-afk/">Портфолио</a> · <a href="https://github.com/rnsnwk-afk/nft-profile-scanner/releases">Релизы</a> · <a href="LICENSE">Лицензия</a> · <a href="docs/showcase/README.md">Об оформлении</a>
</p>

<p align="center">
  <a href="#top"><picture><source media="(prefers-color-scheme: light)" srcset="docs/showcase/footer-light.svg"><img src="docs/showcase/footer.svg" alt="Наверх" width="100%"></picture></a>
</p>
