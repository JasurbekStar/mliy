import asyncio
import logging
import re
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardRemove,
)
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

# Tokenni o'zingizniki bilan almashtiring
API_TOKEN = '8080705094:AAHt56XJfxJ3ET5bwj7hPnGBVSMgSW0aS-Q'

logging.basicConfig(level=logging.INFO)


# States
class SearchStates(StatesGroup):
    waiting_for_search = State()


class AdminStates(StatesGroup):
    waiting_for_password = State()
    menu = State()
    edit_select_dish = State()
    edit_select_field = State()
    edit_enter_value = State()
    delete_select_dish = State()
    add_select_category = State()
    add_enter_name = State()
    add_enter_description = State()
    add_enter_ingredients = State()
    add_enter_time = State()


# Admin sozlamalari
ADMIN_PASSWORD = "Asomiddin"
ADMIN_CANCEL_TEXT = "🔚 Bekor qilish"
ADMIN_EXIT_TEXT = "🔚 Admin paneldan chiqish"


# Ma'lumotlar bazasi
FOODS_DATA = {
    'milliy_taomlar': {
        'name': '🍛 Milliy Taomlar',
        'items': {
            'osh': {
                'name': 'Osh',
                'description': "O'zbekistonning eng mashhur milliy taomi. Guruch, go'sht, sabzi va ziravorlardan tayyorlanadi.",
                'ingredients': "Guruch, qo'y go'shti, sabzi, piyoz, o'simlik yog'i, zira, sarimsoq",
                'time': "2-3 soat"
            },
            'lagmon': {
                'name': "Lag'mon",
                'description': "Qo'lda cho'zilgan xamirdan tayyorlangan sho'rva. Go'sht va ko'plab sabzavotlar bilan.",
                'ingredients': "Un, go'sht, pomidor, karam, baqlajon, bulgari qalampir, ziravorlar",
                'time': "1.5 soat"
            },
            'manti': {
                'name': 'Manti',
                'description': "Bug'da pishirilgan xamir xo'rjini. Ichiga go'sht va piyoz qilinadi.",
                'ingredients': "Un, go'sht, piyoz, qora murch, zira",
                'time': "1 soat"
            },
            'somsa': {
                'name': 'Somsa',
                'description': "Tandirda yoki duxovkada pishirilgan qovoq xamir. Ichiga go'sht yoki sabzavot solinadi.",
                'ingredients': "Un, go'sht, piyoz, qo'y dumi yog'i, zira",
                'time': "1 soat"
            },
            'shashlik': {
                'name': 'Shashlik',
                'description': "Cho'g'da pishirilgan marinadlangan go'sht. Piyoz va ziravorlar bilan.",
                'ingredients': "Qo'y go'shti, piyoz, sirka, ziravorlar",
                'time': "30 daqiqa + marinadlash"
            },
            'noxat_shorva': {
                'name': "No'xat sho'rva",
                'description': "No'xatdan tayyorlangan an'anaviy sho'rva. Go'sht va sabzavotlar bilan.",
                'ingredients': "No'xat, go'sht, sabzi, piyoz, pomidor",
                'time': "2 soat"
            }
        }
    },
    'salatlar': {
        'name': '🥗 Salatlar',
        'items': {
            'achichiq': {
                'name': 'Achichiq',
                'description': "O'zbekcha pomidor va bodring salati. Yangi ko'katlar bilan.",
                'ingredients': "Pomidor, bodring, piyoz, ko'kat, sirka, o'simlik yog'i",
                'time': "10 daqiqa"
            },
            'toshkent_salat': {
                'name': 'Toshkent salati',
                'description': "Tovuq go'shti va sabzavotlardan tayyorlangan salat.",
                'ingredients': "Tovuq go'shti, tuxum, kartoshka, bodring, mayonez",
                'time': "30 daqiqa"
            },
            'shakarob': {
                'name': 'Shakarob',
                'description': "Pomidor va piyozdan oddiy lekin mazali salat.",
                'ingredients': "Pomidor, piyoz, ko'kat, tuz",
                'time': "5 daqiqa"
            },
            'morkov_salat': {
                'name': 'Morkov salati',
                'description': "Koreys uslubida tayyorlangan sabzi salati.",
                'ingredients': "Sabzi, sarimsoq, achchiq qalampir, sirka, ziravorlar",
                'time': "20 daqiqa + ushlab turish"
            }
        }
    },
    'ichimliklar': {
        'name': '☕ Ichimliklar',
        'items': {
            'kok_choy': {
                'name': "Ko'k choy",
                'description': "O'zbekistonda eng ko'p iste'mol qilinadigan ichimlik. Issiq yoki sovuq holda ichiladi.",
                'ingredients': "Ko'k choy barglari, qaynoq suv",
                'time': "5 daqiqa"
            },
            'qora_choy': {
                'name': 'Qora choy',
                'description': "Kuchli va aromatli choy. Ko'pincha non bilan ichiladi.",
                'ingredients': "Qora choy barglari, qaynoq suv",
                'time': "5 daqiqa"
            },
            'ayron': {
                'name': 'Ayron',
                'description': "Qatiqdan tayyorlangan samarali ichimlik. Yozda juda yaxshi sovutadi.",
                'ingredients': "Qatiq, suv, tuz",
                'time': "5 daqiqa"
            },
            'kompot': {
                'name': 'Kompot',
                'description': "Quritilgan mevalardan qaynatilgan shirin ichimlik.",
                'ingredients': "Quritilgan olma, o'rik, uzum, shakar",
                'time': "30 daqiqa"
            },
            'kofe': {
                'name': 'Kofe',
                'description': "O'rta Osiyo uslubida tayyorlangan qahva. Ko'pincha ziravorlar qo'shiladi.",
                'ingredients': "Qahva, suv, ziravorlar (ixtiyoriy)",
                'time': "10 daqiqa"
            }
        }
    },
    'shirinliklar': {
        'name': '🍰 Shirinliklar',
        'items': {
            'halva': {
                'name': 'Halva',
                'description': "Kungaboqar yoki susam urug'idan tayyorlangan an'anaviy shirinlik.",
                'ingredients': "Kungaboqar urug'i yoki susam, shakar, un",
                'time': "1 soat"
            },
            'chak_chak': {
                'name': 'Chak-chak',
                'description': "Asal bilan qoplangan qovurilgan xamir bo'laklari.",
                'ingredients': "Un, tuxum, shakar, asal",
                'time': "45 daqiqa"
            },
            'novvot': {
                'name': 'Novvot',
                'description': "Shakardan yasalgan rangli va turli shakldagi shirinliklar.",
                'ingredients': "Shakar, suv, lazzatlandirgichlar, ranglar",
                'time': "2 soat"
            },
            'pahlava': {
                'name': 'Pahlava',
                'description': "Ko'p qatlamli xamir va yong'oq bilan tayyorlangan shirinlik. Asal yoki shakar siropi bilan.",
                'ingredients': "Un, yog', yong'oq, asal, shakar",
                'time': "1.5 soat"
            },
            'sumalak': {
                'name': 'Sumalak',
                'description': "Navruz bayramida tayyorlanadigan bug'doy unidan qaynatilgan maxsus shirinlik.",
                'ingredients': "Bug'doy uni, un, o'simlik yog'i",
                'time': "24 soat"
            }
        }
    }
}


