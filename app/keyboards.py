from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def countries_keyboard(rows):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=row.name, callback_data=f"country:{row.id}")]
        for row in rows
    ])

def stock_keyboard(rows):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"ID {row.id}", callback_data=f"stock:{row.id}")]
        for row in rows
    ])

def home_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📱 Beli NOKOS", callback_data="nokos")],
        [InlineKeyboardButton(text="🛍 Layanan SMM", callback_data="smm_info")],
    ])
