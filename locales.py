from config import SUPPORT_USERNAME

TEXTS = {
    'uz': {
        'welcome': "👋 Assalomu alaykum, {name}!\n\n⚔️ Mobile Legends donat botiga xush kelibsiz!\n💎 Qulay narxlarda olmos sotib oling.",
        'select_product': "Olmos paketini tanlang:",
        'enter_id_server': "✅ Tanlandi: {product}\n\n🔢 Endi Player ID va Server ID kiriting:\nFormat: `123456789 (3333)` yoki `123456789 3333`",
        'invalid_format': "❌ Noto'g'ri format. Qayta kiriting:",
        'invalid_id_length': "❌ ID yoki Server xato. Player ID 6-10, Server ID 3-5 raqam bo'lishi kerak.",
        'confirm_order': "📋 Buyurtma tasdiqlash:\n\n👤 Foydalanuvchi: {user}\n💎 Mahsulot: {product}\n💰 Narxi: {price:,} so'm\n🆔 Player ID: {player_id}\n🖥 Server ID: {server_id}\n\n✅ Tasdiqlaysizmi?",
        'order_cancelled': "❌ Buyurtma bekor qilindi.",
        'payment_info': (
            "💳 Bank kartasiga to'lov:\n\n"
            "💰 To'lov summasi: {price:,} so'm\n"
            "🆔 Buyurtma raqami: #{order_id}\n\n"
            "📋 Karta ma'lumotlari:\n"
            "💳 Karta raqami: `{card}`\n"
            "👤 Karta egasi: `{holder}`\n"
            "🏦 Bank: `{bank}`\n\n"
            "✅ To'lov qilgandan so'ng, chekni shu yerga rasm ko'rinishida yuboring!"
        ),
        'order_confirmed': "✅ Buyurtma qabul qilindi! To'lov qilgandan so'ng chekni yuboring.",
        'send_receipt': "📤 Iltimos, to'lov chekini rasm yoki fayl ko'rinishida yuboring:",
        'receipt_received': "✅ Chek qabul qilindi! Administrator tekshiradi.",
        'order_completed': "✅ Buyurtma #{order_id} bajarildi!\n💎 Olmoslar hisobingizga tushdi!",
        'order_cancelled_admin': "❌ Buyurtma #{order_id} bekor qilindi!\nMablag'lar 24 soat ichida qaytariladi.",
        'stats': "📊 Bot statistikasi:\n\n👥 Foydalanuvchilar: {users}\n📦 Jami buyurtmalar: {orders}\n⏳ To'lov kutilmoqda: {pending}",
        'contact_admin': f"📞 Qo'llab-quvvatlash xizmati:\n\n👨‍💻 Administrator bilan bog'lanish: {SUPPORT_USERNAME}\n\n💬 Savollaringiz bo'lsa, bemalol murojaat qiling!",
        'help': "❓ Yordam:\n\n1. Paket tanlang\n2. ID va Server kiriting\n3. To'lov qiling\n4. Chek yuboring\n5. 5-15 daqiqada olmos kiritiladi",
        'orders_history': "📋 Sizning buyurtmalariz:\n",
        'no_orders': "📋 Hozircha buyurtmalar yo'q.",
        'select_lang': "🌐 Tilni tanlang / Выберите язык:",
        'lang_changed': "✅ Til o'zgartirildi!",
        'back': "🔙 Orqaga",
        'cancel': "❌ Bekor qilish",
        'confirm': "✅ Tasdiqlash",
        'main_menu': "🏠 Bosh menyu"
    },
    'ru': {
        'welcome': "👋 Привет, {name}!\n\n⚔️ Добро пожаловать в донат бот Mobile Legends!\n💎 Покупайте алмазы по выгодным ценам.",
        'select_product': "Выберите пакет алмазов:",
        'enter_id_server': "✅ Выбрано: {product}\n\n🔢 Введите Player ID и Server ID:\nФормат: `123456789 (3333)` или `123456789 3333`",
        'invalid_format': "❌ Неверный формат. Попробуйте снова:",
        'invalid_id_length': "❌ Неверный ID. Player ID должен быть 6-10 цифр, Server ID 3-5 цифр.",
        'confirm_order': "📋 Подтверждение заказа:\n\n👤 Пользователь: {user}\n💎 Товар: {product}\n💰 Цена: {price:,} сум\n🆔 Player ID: {player_id}\n🖥 Server ID: {server_id}\n\n✅ Подтверждаете?",
        'order_cancelled': "❌ Заказ отменен.",
        'payment_info': (
            "💳 Оплата на банковскую карту:\n\n"
            "💰 Сумма платежа: {price:,} сум\n"
            "🆔 Номер заказа: #{order_id}\n\n"
            "📋 Данные карты:\n"
            "💳 Номер карты: `{card}`\n"
            "👤 Владелец карты: `{holder}`\n"
            "🏦 Банк: `{bank}`\n\n"
            "✅ После оплаты отправьте чек сюда в виде фото!"
        ),
        'order_confirmed': "✅ Заказ принят! Отправьте чек после оплаты.",
        'send_receipt': "📤 Пожалуйста, отправьте чек оплаты (фото или файл):",
        'receipt_received': "✅ Чек получен! Администратор проверит.",
        'order_completed': "✅ Заказ #{order_id} выполнен!\n💎 Алмазы зачислены!",
        'order_cancelled_admin': "❌ Заказ #{order_id} отменен!\nСредства вернутся в течение 24 часов.",
        'stats': "📊 Статистика бота:\n\n👥 Пользователи: {users}\n📦 Всего заказов: {orders}\n⏳ Ожидают оплаты: {pending}",
        'contact_admin': f"📞 Служба поддержки:\n\n👨‍💻 Связаться с администратором: {SUPPORT_USERNAME}\n\n💬 Если у вас есть вопросы, обращайтесь!",
        'help': "❓ Помощь:\n\n1. Выберите пакет\n2. Введите ID и Server\n3. Оплатите\n4. Отправьте чек\n5. Алмазы придут за 5-15 мин",
        'orders_history': "📋 Ваши заказы:\n",
        'no_orders': "📋 Пока нет заказов.",
        'select_lang': "🌐 Выберите язык / Tilni tanlang:",
        'lang_changed': "✅ Язык изменен!",
        'back': "🔙 Назад",
        'cancel': "❌ Отмена",
        'confirm': "✅ Подтвердить",
        'main_menu': "🏠 Главное меню"
    }
}

def get_text(lang, key, **kwargs):
    return TEXTS.get(lang, TEXTS['uz'])[key].format(**kwargs)