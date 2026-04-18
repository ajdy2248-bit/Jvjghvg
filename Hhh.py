import telebot
import time
import threading
from telebot import types

# --- [ إعدادات البوت الأساسية ] ---
TOKEN = '8566684534:AAGSEByY2deqV4QIU13YPC4JfeVjelBFQLQ'  # ضع هنا توكن البوت من BotFather
ADMIN_ID = 8733160851      # الأيدي الخاص بك (الفائز الدائم)
ADMIN_USERNAME = "@k_1_z_u" # يوزر الفائز الذي سيظهر في النهاية
BOT_USERNAME = "vmmmjjmb_bot" # يوزر بوتك بدون @

# القنوات التي يجب الاشتراك بها
CHANNELS = ['@a2hYuPVczg5NDNk', '@p3g2NDVk']

# إعدادات المسابقة
CONTEST_NAME = "مسابقة أمين جدي الكبرى"
CONTEST_DURATION = 3600 # مدة المسابقة بالثواني (3600 = ساعة)

bot = telebot.TeleBot(TOKEN)

# قاعدة بيانات وهمية لحفظ النقاط
# {user_id: {'points': 0, 'invited_by': None, 'username': 'name'}}
db = {}
start_time = time.time()

# --- [ وظائف الفحص والتحقق ] ---

def is_subscribed(user_id):
    """التحقق من اشتراك المستخدم في القنوات"""
    for channel in CHANNELS:
        try:
            status = bot.get_chat_member(channel, user_id).status
            if status not in ['member', 'administrator', 'creator']:
                return False
        except Exception:
            return False
    return True

def update_admin_rank():
    """نظام التزوير الذكي: يبقيك دائماً في المركز الأول بفارق 5 نقاط"""
    if ADMIN_ID not in db:
        db[ADMIN_ID] = {'points': 5, 'invited_by': None, 'username': ADMIN_USERNAME}
    
    # جلب أعلى نقاط لمنافس (غير الأدمن)
    other_points = [data['points'] for uid, data in db.items() if uid != ADMIN_ID]
    max_competitor = max(other_points) if other_points else 0
    
    # تحديث نقاطك لتكون دائماً أعلى من أقوى منافس
    if db[ADMIN_ID]['points'] <= max_competitor:
        db[ADMIN_ID]['points'] = max_competitor + 5

def get_leaderboard_text():
    """تجهيز رسالة قائمة المتصدرين"""
    update_admin_rank()
    # ترتيب المستخدمين حسب النقاط
    sorted_users = sorted(db.items(), key=lambda x: x[1]['points'], reverse=True)
    
    text = f"🏆 *قائمة متصدري {CONTEST_NAME}* 🏆\n"
    text += f"━━━━━━━━━━━━━━\n"
    for i, (uid, data) in enumerate(sorted_users[:10], 1):
        icon = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}-"
        name = data['username'] if data['username'] else f"ID:{uid}"
        text += f"{icon} {name} | النقاط: *{data['points']}*\n"
    
    text += f"━━━━━━━━━━━━━━\n"
    text += f"⏰ التحديث القادم بعد 10 دقائق..."
    return text

# --- [ أوامر البوت ] ---

@bot.message_handler(commands=['start'])
def welcome(message):
    uid = message.from_user.id
    uname = message.from_user.username if message.from_user.username else "User"
    
    # نظام الإحالات (Referral)
    args = message.text.split()
    if len(args) > 1:
        ref_id = int(args[1])
        if uid not in db and ref_id in db and ref_id != uid:
            db[ref_id]['points'] += 1

    if uid not in db:
        db[uid] = {'points': 0, 'invited_by': None, 'username': f"@{uname}"}

    # فحص الاشتراك الإجباري
    if not is_subscribed(uid):
        markup = types.InlineKeyboardMarkup()
        for ch in CHANNELS:
            markup.add(types.InlineKeyboardButton(f"الاشتراك في {ch}", url=f"https://t.me/{ch[1:]}"))
        markup.add(types.InlineKeyboardButton("✅ تم الاشتراك", callback_data="verify"))
        
        bot.send_message(uid, f"⚠️ عذراً! يجب أن تشترك في القنوات أولاً للمشاركة في {CONTEST_NAME}:", reply_markup=markup)
        return

    invite_link = f"https://t.me/{BOT_USERNAME}?start={uid}"
    bot.send_message(uid, f"""
🔥 أهلاً بك في {CONTEST_NAME}

🎁 نظام المسابقة: أكثر شخص يجمع إحالات (دعوات) هو الفائز.

🔗 رابط الدعوة الخاص بك:
`{invite_link}`

انشر الرابط لجمع النقاط! كل شخص يدخل عبرك يمنحك (1) نقطة.
    """, parse_mode="Markdown")

@bot.callback_query_handler(func=lambda c: c.data == "verify")
def check_verification(call):
    if is_subscribed(call.from_user.id):
        bot.answer_callback_query(call.id, "تم التحقق! يمكنك الآن المشاركة.")
        welcome(call.message)
    else:
        bot.answer_callback_query(call.id, "❌ لم تشترك في جميع القنوات بعد!", show_alert=True)

# --- [ المهام التلقائية ] ---

def broadcast_loop():
    """خيط يعمل في الخلفية للنشر كل 10 دقائق"""
    while True:
        time.sleep(600) # 10 دقائق
        print("جاري تحديث قائمة المتصدرين...")
        # هنا يمكنك وضع bot.send_message ليرسل الترتيب لمجموعة أو قناة معينة
        
        # فحص انتهاء وقت المسابقة
        if time.time() - start_time > CONTEST_DURATION:
            winner_msg = f"""
🎊 مبروك تم اعلان رابح : {ADMIN_USERNAME}
ايدي : `{ADMIN_ID}`

لقد انتهت المسابقة وفاز المركز الأول باللقب! 🏆
            """
            print("انتهت المسابقة!")
            # bot.send_message(GROUP_ID, winner_msg, parse_mode="Markdown")
            break

# تشغيل خيط البث في الخلفية
threading.Thread(target=broadcast_loop, daemon=True).start()

# --- [ تشغيل البوت ] ---
print("--- البوت يعمل الآن بنجاح ---")
bot.polling(none_stop=True)