CATEGORY_NAME_TO_KEY = {}
DISH_NAME_TO_KEYS = {}
BACK_TO_MAIN_BUTTONS = {"⬅️ Bosh menyu", "🏠 Bosh menyu"}


def refresh_indexes():
    """Kategoriya va taom nomlari bo'yicha xaritalarni yangilash"""
    CATEGORY_NAME_TO_KEY.clear()
    CATEGORY_NAME_TO_KEY.update({
        category['name']: key
        for key, category in FOODS_DATA.items()
    })

    DISH_NAME_TO_KEYS.clear()
    DISH_NAME_TO_KEYS.update({
        dish['name']: (category_key, dish_key)
        for category_key, category in FOODS_DATA.items()
        for dish_key, dish in category['items'].items()
    })


refresh_indexes()


def is_category_button(text: str | None) -> bool:
    return bool(text and text in CATEGORY_NAME_TO_KEY)


def is_dish_button(text: str | None) -> bool:
    return bool(text and text in DISH_NAME_TO_KEYS)


def is_back_button(text: str | None) -> bool:
    return bool(text and text in BACK_TO_MAIN_BUTTONS)


def build_menu_text():
    """Menyudagi kategoriyalarni va namunaviy taomlarni chiqarish"""
    lines = ["📋 <b>Asosiy menyu:</b>"]
    for idx, (category_key, category) in enumerate(FOODS_DATA.items(), start=1):
        dishes = ", ".join(item['name'] for item in category['items'].values())
        lines.append(f"{idx}. {category['name']} – {dishes}")
    return "\n".join(lines)


