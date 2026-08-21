from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters
import random

# ========== SETTINGS ==========
TOKEN = "8643124041:AAEK7E9XNddKYIXNhcQIkoG163pmEUb5O4M"
ADMIN_ID = 8251829971 # ✅ আপনার ID বসানো হলো
BOT_USERNAME = "BDKING_MEDIA_BOT"

DEPOSIT_CHANNEL = "@King_service_bd_channel2"
ORDER_CHANNEL = "@King_service_bdChannel"
BKASH_NUMBER = "01350516816"
NAGAD_NUMBER = "01350516816"
SUPPORT_USERNAME = "https://t.me/Tamanna724585"

CHANNEL_1 = "https://t.me/King_service_bdChannel"
CHANNEL_2 = "https://t.me/King_service_bd_channel2"
REFER_BONUS = 0.50

USER_DATA = {}
PENDING_DEPOSIT = {}
ORDER_DATA = {}

def get_user_data(user):
    if user.id not in USER_DATA:
        USER_DATA[user.id] = {
            "name": user.first_name, "username": f"@{user.username}" if user.username else "None",
            "balance": 0.00, "spent": 0.00, "refer": 0, "refer_earn": 0.00, "status": "Unverified", "referred_by": None
        }
    return USER_DATA[user.id]

async def is_admin(context, user_id, chat_id):
    try:
        chat_id_int = int(chat_id.replace("@", "-100")) if chat_id.startswith("@") else chat_id
        member = await context.bot.get_chat_member(chat_id_int, user_id)
        return member.status in ['administrator', 'creator']
    except: return False

# ========== 1. START + VERIFY ==========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    args = context.args
    if args:
        try:
            referrer_id = int(args[0])
            if referrer_id!= user.id and user.id not in USER_DATA:
                get_user_data(user)
                USER_DATA[user.id]["referred_by"] = referrer_id
                if referrer_id in USER_DATA:
                    USER_DATA[referrer_id]["refer"] += 1
                    USER_DATA[referrer_id]["refer_earn"] += REFER_BONUS
                    USER_DATA[referrer_id]["balance"] += REFER_BONUS
                    await context.bot.send_message(referrer_id, f"🎉 অভিনন্দন!\nআপনার রেফারে {user.first_name} জয়েন করেছে।\n💰 {REFER_BONUS} TK বোনাস পেয়েছেন।")
        except: pass

    get_user_data(user)
    keyboard = [
        [InlineKeyboardButton("📢 Channel 1", url=CHANNEL_1)],
        [InlineKeyboardButton("📢 Channel 2", url=CHANNEL_2)],
        [InlineKeyboardButton("✅ Verify", callback_data="verify")]
    ]
    await update.message.reply_text("🚀 *BD KING MEDIA BOT*\n\nবট ব্যবহার করতে আগে নিচের ২ টা চ্যানেল Join করুন।", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

async def main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE, edit=False):
    u = get_user_data(update.effective_user)
    text = f"🚀 *BD KING MEDIA BOT*\n\n💰 ব্যালেন্স: {u['balance']:.2f} TK"
    keyboard = [
        [InlineKeyboardButton("🟢 Buy Service", callback_data="buy"), InlineKeyboardButton("💰 Deposit", callback_data="deposit")],
        [InlineKeyboardButton("👥 Refer & Earn", callback_data="refer"), InlineKeyboardButton("📜 Service Price", callback_data="price_list")],
        [InlineKeyboardButton("📞 সাপোর্ট", callback_data="support"), InlineKeyboardButton("👤 My Profile", callback_data="my_profile")]
    ]
    if edit: await update.callback_query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")
    else: await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

# ========== 2. REFER SYSTEM ==========
async def show_refer(query, user):
    u = get_user_data(user)
    refer_link = f"https://t.me/{BOT_USERNAME}?start={user.id}"
    text = f"""👥 *REFER & EARN*
━━━━━━━━━━━━━━
প্রতি রেফারে পান: *{REFER_BONUS} TK* 💰

আপনার রেফার লিংক:
`{refer_link}`

মোট রেফার: {u['refer']} জন
রেফার থেকে আয়: {u['refer_earn']:.2f} TK
━━━━━━━━━━━━━━"""
    keyboard = [[InlineKeyboardButton("⬅️ মেইন মেনু", callback_data="back_to_menu")]]
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

