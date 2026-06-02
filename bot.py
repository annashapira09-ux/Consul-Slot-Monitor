from __future__ import annotations

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.filters import Command, CommandObject
from aiogram.types import Message
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import BOT_TOKEN, CHECK_INTERVAL_MINUTES
from checker import CHECKERS
from storage import CONSULATES, subscribe, unsubscribe, subscribers_for, subscriptions_of

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger(__name__)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

CONSULATE_NAMES = {"uk": "Великобритания", "ch": "Швейцария"}

_last_state: dict[str, bool] = {c: False for c in CONSULATES}


@dp.message(Command("start"))
async def cmd_start(message: Message) -> None:
    await message.answer(
        "Привет! Я отслеживаю свободные слоты записи в консульствах Москвы.\n\n"
        "Команды:\n"
        "/subscribe uk — подписаться на UK\n"
        "/subscribe ch — подписаться на Швейцарию\n"
        "/unsubscribe — отписаться от всего\n"
        "/status — посмотреть текущие подписки"
    )


@dp.message(Command("subscribe"))
async def cmd_subscribe(message: Message, command: CommandObject) -> None:
    arg = (command.args or "").strip().lower()
    if arg not in CONSULATES:
        await message.answer("Укажи консульство: /subscribe uk или /subscribe ch")
        return
    ok = subscribe(message.from_user.id, arg)
    name = CONSULATE_NAMES[arg]
    await message.answer(f"Подписка на {name} {'оформлена ✅' if ok else 'уже была активна'}")


@dp.message(Command("unsubscribe"))
async def cmd_unsubscribe(message: Message) -> None:
    removed = unsubscribe(message.from_user.id)
    if removed:
        await message.answer(f"Отписан от {removed} рассылки(ок)")
    else:
        await message.answer("Активных подписок не было")


@dp.message(Command("status"))
async def cmd_status(message: Message) -> None:
    subs = subscriptions_of(message.from_user.id)
    if not subs:
        await message.answer("Подписок нет. Используй /subscribe uk или /subscribe ch")
        return
    names = ", ".join(CONSULATE_NAMES[c] for c in subs)
    await message.answer(f"Активные подписки: {names}")


async def run_checks() -> None:
    for code, fn in CHECKERS.items():
        try:
            result = await fn()
        except Exception:
            logger.exception("Checker %s failed", code)
            continue

        was_available = _last_state[code]
        _last_state[code] = result.available

        if result.available and not was_available:
            text = f"🎉 {CONSULATE_NAMES[code]}: появились слоты!\n{result.message}"
            for uid in subscribers_for(code):
                try:
                    await bot.send_message(uid, text)
                except Exception:
                    logger.exception("Failed to notify user %s", uid)


async def main() -> None:
    scheduler = AsyncIOScheduler()
    scheduler.add_job(run_checks, "interval", minutes=CHECK_INTERVAL_MINUTES, next_run_time=None)
    scheduler.start()
    logger.info("Scheduler started, interval=%s min", CHECK_INTERVAL_MINUTES)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