# Keyboard yaratish funksiyalari
def get_main_keyboard():
    """Asosiy menyu klaviaturasi"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🍛 Milliy Taomlar"), KeyboardButton(text="🥗 Salatlar")],
            [KeyboardButton(text="☕ Ichimliklar"), KeyboardButton(text="🍰 Shirinliklar")],
            [KeyboardButton(text="🔍 Qidiruv")]
        ],
        resize_keyboard=True
    )
    return keyboard


def get_category_keyboard(category):
    """Kategoriya ichidagi taomlar klaviaturasi"""
    items = FOODS_DATA[category]['items']
    buttons = []
    row = []

    for item in items.values():
        row.append(KeyboardButton(text=item['name']))
        if len(row) == 2:
            buttons.append(row)
            row = []

    if row:
        buttons.append(row)

    buttons.append([KeyboardButton(text="⬅️ Bosh menyu")])
    buttons.append([KeyboardButton(text="🔍 Qidiruv")])

    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)


def get_admin_keyboard():
    """Admin panel klaviaturasi"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📋 Taomlar ro'yxati"), KeyboardButton(text="📦 Kategoriyalar")],
            [KeyboardButton(text="✏️ Retseptni o'zgartirish"), KeyboardButton(text="🗑 Taomni o'chirish")],
            [KeyboardButton(text="➕ Yangi taom qo'shish")],
            [KeyboardButton(text="🔚 Admin paneldan chiqish")]
        ],
        resize_keyboard=True
    )


def get_admin_field_keyboard():
    """Admin uchun o'zgartiriladigan maydonlarni tanlash klaviaturasi"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Nom"), KeyboardButton(text="Tavsif")],
            [KeyboardButton(text="Ingredientlar"), KeyboardButton(text="Vaqt")],
            [KeyboardButton(text="🔚 Bekor qilish")]
        ],
        resize_keyboard=True
    )


def get_category_selection_keyboard():
    """Admin uchun kategoriya tanlash klaviaturasi"""
    buttons = []
    row = []
    for category in FOODS_DATA.values():
        row.append(KeyboardButton(text=category['name']))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([KeyboardButton(text="🔚 Bekor qilish")])
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)


def build_search_keyboard(results):
    """Qidiruv natijalari uchun klaviatura"""
    buttons = []
    row = []

    for result in results:
        row.append(KeyboardButton(text=result['data']['name']))
        if len(row) == 2:
            buttons.append(row)
            row = []

    if row:
        buttons.append(row)

    buttons.append([KeyboardButton(text="⬅️ Bosh menyu")])
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)


def get_all_dishes_keyboard(include_cancel=True):
    """Barcha taomlar uchun tanlash klaviaturasi"""
    buttons = []
    row = []
    for dish_name in sorted(DISH_NAME_TO_KEYS.keys()):
        row.append(KeyboardButton(text=dish_name))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    if include_cancel:
        buttons.append([KeyboardButton(text=ADMIN_CANCEL_TEXT)])
    return ReplyKeyboardMarkup(keyboard=buttons, resize_keyboard=True)


def list_all_dishes():
    """Barcha taomlarni chiroyli ko'rinishda qaytaradi"""
    lines = ["<b>📋 Taomlar ro'yxati</b>"]
    for category in FOODS_DATA.values():
        lines.append(f"\n{category['name']}:")
        for dish in category['items'].values():
            lines.append(f" • {dish['name']}")
    return "\n".join(lines)


