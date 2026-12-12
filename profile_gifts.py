#!/usr/bin/env python3
"""Discover Telegram profile NFTs by probing collectible gift slugs."""

from __future__ import annotations

import argparse
import asyncio
import csv
import json
import math
import os
import random
import re
import sys
from dataclasses import dataclass
from pathlib import Path

from telethon import TelegramClient, functions
from telethon.errors import FloodWaitError, RPCError


PAGE_SIZE = 100
STATE_FILE = "slug_scan_state.json"
DEFAULT_OUTPUT = "found_nfts.csv"
CSV_FIELDS = (
    "username",
    "user_id",
    "profile_url",
    "gift_title",
    "gift_number",
    "nft_url",
    "collectible_id",
    "gift_type_id",
)


@dataclass
class GiftCollection:
    title: str
    prefix: str
    gift_id: int
    max_number: int
    start: int = 0
    step: int = 1
    checked: int = 0

    def __post_init__(self) -> None:
        self.max_number = max(1, self.max_number)
        if not (0 <= self.start < self.max_number):
            self._new_permutation()
        elif self.max_number > 1 and (
            not (1 <= self.step < self.max_number)
            or math.gcd(self.step, self.max_number) != 1
        ):
            self._new_permutation()
        self.checked = min(max(0, self.checked), self.max_number)

    def _new_permutation(self) -> None:
        self.start = random.randrange(self.max_number)
        if self.max_number == 1:
            self.step = 0
            return
        while True:
            self.step = random.randrange(1, self.max_number)
            if math.gcd(self.step, self.max_number) == 1:
                break

    @property
    def remaining(self) -> int:
        return self.max_number - self.checked

    def next_number(self) -> int | None:
        if self.checked >= self.max_number:
            return None
        value = ((self.start + self.step * self.checked) % self.max_number) + 1
        self.checked += 1
        return value


def slug_prefixes(title: str) -> list[str]:
    words = re.findall(r"[A-Za-z0-9]+", title)
    if not words:
        return []
    candidates = [
        "".join(word[:1].upper() + word[1:] for word in words),
        "".join(words),
        "".join(words).lower(),
    ]
    return list(dict.fromkeys(candidates))


def parse_slug_prefix(slug: str) -> str | None:
    match = re.fullmatch(r"(.+)-\d+", slug)
    return match.group(1) if match else None


async def api_call(client: TelegramClient, request):
    while True:
        try:
            return await client(request)
        except FloodWaitError as exc:
            print(f"Telegram попросил паузу: {exc.seconds} сек.", file=sys.stderr)
            await asyncio.sleep(exc.seconds + 1)


async def unique_by_slug(client: TelegramClient, slug: str):
    try:
        response = await api_call(
            client,
            functions.payments.GetUniqueStarGiftRequest(slug=slug),
        )
    except RPCError:
        return None
    gift = getattr(response, "gift", None)
    return (response, gift) if gift is not None and "StarGiftUnique" in type(gift).__name__ else None


async def resale_seed(client: TelegramClient, gift_id: int):
    try:
        response = await api_call(
            client,
            functions.payments.GetResaleStarGiftsRequest(
                gift_id=gift_id,
                offset="",
                limit=1,
            ),
        )
    except RPCError:
        return None
    for gift in getattr(response, "gifts", []):
        if "StarGiftUnique" in type(gift).__name__ and getattr(gift, "slug", None):
            return gift
    return None


async def discover_collections(client: TelegramClient) -> list[GiftCollection]:
    catalog = await api_call(client, functions.payments.GetStarGiftsRequest(hash=0))
    collections = []
    seen_prefixes = set()

    for base_gift in getattr(catalog, "gifts", []):
        title = getattr(base_gift, "title", None)
        gift_id = getattr(base_gift, "id", None)
        if not title or gift_id is None:
            continue

        seed = None
        prefix = None
        for candidate in slug_prefixes(title):
            result = await unique_by_slug(client, f"{candidate}-1")
            if result:
                seed, _gift = result
                prefix = candidate
                break

        if seed is None:
            seed_gift = await resale_seed(client, gift_id)
            if seed_gift is not None:
                seed = seed_gift
                prefix = parse_slug_prefix(seed_gift.slug)

        if not prefix or prefix in seen_prefixes:
            continue

        collectible = getattr(seed, "gift", None) if hasattr(seed, "gift") else seed
        number = getattr(collectible, "availability_issued", None)
        if not number:
            number = getattr(collectible, "availability_total", None)
        if not number:
            number = getattr(base_gift, "availability_total", None)
        if not number:
            number = getattr(collectible, "num", None)
        if not number:
            continue

        collections.append(
            GiftCollection(
                title=title,
                prefix=prefix,
                gift_id=gift_id,
                max_number=int(number),
            )
        )
        seen_prefixes.add(prefix)
        print(f"Коллекция: {title} ({prefix}), проверяю номера 1–{int(number)}", file=sys.stderr)

    return collections


