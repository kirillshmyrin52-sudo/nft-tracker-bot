from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command, CommandObject
from aiogram.enums import ParseMode
from loguru import logger

from services.ton_service import ton_service
from services.eth_service import eth_service
from config import settings

router = Router()


def is_admin(user_id: int) -> bool:
    return user_id in settings.ADMIN_IDS


@router.message(Command("start"))
async def cmd_start(message: Message):
    text = (
        "🔍 <b>NFT Tracker Bot</b>\n\n"
        "Я умею:\n"
        "• Показывать холдеров коллекций (TON + Ethereum)\n"
        "• Проверять NFT на кошельке\n"
        "• Мониторить новые покупки (скоро)\n"
        "• Искать связанные Telegram-аккаунты\n\n"
        "<b>Команды:</b>\n"
        "/holders [сеть] [адрес] — список холдеров\n"
        "/check [сеть] [кошелёк] — NFT на кошельке\n"
        "/add [сеть] [адрес] [название] — добавить коллекцию (админ)\n"
        "/help — справка\n\n"
        "Примеры:\n"
        "<code>/holders ton EQ...адрес</code>\n"
        "<code>/holders eth 0x...контракт</code>\n"
        "<code>/check ton UQ...кошелёк</code>"
    )
    await message.answer(text, parse_mode=ParseMode.HTML)


@router.message(Command("help"))
async def cmd_help(message: Message):
    await cmd_start(message)


@router.message(Command("holders"))
async def cmd_holders(message: Message, command: CommandObject):
    if not command.args:
        await message.answer(
            "Использование:\n"
            "<code>/holders ton EQ...адрес_коллекции</code>\n"
            "<code>/holders eth 0x...контракт</code>",
            parse_mode=ParseMode.HTML
        )
        return

    parts = command.args.strip().split()
    if len(parts) < 2:
        await message.answer("Нужно указать сеть и адрес")
        return

    chain = parts[0].lower()
    address = parts[1]

    await message.answer(f"⏳ Ищу холдеров на <b>{chain.upper()}</b>...")

    holders = []
    if chain in ("ton", "t"):
        holders = await ton_service.get_holders(address, limit=50)
    elif chain in ("eth", "ethereum", "e"):
        holders = await eth_service.get_holders(address, limit=50)
    else:
        await message.answer("Поддерживаемые сети: <code>ton</code> и <code>eth</code>")
        return

    if not holders:
        await message.answer("Холдеры не найдены или ошибка API. Проверь адрес и ключи.")
        return

    # Сортируем по количеству
    holders = sorted(holders, key=lambda x: x["balance"], reverse=True)[:30]

    lines = [f"<b>Холдеры ({len(holders)})</b>\n"]
    for i, h in enumerate(holders, 1):
        wallet_short = h["wallet"][:8] + "..." + h["wallet"][-6:] if len(h["wallet"]) > 20 else h["wallet"]
        lines.append(f"{i}. <code>{wallet_short}</code> — {h['balance']} NFT")

    text = "\n".join(lines)
    if len(text) > 4000:
        text = text[:4000] + "\n..."

    await message.answer(text, parse_mode=ParseMode.HTML)


@router.message(Command("check"))
async def cmd_check(message: Message, command: CommandObject):
    if not command.args:
        await message.answer(
            "Использование:\n"
            "<code>/check ton UQ...кошелёк</code>\n"
            "<code>/check eth 0x...адрес</code>",
            parse_mode=ParseMode.HTML
        )
        return

    parts = command.args.strip().split()
    if len(parts) < 2:
        await message.answer("Нужно указать сеть и кошелёк")
        return

    chain = parts[0].lower()
    wallet = parts[1]

    await message.answer(f"⏳ Смотрю NFT на кошельке...")

    nfts = []
    if chain in ("ton", "t"):
        nfts = await ton_service.get_wallet_nfts(wallet)
    elif chain in ("eth", "ethereum", "e"):
        nfts = await eth_service.get_wallet_nfts(wallet)
    else:
        await message.answer("Поддерживаемые сети: <code>ton</code> и <code>eth</code>")
        return

    if not nfts:
        await message.answer("NFT не найдены или ошибка API.")
        return

    lines = [f"<b>Найдено NFT: {len(nfts)}</b>\n"]
    for i, nft in enumerate(nfts[:20], 1):
        if chain in ("ton", "t"):
            name = nft.get("metadata", {}).get("name") or nft.get("name") or "Без имени"
            coll = nft.get("collection", {}).get("name", "")
        else:
            name = nft.get("name") or nft.get("title") or "Без имени"
            coll = nft.get("contract", {}).get("name", "")

        lines.append(f"{i}. {name}" + (f" ({coll})" if coll else ""))

    text = "\n".join(lines)
    await message.answer(text, parse_mode=ParseMode.HTML)


@router.message(Command("add"))
async def cmd_add(message: Message, command: CommandObject):
    if not is_admin(message.from_user.id):
        await message.answer("Только для админов")
        return

    if not command.args:
        await message.answer(
            "Использование:\n"
            "<code>/add ton EQ...адрес Название коллекции</code>",
            parse_mode=ParseMode.HTML
        )
        return

    # Пока просто подтверждаем, сохранение в БД добавим дальше
    parts = command.args.strip().split(maxsplit=2)
    if len(parts) < 3:
        await message.answer("Формат: /add <сеть> <адрес> <название>")
        return

    chain, address, name = parts
    await message.answer(
        f"✅ Коллекция добавлена (пока в памяти):\n"
        f"Сеть: <b>{chain}</b>\n"
        f"Адрес: <code>{address}</code>\n"
        f"Название: {name}",
        parse_mode=ParseMode.HTML
    )
