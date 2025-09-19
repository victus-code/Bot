import telebot
from telebot.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove

TOKEN = "7671897103:AAESwgT67w0iZ-thI5FHFIRihlHObNW5xIg"  # BotFather’dan olgan tokeningizni shu yerga yozing
ADMIN_ID = 7476070737       # Admin (restoran egasi) chat_id sini shu yerga yozing

bot = telebot.TeleBot(TOKEN)

# Ovqatlar menyusi
menu = {
    "🥟 Manti": 25000,
    "🍛 Palov": 30000,
    "🥗 Achchiq-chuchuk": 15000,
    "🥖 Non": 5000,
    "🥤 Kompot": 8000
}

orders = {}   # {user_id: {"foods": [], "phone": None, "location": None}}

# Start
@bot.message_handler(commands=["start"])
def start(message):
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    for item in menu.keys():
        markup.add(KeyboardButton(item))
    markup.add(KeyboardButton("🛒 Buyurtmani ko‘rish"))
    markup.add(KeyboardButton("✅ Buyurtmani tasdiqlash"))

    bot.send_message(
        message.chat.id,
        "👋 Assalomu alaykum!\nMilliy taomlarimizga buyurtma berishingiz mumkin.\nQuyidagidan tanlang:",
        reply_markup=markup
    )

# Ovqat qo‘shish
@bot.message_handler(func=lambda m: m.text in menu.keys())
def add_order(message):
    user_id = message.chat.id
    if user_id not in orders:
        orders[user_id] = {"foods": [], "phone": None, "location": None}
    orders[user_id]["foods"].append(message.text)
    bot.send_message(user_id, f"✅ {message.text} buyurtmangizga qo‘shildi.")

# Buyurtmani ko‘rish
@bot.message_handler(func=lambda m: m.text == "🛒 Buyurtmani ko‘rish")
def view_order(message):
    user_id = message.chat.id
    if user_id not in orders or not orders[user_id]["foods"]:
        bot.send_message(user_id, "🛒 Sizda hali buyurtma yo‘q.")
    else:
        text = "📋 Buyurtmangiz:\n"
        total = 0
        for food in orders[user_id]["foods"]:
            text += f"• {food} - {menu[food]} so‘m\n"
            total += menu[food]
        text += f"\n💰 Jami: {total} so‘m"
        bot.send_message(user_id, text)

# Buyurtmani tasdiqlash
@bot.message_handler(func=lambda m: m.text == "✅ Buyurtmani tasdiqlash")
def confirm_order(message):
    user_id = message.chat.id
    if user_id not in orders or not orders[user_id]["foods"]:
        bot.send_message(user_id, "❌ Sizda hali buyurtma yo‘q.")
        return
    
    markup = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    phone_btn = KeyboardButton("📞 Telefon raqamni yuborish", request_contact=True)
    loc_btn = KeyboardButton("📍 Manzil yuborish", request_location=True)
    markup.add(phone_btn)
    markup.add(loc_btn)

    bot.send_message(
        user_id,
        "📞 Telefon raqamingiz va 📍 manzilingizni yuboring:",
        reply_markup=markup
    )

# Telefon raqamni olish
@bot.message_handler(content_types=["contact"])
def get_phone(message):
    user_id = message.chat.id
    if user_id in orders:
        orders[user_id]["phone"] = message.contact.phone_number
        bot.send_message(user_id, "✅ Telefon raqamingiz qabul qilindi.")
        check_ready(user_id)

# Geolokatsiyani olish
@bot.message_handler(content_types=["location"])
def get_location(message):
    user_id = message.chat.id
    if user_id in orders:
        loc = f"{message.location.latitude}, {message.location.longitude}"
        orders[user_id]["location"] = loc
        bot.send_message(user_id, "✅ Manzilingiz qabul qilindi.")
        check_ready(user_id)

# Buyurtma to‘liq bo‘lsa admin’ga yuborish
def check_ready(user_id):
    order = orders[user_id]
    if order["phone"] and order["location"]:
        foods = "\n".join([f"• {f} - {menu[f]} so‘m" for f in order["foods"]])
        total = sum([menu[f] for f in order["foods"]])
        
        text = (
            f"📦 Yangi buyurtma!\n\n"
            f"{foods}\n\n"
            f"💰 Jami: {total} so‘m\n"
            f"📞 Telefon: {order['phone']}\n"
            f"📍 Manzil: {order['location']}\n"
            f"👤 Mijoz: @{bot.get_chat(user_id).username or 'username yo‘q'}"
        )
        
        bot.send_message(ADMIN_ID, text)
        bot.send_message(user_id, "✅ Buyurtmangiz qabul qilindi! Tez orada siz bilan bog‘lanamiz.", reply_markup=ReplyKeyboardRemove())
        
        # Buyurtma statusini qo‘shish
        orders[user_id]["status"] = "Yangi"

# Admin status o‘zgartirishi
@bot.message_handler(commands=["status"])
def change_status(message):
    if message.chat.id != ADMIN_ID:
        return
    try:
        args = message.text.split(maxsplit=2)
        user_id = int(args[1])
        new_status = args[2]
        if user_id in orders:
            orders[user_id]["status"] = new_status
            bot.send_message(user_id, f"📦 Buyurtma holati: {new_status}")
            bot.send_message(ADMIN_ID, f"✅ Status o‘zgartirildi: {user_id} → {new_status}")
        else:
            bot.send_message(ADMIN_ID, "❌ Bunday user_id topilmadi.")
    except:
        bot.send_message(ADMIN_ID, "❌ Foydalanish: /status user_id status")

print("🤖 Bot ishga tushdi...")
bot.polling(none_stop=True)