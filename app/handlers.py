from decimal import Decimal, InvalidOperation
from aiogram import Router, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, CallbackQuery
from sqlalchemy import select, func

from app.config import load_settings
from app.db import Session, Country, NokosStock, Order
from app.keyboards import countries_keyboard, stock_keyboard, home_keyboard

router = Router()
settings = load_settings()

def is_admin(user_id: int) -> bool:
    return user_id in settings.admin_ids

@router.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "𝑬𝑽𝑶𝑵𝑰𝑿 𝑨𝑼𝑻𝑶𝑹𝑫𝑬𝑹\n\nPilih layanan yang ingin kamu gunakan:",
        reply_markup=home_keyboard()
    )

@router.callback_query(F.data == "nokos")
async def choose_country(callback: CallbackQuery):
    async with Session() as session:
        result = await session.scalars(select(Country).where(Country.active.is_(True)).order_by(Country.name))
        countries = list(result)
    if not countries:
        await callback.answer("Stok negara belum tersedia.", show_alert=True)
        return
    await callback.message.edit_text("Pilih negara:", reply_markup=countries_keyboard(countries))
    await callback.answer()

@router.callback_query(F.data.startswith("country:"))
async def choose_stock(callback: CallbackQuery):
    country_id = int(callback.data.split(":", 1)[1])
    async with Session() as session:
        result = await session.scalars(select(NokosStock).where(
            NokosStock.country_id == country_id,
            NokosStock.status == "available"
        ).order_by(NokosStock.id))
        rows = list(result)
    if not rows:
        await callback.answer("Stok nomor di negara ini sedang kosong.", show_alert=True)
        return
    await callback.message.edit_text("Pilih ID nomor yang tersedia:", reply_markup=stock_keyboard(rows))
    await callback.answer()

@router.callback_query(F.data.startswith("stock:"))
async def buy_stock(callback: CallbackQuery):
    stock_id = int(callback.data.split(":", 1)[1])
    async with Session() as session:
        async with session.begin():
            stock = await session.scalar(select(NokosStock).where(
                NokosStock.id == stock_id
            ).with_for_update())
            if stock is None or stock.status != "available":
                await callback.answer("Nomor sudah tidak tersedia.", show_alert=True)
                return
            # Initial scaffold: stock is reserved for admin confirmation, not marked paid.
            stock.status = "reserved"
            session.add(Order(
                user_id=callback.from_user.id,
                kind="nokos",
                item_ref=str(stock.id),
                amount=stock.price,
                status="awaiting_admin_payment"
            ))
            phone_number = stock.phone_number
            price = stock.price
    await callback.message.edit_text(
        f"Permintaan pesanan dibuat.\nNomor: {phone_number}\nHarga: Rp{price:,.0f}\n\nSilakan hubungi admin untuk konfirmasi pembayaran."
    )
    await callback.answer("Pesanan dibuat.")

@router.message(Command("addcountry"))
async def add_country(message: Message):
    if not is_admin(message.from_user.id):
        return
    parts = (message.text or "").split(maxsplit=2)
    if len(parts) != 3:
        await message.answer("Format: /addcountry Nama_Negara KODE")
        return
    name, code = parts[1].replace("_", " "), parts[2].upper()
    async with Session() as session:
        existing = await session.scalar(select(Country).where(Country.code == code))
        if existing:
            await message.answer("Kode negara sudah terdaftar.")
            return
        session.add(Country(name=name, code=code))
        await session.commit()
    await message.answer(f"Negara {name} ({code}) berhasil ditambahkan.")

@router.message(Command("addstock"))
async def add_stock(message: Message):
    if not is_admin(message.from_user.id):
        return
    parts = (message.text or "").split(maxsplit=3)
    if len(parts) != 4:
        await message.answer("Format: /addstock KODE_NEGARA NOMOR HARGA")
        return
    code, number, raw_price = parts[1], parts[2], parts[3]
    try:
        price = Decimal(raw_price)
        if price <= 0:
            raise InvalidOperation
    except InvalidOperation:
        await message.answer("Harga tidak valid.")
        return
    async with Session() as session:
        country = await session.scalar(select(Country).where(Country.code == code.upper()))
        if not country:
            await message.answer("Negara tidak ditemukan. Tambahkan dengan /addcountry dulu.")
            return
        exists = await session.scalar(select(NokosStock).where(NokosStock.phone_number == number))
        if exists:
            await message.answer("Nomor tersebut sudah pernah dimasukkan.")
            return
        session.add(NokosStock(country_id=country.id, phone_number=number, price=price))
        await session.commit()
    await message.answer("Stok berhasil ditambahkan.")

@router.message(Command("stock"))
async def stock_status(message: Message):
    if not is_admin(message.from_user.id):
        return
    async with Session() as session:
        count = await session.scalar(select(func.count()).select_from(NokosStock).where(NokosStock.status == "available"))
    await message.answer(f"Stok tersedia: {count or 0}")

@router.callback_query(F.data == "smm_info")
async def smm_info(callback: CallbackQuery):
    await callback.answer()
    await callback.message.answer(
        "Integrasi SMM Medanpedia akan diaktifkan setelah endpoint dan format API akun dikonfirmasi."
    )