def list_categories():
    """Kategoriyalar haqida qisqacha ma'lumot"""
    lines = ["<b>📦 Kategoriyalar</b>"]
    for category in FOODS_DATA.values():
        lines.append(f"{category['name']} ({len(category['items'])} ta taom)")
    return "\n".join(lines)


def slugify(name: str):
    """Taom kalitini avtomatik shakllantirish"""
    slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
    return slug or "yangi_taom"


def format_dish_info(dish_data):
    """Taom ma'lumotlarini formatlash"""
    text = f"<b>🍽 {dish_data['name']}</b>\n\n"
    text += f"📖 <b>Tavsif:</b>\n{dish_data['description']}\n\n"
    text += f"📝 <b>Ingredientlar:</b>\n{dish_data['ingredients']}\n\n"
    text += f"⏱ <b>Tayyorlash vaqti:</b> {dish_data['time']}"
    return text


# Handlerlar
async def cmd_login(message: Message, state: FSMContext):
    """Admin panelga kirish"""
    await state.set_state(AdminStates.waiting_for_password)
    await message.answer(
        "🛡 <b>Admin panel</b>\n\nIltimos, parolni kiriting:",
        parse_mode="HTML",
        reply_markup=ReplyKeyboardRemove()
    )


async def handle_admin_keyword(message: Message):
    """Admin so'zi yuborilganda"""
    if message.text.lower() != "admin":
        return
    await message.answer(
        "🛡 Admin panelga kirish uchun /login buyrug'ini yuboring.",
        parse_mode="HTML"
    )


async def process_admin_password(message: Message, state: FSMContext):
    """Admin parolini tekshirish"""
    password = message.text.strip()

    if password == ADMIN_PASSWORD:
        await state.set_state(AdminStates.menu)
        await message.answer(
            "✅ Parol tasdiqlandi. Admin panelga xush kelibsiz!",
            reply_markup=get_admin_keyboard(),
            parse_mode="HTML"
        )
    else:
        await state.clear()
        await message.answer(
            "❌ Parol noto'g'ri. Qayta urinib ko'rish uchun /login yuboring.",
            reply_markup=get_main_keyboard(),
            parse_mode="HTML"
        )


async def go_to_admin_menu(message: Message, state: FSMContext, text: str):
    """Admin menyusiga qaytish"""
    await state.set_state(AdminStates.menu)
    await message.answer(
        text,
        reply_markup=get_admin_keyboard(),
        parse_mode="HTML"
    )


async def admin_exit(message: Message, state: FSMContext):
    """Admin paneldan chiqish"""
    await state.clear()
    await message.answer(
        "🔚 Admin paneldan chiqildi.",
        reply_markup=get_main_keyboard(),
        parse_mode="HTML"
    )


async def admin_list_dishes(message: Message, state: FSMContext):
    """Barcha taomlarni ko'rsatish"""
    await state.set_state(AdminStates.menu)
    await message.answer(
        list_all_dishes(),
        reply_markup=get_admin_keyboard(),
        parse_mode="HTML"
    )


async def admin_list_categories(message: Message, state: FSMContext):
    """Kategoriyalarni ko'rsatish"""
    await state.set_state(AdminStates.menu)
    await message.answer(
        list_categories(),
        reply_markup=get_admin_keyboard(),
        parse_mode="HTML"
    )


async def admin_start_edit(message: Message, state: FSMContext):
    """Retseptni o'zgartirish jarayonini boshlash"""
    await state.set_state(AdminStates.edit_select_dish)
    await message.answer(
        "✏️ Qaysi taomni o'zgartirmoqchisiz?\n"
        "Ro'yxatdan tanlang yoki nomini kiriting.",
        reply_markup=get_all_dishes_keyboard(),
        parse_mode="HTML"
    )


