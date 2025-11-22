import logging
import re
import json
from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup,
    KeyboardButton, ReplyKeyboardMarkup
)
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes, ConversationHandler
)
from database import SessionLocal, User, Order
from config import BOT_TOKEN, ADMIN_IDS, SUPPORT_USERNAME, BANK_CARD_NUMBER, CARD_HOLDER_NAME, BANK_NAME
from locales import get_text

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Load products
with open('products.json', 'r', encoding='utf-8') as f:
    PRODUCTS = json.load(f)

# States
LANG, MENU, SELECT_PRODUCT, SELECT_BONUS, ENTER_ID, CONFIRM, SEND_RECEIPT, ADMIN_ACTION = range(8)


def get_user_language(user_id):
    session = SessionLocal()
    user = session.query(User).filter_by(telegram_id=user_id).first()
    lang = user.language if user else 'uz'
    session.close()
    return lang


def get_main_menu(lang):
    keyboard = [
        [KeyboardButton("💎 Olmos sotib olish" if lang == 'uz' else "💎 Купить алмазы")],
        [KeyboardButton("🎁 2X Bonus" if lang == 'uz' else "🎁 2X Бонус")],
        [KeyboardButton("📋 Buyurtmalarim" if lang == 'uz' else "📋 Мои заказы")],
        [KeyboardButton("⚙️ Sozlamalar" if lang == 'uz' else "⚙️ Настройки"),
         KeyboardButton("❓ Yordam" if lang == 'uz' else "❓ Помощь")],
        [KeyboardButton("📞 Qo'llab-quvvatlash" if lang == 'uz' else "📞 Поддержка")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def get_all_products_keyboard(lang):
    """FAQAT oddiy paketlar va proplar"""
    products = PRODUCTS.get(lang, PRODUCTS['uz'])
    keyboard = []

    # FAQAT oddiy paketlar (19 ta)
    for item in products["packages"]:
        keyboard.append([InlineKeyboardButton(
            f"💎 {item['diamonds']} olmos – {item['price']:,} so'm",
            callback_data=f"pkg_{item['diamonds']}_{item['price']}"
        )])

    # PROPLAR (2 ta)
    for item in products["passes"]:
        keyboard.append([InlineKeyboardButton(
            item['name'],
            callback_data=f"pass_{item['name']}_{item['price']}"
        )])

    return InlineKeyboardMarkup(keyboard)


def get_bonus_keyboard(lang):
    """FAQAT 2X Bonus paketlar"""
    products = PRODUCTS.get(lang, PRODUCTS['uz'])
    keyboard = []

    for item in products["double_bonus"]:
        keyboard.append([InlineKeyboardButton(
            f"🎁 {item['label']} – {item['price']:,} so'm",
            callback_data=f"db_{item['diamonds']}_{item['bonus']}_{item['price']}"
        )])

    keyboard.append([InlineKeyboardButton(
        get_text(lang, 'back'),
        callback_data="back_to_menu"
    )])

    return InlineKeyboardMarkup(keyboard)


# Start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    session = SessionLocal()

    db_user = session.query(User).filter_by(telegram_id=user.id).first()
    if not db_user:
        db_user = User(
            telegram_id=user.id,
            username=user.username,
            full_name=user.full_name,
            language='uz'
        )
        session.add(db_user)
        session.commit()
        session.close()

        keyboard = [
            [InlineKeyboardButton("🇺🇿 O'zbekcha", callback_data="lang_uz")],
            [InlineKeyboardButton("🇷🇺 Русский", callback_data="lang_ru")]
        ]
        await update.message.reply_text("🌐 Tilni tanlang / Выберите язык:", reply_markup=InlineKeyboardMarkup(keyboard))
        return LANG

    lang = db_user.language
    session.close()

    welcome = get_text(lang, 'welcome', name=user.full_name)
    await update.message.reply_text(welcome, reply_markup=get_main_menu(lang))
    return MENU


# Language selection
async def language_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    lang = query.data.split('_')[1]
    user_id = query.from_user.id

    session = SessionLocal()
    user = session.query(User).filter_by(telegram_id=user_id).first()
    user.language = lang
    session.commit()
    session.close()

    await query.edit_message_text(get_text(lang, 'lang_changed'))
    await context.bot.send_message(
        user_id,
        get_text(lang, 'welcome', name=query.from_user.full_name),
        reply_markup=get_main_menu(lang)
    )
    return MENU


# Menu handler
async def menu_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = get_user_language(update.effective_user.id)
    text = update.message.text

    if text in ["💎 Olmos sotib olish", "💎 Купить алмазы"]:
        return await show_all_products(update, context, lang)
    elif text in ["🎁 2X Bonus", "🎁 2X Бонус"]:
        return await show_bonus_products(update, context, lang)
    elif text in ["📋 Buyurtmalarim", "📋 Мои заказы"]:
        return await show_orders(update, context, lang)
    elif text in ["❓ Yordam", "❓ Помощь"]:
        return await show_help(update, context, lang)
    elif text in ["⚙️ Sozlamalar", "⚙️ Настройки"]:
        return await show_settings(update, context, lang)
    elif text in ["📞 Qo'llab-quvvatlash", "📞 Поддержка"]:
        return await show_support(update, context, lang)

    return MENU


# Barcha mahsulotlar (FAQAT oddiy paketlar)
async def show_all_products(update: Update, context: ContextTypes.DEFAULT_TYPE, lang=None):
    if not lang:
        lang = get_user_language(update.effective_user.id)

    keyboard = get_all_products_keyboard(lang)

    await update.message.reply_text(
        f"💎 *{get_text(lang, 'select_product')}*\n\n",
        reply_markup=keyboard,
        parse_mode="Markdown"
    )
    return SELECT_PRODUCT


# FAQAT 2X Bonus paketlar
async def show_bonus_products(update: Update, context: ContextTypes.DEFAULT_TYPE, lang=None):
    if not lang:
        lang = get_user_language(update.effective_user.id)

    keyboard = get_bonus_keyboard(lang)

    await update.message.reply_text(
        f"🎁 *2X BONUS ALMAZLAR:*\n\n",
        reply_markup=keyboard,
        parse_mode="Markdown"
    )
    return SELECT_BONUS


# Product callback
async def product_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    # Orqaga tugmasi
    if query.data == "back_to_menu":
        lang = get_user_language(query.from_user.id)
        try:
            await query.edit_message_text("🏠 Bosh menyu")
        except:
            pass
        await context.bot.send_message(
            query.from_user.id,
            get_text(lang, 'select_product'),
            reply_markup=get_main_menu(lang)
        )
        return MENU

    user_id = query.from_user.id
    lang = get_user_language(user_id)
    data = query.data

    if data.startswith("db_"):
        _, diamonds, bonus, price = data.split("_")
        total = int(diamonds) + int(bonus)
        context.user_data['order'] = {
            'name': f"{diamonds}+{bonus}",
            'diamonds': total,
            'price': int(price),
            'type': 'double_bonus'
        }
    elif data.startswith("pkg_"):
        _, diamonds, price = data.split("_")
        context.user_data['order'] = {
            'name': f"{diamonds} olmos",
            'diamonds': int(diamonds),
            'price': int(price),
            'type': 'package'
        }
    elif data.startswith("pass_"):
        _, name, price = data.split("_", 2)
        context.user_data['order'] = {
            'name': name,
            'diamonds': 0,
            'price': int(price),
            'type': 'pass'
        }

    await query.edit_message_text(get_text(lang, 'enter_id_server', product=context.user_data['order']['name']))
    return ENTER_ID


# Text product handler
async def text_product_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = get_user_language(update.effective_user.id)
    text = update.message.text

    if text == get_text(lang, 'cancel'):
        await update.message.reply_text(get_text(lang, 'order_cancelled'), reply_markup=get_main_menu(lang))
        return MENU

    match = re.search(r'(\d+)', text)
    if not match:
        await update.message.reply_text(get_text(lang, 'invalid_format'))
        return SELECT_PRODUCT

    diamond_input = int(match.group(1))
    products = PRODUCTS.get(lang, PRODUCTS['uz'])

    found = None
    for item in products['packages']:
        if item['diamonds'] == diamond_input:
            found = item
            found['type'] = 'package'
            found['name'] = f"{item['diamonds']} olmos"
            break

    if not found:
        for item in products['double_bonus']:
            if item['diamonds'] == diamond_input:
                found = item
                found['name'] = item['label']
                found['diamonds'] = item['diamonds'] + item['bonus']
                found['type'] = 'double_bonus'
                break

    if not found:
        for item in products['passes']:
            if str(diamond_input) in item['name']:
                found = item
                found['type'] = 'pass'
                found['name'] = item['name']
                break

    if not found:
        await update.message.reply_text("❌ Paket topilmadi" if lang == 'uz' else "❌ Пакет не найден")
        return SELECT_PRODUCT

    context.user_data['order'] = found

    await update.message.reply_text(
        get_text(lang, 'enter_id_server', product=found['name']),
        parse_mode="Markdown"
    )
    return ENTER_ID


# ID and Server handler
def validate_id_server(player_id, server_id):
    return 6 <= len(player_id) <= 10 and 3 <= len(server_id) <= 5 and player_id.isdigit() and server_id.isdigit()


async def id_server_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = get_user_language(update.effective_user.id)
    text = update.message.text

    if text == get_text(lang, 'cancel'):
        await update.message.reply_text(get_text(lang, 'order_cancelled'), reply_markup=get_main_menu(lang))
        return MENU

    match = re.search(r'(\d+)[\s\(\)]+(\d+)', text)
    if not match:
        await update.message.reply_text(get_text(lang, 'invalid_format'))
        return ENTER_ID

    player_id, server_id = match.groups()

    if not validate_id_server(player_id, server_id):
        await update.message.reply_text(get_text(lang, 'invalid_id_length'))
        return ENTER_ID

    context.user_data['order']['player_id'] = player_id
    context.user_data['order']['server_id'] = server_id

    order = context.user_data['order']
    text = get_text(lang, 'confirm_order',
                    user=update.effective_user.full_name,
                    product=order['name'],
                    price=order['price'],
                    player_id=player_id,
                    server_id=server_id)

    keyboard = ReplyKeyboardMarkup([
        [KeyboardButton(get_text(lang, 'confirm'))],
        [KeyboardButton(get_text(lang, 'cancel'))]
    ], resize_keyboard=True)

    await update.message.reply_text(text, reply_markup=keyboard)
    return CONFIRM


# Confirmation handler
async def confirm_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = get_user_language(update.effective_user.id)
    text = update.message.text

    if text == get_text(lang, 'cancel'):
        await update.message.reply_text(get_text(lang, 'order_cancelled'), reply_markup=get_main_menu(lang))
        return MENU

    if text == get_text(lang, 'confirm'):
        order_data = context.user_data['order']
        user_id = update.effective_user.id

        # Save order
        session = SessionLocal()
        order = Order(
            user_id=user_id,
            product_name=order_data['name'],
            amount=order_data['price'],
            diamonds=order_data['diamonds'],
            player_id=order_data['player_id'],
            server_id=order_data['server_id']
        )
        session.add(order)
        session.commit()
        order_id = order.id
        session.close()

        context.user_data['current_order_id'] = order_id

        # Bank card payment info
        payment_text = get_text(lang, 'payment_info',
                                price=order_data['price'],
                                order_id=order_id,
                                card=BANK_CARD_NUMBER,
                                holder=CARD_HOLDER_NAME,
                                bank=BANK_NAME)

        await update.message.reply_text(payment_text, reply_markup=get_main_menu(lang), parse_mode="Markdown")
        await update.message.reply_text(get_text(lang, 'send_receipt'))
        return SEND_RECEIPT

    return CONFIRM


# Receipt handler
async def receipt_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang = get_user_language(update.effective_user.id)
    order_id = context.user_data.get('current_order_id')

    if not order_id:
        await update.message.reply_text(
            "❌ Xatolik! Qayta urinib ko'ring." if lang == 'uz' else "❌ Ошибка! Попробуйте снова.")
        return MENU

    # Get photo or document
    photo = None
    if update.message.photo:
        photo = update.message.photo[-1].file_id
    elif update.message.document:
        photo = update.message.document.file_id

    if not photo:
        await update.message.reply_text(get_text(lang, 'send_receipt'))
        return SEND_RECEIPT

    # Save receipt
    session = SessionLocal()
    order = session.query(Order).filter_by(id=order_id).first()
    if order:
        order.receipt_photo = photo
        order.status = 'payment_sent'
        session.commit()

        # Notify admins
        user = session.query(User).filter_by(telegram_id=order.user_id).first()
        for admin_id in ADMIN_IDS:
            try:
                keyboard = InlineKeyboardMarkup([
                    [
                        InlineKeyboardButton("✅ Tasdiqlash", callback_data=f"admin_approve_{order.id}"),
                        InlineKeyboardButton("❌ Bekor qilish", callback_data=f"admin_cancel_{order.id}")
                    ]
                ])

                caption = (
                    f"🛒 Yangi to'lov:\n\n"
                    f"Buyurtma: #{order.id}\n"
                    f"Foydalanuvchi: @{user.username} ({user.full_name})\n"
                    f"Mahsulot: {order.product_name}\n"
                    f"Summa: {order.amount:,} so'm\n"
                    f"Player ID: {order.player_id}\n"
                    f"Server: {order.server_id}"
                )

                await context.bot.send_photo(
                    chat_id=admin_id,
                    photo=photo,
                    caption=caption,
                    reply_markup=keyboard
                )
                logger.info(f"✅ Chek adminga yuborildi: {admin_id}")

            except Exception as e:
                logger.error(f"❌ Admin {admin_id} ga yuborish muvaffaqiyatsiz: {e}")
                # Fallback
                try:
                    await context.bot.send_message(
                        chat_id=admin_id,
                        text=caption + f"\n\n📷 Chek: {photo}",
                        reply_markup=keyboard
                    )
                except Exception as e2:
                    logger.error(f"❌ Fallback ham muvaffaqiyatsiz: {e2}")

    session.close()

    await update.message.reply_text(get_text(lang, 'receipt_received'), reply_markup=get_main_menu(lang))
    return MENU


# Admin callback
async def admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.from_user.id not in ADMIN_IDS:
        await query.answer("❌ Sizda huquq yo'q!", show_alert=True)
        return

    data = query.data
    action, order_id = data.split('_')[1:]
    order_id = int(order_id)

    session = SessionLocal()
    order = session.query(Order).filter_by(id=order_id).first()

    if not order:
        await query.edit_message_caption("❌ Buyurtma topilmadi!")
        session.close()
        return

    user = session.query(User).filter_by(telegram_id=order.user_id).first()

    if action == 'approve':
        order.status = 'completed'
        session.commit()
        await query.edit_message_caption(f"✅ Buyurtma #{order_id} tasdiqlandi!")
        try:
            await context.bot.send_message(order.user_id, get_text(user.language, 'order_completed', order_id=order_id))
        except:
            pass
    elif action == 'cancel':
        order.status = 'cancelled'
        session.commit()
        await query.edit_message_caption(f"❌ Buyurtma #{order_id} bekor qilindi!")
        try:
            await context.bot.send_message(order.user_id,
                                           get_text(user.language, 'order_cancelled_admin', order_id=order_id))
        except:
            pass

    session.close()


# Show orders
async def show_orders(update: Update, context: ContextTypes.DEFAULT_TYPE, lang=None):
    if not lang:
        lang = get_user_language(update.effective_user.id)

    session = SessionLocal()
    orders = session.query(Order).filter_by(user_id=update.effective_user.id).order_by(Order.created_at.desc()).limit(
        5).all()

    if not orders:
        text = get_text(lang, 'no_orders')
    else:
        text = get_text(lang, 'orders_history')
        for order in orders:
            status = {
                "pending": "⏳",
                "confirmed": "✅",
                "payment_sent": "📤",
                "completed": "✅",
                "cancelled": "❌"
            }.get(order.status, "❓")

            text += (
                f"🆔 #{order.id}: {order.product_name} - {order.amount:,} so'm\n"
                f"Status: {status} {order.status}\n"
                f"Vaqt: {order.created_at.strftime('%d.%m.%Y %H:%M')}\n\n"
            )

    session.close()
    await update.message.reply_text(text, reply_markup=get_main_menu(lang))
    return MENU


# Help
async def show_help(update: Update, context: ContextTypes.DEFAULT_TYPE, lang=None):
    if not lang:
        lang = get_user_language(update.effective_user.id)

    await update.message.reply_text(get_text(lang, 'help'), reply_markup=get_main_menu(lang))
    return MENU


# Support
async def show_support(update: Update, context: ContextTypes.DEFAULT_TYPE, lang=None):
    if not lang:
        lang = get_user_language(update.effective_user.id)

    await update.message.reply_text(get_text(lang, 'contact_admin'), reply_markup=get_main_menu(lang))
    return MENU


# Settings
async def show_settings(update: Update, context: ContextTypes.DEFAULT_TYPE, lang=None):
    if not lang:
        lang = get_user_language(update.effective_user.id)

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🇺🇿 O'zbekcha" if lang == 'ru' else "🇷🇺 Русский",
                              callback_data=f"lang_{'uz' if lang == 'ru' else 'ru'}")]
    ])

    await update.message.reply_text("Tilni o'zgartirish / Сменить язык:", reply_markup=keyboard)
    return MENU