def load_scan_state(path: str, collections: list[GiftCollection]) -> None:
    state_path = Path(path)
    if not state_path.exists():
        return
    try:
        saved = json.loads(state_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return
    for collection in collections:
        item = saved.get(collection.prefix)
        if not item or item.get("max_number") != collection.max_number:
            continue
        collection.start = int(item.get("start", 0))
        collection.step = int(item.get("step", 1))
        collection.checked = int(item.get("checked", 0))
        collection.__post_init__()


def save_scan_state(path: str, collections: list[GiftCollection]) -> None:
    data = {
        collection.prefix: {
            "max_number": collection.max_number,
            "start": collection.start,
            "step": collection.step,
            "checked": collection.checked,
        }
        for collection in collections
    }
    target = Path(path)
    temporary = target.with_suffix(target.suffix + ".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(target)


def load_seen(output_path: str) -> set[tuple[int, str]]:
    path = Path(output_path)
    if not path.exists() or path.stat().st_size == 0:
        return set()
    seen = set()
    try:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream):
                if row.get("user_id") and row.get("nft_url"):
                    seen.add((int(row["user_id"]), row["nft_url"]))
    except (OSError, ValueError, csv.Error):
        print(f"Не смог прочитать прежний CSV {path}; начну без дедупликации.", file=sys.stderr)
    return seen


def append_result(row: dict, output_path: str) -> None:
    path = Path(output_path)
    needs_header = not path.exists() or path.stat().st_size == 0
    with path.open("a", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=CSV_FIELDS)
        if needs_header:
            writer.writeheader()
        writer.writerow(row)


def peer_id_and_kind(peer) -> tuple[int | None, str | None]:
    if peer is None:
        return None, None
    name = type(peer).__name__
    if name == "PeerUser":
        return getattr(peer, "user_id", None), "user"
    if name in ("PeerChannel", "PeerChat"):
        return getattr(peer, "channel_id", None) or getattr(peer, "chat_id", None), "chat"
    return None, None


async def resolve_profile_peer(client: TelegramClient, response, peer):
    peer_id, kind = peer_id_and_kind(peer)
    if peer_id is None:
        return None
    entities = getattr(response, "users", []) if kind == "user" else getattr(response, "chats", [])
    entity = next((item for item in entities if getattr(item, "id", None) == peer_id), None)
    if entity is not None:
        return entity
    try:
        return await client.get_entity(peer)
    except (ValueError, RPCError):
        return None


async def gift_is_on_profile(client: TelegramClient, entity, slug: str) -> bool:
    offset = ""
    seen_offsets = set()
    while True:
        response = await api_call(
            client,
            functions.payments.GetSavedStarGiftsRequest(
                peer=entity,
                offset=offset,
                limit=PAGE_SIZE,
                exclude_unsaved=True,
            ),
        )
        for saved in getattr(response, "gifts", []):
            gift = getattr(saved, "gift", None)
            if gift is not None and getattr(gift, "slug", None) == slug:
                return True
        next_offset = getattr(response, "next_offset", None)
        if not next_offset or next_offset in seen_offsets:
            return False
        seen_offsets.add(next_offset)
        offset = next_offset


async def profile_for_gift(client: TelegramClient, response, gift):
    peer = getattr(gift, "host_id", None) or getattr(gift, "owner_id", None)
    if peer is None:
        return None
    entity = await resolve_profile_peer(client, response, peer)
    if entity is None:
        return None
    username = getattr(entity, "username", None)
    if not username:
        return None
    if await gift_is_on_profile(client, entity, gift.slug):
        return entity
    return None


async def inspect_candidate(client: TelegramClient, slug: str, output_path: str, seen: set) -> bool:
    result = await unique_by_slug(client, slug)
    if result is None:
        return False
    response, gift = result
    entity = await profile_for_gift(client, response, gift)
    if entity is None:
        return False

    username = entity.username
    nft_url = f"https://t.me/nft/{gift.slug}"
    identity = (entity.id, nft_url)
    if identity not in seen:
        row = {
            "username": f"@{username}",
            "user_id": entity.id,
            "profile_url": f"https://t.me/{username}",
            "gift_title": getattr(gift, "title", None),
            "gift_number": getattr(gift, "num", None),
            "nft_url": nft_url,
            "collectible_id": getattr(gift, "id", None),
            "gift_type_id": getattr(gift, "gift_id", None),
        }
        append_result(row, output_path)
        seen.add(identity)
        print(
            f"@{username} | https://t.me/{username} | {nft_url}",
            flush=True,
        )
    return True


def arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Генерирует ссылки на collectible gifts и ищет подарки, закреплённые в профилях."
    )
    parser.add_argument("--output", default=DEFAULT_OUTPUT, help="CSV-файл с найденными профилями")
    parser.add_argument("--state", default=STATE_FILE, help="Файл прогресса перебора")
    parser.add_argument("--checks", type=int, default=1000, help="Сколько случайных номеров проверить; 0 — все оставшиеся")
    parser.add_argument("--delay", type=float, default=0.5, help="Пауза между NFT-ссылками, секунд")
    parser.add_argument("--session", default=".tg_profile_gifts", help="Файл локальной Telegram-сессии")
    return parser.parse_args()