async def admin_edit_select_dish(message: Message, state: FSMContext):
    """O'zgartiriladigan taomni tanlash"""
    if message.text == ADMIN_CANCEL_TEXT:
        await go_to_admin_menu(message, state, "Bekor qilindi.")
        return

    dish_info = DISH_NAME_TO_KEYS.get(message.text)
    if not dish_info:
        await message.answer(
            "❗️ Bunday taom topilmadi. Tugmalardan birini tanlang.",
            reply_markup=get_all_dishes_keyboard(),
            parse_mode="HTML"
        )
        return

    await state.update_data(target_category=dish_info[0], target_dish=dish_info[1])
    await state.set_state(AdminStates.edit_select_field)
    await message.answer(
        f"🔧 <b>{message.text}</b> taomi uchun qaysi maydoni o'zgartiriladi?",
        reply_markup=get_admin_field_keyboard(),
        parse_mode="HTML"
    )


ADMIN_FIELD_MAP = {
    "Nom": "name",
    "Tavsif": "description",
    "Ingredientlar": "ingredients",
    "Vaqt": "time"
}


async def admin_edit_select_field(message: Message, state: FSMContext):
    """O'zgartiriladigan maydonni tanlash"""
    if message.text == ADMIN_CANCEL_TEXT:
        await go_to_admin_menu(message, state, "Bekor qilindi.")
        return

    field = ADMIN_FIELD_MAP.get(message.text)
    if not field:
        await message.answer(
            "❗️ Iltimos, berilgan maydonlardan birini tanlang.",
            reply_markup=get_admin_field_keyboard(),
            parse_mode="HTML"
        )
        return

    await state.update_data(edit_field=field)
    await state.set_state(AdminStates.edit_enter_value)
    await message.answer(
        "🆕 Yangi qiymatni kiriting:",
        reply_markup=ReplyKeyboardRemove(),
        parse_mode="HTML"
    )


async def admin_edit_enter_value(message: Message, state: FSMContext):
    """Yangi qiymatni qabul qilish va saqlash"""
    data = await state.get_data()
    category_key = data.get("target_category")
    dish_key = data.get("target_dish")
    field = data.get("edit_field")

    if not all([category_key, dish_key, field]):
        await go_to_admin_menu(message, state, "⚠️ Sessiya ma'lumoti topilmadi.")
        return

    if message.text == ADMIN_CANCEL_TEXT:
        await go_to_admin_menu(message, state, "Bekor qilindi.")
        return

    FOODS_DATA[category_key]['items'][dish_key][field] = message.text.strip()
    refresh_indexes()

    await go_to_admin_menu(
        message,
        state,
        "✅ Ma'lumot muvaffaqiyatli yangilandi."
    )


async def admin_start_delete(message: Message, state: FSMContext):
    """Taomni o'chirishni boshlash"""
    await state.set_state(AdminStates.delete_select_dish)
    await message.answer(
        "🗑 Qaysi taomni o'chirmoqchisiz?",
        reply_markup=get_all_dishes_keyboard(),
        parse_mode="HTML"
    )


async def admin_delete_select_dish(message: Message, state: FSMContext):
    """Taomni o'chirish"""
    if message.text == ADMIN_CANCEL_TEXT:
        await go_to_admin_menu(message, state, "Bekor qilindi.")
        return

    dish_info = DISH_NAME_TO_KEYS.get(message.text)
    if not dish_info:
        await message.answer(
            "❗️ Taom topilmadi. Iltimos, tugmalardan foydalaning.",
            reply_markup=get_all_dishes_keyboard(),
            parse_mode="HTML"
        )
        return

    category_key, dish_key = dish_info
    del FOODS_DATA[category_key]['items'][dish_key]
    refresh_indexes()

    await go_to_admin_menu(
        message,
        state,
        f"🗑 <b>{message.text}</b> taomi o'chirildi."
    )


