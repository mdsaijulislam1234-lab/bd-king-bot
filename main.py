import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, Bot
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# ========= SETTINGS =========
TOKEN = "8643124041:AAEa-dtHesRJpaDeCAaBfYQs513N2D3dZUA"
ADMIN_IDS = [8521643367, 8251829971] # আপনারা 2 জন

CHANNEL1 = "@King_service_bdChannel"  # Order Channel
CHANNEL2 = "@King_service_bd_channel2" # Deposit Channel
CHANNEL1_LINK = "https://t.me/King_service_bdChannel"
CHANNEL2_LINK = "https://t.me/King_service_bd_channel2"

BKASH_NAGAD = "01350516816"
# ============================

logging.basicConfig(level=logging.INFO)
user_balance = {} # ডেমো ব্যালেন্স। পরে Database লাগাবেন
user_orders = {} # অর্ডার সেভ করার জন্য

# আপনার Service Price List - এখানে এডিট করবেন
SERVICES = {
    "facebook_follow": {"name": "Facebook Follow 1K", "price": 150},
    "instagram_follow": {"name": "Instagram Follow 1K", "price": 200},
    "youtube_sub": {"name": "YouTube Subscriber 1K", "price": 1200},
}

async def check_join(bot: Bot, user_id):
    try:
        m1 = await bot.get_chat_member(CHANNEL1, user_id)
        m2 = await bot.get_chat_member(CHANNEL2, user_id)
        return m1.status not in ['left', 'kicked'] and m2.status not in ['left', 'kicked']
    except:
        return False

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not await check_join(context.bot, user_id):
        keyboard = [[InlineKeyboardButton("Channel 1", url=CHANNEL1_LINK)],
                    [InlineKeyboardButton("Channel 2", url=CHANNEL2_LINK)],
                    [InlineKeyboardButton("✅ Join Done", callback_data="check_join")]]
        await update.message.reply_text(
            "⚠️ বট ব্যবহার করতে 2টা চ্যানেল জয়েন করা বাধ্যতামূলক",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return
    
    keyboard = [
        [InlineKeyboardButton("🛒 Order করুন", callback_data="order_menu")],
        [InlineKeyboardButton("💰 Deposit করুন", callback_data="deposit_menu")],
        [InlineKeyboardButton("💳 Balance", callback_data="balance")]
    ]
    await update.message.reply_text("👑 BD KING MEDIA তে স্বাগতম", reply_markup=InlineKeyboardMarkup(keyboard))

async def check_join_btn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer()
    if await check_join(context.bot, update.effective_user.id):
        await start(update, context)
    else:
        await update.callback_query.message.reply_text("❌ আগে 2টা চ্যানেল জয়েন করেন")

async def order_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = []
    for key, val in SERVICES.items():
        keyboard.append([InlineKeyboardButton(f"{val['name']} - {val['price']} TK", callback_data=f"buy_{key}")])
    await update.callback_query.message.reply_text("আপনার সার্ভিস সিলেক্ট করুন:", reply_markup=InlineKeyboardMarkup(keyboard))

async def deposit_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = f"💰 ডিপোজিট করার নিয়ম:\n1. {BKASH_NAGAD} নাম্বারে টাকা Send করুন\n2. Transaction ID + Amount স্ক্রিনশট দিন"
    await update.callback_query.message.reply_text(text)

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE): # Deposit Proof
    user_id = update.effective_user.id
    caption = update.message.caption or "Deposit Proof"
    keyboard = [
        [InlineKeyboardButton("✅ Confirm", callback_data=f"dep_confirm_{user_id}")],
        [InlineKeyboardButton("❌ Reject", callback_data=f"dep_reject_{user_id}")]
    ]
    await context.bot.send_photo(CHANNEL2, photo=update.message.photo[-1].file_id, 
                                 caption=f"New Deposit\nUser: {user_id}\n{caption}", 
                                 reply_markup=InlineKeyboardMarkup(keyboard))
    await update.message.reply_text("✅ আপনার ডিপোজিট প্রুফ এডমিনের কাছে পাঠানো হয়েছে")

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE): # Order
    user_id = update.effective_user.id
    order_id = len(user_orders) + 1
    user_orders[order_id] = {"user": user_id, "text": update.message.text}
    
    keyboard = [
        [InlineKeyboardButton("✅ Confirm", callback_data=f"ord_confirm_{order_id}")],
        [InlineKeyboardButton("❌ Reject", callback_data=f"ord_reject_{order_id}")]
    ]
    await context.bot.send_message(CHANNEL1, 
        f"New Order #{order_id}\nUser: {user_id}\nDetails: {update.message.text}", 
        reply_markup=InlineKeyboardMarkup(keyboard))
    await update.message.reply_text("✅ আপনার অর্ডার এডমিনের কাছে পাঠানো হয়েছে")

async def admin_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    admin_id = query.from_user.id
    if admin_id not in ADMIN_IDS:
        await query.answer("আপনি এডমিন না", show_alert=True)
        return
    
    data = query.data
    await query.answer()
    
    # Deposit Confirm/Reject
    if data.startswith("dep_"):
        _, action, user_id = data.split("_")
        user_id = int(user_id)
        if action == "confirm":
            amount = 500 # এখানে আপনি Amount লিখে দিবেন বা Caption থেকে নিবেন
            user_balance[user_id] = user_balance.get(user_id, 0) + amount
            await context.bot.send_message(user_id, f"✅ সফল!\nআপনার {amount} TK ডিপোজিট কনফার্ম হয়েছে।\nনতুন ব্যালেন্স: {user_balance[user_id]} TK")
            await query.edit_message_caption(query.message.caption + "\n\n✅ CONFIRMED BY ADMIN")
        else:
            await context.bot.send_message(user_id, "❌ ব্যর্থ!\nআপনার ডিপোজিট রিজেক্ট করা হয়েছে।\nটাকা আপনার ব্যালেন্সে যোগ হয়নি।")
            await query.edit_message_caption(query.message.caption + "\n\n❌ REJECTED BY ADMIN")
    
    # Order Confirm/Reject
    if data.startswith("ord_"):
        _, action, order_id = data.split("_")
        order_id = int(order_id)
        user_id = user_orders[order_id]['user']
        if action == "confirm":
            await context.bot.send_message(user_id, f"✅ সফল!\nআপনার অর্ডার #{order_id} কনফার্ম হয়েছে। কাজ শুরু হবে শীঘ্রই")
            await query.edit_message_text(query.message.text + "\n\n✅ CONFIRMED BY ADMIN")
        else:
            await context.bot.send_message(user_id, f"❌ ব্যর্থ!\nআপনার অর্ডার #{order_id} রিজেক্ট করা হয়েছে।")
            await query.edit_message_text(query.message.text + "\n\n❌ REJECTED BY ADMIN")

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(check_join_btn, pattern="check_join"))
app.add_handler(CallbackQueryHandler(order_menu, pattern="order_menu"))
app.add_handler(CallbackQueryHandler(deposit_menu, pattern="deposit_menu"))
app.add_handler(CallbackQueryHandler(admin_buttons))
app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

print("Bot is running...")
app.run_polling()