async def run(args: argparse.Namespace) -> int:
    api_id_text = os.environ.get("TG_API_ID")
    api_hash = os.environ.get("TG_API_HASH")
    if not api_id_text or not api_hash:
        print("Задай TG_API_ID и TG_API_HASH из my.telegram.org.", file=sys.stderr)
        return 2
    try:
        api_id = int(api_id_text)
    except ValueError:
        print("TG_API_ID должен быть числом.", file=sys.stderr)
        return 2
    if args.checks < 0 or args.delay < 0:
        print("--checks и --delay не могут быть отрицательными.", file=sys.stderr)
        return 2

    client = TelegramClient(args.session, api_id, api_hash)
    async with client:
        if not await client.is_user_authorized():
            await client.start()
        collections = await discover_collections(client)
        if not collections:
            print("Не удалось получить коллекции и верхние номера для проверки.", file=sys.stderr)
            return 1
        load_scan_state(args.state, collections)
        seen = load_seen(args.output)
        remaining = sum(collection.remaining for collection in collections)
        checks = remaining if args.checks == 0 else min(args.checks, remaining)
        if checks == 0:
            print("Все номера в найденных коллекциях уже проверены.", file=sys.stderr)
            return 0

        print(
            f"Старт: проверю {checks} случайных ссылок из {remaining} оставшихся номеров.",
            file=sys.stderr,
        )
        active = [collection for collection in collections if collection.remaining]
        found = 0
        completed = 0
        try:
            while completed < checks and active:
                collection = random.choice(active)
                number = collection.next_number()
                if number is None:
                    active.remove(collection)
                    continue
                slug = f"{collection.prefix}-{number}"
                try:
                    if await inspect_candidate(client, slug, args.output, seen):
                        found += 1
                except FloodWaitError as exc:
                    print(f"Telegram попросил паузу: {exc.seconds} сек.", file=sys.stderr)
                    await asyncio.sleep(exc.seconds + 1)
                except RPCError as exc:
                    print(f"{slug}: API-ошибка {exc}", file=sys.stderr)

                completed += 1
                if completed % 25 == 0:
                    save_scan_state(args.state, collections)
                    print(f"Проверено {completed}/{checks}; найдено профилей: {found}", file=sys.stderr)
                if args.delay:
                    await asyncio.sleep(args.delay)
                active = [collection for collection in active if collection.remaining]
        finally:
            save_scan_state(args.state, collections)

    print(f"Готово. Проверено ссылок: {completed}; найдено профилей: {found}", file=sys.stderr)
    return 0


def main() -> None:
    try:
        raise SystemExit(asyncio.run(run(arguments())))
    except KeyboardInterrupt:
        print("Остановлено; прогресс сохранён.", file=sys.stderr)


if __name__ == "__main__":
    main()