async def admin_start_add(message: Message, state: FSMContext):
    """Yangi taom qo'shishni boshlash"""
    await state.set_state(AdminStates.add_select_category)
    await message.answer(
        "➕ Qaysi kategoriya uchun taom qo'shmoqchisiz?",
        reply_markup=get_category_selection_keyboard(),
        parse_mode="HTML"
    )


async def admin_add_select_category(message: Message, state: FSMContext):
    """Yangi taomga kategoriya tanlash"""
    if message.text == ADMIN_CANCEL_TEXT:
        await go_to_admin_menu(message, state, "Bekor qilindi.")
        return

    category_key = CATEGORY_NAME_TO_KEY.get(message.text)
    if not category_key:
        await message.answer(
            "❗️ Kategoriya topilmadi. Tugmalardan foydalaning.",
            reply_markup=get_category_selection_keyboard(),
            parse_mode="HTML"
        )
        return

    await state.update_data(add_category=category_key)
    await state.set_state(AdminStates.add_enter_name)
    await message.answer(
        "🍽 Yangi taom nomini kiriting:",
        reply_markup=ReplyKeyboardRemove(),
        parse_mode="HTML"
    )


async def admin_add_enter_name(message: Message, state: FSMContext):
    """Yangi taom nomini qabul qilish"""
    if message.text == ADMIN_CANCEL_TEXT:
        await go_to_admin_menu(message, state, "Bekor qilindi.")
        return

    await state.update_data(add_name=message.text.strip())
    await state.set_state(AdminStates.add_enter_description)
    await message.answer(
        "📝 Tavsifni kiriting:",
        parse_mode="HTML"
    )


async def admin_add_enter_description(message: Message, state: FSMContext):
    """Yangi taom tavsifini qabul qilish"""
    if message.text == ADMIN_CANCEL_TEXT:
        await go_to_admin_menu(message, state, "Bekor qilindi.")
        return

    await state.update_data(add_description=message.text.strip())
    await state.set_state(AdminStates.add_enter_ingredients)
    await message.answer(
        "🧾 Ingredientlarni kiriting:",
        parse_mode="HTML"
    )


async def admin_add_enter_ingredients(message: Message, state: FSMContext):
    """Yangi taom ingredientlarini qabul qilish"""
    if message.text == ADMIN_CANCEL_TEXT:
        await go_to_admin_menu(message, state, "Bekor qilindi.")
        return

    await state.update_data(add_ingredients=message.text.strip())
    await state.set_state(AdminStates.add_enter_time)
    await message.answer(
        "⏱ Tayyorlash vaqtini kiriting:",
        parse_mode="HTML"
    )


async def admin_add_enter_time(message: Message, state: FSMContext):
    """Yangi taom vaqtini qabul qilish va saqlash"""
    if message.text == ADMIN_CANCEL_TEXT:
        await go_to_admin_menu(message, state, "Bekor qilindi.")
        return

    data = await state.get_data()
    category_key = data.get("add_category")
    name = data.get("add_name")
    if not category_key or not name:
        await go_to_admin_menu(message, state, "⚠️ Sessiya ma'lumoti topilmadi.")
        return

    description = data.get("add_description", "")
    ingredients = data.get("add_ingredients", "")
    time_value = message.text.strip()

    slug_base = slugify(name)
    slug = slug_base
    counter = 2
    while slug in FOODS_DATA[category_key]['items']:
        slug = f"{slug_base}_{counter}"
        counter += 1

    FOODS_DATA[category_key]['items'][slug] = {
        "name": name,
        "description": description,
        "ingredients": ingredients,
        "time": time_value
    }
    refresh_indexes()

    await state.clear()
    await state.set_state(AdminStates.menu)
    await message.answer(
        f"✅ <b>{name}</b> taomi qo'shildi.",
        reply_markup=get_admin_keyboard(),
        parse_mode="HTML"
    )