# Admin commands
async def admin_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ Sizda huquq yo'q!")
        return

    lang = get_user_language(update.effective_user.id)
    session = SessionLocal()

    total_users = session.query(User).count()
    total_orders = session.query(Order).count()
    pending_orders = session.query(Order).filter(Order.status.in_(['confirmed', 'payment_sent'])).count()

    stats_text = get_text(lang, 'stats', users=total_users, orders=total_orders, pending=pending_orders)
    await update.message.reply_text(stats_text)
    session.close()


async def admin_orders(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("❌ Sizda huquq yo'q!")
        return

    session = SessionLocal()
    orders = session.query(Order).filter(Order.status.in_(['confirmed', 'payment_sent'])).limit(10).all()

    if not orders:
        await update.message.reply_text("✅ Barcha buyurtmalar tekshirildi!")
    else:
        for order in orders:
            user = session.query(User).filter_by(telegram_id=order.user_id).first()
            keyboard = InlineKeyboardMarkup([
                [
                    InlineKeyboardButton("✅ Tasdiqlash", callback_data=f"admin_approve_{order.id}"),
                    InlineKeyboardButton("❌ Bekor qilish", callback_data=f"admin_cancel_{order.id}")
                ]
            ])

            text = (
                f"🛒 Buyurtma #{order.id}\n"
                f"👤 User: @{user.username} ({user.full_name})\n"
                f"💎 Mahsulot: {order.product_name}\n"
                f"💰 Summa: {order.amount:,} so'm\n"
                f"🆔 Player ID: {order.player_id}\n"
                f"🖥 Server: {order.server_id}\n"
                f"📊 Status: {order.status}"
            )

            await update.message.reply_text(text, reply_markup=keyboard)

    session.close()


# Main function
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            LANG: [CallbackQueryHandler(language_callback, pattern="^lang_")],
            MENU: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, menu_handler),
                CallbackQueryHandler(language_callback, pattern="^lang_")
            ],
            SELECT_PRODUCT: [
                CallbackQueryHandler(product_callback, pattern="^(pkg_|pass_)"),
                MessageHandler(filters.TEXT & ~filters.COMMAND, text_product_handler)
            ],
            SELECT_BONUS: [
                CallbackQueryHandler(product_callback, pattern="^(db_|back_to_menu)"),
                MessageHandler(filters.TEXT & ~filters.COMMAND, text_product_handler)
            ],
            ENTER_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, id_server_handler)],
            CONFIRM: [MessageHandler(filters.TEXT & ~filters.COMMAND, confirm_handler)],
            SEND_RECEIPT: [
                MessageHandler(filters.PHOTO | filters.Document.ALL, receipt_handler),
                MessageHandler(filters.TEXT & ~filters.COMMAND, receipt_handler)
            ]
        },
        fallbacks=[CommandHandler("start", start)],
        per_message=False
    )

    app.add_handler(conv_handler)
    app.add_handler(CommandHandler("stats", admin_stats))
    app.add_handler(CommandHandler("orders", admin_orders))
    app.add_handler(CallbackQueryHandler(admin_callback, pattern="^admin_"))

    logger.info("Bot ishga tushdi...")
    app.run_polling()


if __name__ == "__main__":
    main()