# ========== 3. BUY SERVICE - 5 CATEGORY ==========
async def show_categories(query):
    keyboard = [
        [InlineKeyboardButton("🎵 TikTok", callback_data="cat_tiktok"), InlineKeyboardButton("🔵 Facebook", callback_data="cat_facebook")],
        [InlineKeyboardButton("📷 Instagram", callback_data="cat_instagram"), InlineKeyboardButton("✈️ Telegram", callback_data="cat_telegram")],
        [InlineKeyboardButton("🎥 YouTube", callback_data="cat_youtube")],
        [InlineKeyboardButton("⬅️ মেইন মেনু", callback_data="back_to_menu")]
    ]
    await query.edit_message_text("🟢 *সার্ভিস ক্যাটাগরি সিলেক্ট করুন*", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

SERVICES = {
    "telegram": [["👥 1K Member", 30], ["💎 1K Lifetime Member", 150], ["👁️ Post View 1K", 10], ["🔥 Post React 1K", 20], ["📊 100 Vote", 15]],
    "tiktok": [["🎵 1K Like", 25], ["👀 10K View", 15], ["👥 1K Follower", 60], ["🔄 1K Share", 30], ["💬 100 Real Comment", 40]],
    "youtube": [["🎥 1K Subscriber", 250], ["👍 1K Like", 20], ["👀 1K View", 25], ["💬 100 Comment", 50]],
    "instagram": [["📷 1K Follower", 70], ["❤️ 1K Like", 20], ["👀 10K View", 15], ["👀 100K View", 100]],
    "facebook": [["👥 1K Real Follower", 80], ["👍 1K Post React", 25], ["💬 100 Comment", 45], ["🔄 1K Share", 35], ["🎬 1K Video View", 20]]
}

async def show_services(query, cat):
    cat_name = {"telegram":"✈️ Telegram","tiktok":"🎵 TikTok","youtube":"🎥 YouTube","instagram":"📷 Instagram","facebook":"🔵 Facebook"}
    text = f"*{cat_name[cat]} সার্ভিস*\nসার্ভিস সিলেক্ট করুন 👇"
    keyboard = []
    for name, price in SERVICES[cat]:
        safe_name = name.replace(' ', '-')
        callback = f"order_{cat}_{price}_{safe_name}"
        keyboard.append([InlineKeyboardButton(f"{name} - {price} TK", callback_data=callback)])
    keyboard.append([InlineKeyboardButton("⬅️ ব্যাক করুন", callback_data="buy")])
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

# ========== 4. BUTTON + ORDER HANDLER ==========
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query; await query.answer(); user = query.from_user; data = query.data; u = get_user_data(user)

    if data == "verify": await main_menu(update, context, edit=True)
    elif data == "back_to_menu": await main_menu(update, context, edit=True)
    elif data == "buy": await show_categories(query)
    elif data == "refer": await show_refer(query, user)
    elif data.startswith("cat_"): await show_services(query, data.split("_")[1])
    elif data == "price_list": await show_price_list(query)
    elif data == "deposit": context.user_data['step'] = "waiting_amount"; await query.edit_message_text("💰 কত টাকা ডিপোজিট করবেন?\n*সর্বনিম্ন: 10 TK | সর্বোচ্চ: 5000 TK*", parse_mode="Markdown")
    elif data == "bkash": await show_payment(query, context, "Bkash", BKASH_NUMBER)
    elif data == "nagad": await show_payment(query, context, "Nagad", NAGAD_NUMBER)
    elif data == "my_profile": await show_profile(query, user)
    elif data == "support": await show_support(query)

    elif data.startswith("order_"):
        _, cat, price, safe_name = data.split("_", 3); price = int(price); name = safe_name.replace('-', ' ')
        if u['balance'] < price: await query.answer(f"❌ ব্যালেন্স নেই। আপনার ব্যালেন্স: {u['balance']:.2f} TK", show_alert=True); return
        u['balance'] -= price; u['spent'] += price
        context.user_data['order'] = {'service': f"{cat} {name}", 'price': price}
        context.user_data['step'] = "waiting_link"
        await query.edit_message_text(f"📦 *সার্ভিস*: {cat} {name}\n💰 *প্রাইস*: {price} TK\nএখন লিংক/ইউজারনেম/পোস্ট লিংক পাঠান 👇", parse_mode="Markdown")

    elif data.startswith("confirm_deposit_"):
        if user.id!= ADMIN_ID: await query.answer("❌ Permission নেই", show_alert=True); return
        req_id = data.split("_")[2]; req = PENDING_DEPOSIT.get(req_id)
        if req: USER_DATA[req['user_id']]['balance'] += req['amount']
        await context.bot.send_message(req['user_id'], f"✅ আপনার {req['amount']} TK ডিপোজিট সফল হয়েছে।\nনতুন ব্যালেন্স: {USER_DATA[req['user_id']]['balance']:.2f} TK")
        await query.edit_message_caption(caption=query.message.caption + "\n\n✅ *Approved by Admin*", parse_mode="Markdown")

    elif data.startswith("reject_deposit_"):
        if user.id!= ADMIN_ID: await query.answer("❌ Permission নেই", show_alert=True); return
        req_id = data.split("_")[2]; req = PENDING_DEPOSIT.get(req_id)
        if req: await context.bot.send_message(req['user_id'], f"❌ আপনার {req['amount']} TK ডিপোজিট বাতিল করা হয়েছে।")
        await query.edit_message_caption(caption=query.message.caption + "\n\n❌ *Rejected by Admin*", parse_mode="Markdown")

    elif data.startswith("confirm_order_"):
        if not await is_admin(context, user.id, ORDER_CHANNEL): await query.answer("❌ Permission নেই", show_alert=True); return
        order_id = data.split("_")[2]; order = ORDER_DATA.get(order_id)
        if order: await context.bot.send_message(order['user_id'], f"✅ আপনার অর্ডার Approved হয়েছে।\n📦 সার্ভিস: {order['service']}\n🔗 লিংক: {order['link']}\nশীঘ্রই কাজ শুরু হবে।")
        await query.edit_message_text(text=query.message.text + f"\n\n✅ *Confirmed by {user.first_name}*", parse_mode="Markdown")

    elif data.startswith("reject_order_"):
        if not await is_admin(context, user.id, ORDER_CHANNEL): await query.answer("❌ Permission নেই", show_alert=True); return
        order_id = data.split("_")[2]; order = ORDER_DATA.get(order_id)
        if order: USER_DATA[order['user_id']]['balance'] += order['price']
        await context.bot.send_message(order['user_id'], f"❌ আপনার অর্ডার Reject করা হয়েছে।\n{order['price']} TK আপনার ব্যালেন্সে রিফান্ড করা হয়েছে।")
        await query.edit_message_text(text=query.message.text + f"\n\n❌ *Rejected by {user.first_name}*", parse_mode="Markdown")

# ========== 5. OTHER PAGES ==========
async def show_payment(query, context, method, number):
    amount = context.user_data.get('amount', 0)
    text = f"💳 *{method} PAYMENT*\n━━━━━━━━━━━━━━\n🔹 নাম্বার: `{number}`\n💰 পরিমাণ: {amount} TK\n━━━━━━━━━━━━━━\n✅ পেমেন্ট করে নিচে স্ক্রিনশট পাঠান।"
    context.user_data['step'] = "waiting_screenshot"; context.user_data['method'] = method
    await query.edit_message_text(text, parse_mode="Markdown")

async def show_profile(query, user):
    u = get_user_data(user)
    text = f"👤 *MY PROFILE*\n━━━━━━━━━━━━━━\nনাম: {u['name']}\nইউজার: {u['username']}\nআইডি: `{user.id}`\n\n💰 ব্যালেন্স: {u['balance']:.2f} TK\n💸 মোট খরচ: {u['spent']:.2f} TK\n👥 মোট রেফার: {u['refer']} জন\n💎 রেফার আয়: {u['refer_earn']:.2f} TK\n⭐ স্ট্যাটাস: {u['status']}\n━━━━━━━━━━━━━━"
    keyboard = [[InlineKeyboardButton("⬅️ মেইন মেনু", callback_data="back_to_menu")]]
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

async def show_support(query):
    text = "📞 *সাপোর্ট সেন্টার*\n\n⏰ সময়: সকাল ১০টা - রাত ১০টা\nযেকোনো সমস্যায় অ্যাডমিনকে মেসেজ দিন।"
    keyboard = [[InlineKeyboardButton("💬 অ্যাডমিনের সাথে কথা বলুন", url=SUPPORT_USERNAME)], [InlineKeyboardButton("🔙 মেইন মেনু", callback_data="back_to_menu")]]
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

async def show_price_list(query):
    text = "📜 *FULL PRICE LIST*\n━━━━━━━━━━━━━━\n"
    for cat, items in SERVICES.items():
        text += f"\n*{cat.upper()}*\n"
        for name, price in items: text += f"{name}: {price} TK\n"
    keyboard = [[InlineKeyboardButton("⬅️ মেইন মেনু", callback_data="back_to_menu")]]
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

# ========== 6. MESSAGE HANDLER ==========
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user; step = context.user_data.get('step')
    if step == "waiting_amount" and update.message.text.isdigit():
        amount = int(update.message.text)
        if 10 <= amount <= 5000:
            context.user_data['amount'] = amount
            keyboard = [[InlineKeyboardButton("💰 Bkash", callback_data="bkash")], [InlineKeyboardButton("💰 Nagad", callback_data="nagad")]]
            await update.message.reply_text(f"💰 {amount} TK\nপেমেন্ট মেথড সিলেক্ট করুন:", reply_markup=InlineKeyboardMarkup(keyboard))
        else: await update.message.reply_text("❌ 10 থেকে 5000 টাকার মধ্যে লিখুন।")

    elif step == "waiting_screenshot" and update.message.photo:
        amount = context.user_data['amount']; method = context.user_data['method']
        req_id = f"deposit_{user.id}_{random.randint(1000,9999)}"; PENDING_DEPOSIT[req_id] = {'user_id': user.id, 'amount': amount, 'method': method}
        caption = f"🚨 *নতুন ডিপোজিট রিকুয়েস্ট* 🚨\n━━━━━━━━━━━━━━\n👤 নাম: {user.first_name}\n🆔 আইডি: `{user.id}`\n💰 পরিমাণ: {amount} TK\n💳 মেথড: {method}"
        keyboard = [[InlineKeyboardButton("✅ Confirm", callback_data=f"confirm_deposit_{req_id}")], [InlineKeyboardButton("❌ Reject", callback_data=f"reject_deposit_{req_id}")]]
        await context.bot.send_photo(chat_id=DEPOSIT_CHANNEL, photo=update.message.photo[-1].file_id, caption=caption, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")
        await update.message.reply_text("✅ স্ক্রিনশট জমা হয়েছে। এডমিন ভেরিফাই করলে ব্যালেন্স এড হবে।")
        context.user_data.clear()

    elif step == "waiting_link" and update.message.text:
        order = context.user_data['order']; order_id = f"order_{user.id}_{random.randint(1000,9999)}"
        ORDER_DATA[order_id] = {'user_id': user.id, 'service': order['service'], 'link': update.message.text, 'price': order['price']}
        caption = f"🚨 *NEW ORDER* 🚨\n━━━━━━━━━━━━━━\n👤 নাম: {user.first_name}\n🆔 আইডি: `{user.id}`\n📦 সার্ভিস: {order['service']}\n🔗 লিংক: {update.message.text}\n💰 প্রাইস: {order['price']} TK"
        keyboard = [[InlineKeyboardButton("✅ Confirm", callback_data=f"confirm_order_{order_id}")], [InlineKeyboardButton("❌ Reject", callback_data=f"reject_order_{order_id}")]]
        await context.bot.send_message(chat_id=ORDER_CHANNEL, text=caption, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")
        await update.message.reply_text("✅ অর্ডার জমা হয়েছে। Admin Approve করলে কাজ শুরু হবে।")
        context.user_data.clear()

# ========== RUN ==========
app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(button))
app.add_handler(MessageHandler(filters.TEXT | filters.PHOTO, handle_message))
print("Bot Running...")
app.run_polling()