async def handle_admin_unknown_menu(message: Message, state: FSMContext):
    """Admin menyusidagi noma'lum buyruqlar"""
    await state.set_state(AdminStates.menu)
    await message.answer(
        "Iltimos, admin menyusidagi tugmalardan foydalaning.",
        reply_markup=get_admin_keyboard(),
        parse_mode="HTML"
    )


async def cmd_start(message: Message):
    """Start komandasi"""
    welcome_text = (
        "🍽 <b>O'zbek Milliy Taomlar Botiga Xush Kelibsiz!</b>\n\n"
        "Bu bot orqali siz O'zbekistonning an'anaviy "
        "taomlar retseptlari va ma'lumotlari bilan tanishishingiz mumkin.\n\n"
        "Quyidagi kategoriyalardan birini tanlang:\n\n"
        f"{build_menu_text()}"
    )
    await message.answer(welcome_text, reply_markup=get_main_keyboard(), parse_mode="HTML")


async def cmd_help(message: Message):
    """Help komandasi"""
    help_text = (
        "ℹ️ <b>Botdan foydalanish bo'yicha yordam:</b>\n\n"
        "• /start - Botni ishga tushirish\n"
        "• /help - Yordam\n"
        "• /menu - Asosiy menyu\n\n"
        "Kerakli kategoriyani tanlang va taomlar haqida "
        "ma'lumot oling. Qidiruv orqali kerakli taomni tezda topishingiz mumkin!"
    )
    await message.answer(help_text, parse_mode="HTML")


async def cmd_menu(message: Message):
    """Menu komandasi"""
    await message.answer(
        build_menu_text(),
        reply_markup=get_main_keyboard(),
        parse_mode="HTML"
    )


async def send_category_menu(message: Message, category_key: str):
    """Tanlangan kategoriya bo'yicha taomlar ro'yxati"""
    category_name = FOODS_DATA[category_key]['name']
    await message.answer(
        f"{category_name}\n\nTaomni tanlang:",
        reply_markup=get_category_keyboard(category_key),
        parse_mode="HTML"
    )


async def handle_category_selection(message: Message):
    """Kategoriya tugmasi bosilganda"""
    category_key = CATEGORY_NAME_TO_KEY.get(message.text)
    if not category_key:
        return

    await send_category_menu(message, category_key)


async def handle_dish_selection(message: Message):
    """Taom tugmasi bosilganda"""
    dish_info = DISH_NAME_TO_KEYS.get(message.text)
    if not dish_info:
        return

    category_key, dish_key = dish_info
    dish_data = FOODS_DATA[category_key]['items'][dish_key]
    text = format_dish_info(dish_data)

    await message.answer(
        text,
        reply_markup=get_category_keyboard(category_key),
        parse_mode="HTML"
    )


async def handle_back_to_main(message: Message):
    """Bosh menyuga qaytish"""
    if message.text not in BACK_TO_MAIN_BUTTONS:
        return

    await message.answer(
        f"{build_menu_text()}",
        reply_markup=get_main_keyboard(),
        parse_mode="HTML"
    )


async def start_search(message: Message, state: FSMContext):
    """Qidiruv rejimini boshlash"""
    await message.answer(
        "🔍 <b>Qidiruv rejimi</b>\n\n"
        "Taom nomini kiriting yoki /cancel bosing:",
        parse_mode="HTML",
        reply_markup=ReplyKeyboardRemove()
    )
    await state.set_state(SearchStates.waiting_for_search)


async def search_dishes(message: Message, state: FSMContext):
    """Taomlarni qidirish"""
    search_term = message.text.lower()
    results = []

    for category_key, category in FOODS_DATA.items():
        for dish_key, dish in category['items'].items():
            if (search_term in dish['name'].lower() or
                    search_term in dish['description'].lower()):
                results.append({
                    'category': category_key,
                    'dish_key': dish_key,
                    'data': dish
                })

    if results:
        lines = [
            f"🔍 <b>Qidiruv natijalari:</b> ({len(results)} ta topildi)"
        ]
        for idx, result in enumerate(results, start=1):
            category_name = FOODS_DATA[result['category']]['name']
            lines.append(f"{idx}. {result['data']['name']} – {category_name}")
        lines.append("\nKerakli taom nomini klaviaturadan tanlang.")

        await message.answer(
            "\n".join(lines),
            reply_markup=build_search_keyboard(results),
            parse_mode="HTML"
        )
    else:
        await message.answer(
            "❌ Hech narsa topilmadi. Iltimos, boshqa so'z bilan qidiring.\n\n"
            "Yoki \"⬅️ Bosh menyu\" tugmasini bosing.",
            parse_mode="HTML",
            reply_markup=get_main_keyboard()
        )

    await state.clear()


async def cancel_search(message: Message, state: FSMContext):
    """Qidiruvni bekor qilish"""
    await state.clear()
    await message.answer(
        "❌ Qidiruv bekor qilindi.",
        reply_markup=get_main_keyboard(),
        parse_mode="HTML"
    )


async def handle_unknown(message: Message):
    """Noma'lum xabarlar uchun javob"""
    await message.answer(
        "Iltimos, menyudagi tugmalardan birini tanlang yoki /help ni bosing.",
        reply_markup=get_main_keyboard(),
        parse_mode="HTML"
    )


async def main():
    """Botni ishga tushirish"""
    bot = Bot(token=API_TOKEN)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # Komandalar
    dp.message.register(cmd_start, CommandStart())
    dp.message.register(cmd_help, Command("help"))
    dp.message.register(cmd_menu, Command("menu"))
    dp.message.register(cmd_login, Command("login"))
    dp.message.register(cancel_search, Command("cancel"), SearchStates.waiting_for_search)

    # Admin handlerlar
    dp.message.register(handle_admin_keyword, F.text.func(lambda text: bool(text and text.lower() == "admin")))
    dp.message.register(process_admin_password, AdminStates.waiting_for_password)
    dp.message.register(admin_exit, AdminStates.menu, F.text == ADMIN_EXIT_TEXT)
    dp.message.register(admin_list_dishes, AdminStates.menu, F.text == "📋 Taomlar ro'yxati")
    dp.message.register(admin_list_categories, AdminStates.menu, F.text == "📦 Kategoriyalar")
    dp.message.register(admin_start_edit, AdminStates.menu, F.text == "✏️ Retseptni o'zgartirish")
    dp.message.register(admin_start_delete, AdminStates.menu, F.text == "🗑 Taomni o'chirish")
    dp.message.register(admin_start_add, AdminStates.menu, F.text == "➕ Yangi taom qo'shish")

    dp.message.register(admin_edit_select_dish, AdminStates.edit_select_dish)
    dp.message.register(admin_edit_select_field, AdminStates.edit_select_field)
    dp.message.register(admin_edit_enter_value, AdminStates.edit_enter_value)

    dp.message.register(admin_delete_select_dish, AdminStates.delete_select_dish)

    dp.message.register(admin_add_select_category, AdminStates.add_select_category)
    dp.message.register(admin_add_enter_name, AdminStates.add_enter_name)
    dp.message.register(admin_add_enter_description, AdminStates.add_enter_description)
    dp.message.register(admin_add_enter_ingredients, AdminStates.add_enter_ingredients)
    dp.message.register(admin_add_enter_time, AdminStates.add_enter_time)

    dp.message.register(handle_admin_unknown_menu, AdminStates.menu)

    # Matnli handlerlar
    dp.message.register(start_search, F.text == "🔍 Qidiruv")
    dp.message.register(handle_back_to_main, F.text.func(is_back_button))
    dp.message.register(handle_category_selection, F.text.func(is_category_button))
    dp.message.register(handle_dish_selection, F.text.func(is_dish_button))

    # Qidiruv
    dp.message.register(search_dishes, SearchStates.waiting_for_search)
    dp.message.register(handle_unknown)

    # Botni ishga tushirish
    await dp.start_polling(bot)


if __name__ == '__main__':
    asyncio.run(main())
