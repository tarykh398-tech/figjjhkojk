#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# ELITE DOWNLOAD 👑 V5 NEXT GENERATION  |  Telegram Media Downloader  |  pyTelegramBotAPI + SQLite
# TikTok / Instagram / Facebook / X / Pinterest / Snapchat / Direct URLs
import os, re, io, json, glob, time, shutil, socket, logging, sqlite3, secrets, threading, queue
import subprocess, tempfile, html, ipaddress, csv, signal
from logging.handlers import RotatingFileHandler
from datetime import date
from urllib.parse import urlparse
import requests
import yt_dlp
import telebot
from telebot import types

# ====================== الإعدادات ======================
BOT_USERNAME = "elite_download_TikTok_bot"
BOT_LINK = "https://t.me/" + BOT_USERNAME
DEV = "https://t.me/elite_fx_editor"
BOT_TOKEN = (os.environ.get("BOT_TOKEN", "").strip()
             or "9086596597:AAFs30gtRPSelugHQmMB4FfeoFiFhcO9Btg")
# Vid Kraken (اختياري): مفتاح الـAPI. لو مش موجود المزوّد بيقفل خالص ومفيش أي رسالة خطأ جديدة.
VIDKRAKEN_API_KEY = (os.environ.get("f49f203e-70a0-4889-8f92-13f959360c2a", "") or "").strip()
# رقمك في تليجرام (اختياري): ADMIN_ID=8831078167 أو أكتر من واحد بفاصلة
ADMIN_IDS = [int(x) for x in re.findall(r"\d{5,}", os.environ.get("ADMIN_ID", ""))]
DATA_DIR = os.environ.get("DATA_DIR", ".")
DB_FILE = os.path.join(DATA_DIR, "elite_pro.db")
# فيديو الترحيب: حط الـ file_id في خانة WELCOME_VIDEO_ID في الاستضافة،
# أو اكتبه هنا بين علامتي التنصيص لو الاستضافة مش بتاخد المتغيرات.
WELCOME_VIDEO_FALLBACK = "BAACAgQAAxkBAANJaxOpgsQlAAEZEl5RvcA71P6Cyu_qAAKIIQAC1COhUCbGYwW6ufA-PQQ"
# صورة الترحيب (البانر): ابعت الصورة للبوت وانت المطور (كصورة مش كملف)، انسخ الـ file_id وحطه هنا.
# لو فاضي أو فشل، البوت بيبعت فيديو الترحيب، وبعده نص بس.
WELCOME_PHOTO_FALLBACK = "PUT_WELCOME_PHOTO_FILE_ID_HERE"
MAX_MB = 49
MAX_BYTES = MAX_MB * 1024 * 1024
UA = {"User-Agent": "Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Mobile Safari/537.36"}
START_TS = int(time.time())
WORKERS = 3
PLATFORMS = ["tiktok", "instagram", "facebook", "x", "pinterest", "snapchat", "youtube", "direct"]
PLAT_NAME = {"tiktok": "TikTok", "instagram": "Instagram", "facebook": "Facebook",
             "x": "X (Twitter)", "pinterest": "Pinterest", "snapchat": "Snapchat", "youtube": "YouTube", "direct": "Direct URL"}
PLAT_ICON = {"tiktok": "🎵", "instagram": "📸", "facebook": "📘", "x": "✖️",
             "pinterest": "📌", "snapchat": "👻", "youtube": "▶️", "direct": "🔗"}
DEFAULTS = {"free_daily": "10", "vip_daily": "50", "free_links": "2", "vip_links": "5",
            "maintenance": "0", "off": "", "ad": "", "force_channel": "", "workers": "3", "auto_backup": "1"}
PL_FREE, PL_VIP = 3, 8          # أقصى عدد عناصر قائمة التشغيل/الألبوم في المرة
VIP_PLANS = (7, 30, 90, 365)    # مدد عضوية VIP بالأيام (للتوافق مع الصيغة القديمة "رقم أيام")
# أزرار مدد VIP في لوحة المطور: (كود، اسم، ثواني). كل زرار بيحط vip_until = الوقت الحالي + المدة
VIP_DURATIONS = (("h", "⏱ ساعة", 3600), ("d", "📅 يوم", 86400), ("w", "🗓 أسبوع", 7 * 86400),
                 ("m", "🌙 شهر", 30 * 86400), ("q", "📆 3 شهور", 90 * 86400), ("y", "👑 سنة", 365 * 86400))
BOT_VERSION = "V5 NEXT GENERATION"

class RedactFormatter(logging.Formatter):
    """يمنع ظهور التوكن في أي لوج"""
    def format(self, record):
        out = super().format(record)
        tok = BOT_TOKEN
        if tok and tok != "PUT_YOUR_BOT_TOKEN_HERE":
            out = out.replace(tok, "***TOKEN***")
        vk = globals().get("VIDKRAKEN_API_KEY") or ""
        if len(vk) > 8:
            out = out.replace(vk, "***VIDKRAKEN_KEY***")
        out = re.sub(r"(?i)bearer\s+[A-Za-z0-9._\-]{16,}", "Bearer ***", out)
        return re.sub(r"\b\d{6,12}:[A-Za-z0-9_-]{30,}\b", "***TOKEN***", out)

_fmt = RedactFormatter("%(asctime)s %(levelname)s %(message)s")
_root = logging.getLogger()
_root.setLevel(logging.INFO)
_sh = logging.StreamHandler()
_sh.setFormatter(_fmt)
_root.addHandler(_sh)
try:
    _fh = RotatingFileHandler(os.path.join(DATA_DIR, "elite_errors.log"), maxBytes=400000, backupCount=1,
                              encoding="utf-8")
    _fh.setLevel(logging.WARNING)      # الأخطاء بس في الملف
    _fh.setFormatter(_fmt)
    _root.addHandler(_fh)
except Exception:
    pass
log = logging.getLogger("elite")

# ====================== النصوص (عربي / English) ======================
TX = {
 "ar": {
  "welcome": ("🖤 ━━━━━━━━━━━━━━ 🖤\n"
              "⚜️ <b>ELITE DOWNLOAD 👑</b> ⚜️\n"
              "🖤 ━━━━━━━━━━━━━━ 🖤\n\n"
              "أهلاً بيك في أقوى بوت تحميل 👑\n\n"
              "🎵 TikTok  •  📸 Instagram  •  📘 Facebook\n"
              "✖️ X  •  📌 Pinterest  •  👻 Snapchat  •  🔗 روابط مباشرة\n\n"
              "🎬 اختار الجودة قبل التحميل\n🎧 MP3  •  🖼 صورة الغلاف  •  📚 ألبومات\n"
              "❤️ مفضلة  •  📦 ملفاتك  •  👑 VIP\n\n"
              "ابعتلي أي رابط وأنا أكمّل 👇"),
  "menu_title": "⚜️ <b>القائمة الرئيسية</b>\nاختار من الأزرار 👇",
  "b_dl": "📥 تحميل فيديو", "b_mp3": "🎵 استخراج MP3", "b_thumb": "🖼 استخراج صورة الغلاف",
  "b_stats": "📊 إحصائياتي", "b_hist": "🕘 سجل التحميلات", "b_fav": "❤️ المفضلة",
  "b_lang": "🌐 تغيير اللغة", "b_set": "⚙️ الإعدادات", "b_vip": "👑 VIP", "b_about": "ℹ️ حول البوت",
  "b_mine": "📂 حسابي وملفاتي", "b_files": "📦 مدير الملفات", "b_redo": "🔄 إعادة آخر رابط", "b_top": "📈 ترتيب المنصات",
  "mine_title": "📂 <b>حسابي وملفاتي</b>\nإحصائياتك، سجلك، مفضلتك وملفاتك 👇",
  "files_head": "📦 <b>مدير الملفات</b>  صفحة %d/%d\nاضغط 📤 عشان تستلم الملف تاني فوراً، أو 🗑 عشان تمسحه من قائمتك:",
  "files_empty": "📦 مفيش ملفات لسه. أي حاجة تحمّلها هتظهر هنا.",
  "f_gone": "⚠️ الملف القديم مش متاح على تليجرام، هفتحلك الرابط تاني.",
  "f_deleted": "🗑 اتمسح من قائمتك.",
  "redo_none": "🔄 مفيش رابط سابق. ابعت رابط الأول.",
  "top_head": "📈 <b>ترتيب أكثر المنصات استخداماً</b>\n\n🌍 كل المستخدمين:\n%s\n\n👤 أنت:\n%s",
  "top_none": "— لسه مفيش —",
  "s_status": "🔔 إشعارات حالة التحميل: %s",
  "q_pos": "🕐 في الطابور، ترتيبك: %d",
  "prog": "⏳ جاري التحميل... %d%%",
  "retry": "🔁 حصلت مشكلة، بحاول تاني...",
  "b_pl": "📚 تحميل الكل (%d)", "b_first": "🎬 أول عنصر بس",
  "c_pl": "📚 قائمة / ألبوم", "pl_n": "%d عنصر (هنزّل أول %d)",
  "pl_done": "✅ تم تحميل %d من %d عنصر.", "pl_skip": "⚠️ اتخطيت %d عنصر (أكبر من %dMB أو فشل).",
  "fs_msg": "📢 لازم تشترك في القناة %s الأول عشان تستخدم البوت.\nاشترك وبعدين اضغط «تحقق».",
  "fs_join": "📢 اشترك في القناة", "fs_check": "✅ تحقق من الاشتراك",
  "fs_still": "❌ لسه مش مشترك في القناة.", "fs_ok": "✅ تمام! تقدر تستخدم البوت دلوقتي.",
  "abuse": "🚫 طلبات كتير بسرعة. اتوقفت مؤقتاً لحد %d دقايق.",
  "vip_soon": "⏰ عضوية VIP عندك هتنتهي بكرة (%s). للتجديد كلّم المطور.",
  "vip_ended": "⌛ عضوية VIP انتهت. رجع حسابك عادي. للتجديد كلّم المطور.",
  "vip_plans": "\n\n🗓 المدد المتاحة: أسبوع، شهر، 3 شهور، سنة (بيفعّلها المطور).",
  "vip_stats": "\n\n📈 <b>إحصائياتك الموسعة (VIP)</b>\n🎬 فيديو: %d  🎧 MP3: %d  🖼 غلاف: %d\n❌ فاشل: %d\n📅 آخر 30 يوم: %d (متوسط %.1f/يوم)\n%s",
  "by_plat": "حسب المنصة:",
  "r_ig_login": "انستا محتاج تسجيل دخول من السيرفر", "r_ig_rate": "انستا رافض طلبات كتير من نفس السيرفر (Rate limit)",
  "r_ig_private": "البوست خاص أو مش متاح", "r_ig_404": "الرابط مش موجود",
  "r_ig_timeout": "السيرفر مش عارف يوصل لانستا (Timeout)", "r_ig_403": "انستا رفض الطلب (403)",
  "r_ig_fail": "فشل التحميل من انستا", "r_ig_embed_fail": "طريقة الاحتياط (embed) فشلت كمان",
  "r_x_novideo": "التغريدة مفيهاش فيديو عام أو محتاجة تسجيل دخول",
  "r_audio_fail": "فشل استخراج الصوت من الفيديو",
  "b_rate": "⭐ قيّم البوت", "rate_ask": "⭐ قيّم البوت من 1 لـ 5:", "rate_thanks": "شكراً على تقييمك %s ❤️",
  "b_admin": "🛠 لوحة المطور", "b_dev": "👨‍💻 المطور", "b_home": "🏠 الرئيسية", "b_cancel": "❌ إلغاء",
  "ask_link_dl": "📥 ابعتلي رابط الفيديو (TikTok / Instagram / Facebook / X / Pinterest / Snapchat / رابط مباشر).",
  "ask_link_mp3": "🎵 ابعتلي رابط الفيديو وأنا أطلّعلك الصوت MP3.",
  "ask_link_thumb": "🖼 ابعتلي رابط الفيديو وأنا أجيبلك صورة الغلاف.",
  "no_link": "🔗 ابعتلي رابط فيديو من TikTok أو Instagram أو Facebook أو X أو Pinterest أو Snapchat.",
  "bad_link": "⚠️ ده مش رابط صالح. لازم يبدأ بـ http:// أو https://",
  "unsupported": "⚠️ الرابط ده مش مدعوم.\nالمدعوم: TikTok, Instagram, Facebook, X, Pinterest, Snapchat (Spotlight)، وروابط الفيديو المباشرة (mp4 وغيره).",
  "plat_off": "⏸ تحميل %s موقوف مؤقتاً من المطور.",
  "maint": "🔧 البوت في وضع الصيانة دلوقتي. ارجع بعد شوية 🙏",
  "banned": "🚫 حسابك محظور من استخدام البوت.",
  "slow": "⏳ براحة شوية، استنى ثانيتين وجرب تاني.",
  "busy": "⏳ عندك تحميل شغال دلوقتي، استنى لما يخلص.",
  "limit": "📛 وصلت للحد اليومي (%d تحميل). يتجدد بكرة.\n👑 أعضاء VIP عندهم حد أعلى.",
  "too_many": "ℹ️ هاخد أول %d روابط بس من الرسالة.",
  "fetching": "🔎 بجيب معلومات الفيديو...",
  "card_head": "%s <b>%s</b>",
  "c_title": "📝 العنوان", "c_dur": "⏱ المدة", "c_size": "📦 الحجم المتوقع", "c_q": "🎞 الجودة",
  "unknown": "غير متوفر", "pick": "اختار الجودة 👇",
  "q_hd": "🎬 HD 720p", "q_lite": "📱 خفيف 480p", "q_best": "💎 أعلى جودة (VIP)",
  "q_audio": "🎧 MP3", "q_thumb": "🖼 الغلاف", "q_photo": "🖼 تحميل الصورة",
  "started": "⏳ جاري التحميل... استنى ثواني",
  "queued": "🕐 في الطابور، دورك قرّب...",
  "sending": "📤 جاري الإرسال...",
  "done_cap": "🚀 ELITE DOWNLOAD\nكل منصاتك في مكان واحد\n📩 @" + BOT_USERNAME,
  "too_big": "❌ الملف أكبر من %dMB (حد تليجرام للبوتات).\nجرّب «📱 خفيف 480p» أو «🎧 MP3».",
  "fail": "❌ معرفتش أحمّل ده.", "why": "\n🔍 السبب: ",
  "hint_instagram": "\nتأكد إن الحساب عام (Public) وإن الرابط فيديو أو ريل.",
  "hint_facebook": "\nتأكد إن الفيديو عام (Public).",
  "hint_pinterest": "\nتأكد إن البن عام وفيه فيديو.",
  "hint_snapchat": "\nتأكد إن الرابط Spotlight عام.",
  "r_snap_none": "👻 معرفتش ألاقي فيديو في رابط Snapchat ده. المدعوم: روابط Spotlight العامة. الستوريز والبروفايلات الخاصة مش متاحة.",
  "hint_tiktok": "\nجرب تاني بعد شوية.",
  "hint_x": "\nتأكد إن التغريدة عامة وفيها فيديو. بعض التغريدات بتحتاج تسجيل دخول وده مش بنتجاوزه.",
  "hint_direct": "\nتأكد إن الرابط مباشر لملف فيديو أو صوت ومش محمي بكلمة سر.",
  "no_ffmpeg": "مفيش أداة تحويل الصوت (ffmpeg) على السيرفر",
  "no_thumb": "❌ مفيش صورة غلاف متاحة للرابط ده.",
  "fav_added": "❤️ اتضافت للمفضلة", "fav_exists": "موجودة في المفضلة بالفعل",
  "fav_empty": "❤️ المفضلة فاضية.\nاضغط ❤️ تحت أي ملف بعد التحميل عشان تضيفه.",
  "fav_head": "❤️ <b>المفضلة</b>\nاضغط على رقم عشان تفتح الرابط من تاني:",
  "fav_clear": "🗑 مسح المفضلة", "fav_cleared": "🗑 اتمسحت المفضلة.",
  "hist_empty": "🕘 السجل فاضي. لسه محمّلتش حاجة.",
  "hist_head": "🕘 <b>آخر التحميلات</b>",
  "stats": ("📊 <b>إحصائياتي</b>\n\n👤 %s\n🆔 <code>%d</code>\n📅 انضممت: %s\n"
            "📥 إجمالي التحميلات: <b>%d</b>\n📆 النهاردة: <b>%d / %d</b>\n"
            "📱 أكتر منصة: %s\n👑 الحساب: %s"),
  "acc_free": "عادي", "acc_vip": "VIP لحد %s",
  "set_head": "⚙️ <b>الإعدادات</b>",
  "s_notif": "🔔 الإشعارات: %s", "s_on": "شغالة ✅", "s_off": "مقفولة ❌",
  "s_qual": "🎞 الجودة المفضلة: %s", "s_delhist": "🗑 حذف السجل",
  "s_priv": "🔒 سياسة الخصوصية", "s_terms": "📜 شروط الاستخدام", "s_lang": "🌐 اللغة",
  "q_ask": "اسألني كل مرة", "q_hd_n": "HD 720p", "q_lite_n": "خفيف 480p", "q_best_n": "أعلى جودة (VIP)",
  "q_pick": "🎞 اختار الجودة المفضلة:\nلو اخترت جودة معينة هحمّل على طول من غير ما أسألك.",
  "q_vip_only": "👑 الجودة دي لأعضاء VIP بس.",
  "del_ask": "⚠️ متأكد إنك عايز تمسح السجل والمفضلة؟", "del_yes": "✅ أيوه امسح", "del_done": "🗑 اتمسح السجل.",
  "priv": ("🔒 <b>سياسة الخصوصية</b>\n\nبنسجل: رقمك واسمك ويوزرك وعدد التحميلات وروابط التحميلات "
           "(للسجل والمفضلة والإحصائيات) وبس.\nمش بنخزن الفيديوهات: بتتمسح بعد الإرسال.\n"
           "بتقدر تمسح سجلك من ⚙️ الإعدادات في أي وقت. مش بنشارك بياناتك مع أي طرف."),
  "terms": ("📜 <b>شروط الاستخدام</b>\n\n• البوت للمحتوى العام (Public) واللي مسموح تحمّله.\n"
            "• احترم حقوق الملكية وشروط كل منصة، والمسؤولية على المستخدم.\n"
            "• مبنتجاوزش حماية المنصات ولا المحتوى الخاص.\n• الاستخدام المفرط أو المسيء ممكن يتحظر."),
  "lang_pick": "🌐 اختار اللغة / Choose language:", "lang_set": "✅ تم تغيير اللغة",
  "vip_head": ("👑 <b>ELITE VIP</b>\n\n⚡ أولوية في الطابور\n📈 حد يومي أعلى (%d تحميل)\n🔗 لحد %d روابط في الرسالة\n"
               "🗂 سجل أوسع (30 تحميل)\n💎 جودة أعلى (لحد 1080p ضمن حد 49MB)\n\n"),
  "vip_active": "✅ عضويتك فعّالة لحد: <b>%s</b> (باقي %s)",
  "vip_none": "عضويتك دلوقتي: عادي.\nالتفعيل بيتم من المطور، مفيش دفع جوه البوت.",
  "about": ("ℹ️ <b>ELITE DOWNLOAD 👑</b>\n\nبوت تحميل من TikTok / Instagram / Facebook / X / Pinterest / Snapchat "
            "وروابط الفيديو المباشرة.\n🎧 MP3  •  🖼 غلاف  •  ❤️ مفضلة  •  🕘 سجل\n\n"
            "⚠️ ملاحظات صريحة:\n• Instagram ساعات بيطلب تسجيل دخول ومش بنتجاوزه.\n"
            "• X بيشتغل مع التغريدات العامة اللي فيها فيديو بس.\n"
            "• الحد الأقصى للملف %dMB (قيد تليجرام).\n\nالمطور: @elite_fx_editor"),
  "ad_prefix": "📢 ",
  "only_admin": "🛠 ده للمطور بس 🙏",
  "admin_claim": "✅ بقيت أنت المطور.\nرقمك: <code>%d</code>\n\nحط الرقم ده في ADMIN_ID في إعدادات الاستضافة عشان يفضل معاك بعد أي تشغيل جديد.",
 },
 "en": {
  "welcome": ("🖤 ━━━━━━━━━━━━━━ 🖤\n"
              "⚜️ <b>ELITE DOWNLOAD 👑</b> ⚜️\n"
              "🖤 ━━━━━━━━━━━━━━ 🖤\n\n"
              "Welcome to the most powerful downloader 👑\n\n"
              "🎵 TikTok  •  📸 Instagram  •  📘 Facebook\n"
              "✖️ X  •  📌 Pinterest  •  👻 Snapchat  •  🔗 Direct links\n\n"
              "🎬 Pick the quality before downloading\n🎧 MP3  •  🖼 Thumbnail  •  📚 Albums\n"
              "❤️ Favorites  •  📦 Your files  •  👑 VIP\n\n"
              "Send me any link to start 👇"),
  "menu_title": "⚜️ <b>Main menu</b>\nPick an option 👇",
  "b_dl": "📥 Download video", "b_mp3": "🎵 Extract MP3", "b_thumb": "🖼 Get thumbnail",
  "b_stats": "📊 My stats", "b_hist": "🕘 History", "b_fav": "❤️ Favorites",
  "b_lang": "🌐 Language", "b_set": "⚙️ Settings", "b_vip": "👑 VIP", "b_about": "ℹ️ About",
  "b_mine": "📂 My space", "b_files": "📦 File manager", "b_redo": "🔄 Redo last link", "b_top": "📈 Platform ranking",
  "mine_title": "📂 <b>My space</b>\nYour stats, history, favorites and files 👇",
  "files_head": "📦 <b>File manager</b>  page %d/%d\nTap 📤 to get the file again instantly, or 🗑 to remove it from your list:",
  "files_empty": "📦 No files yet. Anything you download will show up here.",
  "f_gone": "⚠️ The old file is no longer available on Telegram, opening the link again.",
  "f_deleted": "🗑 Removed from your list.",
  "redo_none": "🔄 No previous link. Send a link first.",
  "top_head": "📈 <b>Most used platforms</b>\n\n🌍 All users:\n%s\n\n👤 You:\n%s",
  "top_none": "— nothing yet —",
  "s_status": "🔔 Download status updates: %s",
  "q_pos": "🕐 In the queue, your place: %d",
  "prog": "⏳ Downloading... %d%%",
  "retry": "🔁 Something went wrong, trying again...",
  "b_pl": "📚 Download all (%d)", "b_first": "🎬 First item only",
  "c_pl": "📚 Playlist / album", "pl_n": "%d items (I will download the first %d)",
  "pl_done": "✅ Downloaded %d of %d items.", "pl_skip": "⚠️ Skipped %d items (bigger than %dMB or failed).",
  "fs_msg": "📢 You must join the channel %s first to use the bot.\nJoin, then press «Check».",
  "fs_join": "📢 Join the channel", "fs_check": "✅ Check subscription",
  "fs_still": "❌ You have not joined the channel yet.", "fs_ok": "✅ All set! You can use the bot now.",
  "abuse": "🚫 Too many requests too fast. You are paused for %d minutes.",
  "vip_soon": "⏰ Your VIP membership ends tomorrow (%s). Contact the developer to renew.",
  "vip_ended": "⌛ Your VIP membership has ended. Your account is back to Free. Contact the developer to renew.",
  "vip_plans": "\n\n🗓 Available terms: 1 week, 1 month, 3 months, 1 year (activated by the developer).",
  "vip_stats": "\n\n📈 <b>Your extended stats (VIP)</b>\n🎬 Video: %d  🎧 MP3: %d  🖼 Thumbnail: %d\n❌ Failed: %d\n📅 Last 30 days: %d (avg %.1f/day)\n%s",
  "by_plat": "By platform:",
  "r_ig_login": "Instagram needs a login from this server", "r_ig_rate": "Instagram is rate limiting this server",
  "r_ig_private": "The post is private or unavailable", "r_ig_404": "The link does not exist",
  "r_ig_timeout": "The server cannot reach Instagram (timeout)", "r_ig_403": "Instagram refused the request (403)",
  "r_ig_fail": "Instagram download failed", "r_ig_embed_fail": "The backup method (embed) failed too",
  "r_x_novideo": "The post has no public video or needs a login",
  "r_audio_fail": "Audio extraction from the video failed",
  "b_rate": "⭐ Rate the bot", "rate_ask": "⭐ Rate the bot from 1 to 5:", "rate_thanks": "Thanks for your rating %s ❤️",
  "b_admin": "🛠 Owner panel", "b_dev": "👨‍💻 Developer", "b_home": "🏠 Home", "b_cancel": "❌ Cancel",
  "ask_link_dl": "📥 Send me a video link (TikTok / Instagram / Facebook / X / Pinterest / Snapchat / direct URL).",
  "ask_link_mp3": "🎵 Send me the video link and I will extract the MP3.",
  "ask_link_thumb": "🖼 Send me the video link and I will get its thumbnail.",
  "no_link": "🔗 Send me a video link from TikTok, Instagram, Facebook, X, Pinterest or Snapchat.",
  "bad_link": "⚠️ That is not a valid link. It must start with http:// or https://",
  "unsupported": "⚠️ This link is not supported.\nSupported: TikTok, Instagram, Facebook, X, Pinterest, Snapchat (Spotlight) and direct video links (mp4 etc).",
  "plat_off": "⏸ %s downloads are temporarily disabled by the owner.",
  "maint": "🔧 The bot is under maintenance. Please come back soon 🙏",
  "banned": "🚫 Your account is banned from using this bot.",
  "slow": "⏳ Slow down a little, wait two seconds and try again.",
  "busy": "⏳ You already have a download running, wait for it to finish.",
  "limit": "📛 You reached the daily limit (%d downloads). It resets tomorrow.\n👑 VIP members get a higher limit.",
  "too_many": "ℹ️ I will take only the first %d links of the message.",
  "fetching": "🔎 Getting video info...",
  "card_head": "%s <b>%s</b>",
  "c_title": "📝 Title", "c_dur": "⏱ Duration", "c_size": "📦 Expected size", "c_q": "🎞 Quality",
  "unknown": "N/A", "pick": "Pick a quality 👇",
  "q_hd": "🎬 HD 720p", "q_lite": "📱 Light 480p", "q_best": "💎 Best quality (VIP)",
  "q_audio": "🎧 MP3", "q_thumb": "🖼 Thumbnail", "q_photo": "🖼 Download image",
  "started": "⏳ Downloading... a few seconds",
  "queued": "🕐 In the queue, almost your turn...",
  "sending": "📤 Sending...",
  "done_cap": "🚀 ELITE DOWNLOAD\nAll your platforms in one place\n📩 @" + BOT_USERNAME,
  "too_big": "❌ The file is bigger than %dMB (Telegram bot limit).\nTry «📱 Light 480p» or «🎧 MP3».",
  "fail": "❌ I could not download this.", "why": "\n🔍 Reason: ",
  "hint_instagram": "\nMake sure the account is public and the link is a video or reel.",
  "hint_facebook": "\nMake sure the video is public.",
  "hint_pinterest": "\nMake sure the pin is public and has a video.",
  "hint_snapchat": "\nMake sure the Spotlight link is public.",
  "r_snap_none": "👻 I could not find a video in this Snapchat link. Supported: public Spotlight links. Stories and private profiles are not available.",
  "hint_tiktok": "\nTry again in a bit.",
  "hint_x": "\nMake sure the post is public and has a video. Some posts need login and we do not bypass that.",
  "hint_direct": "\nMake sure the link points directly to a video or audio file with no password.",
  "no_ffmpeg": "No audio converter (ffmpeg) on the server",
  "no_thumb": "❌ No thumbnail is available for this link.",
  "fav_added": "❤️ Added to favorites", "fav_exists": "Already in favorites",
  "fav_empty": "❤️ Favorites are empty.\nTap ❤️ under any downloaded file to add it.",
  "fav_head": "❤️ <b>Favorites</b>\nTap a number to open the link again:",
  "fav_clear": "🗑 Clear favorites", "fav_cleared": "🗑 Favorites cleared.",
  "hist_empty": "🕘 History is empty. You have not downloaded anything yet.",
  "hist_head": "🕘 <b>Recent downloads</b>",
  "stats": ("📊 <b>My stats</b>\n\n👤 %s\n🆔 <code>%d</code>\n📅 Joined: %s\n"
            "📥 Total downloads: <b>%d</b>\n📆 Today: <b>%d / %d</b>\n"
            "📱 Top platform: %s\n👑 Account: %s"),
  "acc_free": "Free", "acc_vip": "VIP until %s",
  "set_head": "⚙️ <b>Settings</b>",
  "s_notif": "🔔 Notifications: %s", "s_on": "ON ✅", "s_off": "OFF ❌",
  "s_qual": "🎞 Preferred quality: %s", "s_delhist": "🗑 Delete history",
  "s_priv": "🔒 Privacy policy", "s_terms": "📜 Terms of use", "s_lang": "🌐 Language",
  "q_ask": "Ask every time", "q_hd_n": "HD 720p", "q_lite_n": "Light 480p", "q_best_n": "Best (VIP)",
  "q_pick": "🎞 Pick your preferred quality:\nIf you pick one, I download right away without asking.",
  "q_vip_only": "👑 This quality is for VIP members only.",
  "del_ask": "⚠️ Are you sure you want to delete history and favorites?", "del_yes": "✅ Yes, delete", "del_done": "🗑 History deleted.",
  "priv": ("🔒 <b>Privacy policy</b>\n\nWe store: your ID, name, username, download counts and the links you downloaded "
           "(for history, favorites and stats) only.\nVideos are not stored: they are deleted after sending.\n"
           "You can delete your history in ⚙️ Settings anytime. We do not share your data."),
  "terms": ("📜 <b>Terms of use</b>\n\n• Use the bot for public content you are allowed to download.\n"
            "• Respect copyright and each platform's terms. The user is responsible.\n"
            "• We do not bypass platform protections or private content.\n• Abuse can lead to a ban."),
  "lang_pick": "🌐 اختار اللغة / Choose language:", "lang_set": "✅ Language changed",
  "vip_head": ("👑 <b>ELITE VIP</b>\n\n⚡ Queue priority\n📈 Higher daily limit (%d downloads)\n🔗 Up to %d links per message\n"
               "🗂 Longer history (30 items)\n💎 Higher quality (up to 1080p within the 49MB cap)\n\n"),
  "vip_active": "✅ Your membership is active until: <b>%s</b> (%s left)",
  "vip_none": "Your account is Free right now.\nActivation is done by the developer. There are no payments inside the bot.",
  "about": ("ℹ️ <b>ELITE DOWNLOAD 👑</b>\n\nDownload from TikTok / Instagram / Facebook / X / Pinterest / Snapchat "
            "and direct video links.\n🎧 MP3  •  🖼 Thumbnail  •  ❤️ Favorites  •  🕘 History\n\n"
            "⚠️ Honest notes:\n• Instagram sometimes asks for login and we do not bypass it.\n"
            "• X works for public posts with video only.\n"
            "• Max file size is %dMB (Telegram limit).\n\nDeveloper: @elite_fx_editor"),
  "ad_prefix": "📢 ",
  "only_admin": "🛠 Owner only 🙏",
  "admin_claim": "✅ You are now the owner.\nYour ID: <code>%d</code>\n\nPut this number in ADMIN_ID in the host settings so it stays after restarts.",
 },
}

# ====================== قاعدة البيانات (SQLite) ======================
DB_LOCK = threading.RLock()
_conn = None

def _connect(path):
    c = sqlite3.connect(path, check_same_thread=False, timeout=20)
    c.row_factory = sqlite3.Row
    return c

def ensure_col(table, col, ddl):
    """ترحيل آمن: يضيف العمود الناقص بدون ما يمس البيانات"""
    cols = [r["name"] for r in _conn.execute("PRAGMA table_info(%s)" % table)]
    if col not in cols:
        _conn.execute("ALTER TABLE %s ADD COLUMN %s %s" % (table, col, ddl))

def db_open():
    global _conn
    try:
        if DATA_DIR and DATA_DIR not in (".", ""):
            os.makedirs(DATA_DIR, exist_ok=True)
        _conn = _connect(DB_FILE)
        _conn.execute("SELECT count(*) FROM sqlite_master").fetchall()
    except sqlite3.DatabaseError:
        # قاعدة بيانات تالفة: منمسحهاش، بنغير اسمها ونبدأ قاعدة جديدة
        log.exception("db corrupt, moving it aside")
        try:
            _conn.close()
        except Exception:
            pass
        try:
            os.replace(DB_FILE, DB_FILE + ".corrupt-%d" % int(time.time()))
        except Exception:
            pass
        _conn = _connect(DB_FILE)
    except Exception:
        log.exception("db file failed, using memory db")
        _conn = _connect(":memory:")
    with DB_LOCK:
        _conn.executescript("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY, name TEXT DEFAULT '', username TEXT DEFAULT '',
            joined INTEGER DEFAULT 0, last_seen INTEGER DEFAULT 0, total INTEGER DEFAULT 0,
            day TEXT DEFAULT '', today INTEGER DEFAULT 0, lang TEXT DEFAULT 'ar',
            banned INTEGER DEFAULT 0, vip_until INTEGER DEFAULT 0,
            quality TEXT DEFAULT 'ask', notify INTEGER DEFAULT 1);
        CREATE TABLE IF NOT EXISTS history(
            id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER, ts INTEGER, platform TEXT,
            kind TEXT, title TEXT DEFAULT '', url TEXT, fav INTEGER DEFAULT 0, ok INTEGER DEFAULT 1);
        CREATE INDEX IF NOT EXISTS h_uid ON history(uid);
        CREATE TABLE IF NOT EXISTS settings(k TEXT PRIMARY KEY, v TEXT);
        CREATE TABLE IF NOT EXISTS ratings(uid INTEGER PRIMARY KEY, stars INTEGER, ts INTEGER);
        CREATE TABLE IF NOT EXISTS admins(id INTEGER PRIMARY KEY);
        CREATE TABLE IF NOT EXISTS admin_log(
            id INTEGER PRIMARY KEY AUTOINCREMENT, ts INTEGER, admin INTEGER, action TEXT, detail TEXT DEFAULT '');
        """)
        # أعمدة V2 (بتتضاف لو القاعدة قديمة)
        ensure_col("users", "vip_notified", "INTEGER DEFAULT 0")
        ensure_col("users", "status_notify", "INTEGER DEFAULT 1")
        ensure_col("users", "last_url", "TEXT DEFAULT ''")
        ensure_col("users", "vip_alerts", "INTEGER DEFAULT 1")
        ensure_col("history", "fid", "TEXT DEFAULT ''")
        ensure_col("history", "ftype", "TEXT DEFAULT ''")
        ensure_col("history", "size", "INTEGER DEFAULT 0")
        _conn.executescript("""
        CREATE TABLE IF NOT EXISTS tickets(
            id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER, kind TEXT DEFAULT 'msg', text TEXT DEFAULT '',
            url TEXT DEFAULT '', status TEXT DEFAULT 'open', ts INTEGER DEFAULT 0,
            reply TEXT DEFAULT '', reply_ts INTEGER DEFAULT 0, seen INTEGER DEFAULT 0);
        CREATE INDEX IF NOT EXISTS t_uid ON tickets(uid);
        CREATE TABLE IF NOT EXISTS feedback(
            id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER, hid INTEGER DEFAULT 0, ok INTEGER DEFAULT 1,
            stars INTEGER DEFAULT 0, note TEXT DEFAULT '', ts INTEGER DEFAULT 0);
        """)
        ensure_col("users", "fb_ask", "INTEGER DEFAULT 1")
        ensure_col("users", "fb_ts", "INTEGER DEFAULT 0")
        _conn.execute("CREATE INDEX IF NOT EXISTS h_ts ON history(ts)")
        _conn.execute("INSERT OR IGNORE INTO settings(k,v) VALUES('schema','2')")
        _conn.commit()

def q(sql, args=(), one=False, write=False):
    with DB_LOCK:
        try:
            cur = _conn.execute(sql, args)
            if write:
                _conn.commit()
                return cur.lastrowid
            rows = cur.fetchall()
            return (rows[0] if rows else None) if one else rows
        except Exception:
            log.exception("db error: %s", sql[:60])
            return None if one else []

def setting(k):
    r = q("SELECT v FROM settings WHERE k=?", (k,), one=True)
    return r["v"] if r else DEFAULTS.get(k, "")

def set_setting(k, v):
    q("INSERT INTO settings(k,v) VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v", (k, str(v)), write=True)

def today():
    return date.today().isoformat()

def now():
    return int(time.time())

def get_user(uid):
    return q("SELECT * FROM users WHERE id=?", (uid,), one=True)

def touch_user(tu):
    """يسجل المستخدم (أول مرة) ويحدّث آخر ظهور. بيرجع صف المستخدم"""
    u = get_user(tu.id)
    name = ((tu.first_name or "") + " " + (tu.last_name or "")).strip()
    if not u:
        q("INSERT INTO users(id,name,username,joined,last_seen,day) VALUES(?,?,?,?,?,?)",
          (tu.id, name, tu.username or "", now(), now(), today()), write=True)
    else:
        q("UPDATE users SET name=?, username=?, last_seen=? WHERE id=?",
          (name, tu.username or "", now(), tu.id), write=True)
    return get_user(tu.id)

def log_admin(uid, action, detail=""):
    """سجل عمليات الإدارة"""
    q("INSERT INTO admin_log(ts,admin,action,detail) VALUES(?,?,?,?)", (now(), uid, action, str(detail)[:200]), write=True)

def is_admin(uid):
    if uid in ADMIN_IDS:
        return True
    return q("SELECT 1 FROM admins WHERE id=?", (uid,), one=True) is not None

def any_admin():
    return bool(ADMIN_IDS) or q("SELECT 1 FROM admins LIMIT 1", one=True) is not None

def is_vip(u):
    """VIP فعلي: وقت الانتهاء المخزّن في الداتابيز لازم يكون بعد الوقت الحالي (بيتقارن مع الساعة في كل استخدام)"""
    return bool(u) and (u["vip_until"] or 0) > now()

def fmt_until(ts):
    return time.strftime("%Y-%m-%d %H:%M", time.localtime(ts))

def fmt_left(ts, ar=True):
    left = max(0, int(ts) - now())
    d, h, m = left // 86400, left % 86400 // 3600, left % 3600 // 60
    if ar:
        if d >= 1: return "%d يوم%s" % (d, (" و %d ساعة" % h) if h else "")
        if h >= 1: return "%d ساعة%s" % (h, (" و %d دقيقة" % m) if m else "")
        return "%d دقيقة" % max(1, m)
    if d >= 1: return "%d d%s" % (d, (" %d h" % h) if h else "")
    if h >= 1: return "%d h%s" % (h, (" %d min" % m) if m else "")
    return "%d min" % max(1, m)

def lang_of(uid):
    u = get_user(uid)
    return (u["lang"] if u and u["lang"] in TX else "ar")

TX["ar"].update({
  "b_help": "❓ المساعدة",
  "help": ("❓ <b>مساعدة ELITE DOWNLOAD 👑</b>\n\n"
           "1️⃣ ابعت رابط فيديو (TikTok / Instagram / Facebook / X / Pinterest / Snapchat / رابط مباشر) واختار الجودة.\n"
           "2️⃣ 🎧 MP3: اضغط الزرار وابعت رابط، أو ابعت فيديو من عندك (لحد 20MB) وهطلّعلك الصوت.\n"
           "3️⃣ 🖼 صورة الغلاف: اضغط الزرار وابعت رابط أو فيديو.\n"
           "4️⃣ 📚 لو الرابط ألبوم/سلايد هيظهرلك زر تحميل الكل (أو أول عنصر بس).\n"
           "5️⃣ 📂 حسابي وملفاتي: إحصائياتك، سجلك، مفضلتك، وملفاتك (تقدر تستلمها تاني بدون تحميل).\n"
           "6️⃣ 🔄 إعادة آخر رابط: يحمّل آخر رابط بعتّه.\n"
           "7️⃣ ⚙️ الإعدادات: الجودة الافتراضية وإشعارات التحميل. 🌐 اللغة من زرار اللغة.\n"
           "8️⃣ 👑 VIP: حدود أعلى وأولوية في الطابور.\n\n"
           "📏 الحد الأقصى للملف %d MB (حد تيليجرام). لو الملف أكبر هقولك.\n"
           "🔒 الملفات المؤقتة بتتمسح تلقائياً بعد الإرسال."),
  "dup": "⏳ نفس الطلب ده شغال بالفعل. استنى لحد ما يخلص.",
  "up_big": "⚠️ الفيديو أكبر من 20MB. تيليجرام مبيسمحش للبوت يستلم ملفات أكبر. ابعتلي رابطه بدل الملف.",
  "up_work": "⏳ بجهّز الملف...",
  "up_fail": "❌ معرفتش أطلّع الصوت/الصورة من الملف ده. جرب فيديو تاني.",
  "up_none": "📎 ابعت فيديو (لحد 20MB).",
  "fi_title": "ℹ️ <b>معلومات الملف</b>\n\n🏷 %s\n🌐 المنصة: %s\n🎞 النوع: %s\n📦 الحجم: %s\n🕒 التاريخ: %s\n🔗 %s",
  "fi_gone": "❌ الملف ده مش موجود.",
})
TX["en"].update({
  "b_help": "❓ Help",
  "help": ("❓ <b>ELITE DOWNLOAD 👑 Help</b>\n\n"
           "1️⃣ Send a video link (TikTok / Instagram / Facebook / X / Pinterest / Snapchat / direct) and pick the quality.\n"
           "2️⃣ 🎧 MP3: tap the button and send a link, or send your own video (up to 20MB) and I extract the audio.\n"
           "3️⃣ 🖼 Thumbnail: tap the button and send a link or a video.\n"
           "4️⃣ 📚 Albums/slideshows show a download-all button (or first item only).\n"
           "5️⃣ 📂 My account and files: your stats, history, favorites and files (re-send without downloading again).\n"
           "6️⃣ 🔄 Redo last link: downloads your last link again.\n"
           "7️⃣ ⚙️ Settings: default quality and download notifications. 🌐 Language button.\n"
           "8️⃣ 👑 VIP: higher limits and queue priority.\n\n"
           "📏 Max file size is %d MB (Telegram limit). I will tell you if a file is bigger.\n"
           "🔒 Temporary files are deleted automatically after sending."),
  "dup": "⏳ This same request is already running. Wait until it finishes.",
  "up_big": "⚠️ The video is over 20MB. Telegram does not let bots receive bigger files. Send me its link instead.",
  "up_work": "⏳ Preparing the file...",
  "up_fail": "❌ I could not extract audio/image from this file. Try another video.",
  "up_none": "📎 Send a video (up to 20MB).",
  "fi_title": "ℹ️ <b>File info</b>\n\n🏷 %s\n🌐 Platform: %s\n🎞 Type: %s\n📦 Size: %s\n🕒 Date: %s\n🔗 %s",
  "fi_gone": "❌ File not found.",
})
TX["ar"].update({'b_sup': '\U0001f6df الدعم الفني', 'sup_title': '\U0001f6df <b>الدعم الفني</b>\n\nاختار اللي محتاجه:', 'sup_b_msg': '✉️ رسالة للمطور', 'sup_b_bug': '🐞 إبلاغ عن مشكلة تحميل', 'sup_b_link': '🔗 رابط لا يعمل', 'sup_b_my': '📋 بلاغاتي', 'sup_ask_msg': '✉️ اكتب رسالتك للمطور (رسالة واحدة):', 'sup_ask_bug': '🐞 اوصف مشكلة التحميل (اكتب الرابط واللي حصل):', 'sup_ask_link': '🔗 ابعت الرابط اللي مش شغال (ولو حابب اكتب ملاحظة معاه):', 'sup_sent': '✅ وصل بلاغك رقم #%d. هتلاقي الرد في 📋 بلاغاتي وهيجيلك إشعار.', 'sup_limit': '⏳ وصلت للحد اليومي للبلاغات (5). جرب بكرة.', 'sup_empty': 'مفيش بلاغات لسه.', 'sup_my_head': '📋 <b>بلاغاتي</b>\n', 'sup_st_open': '🟡 قيد المراجعة', 'sup_st_answered': '🟢 تم الرد', 'sup_st_closed': '⚪ مغلق', 'sup_reply_notice': '\U0001f6df <b>رد الدعم الفني على بلاغك #%d</b>\n\n%s', 'sup_short': '❌ الرسالة فاضية. ابعت نص.', 'fb_ask': '📝 هل نجحت عملية التحميل؟', 'fb_yes': '✅ نجحت', 'fb_no': '❌ فشلت', 'fb_off': '🔕 بلاش أسأل تاني', 'fb_stars': '⭐ قيّم الخدمة:', 'fb_note_b': '✍️ اكتب ملاحظة', 'fb_done_b': 'تم', 'fb_thanks': 'شكراً على تقييمك %s ❤️', 'fb_bug': '😔 آسفين. سجلنا بلاغ #%d تلقائياً وهنراجعه. تقدر تتابعه من \U0001f6df الدعم الفني.', 'fb_note_ask': '✍️ اكتب ملاحظتك (رسالة واحدة):', 'fb_note_ok': '✅ وصلت ملاحظتك، شكراً.', 'fb_off_ok': '🔕 تمام، مش هسألك بعد كده (تقدر ترجّعه من 🔔 مركز الإشعارات).', 'nc_f': '📝 سؤال تقييم بعد التحميل: %s'})
TX["en"].update({'b_sup': '\U0001f6df Support', 'sup_title': '\U0001f6df <b>Support</b>\n\nChoose what you need:', 'sup_b_msg': '✉️ Message the developer', 'sup_b_bug': '🐞 Report a download problem', 'sup_b_link': '🔗 Link not working', 'sup_b_my': '📋 My reports', 'sup_ask_msg': '✉️ Write your message to the developer (one message):', 'sup_ask_bug': '🐞 Describe the download problem (include the link and what happened):', 'sup_ask_link': '🔗 Send the link that does not work (add a note if you like):', 'sup_sent': '✅ Your report #%d was received. The reply will show in 📋 My reports and you will get a notice.', 'sup_limit': '⏳ Daily report limit reached (5). Try again tomorrow.', 'sup_empty': 'No reports yet.', 'sup_my_head': '📋 <b>My reports</b>\n', 'sup_st_open': '🟡 Under review', 'sup_st_answered': '🟢 Answered', 'sup_st_closed': '⚪ Closed', 'sup_reply_notice': '\U0001f6df <b>Support reply to your report #%d</b>\n\n%s', 'sup_short': '❌ Empty message. Send some text.', 'fb_ask': '📝 Did the download work?', 'fb_yes': '✅ It worked', 'fb_no': '❌ It failed', 'fb_off': '🔕 Do not ask again', 'fb_stars': '⭐ Rate the service:', 'fb_note_b': '✍️ Write a note', 'fb_done_b': 'Done', 'fb_thanks': 'Thanks for your rating %s ❤️', 'fb_bug': '😔 Sorry. Report #%d was logged automatically and will be reviewed. Follow it from \U0001f6df Support.', 'fb_note_ask': '✍️ Write your note (one message):', 'fb_note_ok': '✅ Your note was received, thanks.', 'fb_off_ok': '🔕 Okay, I will not ask again (you can turn it back on in 🔔 Notification center).', 'nc_f': '📝 Rating question after download: %s'})
TX["ar"]["help"] += "\n\n🛟 الدعم الفني: ابعت رسالة للمطور أو بلّغ عن مشكلة وتابع الرد من زر 🛟 الدعم الفني."
TX["en"]["help"] += "\n\n🛟 Support: message the developer or report a problem, and follow the reply from the 🛟 Support button."
TX["ar"]["ask_link_mp3"] = "🎵 ابعتلي رابط الفيديو، أو ابعت فيديو من عندك (لحد 20MB)، وأنا أطلّعلك الصوت MP3."
TX["ar"]["ask_link_thumb"] = "🖼 ابعتلي رابط الفيديو، أو ابعت فيديو من عندك (لحد 20MB)، وأنا أجيبلك صورة الغلاف."
TX["en"]["ask_link_mp3"] = "🎵 Send me the video link, or your own video (up to 20MB), and I will extract the MP3."
TX["en"]["ask_link_thumb"] = "🖼 Send me the video link, or your own video (up to 20MB), and I will get its thumbnail."

TX["ar"].update({
  "b_chk": "🔗 فحص الرابط", "b_img": "🖼 استخراج الصور", "b_nc": "🔔 مركز الإشعارات",
  "b_cleanup": "🧹 مسح السجل والملفات المؤقتة", "b_retry": "🔁 إعادة المحاولة", "b_stop": "❌ إلغاء التحميل",
  "ask_link_chk": "🔗 ابعتلي الرابط وأنا أفحصه من غير ما أحمّله: المنصة، النوع، الحجم، وهل شغال.",
  "ask_link_img": "🖼 ابعتلي رابط: سلايد/ألبوم صور (أستخرج كل الصور)، أو صورة، أو فيديو (أجيبلك صورة الغلاف).",
  "chk_head": "🔗 <b>فحص الرابط</b>\n",
  "chk_plat": "🌐 المنصة: %s  (%s)", "chk_on": "مفعّلة ✅", "chk_off": "موقوفة مؤقتاً ⛔",
  "chk_type": "🎞 النوع: %s", "chk_video": "فيديو", "chk_photo": "صورة", "chk_audio": "صوت", "chk_album": "ألبوم / سلايد (%d عنصر)",
  "chk_title": "🏷 العنوان: %s", "chk_dur": "⏱ المدة: %s", "chk_size": "📦 الحجم المتوقع: %s",
  "chk_fit": "✅ داخل حد تيليجرام (%d MB)", "chk_big": "⚠️ ممكن يعدي حد تيليجرام (%d MB). اختار جودة أقل",
  "chk_ok": "✅ الرابط شغال وجاهز للتحميل.",
  "chk_bad": "❌ مقدرتش أوصل للمحتوى. ممكن يكون خاص أو اتمسح أو المنصة حاجباه من السيرفر.",
  "chk_nopl": "⛔ الرابط ده مش مدعوم.\nالمدعوم: TikTok, Instagram, Facebook, X, Pinterest, Snapchat (Spotlight) والروابط المباشرة.",
  "chk_dl": "📥 حمّله دلوقتي",
  "nc_head": "🔔 <b>مركز الإشعارات</b>\n\nتحكم في اللي يوصلك:",
  "nc_b": "📣 إذاعات المطور: %s", "nc_s": "📥 حالة التحميل (تقدم وطابور): %s", "nc_v": "👑 تنبيهات انتهاء VIP: %s",
  "cleanup_ask": "🧹 <b>مسح السجل والملفات المؤقتة</b>\n\nهيتمسح: سجل التحميلات والمفضلة، والروابط المعلّقة، والملفات المؤقتة الخاصة بيك.\nالملفات اللي اتبعتتلك في الشات مش هتتأثر.\n\nمتأكد؟",
  "cleanup_yes": "✅ أيوه امسح", "cleanup_tmp": "🧹 الملفات المؤقتة بس",
  "cleanup_done": "🧹 تم. اتمسح: %d سجل، و%d رابط معلّق. الملفات المؤقتة بتتمسح تلقائياً بعد كل تحميل.",
  "cleanup_tmp_done": "🧹 تم مسح الروابط المعلّقة (%d) والمخزن المؤقت. مفيش ملفات متروكة على السيرفر.",
  "cleanup_busy": "⏳ عندك تحميل شغال دلوقتي. استنى لحد ما يخلص وجرب تاني.",
  "cancelled": "🛑 اتلغى التحميل.", "cx_ok": "🛑 بلغيه...",
  "fail_hint": "\n\n💡 جرب إعادة المحاولة بعد شوية، أو ابعت الرابط تاني.",
  "img_none": "🖼 مفيش صور أستخرجها من الرابط ده.",
})
TX["en"].update({
  "b_chk": "🔗 Check link", "b_img": "🖼 Extract images", "b_nc": "🔔 Notification center",
  "b_cleanup": "🧹 Clear history and temp files", "b_retry": "🔁 Retry", "b_stop": "❌ Cancel download",
  "ask_link_chk": "🔗 Send me the link and I will check it without downloading: platform, type, size and whether it works.",
  "ask_link_img": "🖼 Send a link: an image slideshow/album (I extract all images), a photo, or a video (I get its cover).",
  "chk_head": "🔗 <b>Link check</b>\n",
  "chk_plat": "🌐 Platform: %s  (%s)", "chk_on": "enabled ✅", "chk_off": "temporarily off ⛔",
  "chk_type": "🎞 Type: %s", "chk_video": "video", "chk_photo": "photo", "chk_audio": "audio", "chk_album": "album / slideshow (%d items)",
  "chk_title": "🏷 Title: %s", "chk_dur": "⏱ Duration: %s", "chk_size": "📦 Expected size: %s",
  "chk_fit": "✅ Within Telegram limit (%d MB)", "chk_big": "⚠️ May exceed the Telegram limit (%d MB). Pick a lower quality",
  "chk_ok": "✅ The link works and is ready to download.",
  "chk_bad": "❌ I could not reach the content. It may be private, deleted, or blocked for the server.",
  "chk_nopl": "⛔ This link is not supported.\nSupported: TikTok, Instagram, Facebook, X, Pinterest, Snapchat (Spotlight) and direct links.",
  "chk_dl": "📥 Download it now",
  "nc_head": "🔔 <b>Notification center</b>\n\nControl what reaches you:",
  "nc_b": "📣 Owner broadcasts: %s", "nc_s": "📥 Download status (progress and queue): %s", "nc_v": "👑 VIP expiry alerts: %s",
  "cleanup_ask": "🧹 <b>Clear history and temp files</b>\n\nThis deletes: download history and favorites, pending links, and your temporary files.\nFiles already sent to your chat are not affected.\n\nAre you sure?",
  "cleanup_yes": "✅ Yes, clear", "cleanup_tmp": "🧹 Temp files only",
  "cleanup_done": "🧹 Done. Removed: %d history rows and %d pending links. Temp files are deleted automatically after every download.",
  "cleanup_tmp_done": "🧹 Cleared pending links (%d) and the temp cache. No leftover files on the server.",
  "cleanup_busy": "⏳ You have a download running. Wait for it to finish and try again.",
  "cancelled": "🛑 Download cancelled.", "cx_ok": "🛑 Cancelling...",
  "fail_hint": "\n\n💡 Try again in a moment, or send the link again.",
  "img_none": "🖼 No images to extract from this link.",
})
TX["ar"]["b_files"] = "📥 مدير التحميلات"
TX["en"]["b_files"] = "📥 Download manager"
TX["ar"]["help"] = TX["ar"]["help"].replace("8️⃣ 👑 VIP: حدود أعلى وأولوية في الطابور.", 
   "8️⃣ 👑 VIP: حدود أعلى وأولوية في الطابور.\n9️⃣ 🔗 فحص الرابط: بيفحصه من غير تحميل. 🖼 استخراج الصور: صور السلايد/الألبوم أو الغلاف.\n🔟 🔔 مركز الإشعارات و🧹 مسح السجل والملفات المؤقتة. ❌ تقدر تلغي تحميل شغال أو في الطابور.")
TX["en"]["help"] = TX["en"]["help"].replace("8️⃣ 👑 VIP: higher limits and queue priority.",
   "8️⃣ 👑 VIP: higher limits and queue priority.\n9️⃣ 🔗 Check link: inspects it without downloading. 🖼 Extract images: slideshow/album images or the cover.\n🔟 🔔 Notification center and 🧹 clear history and temp files. ❌ You can cancel a running or queued download.")
def t(uid, key):
    return TX[lang_of(uid)].get(key) or TX["ar"].get(key, key)

def daily_limit(u):
    return int(setting("vip_daily" if is_vip(u) else "free_daily") or 10)

def used_today(u):
    return u["today"] if u and u["day"] == today() else 0

def add_history(uid, plat, kind, title, url, ok=True, fid="", ftype="", size=0):
    hid = q("INSERT INTO history(uid,ts,platform,kind,title,url,ok,fid,ftype,size) VALUES(?,?,?,?,?,?,?,?,?,?)",
            (uid, now(), plat, kind, (title or "")[:120], url, 1 if ok else 0, fid or "", ftype or "", size or 0),
            write=True)
    if ok:
        u = get_user(uid)
        if u:
            n = u["today"] + 1 if u["day"] == today() else 1
            q("UPDATE users SET total=total+1, day=?, today=? WHERE id=?", (today(), n, uid), write=True)
    # نخلي آخر 200 سجل بس لكل مستخدم
    q("DELETE FROM history WHERE uid=? AND fav=0 AND id NOT IN "
      "(SELECT id FROM history WHERE uid=? ORDER BY id DESC LIMIT 200)", (uid, uid), write=True)
    return hid

# ====================== النسخ الاحتياطي ======================
def backup_bytes():
    out = {"backup_bot": BOT_USERNAME, "backup_version": 5, "backup_at": now()}
    for tb in ("users", "history", "settings", "admins", "ratings", "admin_log", "tickets", "feedback"):
        out[tb] = [dict(r) for r in q("SELECT * FROM %s" % tb)]
    set_setting("last_backup", now())
    return json.dumps(out, ensure_ascii=False, indent=1).encode("utf-8")

def restore_backup(d):
    if not isinstance(d, dict) or "users" not in d:
        raise ValueError("bad backup")
    with DB_LOCK:
        for tb in ("users", "history", "settings", "admins", "ratings", "admin_log", "tickets", "feedback"):
            rows = d.get(tb) or []
            if not isinstance(rows, list):
                continue
            cols = [r["name"] for r in _conn.execute("PRAGMA table_info(%s)" % tb)]
            for row in rows:
                if not isinstance(row, dict):
                    continue
                keys = [k for k in row if k in cols]
                if not keys:
                    continue
                _conn.execute("INSERT OR REPLACE INTO %s(%s) VALUES(%s)" % (
                    tb, ",".join(keys), ",".join("?" * len(keys))), [row[k] for k in keys])
        _conn.commit()

# ====================== أدوات التحميل ======================
class Fail(Exception):
    def __init__(self, msg="", user=None):
        super().__init__(msg)
        self.user = user

URL_RE = re.compile(r"(?:https?://|www\.)[^\s<>\"']+", re.I)
VIDEO_EXT = (".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi", ".mp3", ".m4a", ".ogg", ".wav", ".flv", ".3gp")

def platform_of(url):
    h = (urlparse(url).hostname or "").lower()
    def dom(*ds):
        return any(h == d or h.endswith("." + d) for d in ds)
    if dom("tiktok.com", "douyin.com"): return "tiktok"
    if dom("instagram.com", "instagr.am", "ddinstagram.com"): return "instagram"
    if dom("facebook.com", "fb.watch", "fb.com"): return "facebook"
    if dom("x.com", "twitter.com", "fxtwitter.com", "vxtwitter.com", "fixupx.com"): return "x"
    if dom("pinterest.com", "pin.it") or h.startswith("pinterest.") or ".pinterest." in h: return "pinterest"
    if dom("snapchat.com", "snap.com"): return "snapchat"
    if dom("youtube.com", "youtu.be", "youtube-nocookie.com", "ssyoutube.com"): return "youtube"
    if urlparse(url).path.lower().endswith(VIDEO_EXT): return "direct"
    return None

def safe_public_url(url):
    """منع الوصول لعناوين داخلية (حماية السيرفر)"""
    try:
        host = urlparse(url).hostname
        if not host:
            return False
        for info in socket.getaddrinfo(host, None):
            ip = ipaddress.ip_address(info[4][0])
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
                return False
        return True
    except Exception:
        return False

def head_info(url):
    """للروابط المباشرة: النوع والحجم"""
    try:
        r = requests.head(url, headers=UA, timeout=15, allow_redirects=True)
        if r.status_code >= 400 or not r.headers.get("Content-Type"):
            r = requests.get(url, headers=UA, timeout=15, stream=True)
            r.close()
        return r.headers.get("Content-Type", ""), int(r.headers.get("Content-Length") or 0)
    except Exception:
        return "", 0

def ffmpeg_path():
    p = shutil.which("ffmpeg")
    if p: return p
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None

class Cancelled(Exception):
    pass

CANCELLED = set()       # مفاتيح التحميلات اللي المستخدم ضغط إلغاء عليها
_tl = threading.local()      # callback تقدم التحميل للمهمة الحالية

def progress(pct):
    if getattr(_tl, "key", None) in CANCELLED:
        raise Cancelled()
    cb = getattr(_tl, "cb", None)
    if cb:
        try:
            cb(max(0, min(99, int(pct))))
        except Exception:
            pass

def fetch(link, path):
    n = 0
    with requests.get(link, stream=True, timeout=60, headers=UA) as r:
        if r.status_code != 200:
            raise Fail("http %s" % r.status_code)
        # حماية: لو التحويلات وصلت لعنوان داخلي نوقف
        if r.url != link and not safe_public_url(r.url):
            raise Fail("unsafe redirect")
        total = int(r.headers.get("Content-Length") or 0)
        if total > MAX_BYTES:
            raise Fail("big")
        with open(path, "wb") as fh:
            for c in r.iter_content(262144):
                n += len(c)
                if n > MAX_BYTES:
                    raise Fail("big")
                fh.write(c)
                if total:
                    progress(n * 100 / total)
    return path

def ytdlp_opts(fmt, tmp):
    # مهم: من غير User-Agent مخصص (انستا بيرفضه من الاستضافة)
    opts = {"format": fmt, "outtmpl": os.path.join(tmp, "f.%(ext)s"), "quiet": True,
            "no_warnings": True, "noplaylist": True, "max_filesize": MAX_BYTES,
            "socket_timeout": 30, "retries": 3}
    if os.path.exists("cookies.txt"):
        opts["cookiefile"] = "cookies.txt"
    if getattr(_tl, "proxy", None):
        opts["proxy"] = _tl.proxy
    ff = ffmpeg_path()
    if ff:
        opts["ffmpeg_location"] = ff
    t0 = time.time()
    def hook(d):
        # نوقف التحميل بدري لو أكبر من الحد أو أطول من اللازم
        if d.get("status") == "downloading":
            got = d.get("downloaded_bytes") or 0
            est = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            if got > MAX_BYTES or est > MAX_BYTES * 1.3 or time.time() - t0 > 420:
                raise Fail("big")
            if est:
                progress(got * 100 / est)
    opts["progress_hooks"] = [hook]
    return opts

FMT = {
    "audio": "bestaudio[ext=m4a]/bestaudio/best",
    "lite": "best[height<=480][ext=mp4]/best[height<=480]/best[ext=mp4]/best",
    "hd": "best[height<=720][ext=mp4]/best[ext=mp4]/best",
    "best": "best[height<=1080][ext=mp4]/best[ext=mp4]/best",
}

def ytdlp(url, kind, tmp):
    fmt = FMT.get(kind, FMT["hd"])
    with yt_dlp.YoutubeDL(ytdlp_opts(fmt, tmp)) as y:
        y.extract_info(url, download=True)
    files = [f for f in glob.glob(os.path.join(tmp, "f.*")) if not f.endswith((".part", ".ytdl"))]
    if not files:
        raise Fail("no file")
    return files[0], ("audio" if kind == "audio" else "video")

TT_FAILS = []

def tikwm_data(url):
    n = time.time()
    if len([x for x in TT_FAILS if n - x < 120]) >= 3:
        raise Fail("tikwm paused")          # الخدمة واقعة: منضيعش وقت، نروح للبديل على طول
    try:
        r = requests.post("https://www.tikwm.com/api/", data={"url": url, "hd": 1},
                          headers=UA, timeout=25).json()
    except Exception:
        TT_FAILS.append(time.time())
        del TT_FAILS[:-10]
        raise
    if r.get("code") != 0:
        raise Fail("tikwm: %s" % r.get("msg"))
    return r["data"]

def tikwm(url, kind, tmp):
    d = tikwm_data(url)
    if kind == "audio":
        link = d.get("music")
    elif kind in ("hd", "best"):
        link = d.get("hdplay") or d.get("play")
    else:
        link = d.get("play") or d.get("hdplay")
    if not link:
        raise Fail("no link")
    if link.startswith("/"):
        link = "https://www.tikwm.com" + link
    ext = "mp3" if kind == "audio" else "mp4"
    return fetch(link, os.path.join(tmp, "f." + ext)), ("audio" if kind == "audio" else "video")

IG_MOBILE = {"User-Agent": ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
                             "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 "
                             "Mobile/15E148 Safari/604.1")}

def ig_code(url):
    m = re.search(r"instagram\.com/(?:[A-Za-z0-9_.]+/)?(?:reel|reels|p|tv)/([A-Za-z0-9_-]+)", url)
    return m.group(1) if m else None

def ig_embed_html(url):
    code = ig_code(url)
    if not code:
        raise Fail("embed: bad url")
    r = requests.get("https://www.instagram.com/reel/%s/embed/captioned/" % code,
                     headers=IG_MOBILE, timeout=25)
    h = r.text.replace("\\\\/", "/").replace("\\/", "/").replace('\\"', '"')
    return h, r.status_code

def ig_embed(url, kind, tmp):
    h, code = ig_embed_html(url)
    m = re.search(r'"video_url":"(https://[^"]+)"', h)
    if m:
        path = fetch(m.group(1).replace("&amp;", "&"), os.path.join(tmp, "f.mp4"))
        if os.path.getsize(path) < 10000:
            raise Fail("embed: ملف صغير")
        return path, "video"
    img = re.search(r'"display_url":"(https://[^"]+)"', h)
    if img and kind != "audio":
        return fetch(img.group(1).replace("&amp;", "&"), os.path.join(tmp, "f.jpg")), "photo"
    raise Fail("embed: مفيش فيديو في الصفحة (http %s)" % code)

def ig_photo(url, tmp):
    try:
        h, _ = ig_embed_html(url)
        m = re.search(r'"display_url":"(https://[^"]+)"', h)
        if m:
            return fetch(m.group(1).replace("&amp;", "&"), os.path.join(tmp, "f.jpg")), "photo"
    except Exception as e:
        log.info("ig embed photo: %s", e)
    h = requests.get(url, headers=IG_MOBILE, timeout=25).text
    m = (re.search(r'property="og:image"\s+content="([^"]+)"', h) or
         re.search(r'content="([^"]+)"\s+property="og:image"', h))
    if not m:
        raise Fail("no image")
    return fetch(m.group(1).replace("&amp;", "&"), os.path.join(tmp, "f.jpg")), "photo"

def ig_reason(err):
    s = str(err).lower()
    if "empty media response" in s or "login" in s or "logged-in" in s or "cookie" in s:
        return "ig_login"
    if "429" in s or "rate" in s or "too many" in s:
        return "ig_rate"
    if "private" in s or "unavailable" in s or "not available" in s or "not exist" in s:
        return "ig_private"
    if "404" in s:
        return "ig_404"
    if "timed out" in s or "timeout" in s:
        return "ig_timeout"
    if "http 403" in s or "http 401" in s:
        return "ig_403"
    return "ig_fail"

def snap_page(url):
    """Snapchat Spotlight / رابط عام: بنقرأ صفحة الرابط ونطلع الفيديو من og:video. عام بس"""
    r = requests.get(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36", "Accept-Language": "en"},
                     timeout=25, allow_redirects=True)
    host = (urlparse(r.url).hostname or "").lower()
    if not (host == "snapchat.com" or host.endswith(".snapchat.com")):
        raise Fail("snap: redirect", user="snap_none")
    h = r.text
    m = (re.search(r'<meta property="og:video"\s+content="([^"]+)"', h) or
         re.search(r'"contentUrl":"(https:[^"]+)"', h))
    if not m:
        raise Fail("snap: no video", user="snap_none")
    link = html.unescape(m.group(1)).replace("\\u0026", "&")
    if not link.startswith("https://") or "sc-cdn.net" not in link:
        raise Fail("snap: bad media host", user="snap_none")
    tt = re.search(r'<meta property="og:title"\s+content="([^"]*)"', h)
    im = re.search(r'<meta property="og:image"\s+content="([^"]+)"', h)
    title = html.unescape(tt.group(1)) if tt else "Snapchat"
    if "|" in title:
        parts = [x.strip() for x in title.split("|")]
        if "likes" in parts[0] and len(parts) > 2:
            title = re.sub(r"\s*\(@[^)]*\)", "", parts[2]) + (" - " + parts[1] if parts[1] else "")
        else:
            title = parts[0]
    return {"video": link, "title": title[:100], "thumb": html.unescape(im.group(1)) if im else ""}

def snapchat(url, kind, tmp):
    d = snap_page(url)
    return fetch(d["video"], os.path.join(tmp, "f.mp4")), "video"

def pinterest(url, kind, tmp):
    if "pin.it" in url:
        url = requests.get(url, headers=UA, timeout=20, allow_redirects=True).url
    try:
        return ytdlp(url, kind, tmp)
    except Exception as e:
        log.info("pin ytdlp: %s", e)
    h = requests.get(url, headers=UA, timeout=25).text
    if kind != "audio":
        m = re.search(r'https://v1\.pinimg\.com/videos/[^"\\ ]+?\.mp4', h)
        if m:
            return fetch(m.group(0), os.path.join(tmp, "f.mp4")), "video"
    m = (re.search(r'https://i\.pinimg\.com/originals/[^"\\ )]+?\.(?:jpg|png|jpeg|webp)', h) or
         re.search(r'property="og:image"\s+content="([^"]+)"', h))
    if m and kind != "audio":
        link = m.group(0) if m.re.pattern.startswith("https") else m.group(1)
        ext = link.rsplit(".", 1)[-1][:4].split("?")[0]
        return fetch(link, os.path.join(tmp, "f." + ext)), "photo"
    raise Fail("pin")

def x_status(url):
    m = re.search(r"(?:x|twitter|fxtwitter|vxtwitter|fixupx)\.com/([^/?#]+)/status/(\d+)", url)
    return (m.group(1), m.group(2)) if m else (None, None)

def x_media(url):
    """بديل لـ X لو yt-dlp فشل: واجهات عامة (fxtwitter ثم vxtwitter). تغريدات عامة بس"""
    user, tid = x_status(url)
    if not tid:
        raise Fail("x: bad url")
    try:
        j = requests.get("https://api.fxtwitter.com/%s/status/%s" % (user, tid), headers=UA, timeout=20).json()
        tw = j.get("tweet") or {}
        med = tw.get("media") or {}
        vids = med.get("videos") or []
        if vids and vids[0].get("url"):
            v = vids[0]
            return {"video": v["url"], "thumb": v.get("thumbnail_url") or "", "title": tw.get("text", ""),
                    "duration": v.get("duration")}
        photos = med.get("photos") or []
        if photos:
            return {"photo": photos[0].get("url"), "thumb": photos[0].get("url"), "title": tw.get("text", "")}
    except Exception as e:
        log.info("fxtwitter: %s", e)
    try:
        j = requests.get("https://api.vxtwitter.com/%s/status/%s" % (user, tid), headers=UA, timeout=20).json()
        for mm in j.get("media_extended") or []:
            if mm.get("type") in ("video", "gif") and mm.get("url"):
                return {"video": mm["url"], "thumb": mm.get("thumbnail_url") or "", "title": j.get("text", "")}
    except Exception as e:
        log.info("vxtwitter: %s", e)
    raise Fail("x: no media")

def x_download(url, kind, tmp):
    try:
        return ytdlp(url, kind, tmp)
    except Exception as e:
        log.info("x ytdlp: %s", e)
        if "big" in str(e) and isinstance(e, Fail) or "Fail" in type(getattr(e, "exc_info", [None, None])[1] or e).__name__ and "big" in str(e):
            raise Fail("big")
    m = x_media(url)
    if m.get("video"):
        return fetch(m["video"], os.path.join(tmp, "f.mp4")), "video"
    if m.get("photo") and kind != "audio":
        return fetch(m["photo"], os.path.join(tmp, "f.jpg")), "photo"
    raise Fail("x: no video", user="x_novideo")

def extract_audio(path, tmp):
    ff = ffmpeg_path()
    if not ff:
        return None
    out = os.path.join(tmp, "a.mp3")
    try:
        subprocess.run([ff, "-y", "-loglevel", "error", "-i", path, "-vn", "-c:a", "libmp3lame",
                        "-b:a", "128k", out], check=True, timeout=300)
        if os.path.getsize(out) > 0:
            return out
    except Exception as e:
        log.info("mp3 extract: %s", e)
    out = os.path.join(tmp, "a.m4a")
    for args in (["-vn", "-c:a", "copy"], ["-vn", "-c:a", "aac", "-b:a", "128k"]):
        try:
            subprocess.run([ff, "-y", "-loglevel", "error", "-i", path] + args + [out],
                           check=True, timeout=300)
            if os.path.getsize(out) > 0:
                return out
        except Exception as e:
            log.info("audio extract: %s", e)
    return None

def video_frame(path, tmp):
    ff = ffmpeg_path()
    if not ff:
        return None
    out = os.path.join(tmp, "frame.jpg")
    for ss in ("1", "0"):
        try:
            subprocess.run([ff, "-y", "-loglevel", "error", "-ss", ss, "-i", path, "-frames:v", "1", out],
                           check=True, timeout=120)
            if os.path.exists(out) and os.path.getsize(out) > 0:
                return out
        except Exception as e:
            log.info("frame: %s", e)
    return None

def download(url, plat, kind, tmp):
    """بيرجع (مسار، نوع) حيث النوع video / audio / photo"""
    if kind == "thumb":
        return thumbnail(url, plat, tmp), "photo"
    path, typ = download_raw(url, plat, kind, tmp)
    if kind == "audio" and typ == "video":
        if not ffmpeg_path():
            raise Fail("no ffmpeg", user=None)
        a = extract_audio(path, tmp)
        if not a:
            raise Fail("audio convert failed", user="audio_fail")
        return a, "audio"
    if kind == "audio" and typ == "audio" and not path.endswith(".mp3") and ffmpeg_path():
        a = extract_audio(path, tmp)
        if a:
            return a, "audio"
    return path, typ

def download_raw(url, plat, kind, tmp):
    if plat == "youtube":
        return yt_download(url, kind, tmp)
    # Vid Kraken الأول للمنصات اللي بيغطيها، والمزوّدين القديمين احتياطي زي ما هم
    if plat in VK_PLATS and kind != "thumb" and vk_ready() and yt_on("vidkraken"):
        try:
            return vk_client(url, kind, tmp)
        except Cancelled:
            raise
        except Exception as ex:
            log.info("vidkraken %s: %s", plat, str(ex)[:80])
    if plat == "tiktok":
        try:
            return tikwm(url, kind, tmp)
        except Exception as e:
            log.info("tikwm: %s", e)
        return ytdlp(url, kind, tmp)
    if plat == "instagram":
        if "ddinstagram.com" in url:
            url = url.replace("ddinstagram.com", "instagram.com")
        reasons = []
        try:
            return ytdlp(url, kind, tmp)
        except Exception as e:
            log.info("ig ytdlp: %s", e)
            reasons.append(ig_reason(e))
        try:
            return ig_embed(url, kind, tmp)
        except Exception as e:
            log.info("ig embed: %s", e)
            reasons.append("ig_embed_fail")
        try:
            return ig_photo(url, tmp)
        except Exception as e:
            log.info("ig photo: %s", e)
        raise Fail("ig: " + " | ".join(reasons), user="\n".join(dict.fromkeys(reasons)))
    if plat == "pinterest":
        return pinterest(url, kind, tmp)
    if plat == "snapchat":
        return snapchat(url, kind, tmp)
    if plat == "x":
        return x_download(url, kind, tmp)
    if plat == "direct":
        ext = os.path.splitext(urlparse(url).path)[1].lower() or ".mp4"
        path = fetch(url, os.path.join(tmp, "f" + ext))
        return path, ("audio" if ext in (".mp3", ".m4a", ".ogg", ".wav") else "video")
    return ytdlp(url, kind, tmp)

IMG_EXT = (".jpg", ".jpeg", ".png", ".webp")

def ytdlp_playlist(url, kind, tmp, k):
    """قائمة تشغيل/ألبوم: أول k عناصر. بيرجع [(مسار، نوع)]"""
    opts = ytdlp_opts(FMT["audio"] if kind == "audio" else FMT["hd"], tmp)
    opts.update(noplaylist=False, playlist_items="1-%d" % k, ignoreerrors=True,
                outtmpl=os.path.join(tmp, "%(playlist_index)03d.%(ext)s"))
    with yt_dlp.YoutubeDL(opts) as y:
        y.extract_info(url, download=True)
    out = []
    for f in sorted(glob.glob(os.path.join(tmp, "*"))):
        if f.endswith((".part", ".ytdl", ".json")) or not os.path.isfile(f):
            continue
        ext = os.path.splitext(f)[1].lower()
        out.append((f, "photo" if ext in IMG_EXT else ("audio" if ext in (".mp3", ".m4a", ".ogg") else "video")))
    if not out:
        raise Fail("no playlist files")
    return out

def download_playlist(url, plat, kind, tmp, k):
    if plat == "tiktok":
        d = tikwm_data(url)
        imgs = d.get("images") or []
        if imgs:
            out = []
            for n, link in enumerate(imgs[:k], 1):
                try:
                    out.append((fetch(link, os.path.join(tmp, "%03d.jpg" % n)), "photo"))
                except Exception as ex:
                    log.info("tiktok image %d: %s", n, ex)
            if out:
                return out
        return [download(url, plat, "hd", tmp)]
    if plat in ("direct",):
        return [download(url, plat, "hd", tmp)]
    return ytdlp_playlist(url, "hd", tmp, k)

def thumbnail(url, plat, tmp):
    """صورة الغلاف"""
    link = None
    try:
        info = get_info(url, plat)
        link = info.get("thumb")
    except Exception:
        pass
    if link:
        try:
            return fetch(link, os.path.join(tmp, "thumb.jpg"))
        except Exception as e:
            log.info("thumb fetch: %s", e)
    if plat == "direct":
        path, typ = download_raw(url, plat, "hd", tmp)
        fr = video_frame(path, tmp)
        if fr:
            return fr
    raise Fail("no thumb", user=None)

# ---------- معلومات الفيديو قبل التحميل ----------
def est_size(info, maxh):
    """حجم تقريبي بالبايت لأفضل صيغة بارتفاع <= maxh"""
    fm = info.get("formats") or []
    dur = info.get("duration") or 0
    def size(f):
        s = f.get("filesize") or f.get("filesize_approx")
        if not s and f.get("tbr") and dur:
            s = f["tbr"] * 1000 / 8 * dur
        return s or 0
    full = [f for f in fm if f.get("vcodec") not in (None, "none") and f.get("acodec") not in (None, "none")
            and (f.get("height") or 0) <= maxh and size(f)]
    if full:
        return int(size(max(full, key=lambda f: (f.get("height") or 0))))
    vid = [f for f in fm if f.get("vcodec") not in (None, "none") and f.get("acodec") in (None, "none")
           and (f.get("height") or 0) <= maxh and size(f)]
    aud = [f for f in fm if f.get("acodec") not in (None, "none") and f.get("vcodec") in (None, "none") and size(f)]
    if vid:
        return int(size(max(vid, key=lambda f: (f.get("height") or 0))) + (size(aud[-1]) if aud else 0))
    return 0

def max_height(info):
    hs = [f.get("height") or 0 for f in (info.get("formats") or []) if f.get("vcodec") not in (None, "none")]
    return max(hs) if hs else (info.get("height") or 0)

INFO_CACHE = {}

def ytinfo(url, timeout=20):
    """معلومات yt-dlp. بيرجع (info, عدد العناصر). من غير User-Agent مخصص"""
    base = {"quiet": True, "no_warnings": True, "skip_download": True, "socket_timeout": timeout}
    with yt_dlp.YoutubeDL(dict(base, noplaylist=False, extract_flat="in_playlist", playlistend=PL_VIP + 2)) as y:
        i = y.extract_info(url, download=False)
    if i and i.get("_type") == "playlist":
        n = len([x for x in (i.get("entries") or []) if x])
        if n > 1:
            return i, n
        with yt_dlp.YoutubeDL(dict(base, noplaylist=True)) as y:
            i = y.extract_info(url, download=False)
    return i, 1

def apply_ytinfo(info, i, n):
    if n > 1:
        ents = [x for x in (i.get("entries") or []) if x]
        th = i.get("thumbnail") or ""
        if not th and ents:
            ths = ents[0].get("thumbnails") or []
            th = (ths[-1].get("url") if ths else "") or ents[0].get("thumbnail") or ""
        info.update(title=i.get("title") or (ents[0].get("title") if ents else "") or "", thumb=th,
                    playlist=n, ok=True)
        return
    info.update(title=i.get("title") or i.get("description") or "", duration=i.get("duration"),
                thumb=i.get("thumbnail") or "", height=max_height(i), ok=True)
    info["sizes"] = {"hd": est_size(i, 720), "lite": est_size(i, 480), "best": est_size(i, 1080)}

def get_info(url, plat):
    """بيرجع dict: title,duration,thumb,height,sizes{hd,lite,best,audio},photo. مفيش استثناء لو فشل: بيرجع unknown"""
    if url in INFO_CACHE and now() - INFO_CACHE[url][0] < 600:
        return INFO_CACHE[url][1]
    info = {"title": "", "duration": None, "thumb": "", "height": 0, "sizes": {}, "photo": False, "ok": False}
    try:
        if plat == "tiktok":
            d = tikwm_data(url)
            info.update(title=d.get("title") or "", duration=d.get("duration"),
                        thumb=d.get("cover") or d.get("origin_cover") or "", ok=True)
            info["sizes"] = {"hd": d.get("hd_size") or d.get("size") or 0, "lite": d.get("size") or 0,
                             "best": d.get("hd_size") or d.get("size") or 0}
            info["height"] = 720 if d.get("hdplay") else 540
            if d.get("images"):
                info["playlist"] = len(d["images"])
        elif plat == "youtube":
            info.update(yt_info(url))
        elif plat == "direct":
            ctype, size = head_info(url)
            info.update(title=os.path.basename(urlparse(url).path), ok=True)
            info["sizes"] = {"hd": size, "lite": size, "best": size, "audio": size}
            if ctype.startswith("audio"):
                info["audio_only"] = True
        elif plat == "instagram":
            try:
                i, npl = ytinfo(url)
                apply_ytinfo(info, i, npl)
            except Exception as e:
                log.info("ig info ytdlp: %s", e)
                h, _ = ig_embed_html(url)
                m = re.search(r'"display_url":"(https://[^"]+)"', h)
                if m:
                    info["thumb"] = m.group(1).replace("&amp;", "&")
                info["ok"] = bool(m) or ('"video_url"' in h)
                info["photo"] = bool(m) and '"video_url"' not in h
        elif plat == "snapchat":
            d = snap_page(url)
            _, size = head_info(d["video"])
            info.update(title=d["title"], thumb=d["thumb"], ok=True)
            info["sizes"] = {"hd": size, "lite": size, "best": size, "audio": size}
        elif plat == "x":
            try:
                i, npl = ytinfo(url)
                apply_ytinfo(info, i, npl)
            except Exception:
                m = x_media(url)
                info.update(title=m.get("title") or "", duration=m.get("duration"),
                            thumb=m.get("thumb") or "", ok=True, photo=bool(m.get("photo") and not m.get("video")))
        else:
            if plat == "pinterest" and "pin.it" in url:
                url2 = requests.get(url, headers=UA, timeout=20, allow_redirects=True).url
            else:
                url2 = url
            i, npl = ytinfo(url2)
            apply_ytinfo(info, i, npl)
        if info.get("duration") and "audio" not in info["sizes"]:
            info["sizes"]["audio"] = int(info["duration"] * 128000 / 8)
    except Exception as e:
        log.info("get_info %s: %s", plat, e)
        if plat == "pinterest":
            info["photo"] = True  # ممكن يكون صورة، هنجرب عند التحميل
    INFO_CACHE[url] = (now(), info)
    if len(INFO_CACHE) > 300:
        for k in list(INFO_CACHE)[:100]:
            INFO_CACHE.pop(k, None)
    return info

def fmt_dur(s):
    try:
        s = int(s)
        return "%d:%02d" % (s // 60, s % 60) if s < 3600 else "%d:%02d:%02d" % (s // 3600, s % 3600 // 60, s % 60)
    except Exception:
        return None

def fmt_size(b):
    if not b:
        return None
    return ("%.1f MB" % (b / 1048576.0)) if b >= 1048576 else ("%d KB" % max(1, b // 1024))

# ====================== الطابور (أولوية VIP) + حدود الاستخدام ======================
JOBS = queue.PriorityQueue()
_seq = [0]
PENDING = {}            # key -> {uid,url,plat,info,ts}
ACTIVE = set()          # uids عندهم تحميل شغال
LAST_ACT = {}           # uid -> آخر وقت ضغط/رسالة
LOCK = threading.Lock()
ADMIN_STATE = {}        # uid -> {"act":..., ...}
MODE = {}               # uid -> "dl"/"mp3"/"thumb" (الزر اللي ضغطه)

COND = threading.Condition()
RUN = [0]

def max_workers():
    try:
        return max(1, min(6, int(setting("workers") or 3)))
    except Exception:
        return 3

def run_job(fn):
    try:
        fn()
    except Exception:
        log.exception("job crashed")
    finally:
        with COND:
            RUN[0] -= 1
            COND.notify_all()

def worker():
    """موزع المهام: بياخد الأعلى أولوية (VIP) ويشغله لما يبقى فيه مكان. العدد المتزامن بيتغير من اللوحة"""
    while True:
        prio, _, fn = JOBS.get()
        with COND:
            while RUN[0] >= max_workers():
                COND.wait(1)
            RUN[0] += 1
        threading.Thread(target=run_job, args=(fn,), daemon=True).start()

def queue_position():
    with COND:
        return JOBS.qsize() + (1 if RUN[0] >= max_workers() else 0)

def submit(prio, fn):
    with LOCK:
        _seq[0] += 1
        JOBS.put((prio, _seq[0], fn))

DUP = {}                # (uid, url) -> آخر وقت طلب (منع تكرار نفس الطلب)
STRIKES = {}            # uid -> أوقات مرات الضغط السريع
TEMPBLOCK = {}          # uid -> وقت انتهاء الإيقاف المؤقت (منع الإساءة)

def rate_ok(uid, gap=1.2, bucket="m"):
    """تحديد معدل الطلبات. الضغط السريع المتكرر بيوقف المستخدم دقايق"""
    with LOCK:
        n = time.time()
        k = (bucket, uid)
        if n - LAST_ACT.get(k, 0) < gap:
            st = [x for x in STRIKES.get(uid, []) if n - x < 30] + [n]
            STRIKES[uid] = st
            if len(st) >= 10 and not is_admin(uid):
                TEMPBLOCK[uid] = n + 300
                STRIKES[uid] = []
                log.warning("abuse temp-block uid=%s", uid)
            return False
        LAST_ACT[k] = n
        return True

def cleanup_pending():
    n = now()
    for k in [k for k, v in PENDING.items() if n - v["ts"] > 1800]:
        PENDING.pop(k, None)

def sweep_tmp():
    for d in glob.glob(os.path.join(tempfile.gettempdir(), "ed_*")):
        shutil.rmtree(d, ignore_errors=True)

# ====================== واجهة البوت ======================
if not BOT_TOKEN:
    raise SystemExit("❌ BOT_TOKEN مش موجود. حط التوكن مكان PUT_YOUR_BOT_TOKEN_HERE جوه الكود، أو في خانة BOT_TOKEN في إعدادات الاستضافة.")
bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML", threaded=True, num_threads=8)

def B(text, cb=None, url=None):
    return types.InlineKeyboardButton(text, callback_data=cb) if cb else types.InlineKeyboardButton(text, url=url)

def kb(rows):
    m = types.InlineKeyboardMarkup()
    for r in rows:
        m.row(*r)
    return m

def e(s):
    return html.escape(str(s or ""))

def main_menu(uid):
    L = lambda k: t(uid, k)
    rows = [
        [B(L("b_dl"), "m:dl")],
        [B(L("b_mp3"), "m:mp3"), B(L("b_thumb"), "m:thumb")],
        [B(L("b_img"), "m:img"), B(L("b_chk"), "m:chk")],
        [B(L("b_mine"), "m:mine"), B(L("b_redo"), "m:redo")],
        [B(L("b_files"), "m:fl:0"), B(L("b_nc"), "m:nc")],
        [B(L("b_set"), "m:set"), B(L("b_vip"), "m:vip")],
        [B(L("b_lang"), "m:lang"), B(L("b_rate"), "m:rate")],
        [B(L("b_sup"), "m:sup"), B(L("b_help"), "m:help")],
        [B(L("b_about"), "m:about"), B(L("b_dev"), url=DEV)],
    ]
    if is_admin(uid):
        rows.append([B(L("b_admin"), "a:home")])
    return kb(rows)

def mine_menu(uid):
    L = lambda k: t(uid, k)
    return kb([
        [B(L("b_stats"), "m:stats"), B(L("b_hist"), "m:hist")],
        [B(L("b_fav"), "m:fav"), B(L("b_files"), "m:fl:0")],
        [B(L("b_redo"), "m:redo"), B(L("b_top"), "m:top")],
        [B(L("b_home"), "m:home")]])

def home_btn(uid):
    return kb([[B(t(uid, "b_home"), "m:home")]])

def welcome_photo_id():
    v = (os.environ.get("WELCOME_PHOTO_ID", "").strip() or (WELCOME_PHOTO_FALLBACK or "").strip())
    return "" if (not v or v.startswith("PUT_")) else v

def welcome_video_id():
    return (os.environ.get("WELCOME_VIDEO_ID", "").strip() or (WELCOME_VIDEO_FALLBACK or "").strip())

FS_CACHE = {}           # uid -> وقت آخر تحقق ناجح من الاشتراك
FS_ERR = [0, ""]        # آخر خطأ في فحص الاشتراك (للوحة المطور)
ABUSE_MSG = {}
_ME = []

def me_id():
    if not _ME:
        _ME.append(bot.get_me().id)
    return _ME[0]

def fs_channel():
    v = (setting("force_channel") or "").strip()
    v = re.sub(r"^https?://t\.me/", "", v)
    if not v:
        return ""
    if v.startswith("-100") or v.startswith("@"):
        return v
    return "@" + v

def fs_ok(uid):
    """هل المستخدم مشترك في قناة الاشتراك الإجباري؟ (لو مفيش قناة، أو حصل خطأ في الفحص: مسموح)"""
    ch = fs_channel()
    if not ch or is_admin(uid):
        return True
    if time.time() - FS_CACHE.get(uid, 0) < 600:
        return True
    try:
        st = bot.get_chat_member(ch, uid)
        ok = st.status in ("member", "administrator", "creator") or (
            st.status == "restricted" and getattr(st, "is_member", True))
    except Exception as ex:
        FS_ERR[0], FS_ERR[1] = now(), str(ex)[:150]
        log.warning("force-sub check failed (allowing): %s", ex)
        return True
    if ok:
        FS_CACHE[uid] = time.time()
    return ok

def fs_prompt(uid, cid):
    ch = fs_channel()
    rows = []
    if ch.startswith("@"):
        rows.append([B(t(uid, "fs_join"), url="https://t.me/" + ch[1:])])
    rows.append([B(t(uid, "fs_check"), "fs:chk")])
    bot.send_message(cid, t(uid, "fs_msg") % e(ch), reply_markup=kb(rows))

def gate(uid, u, cid):
    """فحوصات الحظر والإيقاف المؤقت والصيانة والاشتراك الإجباري. True لو مسموح"""
    if u and u["banned"]:
        bot.send_message(cid, t(uid, "banned"))
        return False
    until = TEMPBLOCK.get(uid, 0)
    if until > time.time():
        if time.time() - ABUSE_MSG.get(uid, 0) > 60:
            ABUSE_MSG[uid] = time.time()
            bot.send_message(cid, t(uid, "abuse") % max(1, int((until - time.time()) // 60) + 1))
        return False
    if setting("maintenance") == "1" and not is_admin(uid):
        bot.send_message(cid, t(uid, "maint"))
        return False
    if not fs_ok(uid):
        fs_prompt(uid, cid)
        return False
    return True

@bot.message_handler(commands=["help"])
def cmd_help(m):
    u = touch_user(m.from_user)
    uid = m.from_user.id
    if not gate(uid, u, m.chat.id):
        return
    bot.send_message(m.chat.id, t(uid, "help") % MAX_MB, reply_markup=home_btn(uid))

@bot.message_handler(commands=["start"])
def cmd_start(m):
    u = touch_user(m.from_user)
    uid = m.from_user.id
    if not gate(uid, u, m.chat.id):
        return
    MODE.pop(uid, None)
    try:
        # ترحيب متحرك: رسالة بتتعدّل كام مرة قبل الترحيب الأساسي
        am = bot.send_message(m.chat.id, "🖤")
        for fr in ("🖤 ⚜️", "🖤 ⚜️ 👑", "⚜️ <b>ELITE</b> ⚜️", "⚜️ <b>ELITE DOWNLOAD</b> 👑"):
            time.sleep(0.35)
            bot.edit_message_text(fr, m.chat.id, am.message_id)
        time.sleep(0.3)
        bot.delete_message(m.chat.id, am.message_id)
    except Exception:
        pass
    vid = welcome_video_id()
    cap = t(uid, "welcome")
    pid = welcome_photo_id()
    if pid:
        try:
            bot.send_photo(m.chat.id, pid, caption=cap, reply_markup=main_menu(uid))
            return
        except Exception as ex:
            log.info("welcome photo failed, trying video: %s", ex)
    if vid:
        try:
            bot.send_video(m.chat.id, vid, caption=cap, reply_markup=main_menu(uid), supports_streaming=True)
            return
        except Exception as ex:
            log.info("welcome video failed, sending text: %s", ex)
    bot.send_message(m.chat.id, cap, reply_markup=main_menu(uid))

@bot.message_handler(commands=["id"])
def cmd_id(m):
    touch_user(m.from_user)
    bot.send_message(m.chat.id, "🆔 <code>%d</code>\n\nADMIN_ID" % m.from_user.id)

@bot.message_handler(commands=["backup"])
def cmd_backup(m):
    touch_user(m.from_user)
    if not is_admin(m.from_user.id):
        bot.send_message(m.chat.id, t(m.from_user.id, "only_admin"))
        return
    send_backup(m.chat.id)

@bot.message_handler(commands=["admin"])
def cmd_admin(m):
    u = touch_user(m.from_user)
    uid = m.from_user.id
    if is_admin(uid):
        bot.send_message(m.chat.id, admin_stats_text(), reply_markup=admin_menu(uid))
        return
    if not any_admin():
        q("INSERT OR IGNORE INTO admins(id) VALUES(?)", (uid,), write=True)
        bot.send_message(m.chat.id, t(uid, "admin_claim") % uid, reply_markup=admin_menu(uid))
        return
    bot.send_message(m.chat.id, t(uid, "only_admin"))

# ---------- استقبال الروابط ----------
def extract_links(text, limit):
    seen, out = set(), []
    for x in URL_RE.findall(text or ""):
        x = x.rstrip(").,،؛]")
        if x.lower().startswith("www."):
            x = "https://" + x
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out[:limit], len(out) > limit

def handle_links(m, text):
    uid = m.from_user.id
    u = get_user(uid)
    links, over = extract_links(text, int(setting("vip_links" if is_vip(u) else "free_links") or 2))
    if not links:
        if re.search(r"https?:|www\.", text or "", re.I):
            bot.send_message(m.chat.id, t(uid, "bad_link"), reply_markup=main_menu(uid))
        else:
            bot.send_message(m.chat.id, t(uid, "no_link"), reply_markup=main_menu(uid))
        return
    if over:
        bot.send_message(m.chat.id, t(uid, "too_many") % len(links))
    mode = MODE.pop(uid, None)
    if len(links) == 1:
        present_link(m.chat.id, uid, links[0], mode)
    else:
        # روابط متعددة: بنجيب معلومات كل رابط بالتوازي (أسرع)
        for url in links:
            threading.Thread(target=safe_present, args=(m.chat.id, uid, url, mode), daemon=True).start()

def safe_present(cid, uid, url, mode):
    try:
        present_link(cid, uid, url, mode)
    except Exception:
        log.exception("present_link failed")

def check_link(cid, uid, url, plat):
    """فحص الرابط من غير تحميل: المنصة، النوع، الحجم المتوقع، وهل شغال"""
    L = lambda k: t(uid, k)
    wait = bot.send_message(cid, L("fetching"))
    info = get_info(url, plat)
    try:
        bot.delete_message(cid, wait.message_id)
    except Exception:
        pass
    enabled = plat not in (setting("off") or "").split(",")
    lines = [L("chk_head"), L("chk_plat") % (PLAT_NAME[plat], L("chk_on") if enabled else L("chk_off"))]
    if not info.get("ok") and not info.get("photo"):
        lines.append(L("chk_bad"))
        bot.send_message(cid, "\n".join(lines), reply_markup=kb([[B(L("b_home"), "m:home")]]))
        return
    if info.get("playlist"):
        typ = L("chk_album") % info["playlist"]
    elif info.get("photo"):
        typ = L("chk_photo")
    elif info.get("audio_only"):
        typ = L("chk_audio")
    else:
        typ = L("chk_video")
    lines.append(L("chk_type") % typ)
    title = (info.get("title") or "").strip().replace("\n", " ")
    if title:
        lines.append(L("chk_title") % e(title[:90]))
    if info.get("duration"):
        lines.append(L("chk_dur") % fmt_dur(info["duration"]))
    sizes = info.get("sizes") or {}
    big = sizes.get("hd") or sizes.get("best") or 0
    if big:
        lines.append(L("chk_size") % ("~" + fmt_size(big)))
        lines.append((L("chk_big") if big > MAX_BYTES else L("chk_fit")) % MAX_MB)
    lines.append(L("chk_ok"))
    key = new_pending(uid, url, plat, info)
    rows = [[B(L("chk_dl"), "ck:" + key)], [B(L("b_home"), "m:home")]]
    bot.send_message(cid, "\n".join(lines), reply_markup=kb(rows))

def present_link(cid, uid, url, mode=None):
    if not safe_public_url(url):
        bot.send_message(cid, t(uid, "bad_link"))
        return
    if yt_api_url(url):
        bot.send_message(cid, yt_api_note(uid), reply_markup=main_menu(uid))
        return
    plat = platform_of(url)
    if not plat:
        ctype, _ = head_info(url) if urlparse(url).scheme in ("http", "https") else ("", 0)
        if ctype.startswith(("video/", "audio/")):
            plat = "direct"
        else:
            bot.send_message(cid, t(uid, "unsupported"), reply_markup=main_menu(uid))
            return
    if mode == "chk":
        return check_link(cid, uid, url, plat)
    if plat in (setting("off") or "").split(","):
        bot.send_message(cid, t(uid, "plat_off") % PLAT_NAME[plat])
        return
    u = get_user(uid)
    if used_today(u) >= daily_limit(u):
        bot.send_message(cid, t(uid, "limit") % daily_limit(u), reply_markup=main_menu(uid))
        return
    with LOCK:
        dk = (uid, url)
        if now() - DUP.get(dk, 0) < 25 and (uid in ACTIVE or now() - DUP.get(dk, 0) < 6):
            bot.send_message(cid, t(uid, "dup"))
            return
        DUP[dk] = now()
        if len(DUP) > 500:
            for k in [k for k, v in DUP.items() if now() - v > 60]:
                DUP.pop(k, None)
    q("UPDATE users SET last_url=? WHERE id=?", (url, uid), write=True)
    if mode in ("mp3", "thumb"):
        key = new_pending(uid, url, plat, {})
        run_download(cid, None, uid, key, "audio" if mode == "mp3" else "thumb")
        return
    if mode == "img":
        # استخراج الصور: سلايد/ألبوم = كل الصور، صورة واحدة = الصورة، فيديو = صورة الغلاف
        wait_ = bot.send_message(cid, t(uid, "fetching"))
        info_ = get_info(url, plat)
        try:
            bot.delete_message(cid, wait_.message_id)
        except Exception:
            pass
        key = new_pending(uid, url, plat, info_)
        if info_.get("playlist"):
            run_download(cid, None, uid, key, "pl")
        elif info_.get("photo"):
            run_download(cid, None, uid, key, "hd")
        elif info_.get("ok"):
            run_download(cid, None, uid, key, "thumb")
        else:
            bot.send_message(cid, t(uid, "img_none"), reply_markup=main_menu(uid))
        return
    wait = bot.send_message(cid, t(uid, "fetching"))
    info = get_info(url, plat)
    key = new_pending(uid, url, plat, info)
    pref = u["quality"] if u else "ask"
    if pref in ("hd", "lite") or (pref == "best" and is_vip(u)):
        try:
            bot.delete_message(cid, wait.message_id)
        except Exception:
            pass
        run_download(cid, None, uid, key, pref)
        return
    show_card(cid, wait, uid, key)

def new_pending(uid, url, plat, info):
    cleanup_pending()
    key = secrets.token_hex(4)
    PENDING[key] = {"uid": uid, "url": url, "plat": plat, "info": info, "ts": now()}
    return key

def card_text(uid, plat, info):
    L = lambda k: t(uid, k)
    lines = [L("card_head") % (PLAT_ICON[plat], PLAT_NAME[plat])]
    title = (info.get("title") or "").strip().replace("\n", " ")
    lines.append("%s: %s" % (L("c_title"), e(title[:90]) if title else L("unknown")))
    if info.get("channel"):
        lines.append("%s: %s" % (L("c_chan"), e(str(info["channel"])[:40])))
    lines.append("%s: %s" % (L("c_dur"), fmt_dur(info.get("duration")) or L("unknown")))
    if info.get("playlist"):
        lines.append("%s: %s" % (L("c_pl"), L("pl_n") % (info["playlist"], pl_k(uid, info))))
    sizes = info.get("sizes") or {}
    parts = []
    for k, lab in (("lite", "480p"), ("hd", "720p")):
        if sizes.get(k):
            parts.append("%s ~%s" % (lab, fmt_size(sizes[k])))
    if sizes.get("audio"):
        parts.append("MP3 ~%s" % fmt_size(sizes["audio"]))
    lines.append("%s: %s" % (L("c_size"), "  |  ".join(parts) if parts else L("unknown")))
    lines.append("%s: %s" % (L("c_q"), ("%dp" % info["height"]) if info.get("height") else L("unknown")))
    lines.append("\n" + L("pick"))
    return "\n".join(lines)

def pl_k(uid, info):
    return max(1, min(info.get("playlist") or 1, PL_VIP if is_vip(get_user(uid)) else PL_FREE))

def card_kb(uid, key, plat, info):
    L = lambda k: t(uid, k)
    u = get_user(uid)
    sizes = info.get("sizes") or {}
    def lab(k, name):
        s = sizes.get(k)
        warn = " ⚠️" if s and s > MAX_BYTES else ""
        return L(name) + warn
    if info.get("playlist"):
        rows = [[B(L("b_pl") % pl_k(uid, info), "d:pl:" + key)],
                [B(L("b_first"), "d:hd:" + key)],
                [B(L("q_audio"), "d:audio:" + key), B(L("q_thumb"), "d:thumb:" + key)]]
    elif info.get("photo"):
        rows = [[B(L("q_photo"), "d:hd:" + key)]]
    elif info.get("audio_only"):
        rows = [[B(L("q_audio"), "d:audio:" + key)]]
    else:
        rows = [[B(lab("hd", "q_hd"), "d:hd:" + key), B(lab("lite", "q_lite"), "d:lite:" + key)]]
        if is_vip(u):
            rows.append([B(lab("best", "q_best"), "d:best:" + key)])
        rows.append([B(L("q_audio"), "d:audio:" + key), B(L("q_thumb"), "d:thumb:" + key)])
    rows.append([B(L("b_cancel"), "x:" + key)])
    return kb(rows)

def show_card(cid, wait_msg, uid, key):
    p = PENDING[key]
    text = card_text(uid, p["plat"], p["info"])
    markup = card_kb(uid, key, p["plat"], p["info"])
    thumb = p["info"].get("thumb")
    if thumb:
        try:
            bot.send_photo(cid, thumb, caption=text, reply_markup=markup)
            try:
                bot.delete_message(cid, wait_msg.message_id)
            except Exception:
                pass
            return
        except Exception as ex:
            log.info("card photo failed: %s", ex)
    try:
        bot.edit_message_text(text, cid, wait_msg.message_id, reply_markup=markup)
    except Exception:
        bot.send_message(cid, text, reply_markup=markup)

def edit_any(cid, mid, text, markup=None):
    """يعدّل رسالة نصية أو كابشن صورة. لو النص مفيهوش تغيير مبنبعتش رسالة جديدة"""
    try:
        bot.edit_message_text(text, cid, mid, reply_markup=markup)
        return
    except Exception as ex1:
        if "not modified" in str(ex1).lower():
            return
    try:
        bot.edit_message_caption(text, cid, mid, reply_markup=markup)
        return
    except Exception as ex2:
        if "not modified" in str(ex2).lower():
            return
    try:
        bot.send_message(cid, text, reply_markup=markup)
    except Exception:
        log.exception("edit_any send failed")

# ---------- التحميل الفعلي ----------
def run_download(cid, mid, uid, key, kind):
    p = PENDING.get(key)
    if not p or p["uid"] != uid:
        bot.send_message(cid, "🔗 " + t(uid, "no_link"))
        return
    u = get_user(uid)
    if used_today(u) >= daily_limit(u):
        bot.send_message(cid, t(uid, "limit") % daily_limit(u))
        return
    with LOCK:
        if uid in ACTIVE:
            busy = True
        else:
            busy = False
            ACTIVE.add(uid)
    if busy:
        bot.send_message(cid, t(uid, "busy"))
        return
    sn = bool(u["status_notify"])
    pos = queue_position()
    txt = (t(uid, "q_pos") % (pos + 1)) if (pos and sn) else t(uid, "started")
    ckb = kb([[B(t(uid, "b_stop"), "cx:" + key)]])
    CANCELLED.discard(key)
    if mid:
        edit_any(cid, mid, txt, ckb)
        status_mid = mid
    else:
        status_mid = bot.send_message(cid, txt, reply_markup=ckb).message_id
    vip = is_vip(u)
    submit(0 if vip else 1, lambda: do_job(cid, status_mid, uid, key, kind, p))

FINAL_REASONS = ("ig_private", "ig_404", "x_novideo", "audio_fail", "snap_none", "yt_all_fail", "vk_video")

def is_final(ex):
    s_ = str(ex)
    return s_ in ("big", "no ffmpeg") or getattr(ex, "user", None) in FINAL_REASONS

def msg_fid(msg, typ):
    """file_id بتاع الملف اللي اتبعت (لإعادة الإرسال الفوري من مدير الملفات)"""
    try:
        if typ == "audio":
            return msg.audio.file_id, "audio"
        if typ == "photo":
            return msg.photo[-1].file_id, "photo"
        return (msg.video or msg.document).file_id, "video"
    except Exception:
        return "", typ

def send_media(cid, path, typ, title, markup, cap):
    with open(path, "rb") as fh:
        if typ == "audio":
            return bot.send_audio(cid, fh, caption=cap, reply_markup=markup, timeout=180, title=(title or "audio")[:60])
        if typ == "photo":
            return bot.send_photo(cid, fh, caption=cap, reply_markup=markup, timeout=180)
        return bot.send_video(cid, fh, caption=cap, reply_markup=markup, supports_streaming=True, timeout=180)

def reason_text(uid, user):
    out = []
    for ln in str(user).split("\n"):
        key = "r_" + ln
        out.append(TX[lang_of(uid)].get(key) or TX["ar"].get(key) or ln)
    return "\n".join(dict.fromkeys(out))

ERR_NOTIFY = [0]

def notify_admin_error(plat, kind, url, ex):
    """تنبيه المطور بفشل غير متوقع (مرة كل 10 دقايق كحد أقصى عشان مفيش إزعاج). التفاصيل الكاملة في سجل الأخطاء"""
    try:
        if getattr(ex, "user", None) in FINAL_REASONS or str(ex) == "big":
            return
        if time.time() - ERR_NOTIFY[0] < 600:
            return
        ERR_NOTIFY[0] = time.time()
        txt = "⚠️ فشل تحميل غير متوقع\n🌐 %s  |  %s\n🔗 %s\n🧾 %s\n\n(لوحة المطور > 🧾 سجل الأخطاء)" % (
            PLAT_NAME.get(plat, plat), kind, e(url[:150]), e(re.sub(r"\d{6,}:[\w-]{20,}", "***", str(ex))[:200]))
        for a in all_admins():
            try:
                bot.send_message(a, txt)
            except Exception:
                pass
    except Exception:
        log.exception("notify_admin_error")

def do_job(cid, mid, uid, key, kind, p):
    url, plat = p["url"], p["plat"]
    u0 = get_user(uid)
    sn = bool(u0 and u0["status_notify"])
    tmp = tempfile.mkdtemp(prefix="ed_")
    last = [0.0, -1]
    ckb = kb([[B(t(uid, "b_stop"), "cx:" + key)]])
    def cb(pct):
        n = time.time()
        if not sn or n - last[0] < 3 or pct == last[1]:
            return
        last[0], last[1] = n, pct
        edit_any(cid, mid, t(uid, "prog") % pct, ckb)
    _tl.cb = cb
    _tl.key = key
    try:
        if key in CANCELLED:
            raise Cancelled()
        if sn:
            edit_any(cid, mid, t(uid, "started"), ckb)
        files = None
        last_hid = 0
        for attempt in (1, 2):
            try:
                if kind == "pl":
                    k = pl_k(uid, p["info"])
                    k = max(1, min(k, daily_limit(u0) - used_today(u0)))
                    files = download_playlist(url, plat, kind, tmp, k)
                else:
                    files = [download(url, plat, kind, tmp)]
                break
            except Exception as ex:
                if key in CANCELLED:
                    raise Cancelled()
                if attempt == 2 or is_final(ex):
                    raise
                log.info("retrying after: %s", ex)
                if sn:
                    edit_any(cid, mid, t(uid, "retry"), ckb)
                time.sleep(2)
        sent = skipped = 0
        title = p["info"].get("title")
        for path, typ in files:
            u1 = get_user(uid)
            if sent and used_today(u1) >= daily_limit(u1):
                break
            if os.path.getsize(path) > MAX_BYTES:
                skipped += 1
                continue
            if sn:
                edit_any(cid, mid, t(uid, "sending"))
            markup = kb([[B("📩 @" + BOT_USERNAME, url=BOT_LINK)]])
            cap_ = t(uid, "done_cap")
            if plat == "youtube" and YT_LAST.get(url):
                cap_ = cap_ + "\n" + t(uid, "yt_src") % YT_LAST.get(url)
            m_sent = send_media(cid, path, typ, title, markup, cap_)
            fid, ft = msg_fid(m_sent, typ)
            hid = add_history(uid, plat, kind if kind != "pl" else "video", title, url, ok=True,
                              fid=fid, ftype=ft, size=os.path.getsize(path))
            sent += 1
            last_hid = hid
            try:
                bot.edit_message_reply_markup(cid, m_sent.message_id, reply_markup=kb(
                    [[B("❤️", "fv:%d" % hid), B("📩 @" + BOT_USERNAME, url=BOT_LINK)]]))
            except Exception:
                pass
        if not sent:
            add_history(uid, plat, kind if kind != "pl" else "video", title, url, ok=False)
            edit_any(cid, mid, t(uid, "too_big") % MAX_MB, kb([[B(t(uid, "b_home"), "m:home")]]))
            return
        try:
            bot.delete_message(cid, mid)
        except Exception:
            pass
        if kind == "pl":
            msg = t(uid, "pl_done") % (sent, len(files))
            if skipped:
                msg += "\n" + t(uid, "pl_skip") % (skipped, MAX_MB)
            bot.send_message(cid, msg)
        maybe_ask_feedback(cid, uid, last_hid)
        ad = setting("ad").strip()
        if ad and not is_vip(get_user(uid)):
            try:
                bot.send_message(cid, t(uid, "ad_prefix") + e(ad))
            except Exception:
                pass
    except Exception as ex:
        if isinstance(ex, Cancelled) or key in CANCELLED:
            log.info("download cancelled by user %s", uid)
            try:
                edit_any(cid, mid, t(uid, "cancelled"), kb([[B(t(uid, "b_home"), "m:home")]]))
            except Exception:
                pass
            return
        log.exception("download failed")
        add_history(uid, plat, kind if kind != "pl" else "video", p["info"].get("title"), url, ok=False)
        notify_admin_error(plat, kind, url, ex)
        if str(ex) == "big":
            try:
                edit_any(cid, mid, t(uid, "too_big") % MAX_MB, kb([[B(t(uid, "b_home"), "m:home")]]))
            except Exception:
                pass
            return
        msg = t(uid, "fail")
        why = getattr(ex, "user", None)
        if str(ex) == "no ffmpeg":
            why = "no_ffmpeg"
        if kind == "thumb" and not why:
            msg, why = t(uid, "no_thumb"), None
        if why:
            msg += t(uid, "why") + (t(uid, "no_ffmpeg") if why == "no_ffmpeg" else reason_text(uid, why))
        if kind != "thumb":
            msg += t(uid, "hint_" + plat) if ("hint_" + plat) in TX["ar"] else ""
        msg += t(uid, "fail_hint")
        try:
            edit_any(cid, mid, msg, kb([[B(t(uid, "b_retry"), "rr:%s:%s" % (key, kind))],
                                        [B(t(uid, "b_dev"), url=DEV), B(t(uid, "b_home"), "m:home")]]))
        except Exception:
            pass
    finally:
        _tl.cb = None
        _tl.key = None
        CANCELLED.discard(key)
        shutil.rmtree(tmp, ignore_errors=True)
        with LOCK:
            ACTIVE.discard(uid)

# ====================== الأزرار ======================
def stats_text(uid):
    u = get_user(uid)
    L = lambda k: t(uid, k)
    top = q("SELECT platform, COUNT(*) c FROM history WHERE uid=? AND ok=1 GROUP BY platform ORDER BY c DESC LIMIT 1",
            (uid,), one=True)
    acc = (L("acc_vip") % fmt_until(u["vip_until"])) if is_vip(u) else L("acc_free")
    txt = L("stats") % (e(u["name"] or "-"), uid, time.strftime("%Y-%m-%d", time.localtime(u["joined"])),
                        u["total"], used_today(u), daily_limit(u),
                        PLAT_NAME.get(top["platform"], top["platform"]) if top else "—", acc)
    if is_vip(u):
        kinds = {r["kind"]: r["c"] for r in q("SELECT kind, COUNT(*) c FROM history WHERE uid=? AND ok=1 GROUP BY kind", (uid,))}
        fails = q("SELECT COUNT(*) c FROM history WHERE uid=? AND ok=0", (uid,), one=True)["c"]
        d30 = q("SELECT COUNT(*) c FROM history WHERE uid=? AND ok=1 AND ts>?", (uid, now() - 30 * 86400), one=True)["c"]
        plats = q("SELECT platform, COUNT(*) c FROM history WHERE uid=? AND ok=1 GROUP BY platform ORDER BY c DESC", (uid,))
        pl_txt = L("by_plat") + " " + ("  ".join("%s %d" % (PLAT_ICON.get(r["platform"], ""), r["c"]) for r in plats) or "—")
        vids = sum(v for k, v in kinds.items() if k not in ("audio", "thumb"))
        txt += L("vip_stats") % (vids, kinds.get("audio", 0), kinds.get("thumb", 0), fails, d30, d30 / 30.0, pl_txt)
    return txt

def history_view(uid):
    u = get_user(uid)
    n = 30 if is_vip(u) else 10
    rows = q("SELECT * FROM history WHERE uid=? AND ok=1 ORDER BY id DESC LIMIT ?", (uid, n))
    if not rows:
        return t(uid, "hist_empty"), home_btn(uid)
    lines = [t(uid, "hist_head")]
    for i, r in enumerate(rows, 1):
        kind = {"audio": "🎧", "thumb": "🖼"}.get(r["kind"], "🎬")
        lines.append("%d. %s %s %s  <i>%s</i>" % (i, PLAT_ICON.get(r["platform"], ""), kind,
                     e((r["title"] or r["url"])[:40]), time.strftime("%m/%d %H:%M", time.localtime(r["ts"]))))
    return "\n".join(lines), home_btn(uid)

def fav_view(uid):
    rows = q("SELECT * FROM history WHERE uid=? AND fav=1 ORDER BY id DESC LIMIT 20", (uid,))
    if not rows:
        return t(uid, "fav_empty"), home_btn(uid)
    lines = [t(uid, "fav_head")]
    btns, row = [], []
    for i, r in enumerate(rows, 1):
        lines.append("%d. %s %s" % (i, PLAT_ICON.get(r["platform"], ""), e((r["title"] or r["url"])[:50])))
        row.append(B(str(i), "fr:%d" % r["id"]))
        if len(row) == 5:
            btns.append(row)
            row = []
    if row:
        btns.append(row)
    btns.append([B(t(uid, "fav_clear"), "fc"), B(t(uid, "b_home"), "m:home")])
    return "\n".join(lines), kb(btns)

FILES_PER_PAGE = 5

def files_page(uid, page):
    total = q("SELECT COUNT(*) c FROM history WHERE uid=? AND ok=1", (uid,), one=True)["c"]
    if not total:
        return t(uid, "files_empty"), home_btn(uid)
    pages = max(1, (total + FILES_PER_PAGE - 1) // FILES_PER_PAGE)
    page = min(max(0, page), pages - 1)
    rows = q("SELECT * FROM history WHERE uid=? AND ok=1 ORDER BY id DESC LIMIT ? OFFSET ?",
             (uid, FILES_PER_PAGE, page * FILES_PER_PAGE))
    lines = [t(uid, "files_head") % (page + 1, pages), ""]
    btns = []
    for i, r in enumerate(rows, page * FILES_PER_PAGE + 1):
        ico = {"audio": "🎧", "thumb": "🖼"}.get(r["kind"], "🎬")
        sz = fmt_size(r["size"]) or ""
        lines.append("<b>%d.</b> %s %s %s  %s\n    <i>%s</i>" % (i, PLAT_ICON.get(r["platform"], ""), ico,
                     e((r["title"] or r["url"])[:38]), sz, time.strftime("%m/%d %H:%M", time.localtime(r["ts"]))))
        btns.append([B("📤 %d" % i, "fl:%d" % r["id"]), B("ℹ️ %d" % i, "fi:%d:%d" % (r["id"], page)),
                     B("🗑 %d" % i, "fx:%d:%d" % (r["id"], page))])
    nav = []
    if page > 0:
        nav.append(B("◀️", "m:fl:%d" % (page - 1)))
    nav.append(B("%d/%d" % (page + 1, pages), "m:fl:%d" % page))
    if page < pages - 1:
        nav.append(B("▶️", "m:fl:%d" % (page + 1)))
    btns.append(nav)
    btns.append([B(t(uid, "b_mine"), "m:mine"), B(t(uid, "b_home"), "m:home")])
    return "\n".join(lines), kb(btns)

def top_view(uid):
    def fmt(rows):
        return "\n".join("%d. %s %s — %d" % (i, PLAT_ICON.get(r["platform"], ""),
                          PLAT_NAME.get(r["platform"], r["platform"]), r["c"]) for i, r in enumerate(rows, 1)) \
            or t(uid, "top_none")
    g = q("SELECT platform, COUNT(*) c FROM history WHERE ok=1 GROUP BY platform ORDER BY c DESC")
    m = q("SELECT platform, COUNT(*) c FROM history WHERE ok=1 AND uid=? GROUP BY platform ORDER BY c DESC", (uid,))
    return t(uid, "top_head") % (fmt(g), fmt(m)), kb([[B(t(uid, "b_mine"), "m:mine"), B(t(uid, "b_home"), "m:home")]])

def nc_view(uid):
    u = get_user(uid)
    L = lambda k: t(uid, k)
    on = lambda col: L("s_on") if (u[col] if u[col] is not None else 1) else L("s_off")
    return L("nc_head"), kb([
        [B(L("nc_b") % on("notify"), "nc:b")],
        [B(L("nc_s") % on("status_notify"), "nc:s")],
        [B(L("nc_v") % on("vip_alerts"), "nc:v")],
        [B(L("nc_f") % on("fb_ask"), "nc:f")],
        [B(L("b_set"), "m:set"), B(L("b_home"), "m:home")]])

def clear_user_temp(uid):
    """مسح الروابط المعلّقة والكاش الخاص بالمستخدم + أي مجلدات مؤقتة متروكة (لو مفيش تحميل شغال)"""
    n = 0
    for k in [k for k, v in PENDING.items() if v["uid"] == uid]:
        PENDING.pop(k, None)
        CANCELLED.discard(k)
        n += 1
    if not ACTIVE and JOBS.empty():
        sweep_tmp()
    return n

def settings_view(uid):
    u = get_user(uid)
    L = lambda k: t(uid, k)
    qn = {"ask": L("q_ask"), "hd": L("q_hd_n"), "lite": L("q_lite_n"), "best": L("q_best_n")}
    return L("set_head"), kb([
        [B(L("s_notif") % (L("s_on") if u["notify"] else L("s_off")), "st:notif")],
        *([[B(L("yt_set"), "st:yt")]] if is_admin(uid) else []),
        [B(L("s_status") % (L("s_on") if u["status_notify"] else L("s_off")), "st:sn")],
        [B(L("s_qual") % qn.get(u["quality"], u["quality"]), "st:qual")],
        [B(L("b_nc"), "m:nc")],
        [B(L("s_lang"), "m:lang"), B(L("b_cleanup"), "st:del")],
        [B(L("s_priv"), "st:priv"), B(L("s_terms"), "st:terms")],
        [B(L("b_home"), "m:home")]])

def vip_view(uid):
    u = get_user(uid)
    txt = t(uid, "vip_head") % (int(setting("vip_daily")), int(setting("vip_links")))
    if is_vip(u):
        txt += t(uid, "vip_active") % (fmt_until(u["vip_until"]),
                                      fmt_left(u["vip_until"], lang_of(uid) == "ar"))
    else:
        txt += t(uid, "vip_none")
    txt += t(uid, "vip_plans")
    return txt, kb([[B(t(uid, "b_dev"), url=DEV)], [B(t(uid, "b_home"), "m:home")]])

def reply(c, text, markup=None):
    """يرد على الزرار: يعدل الرسالة لو نص، وإلا يبعت جديدة"""
    cid, mid = c.message.chat.id, c.message.message_id
    try:
        bot.edit_message_text(text, cid, mid, reply_markup=markup)
    except Exception as ex:
        if "not modified" in str(ex).lower():
            return
        bot.send_message(cid, text, reply_markup=markup)

@bot.callback_query_handler(func=lambda c: True)
def on_cb(c):
    uid = c.from_user.id
    data = c.data or ""
    u = touch_user(c.from_user)
    try:
        bot.answer_callback_query(c.id)
    except Exception:
        pass
    if data == "fs:chk":
        FS_CACHE.pop(uid, None)
        if fs_ok(uid):
            try:
                bot.delete_message(c.message.chat.id, c.message.message_id)
            except Exception:
                pass
            bot.send_message(c.message.chat.id, t(uid, "fs_ok") + "\n\n" + t(uid, "menu_title"), reply_markup=main_menu(uid))
            return
        bot.send_message(c.message.chat.id, t(uid, "fs_still"))
        return
    if not gate(uid, u, c.message.chat.id):
        return
    if not data.startswith("a:") and not rate_ok(uid, 0.6, "c"):
        return
    L = lambda k: t(uid, k)
    cid = c.message.chat.id

    if data.startswith("a:"):
        return admin_cb(c, data)
    if data == "m:home":
        MODE.pop(uid, None)
        return reply(c, L("menu_title"), main_menu(uid))
    if data in ("m:dl", "m:mp3", "m:thumb", "m:chk", "m:img"):
        MODE[uid] = data[2:] if data != "m:dl" else "dl"
        return reply(c, L({"m:dl": "ask_link_dl", "m:mp3": "ask_link_mp3", "m:thumb": "ask_link_thumb",
                           "m:chk": "ask_link_chk", "m:img": "ask_link_img"}[data]),
                     kb([[B(L("b_cancel"), "m:home"), B(L("b_home"), "m:home")]]))
    if data == "m:mine":
        return reply(c, L("mine_title"), mine_menu(uid))
    if data == "m:redo":
        last = get_user(uid)["last_url"] if get_user(uid) else ""
        if not last:
            r = q("SELECT url FROM history WHERE uid=? ORDER BY id DESC LIMIT 1", (uid,), one=True)
            last = r["url"] if r else ""
        if not last:
            bot.send_message(cid, L("redo_none"))
            return
        return present_link(cid, uid, last, None)
    if data.startswith("m:fl:"):
        try:
            pg = int(data[5:])
        except ValueError:
            pg = 0
        return reply(c, *files_page(uid, pg))
    if data.startswith("fl:"):
        r = q("SELECT * FROM history WHERE id=? AND uid=?", (int(data[3:] or 0), uid), one=True)
        if not r:
            return
        if r["fid"]:
            try:
                mk = kb([[B("❤️", "fv:%d" % r["id"]), B("📩 @" + BOT_USERNAME, url=BOT_LINK)]])
                if r["ftype"] == "audio":
                    bot.send_audio(cid, r["fid"], caption=L("done_cap"), reply_markup=mk)
                elif r["ftype"] == "photo":
                    bot.send_photo(cid, r["fid"], caption=L("done_cap"), reply_markup=mk)
                else:
                    bot.send_video(cid, r["fid"], caption=L("done_cap"), reply_markup=mk, supports_streaming=True)
                return
            except Exception as ex:
                log.info("resend by file_id failed: %s", ex)
        bot.send_message(cid, L("f_gone"))
        return present_link(cid, uid, r["url"], None)
    if data.startswith("fx:"):
        try:
            _, hid, pg = data.split(":")
            q("DELETE FROM history WHERE id=? AND uid=?", (int(hid), uid), write=True)
            return reply(c, *files_page(uid, int(pg)))
        except Exception:
            return
    if data == "m:top":
        return reply(c, *top_view(uid))
    if data == "st:sn":
        q("UPDATE users SET status_notify=1-status_notify WHERE id=?", (uid,), write=True)
        return reply(c, *settings_view(uid))
    if data == "m:stats":
        return reply(c, stats_text(uid), home_btn(uid))
    if data == "m:hist":
        return reply(c, *history_view(uid))
    if data == "m:fav":
        return reply(c, *fav_view(uid))
    if data == "m:lang":
        return reply(c, L("lang_pick"), kb([[B("🇪🇬 العربية", "lg:ar"), B("🇬🇧 English", "lg:en")],
                                            [B(L("b_home"), "m:home")]]))
    if data.startswith("lg:"):
        q("UPDATE users SET lang=? WHERE id=?", (data[3:] if data[3:] in TX else "ar", uid), write=True)
        return reply(c, t(uid, "lang_set") + "\n\n" + t(uid, "menu_title"), main_menu(uid))
    if data == "st:yt":
        if not is_admin(uid):
            return
        return reply(c, *yt_view(uid))
    if data.startswith("st:yt:"):
        if not is_admin(uid):
            return
        parts = data.split(":")
        act = parts[2] if len(parts) > 2 else ""
        pv = parts[3] if len(parts) > 3 else ""
        if act == "t" and pv in YT_PROVIDERS:
            set_setting("yt_on_" + pv, "0" if yt_on(pv) else "1")
            YT_FAILS.pop(pv, None)
            YT_COOL_UNTIL.pop(pv, None)
        elif act in ("u", "d") and pv in YT_PROVIDERS:
            order = yt_order()
            i = order.index(pv)
            j = i - 1 if act == "u" else i + 1
            if 0 <= j < len(order):
                order[i], order[j] = order[j], order[i]
                set_setting("yt_order", ",".join(order))
        elif act == "r":
            set_setting("yt_order", "")
            for x in YT_PROVIDERS:
                set_setting("yt_on_" + x, "1")
        elif act == "search":
            if not yt_api_ready():
                bot.send_message(cid, L("yt_no_key"))
                return
            return reply(c, *yt_search_start(uid))
        elif act == "api":
            return reply(c, yt_api_note(uid), kb([[B(L("b_set"), "st:yt"), B(L("b_home"), "m:home")]]))
        return reply(c, *yt_view(uid))
    if data.startswith("ys:"):
        if not is_admin(uid):
            return
        try:
            _, tok, idx = data.split(":")
            d = YT_SEARCH.get(tok)
            it = d["items"][int(idx)]
        except Exception:
            return
        if not d or d.get("uid") != uid:
            return
        return present_link(cid, uid, "https://www.youtube.com/watch?v=" + it["id"], None)
    if data == "m:set":
        return reply(c, *settings_view(uid))
    if data == "m:vip":
        return reply(c, *vip_view(uid))
    if data == "m:rate":
        mine = q("SELECT stars FROM ratings WHERE uid=?", (uid,), one=True)
        txt = L("rate_ask") + (("\n(%s)" % ("⭐" * mine["stars"])) if mine else "")
        return reply(c, txt, kb([[B("⭐" * i, "rt:%d" % i) for i in (1, 2, 3)],
                                 [B("⭐" * i, "rt:%d" % i) for i in (4, 5)],
                                 [B(L("b_home"), "m:home")]]))
    if data.startswith("rt:"):
        try:
            st = int(data[3:])
        except ValueError:
            st = 0
        if 1 <= st <= 5:
            q("INSERT INTO ratings(uid,stars,ts) VALUES(?,?,?) ON CONFLICT(uid) DO UPDATE SET stars=excluded.stars, ts=excluded.ts",
              (uid, st, now()), write=True)
            return reply(c, L("rate_thanks") % ("⭐" * st), main_menu(uid))
        return
    if data.startswith("fi:"):
        try:
            _, hid, pg = data.split(":")
            r = q("SELECT * FROM history WHERE id=? AND uid=?", (int(hid), uid), one=True)
        except Exception:
            r, pg = None, "0"
        if not r:
            bot.send_message(cid, L("fi_gone"))
            return
        kd = {"audio": "MP3 🎧", "thumb": "🖼", "photo": "🖼"}.get(r["ftype"] or r["kind"], "🎬")
        return reply(c, L("fi_title") % (e((r["title"] or "-")[:80]), PLAT_NAME.get(r["platform"], r["platform"]), kd,
                     fmt_size(r["size"]) or "-", time.strftime("%Y-%m-%d %H:%M", time.localtime(r["ts"])),
                     e((r["url"] or "-")[:200])),
                     kb([[B("📤", "fl:%d" % r["id"]), B("◀️", "m:fl:%s" % pg)], [B(L("b_home"), "m:home")]]))
    if data == "m:help":
        return reply(c, L("help") % MAX_MB, home_btn(uid))
    if data == "m:about":
        return reply(c, L("about") % MAX_MB, home_btn(uid))
    if data == "st:notif":
        q("UPDATE users SET notify=1-notify WHERE id=?", (uid,), write=True)
        return reply(c, *settings_view(uid))
    if data == "st:qual":
        return reply(c, L("q_pick"), kb([
            [B(L("q_ask"), "qs:ask")], [B(L("q_hd_n"), "qs:hd"), B(L("q_lite_n"), "qs:lite")],
            [B(L("q_best_n"), "qs:best")], [B(L("b_home"), "m:set")]]))
    if data.startswith("qs:"):
        val = data[3:]
        if val == "best" and not is_vip(u):
            bot.send_message(cid, L("q_vip_only"))
            return
        if val in ("ask", "hd", "lite", "best"):
            q("UPDATE users SET quality=? WHERE id=?", (val, uid), write=True)
        return reply(c, *settings_view(uid))
    if data == "st:priv":
        return reply(c, L("priv"), kb([[B(L("b_set"), "m:set")]]))
    if data == "st:terms":
        return reply(c, L("terms"), kb([[B(L("b_set"), "m:set")]]))
    if data == "m:sup":
        MODE.pop(uid, None)
        return reply(c, L("sup_title"), kb([
            [B(L("sup_b_msg"), "sup:msg")], [B(L("sup_b_bug"), "sup:bug")],
            [B(L("sup_b_link"), "sup:link")], [B(L("sup_b_my"), "sup:my")],
            [B(L("b_home"), "m:home")]]))
    if data in ("sup:msg", "sup:bug", "sup:link"):
        MODE[uid] = "sup_" + data[4:]
        return reply(c, L("sup_ask_" + data[4:]), kb([[B(L("b_cancel"), "m:sup"), B(L("b_home"), "m:home")]]))
    if data == "sup:my":
        return reply(c, *sup_my_view(uid))
    if data.startswith("fb:"):
        return feedback_cb(c, uid, data)
    if data == "m:nc":
        return reply(c, *nc_view(uid))
    if data in ("nc:b", "nc:s", "nc:v", "nc:f"):
        col = {"nc:b": "notify", "nc:s": "status_notify", "nc:v": "vip_alerts", "nc:f": "fb_ask"}[data]
        q("UPDATE users SET %s=1-COALESCE(%s,1) WHERE id=?" % (col, col), (uid,), write=True)
        return reply(c, *nc_view(uid))
    if data == "st:del":
        return reply(c, L("cleanup_ask"), kb([[B(L("cleanup_yes"), "dh:yes")], [B(L("cleanup_tmp"), "dh:tmp")],
                                              [B(L("b_cancel"), "m:set"), B(L("b_home"), "m:home")]]))
    if data in ("dh:yes", "dh:tmp"):
        if uid in ACTIVE:
            bot.send_message(cid, L("cleanup_busy"))
            return
        npend = clear_user_temp(uid)
        if data == "dh:tmp":
            return reply(c, L("cleanup_tmp_done") % npend, main_menu(uid))
        nh = q("SELECT COUNT(*) c FROM history WHERE uid=?", (uid,), one=True)["c"]
        q("DELETE FROM history WHERE uid=?", (uid,), write=True)
        return reply(c, L("cleanup_done") % (nh, npend), main_menu(uid))
    if data.startswith("rr:"):
        try:
            _, rkey, rkind = data.split(":")
        except ValueError:
            return
        if rkind not in ("hd", "lite", "best", "audio", "thumb", "pl"):
            return
        pp = PENDING.get(rkey)
        if pp and pp["uid"] == uid:
            return run_download(cid, c.message.message_id, uid, rkey, rkind)
        last = get_user(uid)["last_url"] if get_user(uid) else ""
        if last:
            return present_link(cid, uid, last, None)
        bot.send_message(cid, L("redo_none"))
        return
    if data.startswith("ck:"):
        pp = PENDING.get(data[3:])
        if not pp or pp["uid"] != uid:
            bot.send_message(cid, L("no_link"))
            return
        return show_card(cid, c.message, uid, data[3:])
    if data.startswith("cx:"):
        pp = PENDING.get(data[3:])
        if pp and pp["uid"] == uid:
            CANCELLED.add(data[3:])
            edit_any(cid, c.message.message_id, L("cx_ok"))
        return
    if data.startswith("fv:"):
        hid = int(data[3:] or 0)
        r = q("SELECT fav FROM history WHERE id=? AND uid=?", (hid, uid), one=True)
        if r and r["fav"]:
            bot.send_message(cid, L("fav_exists"))
        elif r:
            q("UPDATE history SET fav=1 WHERE id=?", (hid,), write=True)
            bot.send_message(cid, L("fav_added"))
        return
    if data == "fc":
        q("UPDATE history SET fav=0 WHERE uid=?", (uid,), write=True)
        return reply(c, L("fav_cleared"), home_btn(uid))
    if data.startswith("fr:"):
        r = q("SELECT * FROM history WHERE id=? AND uid=?", (int(data[3:] or 0), uid), one=True)
        if r:
            present_link(cid, uid, r["url"], None)
        return
    if data.startswith("x:"):
        PENDING.pop(data[2:], None)
        try:
            bot.delete_message(cid, c.message.message_id)
        except Exception:
            pass
        return
    if data.startswith("d:"):
        _, kind, key = data.split(":", 2)
        if kind == "best" and not is_vip(u):
            bot.send_message(cid, L("q_vip_only"))
            return
        return run_download(cid, c.message.message_id, uid, key, kind)


# ====================== V5: الدعم الفني + التقييم بعد التحميل ======================
TK_KIND = {"msg": "✉️ رسالة", "bug": "🐞 مشكلة تحميل", "link": "🔗 رابط لا يعمل"}

def tk_status(uid, st):
    return t(uid, "sup_st_" + (st if st in ("open", "answered", "closed") else "open"))

def new_ticket(uid, kind, text, url=""):
    tid = q("INSERT INTO tickets(uid,kind,text,url,status,ts) VALUES(?,?,?,?,'open',?)",
            (uid, kind, (text or "")[:800], (url or "")[:500], now()), write=True)
    u = get_user(uid)
    who = "%s  @%s  <code>%d</code>" % (e((u["name"] if u else "-")[:24]), e((u["username"] if u else "") or "-"), uid)
    txt = "🛟 <b>بلاغ جديد #%s</b>  %s\n👤 %s\n\n%s" % (tid, TK_KIND.get(kind, kind), who, e((text or "")[:600]))
    if url:
        txt += "\n🔗 " + e(url[:300])
    for a in all_admins():
        try:
            bot.send_message(a, txt, reply_markup=kb([[B("🛟 فتح البلاغ", "a:tkv:%s" % tid)]]))
        except Exception:
            pass
    return tid

def tickets_today(uid):
    d0 = int(time.mktime(time.strptime(time.strftime("%Y-%m-%d"), "%Y-%m-%d")))
    return q("SELECT COUNT(*) c FROM tickets WHERE uid=? AND ts>=?", (uid, d0), one=True)["c"]

def support_input(m, uid, md):
    txt = (m.text or "").strip()
    cid = m.chat.id
    if not txt:
        bot.send_message(cid, t(uid, "sup_short"))
        return
    MODE.pop(uid, None)
    home = kb([[B(t(uid, "b_sup"), "m:sup"), B(t(uid, "b_home"), "m:home")]])
    if md.startswith("fbnote:"):
        hid = int(md.split(":")[1] or 0)
        r = q("SELECT id FROM feedback WHERE uid=? AND hid=? ORDER BY id DESC LIMIT 1", (uid, hid), one=True)
        if r:
            q("UPDATE feedback SET note=? WHERE id=?", (txt[:500], r["id"]), write=True)
        else:
            q("INSERT INTO feedback(uid,hid,ok,stars,note,ts) VALUES(?,?,1,0,?,?)", (uid, hid, txt[:500], now()), write=True)
        bot.send_message(cid, t(uid, "fb_note_ok"), reply_markup=home)
        return
    if tickets_today(uid) >= 5:
        bot.send_message(cid, t(uid, "sup_limit"), reply_markup=home)
        return
    kind = md[4:] if md[4:] in ("msg", "bug", "link") else "msg"
    url = ""
    mm = re.search(r"https?://\S+", txt)
    if mm and kind in ("bug", "link"):
        url = mm.group(0)
    tid = new_ticket(uid, kind, txt, url)
    bot.send_message(cid, t(uid, "sup_sent") % tid, reply_markup=home)

def sup_my_view(uid):
    rows = q("SELECT * FROM tickets WHERE uid=? ORDER BY id DESC LIMIT 8", (uid,))
    back = kb([[B(t(uid, "b_sup"), "m:sup"), B(t(uid, "b_home"), "m:home")]])
    if not rows:
        return t(uid, "sup_empty"), back
    out = [t(uid, "sup_my_head")]
    for r in rows:
        line = "<b>#%d</b> %s  %s\n%s" % (r["id"], TK_KIND.get(r["kind"], r["kind"]), tk_status(uid, r["status"]), e(r["text"][:120]))
        if r["reply"]:
            line += "\n💬 " + e(r["reply"][:400])
        out.append(line)
    q("UPDATE tickets SET seen=1 WHERE uid=? AND reply!=''", (uid,), write=True)
    return "\n\n".join(out)[:3900], back

def maybe_ask_feedback(cid, uid, hid):
    """سؤال قصير بعد نجاح التحميل (مرة كل 24 ساعة كحد أقصى، وبيتقفل من مركز الإشعارات)"""
    try:
        if not hid:
            return
        u = get_user(uid)
        if not u or not (u["fb_ask"] if u["fb_ask"] is not None else 1):
            return
        if now() - int(u["fb_ts"] or 0) < 86400:
            return
        q("UPDATE users SET fb_ts=? WHERE id=?", (now(), uid), write=True)
        bot.send_message(cid, t(uid, "fb_ask"), reply_markup=kb([
            [B(t(uid, "fb_yes"), "fb:ok:%d" % hid), B(t(uid, "fb_no"), "fb:no:%d" % hid)],
            [B(t(uid, "fb_off"), "fb:off")]]))
    except Exception:
        log.exception("maybe_ask_feedback")

def feedback_cb(c, uid, data):
    L = lambda k: t(uid, k)
    cid = c.message.chat.id
    parts = data.split(":")
    act = parts[1] if len(parts) > 1 else ""
    hid = int(parts[2]) if len(parts) > 2 and parts[2].isdigit() else 0
    if act == "off":
        q("UPDATE users SET fb_ask=0 WHERE id=?", (uid,), write=True)
        return reply(c, L("fb_off_ok"), home_btn(uid))
    if act == "ok":
        return reply(c, L("fb_stars"), kb([
            [B("⭐" * i, "fb:s:%d:%d" % (hid, i)) for i in (1, 2, 3)],
            [B("⭐" * i, "fb:s:%d:%d" % (hid, i)) for i in (4, 5)]]))
    if act == "s":
        st = int(parts[3]) if len(parts) > 3 and parts[3].isdigit() else 0
        if not 1 <= st <= 5:
            return
        q("INSERT INTO feedback(uid,hid,ok,stars,note,ts) VALUES(?,?,1,?,'',?)", (uid, hid, st, now()), write=True)
        q("INSERT INTO ratings(uid,stars,ts) VALUES(?,?,?) ON CONFLICT(uid) DO UPDATE SET stars=excluded.stars, ts=excluded.ts",
          (uid, st, now()), write=True)
        return reply(c, L("fb_thanks") % ("⭐" * st), kb([[B(L("fb_note_b"), "fb:n:%d" % hid)], [B(L("b_home"), "m:home")]]))
    if act == "n":
        MODE[uid] = "fbnote:%d" % hid
        return reply(c, L("fb_note_ask"), kb([[B(L("b_cancel"), "m:home")]]))
    if act == "no":
        r = q("SELECT url, platform FROM history WHERE id=? AND uid=?", (hid, uid), one=True)
        q("INSERT INTO feedback(uid,hid,ok,stars,note,ts) VALUES(?,?,0,0,'',?)", (uid, hid, now()), write=True)
        if tickets_today(uid) >= 5:
            return reply(c, L("sup_limit"), home_btn(uid))
        tid = new_ticket(uid, "bug", "المستخدم أفاد إن التحميل فشل (%s)" % ((r["platform"] if r else "") or "-"), r["url"] if r else "")
        return reply(c, L("fb_bug") % tid, kb([[B(L("b_sup"), "m:sup"), B(L("b_home"), "m:home")]]))

def admin_tickets_view(page):
    PER = 8
    total = q("SELECT COUNT(*) c FROM tickets", one=True)["c"]
    nopen = q("SELECT COUNT(*) c FROM tickets WHERE status='open'", one=True)["c"]
    pages = max(1, (total + PER - 1) // PER)
    page = min(max(0, page), pages - 1)
    rows = q("SELECT t.*, u.name FROM tickets t LEFT JOIN users u ON u.id=t.uid "
             "ORDER BY (t.status='open') DESC, t.id DESC LIMIT ? OFFSET ?", (PER, page * PER))
    ic = {"open": "🟡", "answered": "🟢", "closed": "⚪"}
    lines = ["🛟 <b>البلاغات</b>  صفحة %d/%d\n🟡 مفتوحة: <b>%d</b>  |  الإجمالي: <b>%d</b>\n" % (page + 1, pages, nopen, total)]
    btns, row = [], []
    for r in rows:
        lines.append("%s <b>#%d</b> %s — %s\n    %s" % (ic.get(r["status"], "🟡"), r["id"], TK_KIND.get(r["kind"], r["kind"]),
                                                     e((r["name"] or "-")[:16]), e(r["text"][:60])))
        row.append(B("#%d" % r["id"], "a:tkv:%d" % r["id"]))
        if len(row) == 4:
            btns.append(row); row = []
    if row:
        btns.append(row)
    nav = []
    if page > 0:
        nav.append(B("⬅️", "a:tk:%d" % (page - 1)))
    if page < pages - 1:
        nav.append(B("➡️", "a:tk:%d" % (page + 1)))
    if nav:
        btns.append(nav)
    btns.append([B("🛠 رجوع", "a:home")])
    if not rows:
        lines.append("مفيش بلاغات.")
    return "\n".join(lines)[:3900], kb(btns)

def admin_ticket_detail(tid):
    r = q("SELECT t.*, u.name, u.username FROM tickets t LEFT JOIN users u ON u.id=t.uid WHERE t.id=?", (tid,), one=True)
    if not r:
        return None, None
    txt = "🛟 <b>بلاغ #%d</b>  %s\n👤 %s  @%s  <code>%d</code>\n📅 %s\nالحالة: %s\n\n%s" % (
        r["id"], TK_KIND.get(r["kind"], r["kind"]), e((r["name"] or "-")[:24]), e(r["username"] or "-"), r["uid"],
        time.strftime("%Y-%m-%d %H:%M", time.localtime(r["ts"])),
        {"open": "🟡 مفتوح", "answered": "🟢 تم الرد", "closed": "⚪ مغلق"}.get(r["status"], r["status"]), e(r["text"]))
    if r["url"]:
        txt += "\n\n🔗 " + e(r["url"])
    if r["reply"]:
        txt += "\n\n💬 <b>ردك:</b> " + e(r["reply"])
    return txt[:3900], kb([[B("✍️ رد", "a:tkr:%d" % tid), B("✅ إغلاق", "a:tkc:%d" % tid)],
                            [B("👤 المستخدم", "a:ui:%d:0" % r["uid"])],
                            [B("🛟 البلاغات", "a:tk:0"), B("🛠 رجوع", "a:home")]])

def feedback_admin_text():
    a = q("SELECT COUNT(*) n, SUM(ok) ok, AVG(CASE WHEN stars>0 THEN stars END) av FROM feedback", one=True)
    n = a["n"] or 0
    ok = a["ok"] or 0
    lines = ["📝 <b>تقييمات ما بعد التحميل</b>\n"]
    if not n:
        lines.append("مفيش ردود لسه.")
    else:
        lines.append("✅ نجح: <b>%d</b>   ❌ فشل: <b>%d</b>   (نسبة النجاح %.0f%%)" % (ok, n - ok, 100.0 * ok / n))
        if a["av"]:
            lines.append("⭐ متوسط تقييم الخدمة: <b>%.2f</b> من 5" % a["av"])
    notes = q("SELECT f.*, u.name FROM feedback f LEFT JOIN users u ON u.id=f.uid WHERE f.note!='' ORDER BY f.id DESC LIMIT 8")
    if notes:
        lines.append("\n✍️ <b>آخر الملاحظات</b>")
        for r in notes:
            lines.append("• %s (<code>%d</code>): %s" % (e((r["name"] or "-")[:16]), r["uid"], e(r["note"][:150])))
    return "\n".join(lines)[:3900]

def vip_stats_text():
    n = now()
    act = q("SELECT COUNT(*) c FROM users WHERE vip_until>?", (n,), one=True)["c"]
    soon = q("SELECT COUNT(*) c FROM users WHERE vip_until>? AND vip_until<=?", (n, n + 86400), one=True)["c"]
    week = q("SELECT COUNT(*) c FROM users WHERE vip_until>? AND vip_until<=?", (n, n + 7 * 86400), one=True)["c"]
    exp = q("SELECT COUNT(*) c FROM users WHERE vip_until>0 AND vip_until<=?", (n,), one=True)["c"]
    d = q("SELECT COUNT(*) c FROM history h JOIN users u ON u.id=h.uid WHERE h.ok=1 AND u.vip_until>0 AND h.ts>=?",
          (n - 7 * 86400,), one=True)["c"]
    top = q("SELECT u.id, u.name, u.vip_until, COUNT(h.id) c FROM users u LEFT JOIN history h ON h.uid=u.id AND h.ok=1 "
            "WHERE u.vip_until>? GROUP BY u.id ORDER BY c DESC LIMIT 8", (n,))
    lines = ["👑 <b>إحصائيات VIP</b>\n", "🟢 أعضاء نشطين: <b>%d</b>" % act, "⏰ هتنتهي خلال 24 ساعة: <b>%d</b>" % soon,
             "📆 هتنتهي خلال 7 أيام: <b>%d</b>" % week, "⚪ منتهية: <b>%d</b>" % exp,
             "📥 تحميلات أعضاء VIP (آخر 7 أيام، حسب السجل المحفوظ): <b>%d</b>" % d]
    if top:
        lines.append("\n🏅 <b>الأكثر استخداماً</b>")
        for r in top:
            lines.append("• %s (<code>%d</code>) — %d تحميل — لحد %s" % (e((r["name"] or "-")[:18]), r["id"], r["c"], fmt_until(r["vip_until"])))
    return "\n".join(lines)[:3900]

# ====================== لوحة المطور ======================
def admin_menu(uid):
    maint = setting("maintenance") == "1"
    abk = setting("auto_backup") == "1"
    return kb([
        [B("📊 إحصائيات مباشرة 🔄", "a:stats"), B("📅 يومي (7 أيام)", "a:daily")],
        [B("📆 أسبوعي / شهري", "a:per"), B("🏆 أكثر المنصات", "a:top")],
        [B("🔎 بحث عن مستخدم", "a:uinfo"), B("🏅 الأكثر نشاطاً", "a:tu")],
        [B("👥 المستخدمين", "a:ul:0"), B("⭐ التقييمات", "a:rt:0")],
        [B("📣 إذاعة", "a:bc"), B("⚙️ الحدود", "a:limits")],
        [B("🚫 حظر", "a:ban"), B("✅ إلغاء حظر", "a:unban")],
        [B("🌐 المنصات", "a:plats"), B(("🔧 الصيانة: شغالة ✅" if maint else "🔧 الصيانة: مقفولة"), "a:maint")],
        [B("👑 إدارة VIP", "a:vip"), B("📢 الإعلانات", "a:ads")],
        [B("🔐 الاشتراك الإجباري", "a:fs"), B("⚡ المهام المتزامنة", "a:workers")],
        [B("📤 تصدير الإحصائيات", "a:export"), B("📜 سجل العمليات", "a:log:0")],
        [B("🧾 سجل الأخطاء", "a:err"), B("🛟 البلاغات", "a:tk:0")],
        [B("📝 تقييمات التحميل", "a:fb")],
        [B("💾 نسخة احتياطية", "a:backup"), B("♻️ استرجاع", "a:restore")],
        [B(("🔁 نسخ تلقائي: شغال ✅" if abk else "🔁 نسخ تلقائي: مقفول"), "a:abk"), B("🆔 رقمي", "a:id")],
        [B("🏠 الرئيسية", "m:home")]])

def user_info_text(r):
    tid = r["id"]
    tot_f = q("SELECT COUNT(*) c FROM history WHERE uid=? AND ok=0", (tid,), one=True)["c"]
    return (
        "🔎 <b>معلومات مستخدم</b>\n\n👤 %s\n🔗 @%s\n🆔 <code>%d</code>\n📅 انضم: %s\n🕒 آخر ظهور: %s\n"
        "📥 تحميلات: %d  (فاشلة: %d)\n📆 النهاردة: %d\n🌐 اللغة: %s\n👑 VIP: %s\n🚫 محظور: %s") % (
        e(r["name"]), e(r["username"] or "-"), tid, time.strftime("%Y-%m-%d", time.localtime(r["joined"])),
        time.strftime("%Y-%m-%d %H:%M", time.localtime(r["last_seen"])), r["total"], tot_f, used_today(r),
        r["lang"], (("%s (باقي %s)" % (fmt_until(r["vip_until"]), fmt_left(r["vip_until"]))) if is_vip(r) else "لا"),
        "نعم" if r["banned"] else "لا")

def apply_vip_secs(admin_uid, tid, secs, label=""):
    """تفعيل/تمديد VIP: vip_until = (أبعد من: الآن / الانتهاء الحالي) + المدة. بيتخزن في SQLite كوقت حقيقي"""
    r = get_user(tid)
    if not r:
        return None
    start = max(now(), r["vip_until"] or 0)
    until_ts = int(start + secs)
    # مدة قصيرة (يوم أو أقل): منبعتش تنبيه "قرب ينتهي" فوراً، تنبيه الانتهاء بس
    notified = 1 if until_ts - now() <= 86400 else 0
    q("UPDATE users SET vip_until=?, vip_notified=? WHERE id=?", (until_ts, notified, tid), write=True)
    until = fmt_until(until_ts)
    log_admin(admin_uid, "vip_add", "%d +%s (%s)" % (tid, label or ("%ds" % secs), until))
    try:
        bot.send_message(tid, "👑 " + ("تم تفعيل عضوية VIP عندك لحد %s 🎉" if lang_of(tid) == "ar"
                                       else "Your VIP membership is active until %s 🎉") % until)
    except Exception:
        pass
    return until

def apply_vip(admin_uid, tid, days):
    return apply_vip_secs(admin_uid, tid, days * 86400, "%dd" % days)

def vip_buttons(tid, pg="0"):
    """أزرار المدد: ساعة / يوم / أسبوع / شهر / 3 شهور / سنة"""
    b_ = [B(name, "a:vs:%d:%s:%s" % (tid, code, pg)) for code, name, _ in VIP_DURATIONS]
    return [b_[:3], b_[3:]]

def user_actions_kb(r, pg):
    tid = r["id"]
    return kb([
        [B("✅ فك الحظر" if r["banned"] else "🚫 حظر", "a:bn:%d:%s" % (tid, pg))],
        *vip_buttons(tid, pg),
        [B("➖ إلغاء VIP", "a:vr:%d:%s" % (tid, pg))],
        [B("◀️ رجوع للقائمة", "a:ul:%s" % pg)], [B("🛠 رجوع", "a:home")]])

USERS_PER_PAGE = 10

def users_page(page):
    total = q("SELECT COUNT(*) c FROM users", one=True)["c"]
    pages = max(1, (total + USERS_PER_PAGE - 1) // USERS_PER_PAGE)
    page = min(max(0, page), pages - 1)
    rows = q("SELECT id,name,username,joined,total,vip_until,banned FROM users ORDER BY joined DESC, id DESC "
             "LIMIT ? OFFSET ?", (USERS_PER_PAGE, page * USERS_PER_PAGE))
    lines = ["👥 <b>المستخدمين</b>  (%d)   صفحة %d/%d\n" % (total, page + 1, pages)]
    btns, row = [], []
    for i, r in enumerate(rows, page * USERS_PER_PAGE + 1):
        uname = ("@" + e(r["username"])) if r["username"] else "—"
        lines.append("<b>%d.</b> %s  %s\n    🆔 <code>%d</code>  📅 %s  📥 %d  👑 %s%s" % (
            i, e((r["name"] or "-")[:22]), uname, r["id"],
            time.strftime("%Y-%m-%d", time.localtime(r["joined"])), r["total"],
            "نعم" if (r["vip_until"] or 0) > now() else "لا", "  🚫" if r["banned"] else ""))
        row.append(B(str(i), "a:ui:%d:%d" % (r["id"], page)))
        if len(row) == 5:
            btns.append(row)
            row = []
    if row:
        btns.append(row)
    if not rows:
        lines.append("مفيش مستخدمين لسه.")
    nav = []
    if page > 0:
        nav.append(B("◀️", "a:ul:%d" % (page - 1)))
    nav.append(B("%d/%d" % (page + 1, pages), "a:ul:%d" % page))
    if page < pages - 1:
        nav.append(B("▶️", "a:ul:%d" % (page + 1)))
    btns.append(nav)
    btns.append([B("🛠 رجوع", "a:home")])
    return "\n".join(lines), kb(btns)

def ratings_page(page):
    agg = q("SELECT COUNT(*) c, AVG(stars) a FROM ratings", one=True)
    total = agg["c"] if agg else 0
    avg = (agg["a"] or 0) if agg else 0
    pages = max(1, (total + USERS_PER_PAGE - 1) // USERS_PER_PAGE)
    page = min(max(0, page), pages - 1)
    dist = {r["stars"]: r["c"] for r in q("SELECT stars, COUNT(*) c FROM ratings GROUP BY stars")}
    rows = q("SELECT r.uid, r.stars, r.ts, u.name, u.username FROM ratings r LEFT JOIN users u ON u.id=r.uid "
             "ORDER BY r.ts DESC LIMIT ? OFFSET ?", (USERS_PER_PAGE, page * USERS_PER_PAGE))
    lines = ["⭐ <b>التقييمات</b>  صفحة %d/%d\n" % (page + 1, pages)]
    if total:
        lines.append("📊 المتوسط: <b>%.2f</b> من 5   |   العدد: <b>%d</b>" % (avg, total))
        lines.append("  ".join("%d⭐ %d" % (i, dist.get(i, 0)) for i in (5, 4, 3, 2, 1)) + "\n")
    else:
        lines.append("مفيش تقييمات لسه.")
    btns, row = [], []
    for i, r in enumerate(rows, page * USERS_PER_PAGE + 1):
        uname = ("@" + e(r["username"])) if r["username"] else "—"
        lines.append("<b>%d.</b> %s  %s\n    🆔 <code>%d</code>  %s  📅 %s" % (
            i, e((r["name"] or "-")[:22]), uname, r["uid"], "⭐" * r["stars"],
            time.strftime("%Y-%m-%d %H:%M", time.localtime(r["ts"]))))
        row.append(B(str(i), "a:ui:%d:%d" % (r["uid"], 0)))
        if len(row) == 5:
            btns.append(row)
            row = []
    if row:
        btns.append(row)
    nav = []
    if page > 0:
        nav.append(B("◀️", "a:rt:%d" % (page - 1)))
    nav.append(B("%d/%d" % (page + 1, pages), "a:rt:%d" % page))
    if page < pages - 1:
        nav.append(B("▶️", "a:rt:%d" % (page + 1)))
    btns.append(nav)
    btns.append([B("🛠 رجوع", "a:home")])
    return "\n".join(lines), kb(btns)

def admin_stats_text():
    tot = q("SELECT COUNT(*) c FROM users", one=True)["c"]
    active = q("SELECT COUNT(*) c FROM users WHERE last_seen>?", (now() - 86400,), one=True)["c"]
    new_today = q("SELECT COUNT(*) c FROM users WHERE joined>?", (now() - 86400,), one=True)["c"]
    dl = q("SELECT COUNT(*) c FROM history WHERE ok=1", one=True)["c"]
    dl_t = q("SELECT COUNT(*) c FROM history WHERE ok=1 AND ts>?", (now() - 86400,), one=True)["c"]
    fails = q("SELECT COUNT(*) c FROM history WHERE ok=0", one=True)["c"]
    vips = q("SELECT COUNT(*) c FROM users WHERE vip_until>?", (now(),), one=True)["c"]
    banned = q("SELECT COUNT(*) c FROM users WHERE banned=1", one=True)["c"]
    lb = int(setting("last_backup") or 0)
    up = now() - START_TS
    new7 = q("SELECT COUNT(*) c FROM users WHERE joined>?", (now() - 7 * 86400,), one=True)["c"]
    fsc = fs_channel()
    live = "\n\n⚡ طابور: %d  |  شغال: %d/%d\n🔐 الاشتراك الإجباري: %s\n🏷 الإصدار: %s" % (
        JOBS.qsize(), RUN[0], max_workers(), fsc or "مقفول", BOT_VERSION)
    return ("🛠 <b>لوحة المطور</b>\n\n👥 المستخدمين: <b>%d</b>  (جدد آخر 24س: %d)\n🆕 جدد آخر 7 أيام: %d\n🟢 النشطون (24س): <b>%d</b>\n"
            "📥 التحميلات الناجحة: <b>%d</b>  (آخر 24س: %d)\n❌ محاولات فاشلة: %d\n👑 VIP: %d   🚫 محظور: %d\n\n"
            "💾 آخر نسخة احتياطية: %s\n⏱ شغال من: %s") % (
        tot, new_today, new7, active, dl, dl_t, fails, vips, banned,
        time.strftime("%d/%m %H:%M", time.localtime(lb)) if lb else "لسه مفيش",
        ("%d ساعة" % (up // 3600)) if up >= 3600 else ("%d دقيقة" % max(1, up // 60))) + live

def fs_diagnose(uid, ch, strict=False):
    """فحص قناة الاشتراك الإجباري: موجودة؟ البوت أدمن فيها؟ وهل أنت مشترك؟"""
    try:
        chat = bot.get_chat(ch)
    except Exception as ex:
        return "❌ مش لاقي القناة %s (%s).\nتأكد من اليوزر، وإن القناة عامة أو إن البوت أدمن فيها." % (e(ch), e(str(ex)[:80]))
    try:
        bm = bot.get_chat_member(chat.id, me_id())
        bot_admin = bm.status in ("administrator", "creator")
    except Exception as ex:
        return "❌ مقدرتش أفحص صلاحيات البوت في القناة (%s)." % e(str(ex)[:80])
    if not bot_admin:
        return "❌ البوت مش أدمن في «%s». ضيفه أدمن في القناة وجرب تاني." % e(chat.title or ch)
    out = "✅ القناة «%s» تمام، والبوت أدمن فيها." % e(chat.title or ch)
    try:
        st = bot.get_chat_member(chat.id, uid).status
        out += "\n👤 حالتك في القناة: %s (المطور مستثنى من الاشتراك الإجباري)" % st
    except Exception:
        pass
    if FS_ERR[0] and not strict:
        out += "\n⚠️ آخر خطأ في فحص المستخدمين: %s" % e(FS_ERR[1])
    return out

def send_export(cid):
    """تصدير الإحصائيات: CSV للمستخدمين + ملخص نصي"""
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["id", "name", "username", "joined", "last_seen", "downloads", "vip_until", "banned", "lang"])
    for r in q("SELECT id,name,username,joined,last_seen,total,vip_until,banned,lang FROM users ORDER BY joined"):
        f = lambda ts: time.strftime("%Y-%m-%d %H:%M", time.localtime(ts)) if ts else ""
        w.writerow([r["id"], r["name"], r["username"], f(r["joined"]), f(r["last_seen"]), r["total"],
                    f(r["vip_until"]), r["banned"], r["lang"]])
    f1 = io.BytesIO(("\ufeff" + buf.getvalue()).encode("utf-8"))
    f1.name = "users_%s.csv" % time.strftime("%Y%m%d")
    bot.send_document(cid, f1, caption="📤 المستخدمين (CSV)")
    plats = q("SELECT platform, COUNT(*) c FROM history WHERE ok=1 GROUP BY platform ORDER BY c DESC")
    txt = re.sub(r"<[^>]+>", "", admin_stats_text()) + "\n\n--- المنصات ---\n" + "\n".join(
        "%s: %d" % (PLAT_NAME.get(r["platform"], r["platform"]), r["c"]) for r in plats)
    f2 = io.BytesIO(txt.encode("utf-8"))
    f2.name = "stats_%s.txt" % time.strftime("%Y%m%d")
    bot.send_document(cid, f2, caption="📤 ملخص الإحصائيات")

def all_admins():
    return set(ADMIN_IDS) | {r["id"] for r in q("SELECT id FROM admins")}

def background():
    """مهام خلفية: إشعارات انتهاء VIP + نسخة احتياطية تلقائية للمطور"""
    last_vip = last_bk = 0
    while True:
        time.sleep(30)
        try:
            n = now()
            if n - last_vip >= 60:
                last_vip = n
                vip_watch()
            if n - last_bk >= 3600:
                last_bk = n
                auto_backup()
        except Exception:
            log.exception("background loop")

def vip_watch():
    n = now()
    for r in q("SELECT id,vip_until,vip_notified FROM users WHERE vip_until>0 AND vip_until<=? AND vip_notified<2 "
               "AND COALESCE(vip_alerts,1)=1", (n,)):
        try:
            bot.send_message(r["id"], t(r["id"], "vip_ended"))
        except Exception:
            pass
        q("UPDATE users SET vip_notified=2 WHERE id=?", (r["id"],), write=True)
    for r in q("SELECT id,vip_until FROM users WHERE vip_until>? AND vip_until<=? AND vip_notified<1 "
               "AND COALESCE(vip_alerts,1)=1", (n, n + 86400)):
        try:
            bot.send_message(r["id"], t(r["id"], "vip_soon") % fmt_until(r["vip_until"]))
        except Exception:
            pass
        q("UPDATE users SET vip_notified=1 WHERE id=?", (r["id"],), write=True)

def auto_backup():
    if setting("auto_backup") != "1":
        return
    if q("SELECT COUNT(*) c FROM users", one=True)["c"] == 0:
        return
    if now() - int(setting("last_auto_backup") or 0) < 86400:
        return
    set_setting("last_auto_backup", now())
    for a in all_admins():
        try:
            send_backup(a)
        except Exception as ex:
            log.info("auto backup to %s failed: %s", a, ex)

def send_backup(cid):
    b = backup_bytes()
    n = q("SELECT COUNT(*) c FROM users", one=True)["c"]
    f = io.BytesIO(b)
    f.name = "elite_backup_%s.json" % time.strftime("%Y%m%d_%H%M")
    bot.send_document(cid, f, caption="💾 نسخة احتياطية كاملة\n👥 مستخدمين: %d\n\n"
                      "احتفظ بالملف. لو الاستضافة مسحت البيانات ابعته هنا تاني (♻️ استرجاع)." % n)

def ask_admin(c, act, prompt):
    ADMIN_STATE[c.from_user.id] = {"act": act}
    reply(c, prompt + "\n\n(ابعت /cancel للإلغاء)", None)

def admin_cb(c, data):
    uid = c.from_user.id
    cid = c.message.chat.id
    if not is_admin(uid):
        if data == "a:home" or data == "a:claim":
            pass
        if not any_admin():
            q("INSERT OR IGNORE INTO admins(id) VALUES(?)", (uid,), write=True)
            bot.send_message(cid, t(uid, "admin_claim") % uid, reply_markup=admin_menu(uid))
        else:
            bot.send_message(cid, t(uid, "only_admin"))
        return
    ADMIN_STATE.pop(uid, None)
    if data in ("a:maint", "a:adclr", "a:bcgo", "a:abk", "a:fsoff", "a:backup", "a:export") or data.startswith("a:pt:"):
        log_admin(uid, data[2:], "")
    if data in ("a:home", "a:stats"):
        return reply(c, admin_stats_text(), admin_menu(uid))
    back = kb([[B("🛠 رجوع", "a:home")]])
    if data == "a:id":
        return reply(c, "🆔 <code>%d</code>" % uid, back)
    if data == "a:abk":
        set_setting("auto_backup", "0" if setting("auto_backup") == "1" else "1")
        return reply(c, admin_stats_text(), admin_menu(uid))
    if data == "a:workers":
        return ask_admin(c, "workers", "⚡ المهام المتزامنة الحالية: %d (من 1 لـ 6).\nابعت الرقم الجديد (3 مناسب للاستضافات الموبايل):" % max_workers())
    if data.startswith("a:log:"):
        try:
            pg = max(0, int(data[6:]))
        except ValueError:
            pg = 0
        per = 12
        total = q("SELECT COUNT(*) c FROM admin_log", one=True)["c"]
        pages = max(1, (total + per - 1) // per)
        pg = min(pg, pages - 1)
        rows = q("SELECT * FROM admin_log ORDER BY id DESC LIMIT ? OFFSET ?", (per, pg * per))
        lines = ["📜 <b>سجل العمليات</b>  صفحة %d/%d\n" % (pg + 1, pages)]
        for r in rows:
            lines.append("%s  <code>%d</code>  <b>%s</b> %s" % (time.strftime("%m/%d %H:%M", time.localtime(r["ts"])),
                         r["admin"], e(r["action"]), e(r["detail"])))
        if not rows:
            lines.append("مفيش عمليات مسجلة لسه.")
        nav = []
        if pg > 0:
            nav.append(B("◀️", "a:log:%d" % (pg - 1)))
        nav.append(B("%d/%d" % (pg + 1, pages), "a:log:%d" % pg))
        if pg < pages - 1:
            nav.append(B("▶️", "a:log:%d" % (pg + 1)))
        return reply(c, "\n".join(lines), kb([nav, [B("🛠 رجوع", "a:home")]]))
    if data == "a:export":
        send_export(cid)
        return
    if data == "a:fs" or data in ("a:fstest", "a:fsoff"):
        ch = fs_channel()
        if data == "a:fsoff":
            set_setting("force_channel", "")
            FS_CACHE.clear()
            ch = ""
        txt = "🔐 <b>الاشتراك الإجباري</b>\n\nالقناة الحالية: %s\n\n" % (e(ch) if ch else "— مقفول (مفيش قناة) —")
        if data == "a:fstest":
            if not ch:
                txt += "❌ مفيش قناة متحددة. اضغط «تغيير القناة» الأول."
            else:
                txt += fs_diagnose(uid, ch)
        else:
            txt += ("المستخدم لازم يشترك في القناة قبل ما يستخدم البوت.\n"
                    "⚠️ لازم البوت يكون <b>أدمن</b> في القناة.")
        return reply(c, txt, kb([[B("✏️ تغيير القناة", "a:fsset"), B("🧪 اختبار", "a:fstest")],
                                 [B("🗑 إلغاء الاشتراك الإجباري", "a:fsoff")], [B("🛠 رجوع", "a:home")]]))
    if data == "a:fsset":
        return ask_admin(c, "fschan", "✏️ ابعت يوزر القناة، مثال: @my_channel\n(لازم تضيف البوت أدمن في القناة الأول). هتتأكد منها قبل ما تتحفظ.")
    if data == "a:daily":
        rows = q("SELECT date(ts,'unixepoch','localtime') d, COUNT(*) c FROM history WHERE ok=1 AND ts>? "
                 "GROUP BY d ORDER BY d DESC", (now() - 7 * 86400,))
        new = {r["d"]: r["c"] for r in q("SELECT date(joined,'unixepoch','localtime') d, COUNT(*) c FROM users "
                                          "WHERE joined>? GROUP BY d", (now() - 7 * 86400,))}
        txt = "📅 <b>آخر 7 أيام</b>\n\n" + ("\n".join("%s  📥 %d  👥 +%d" % (r["d"], r["c"], new.get(r["d"], 0))
                                               for r in rows) or "مفيش بيانات لسه")
        return reply(c, txt, back)
    if data == "a:per":
        def per(days):
            since = now() - days * 86400
            return (q("SELECT COUNT(*) c FROM history WHERE ok=1 AND ts>?", (since,), one=True)["c"],
                    q("SELECT COUNT(*) c FROM users WHERE joined>?", (since,), one=True)["c"],
                    q("SELECT COUNT(*) c FROM users WHERE last_seen>?", (since,), one=True)["c"],
                    q("SELECT COUNT(*) c FROM history WHERE ok=0 AND ts>?", (since,), one=True)["c"])
        lines = ["📆 <b>الإحصائيات حسب الفترة</b>\n"]
        for lab, d in (("اليوم (24س)", 1), ("آخر 7 أيام", 7), ("آخر 30 يوم", 30)):
            dl, nw, ac, fl = per(d)
            lines.append("<b>%s</b>\n📥 تحميلات: %d   ❌ فاشلة: %d\n🆕 جدد: %d   🟢 نشطون: %d\n" % (lab, dl, fl, nw, ac))
        pl = q("SELECT platform, COUNT(*) c FROM history WHERE ok=1 AND ts>? GROUP BY platform ORDER BY c DESC",
               (now() - 30 * 86400,))
        lines.append("🏆 <b>المنصات (30 يوم)</b>\n" + ("\n".join("%s %s: %d" % (PLAT_ICON.get(r["platform"], ""),
                     PLAT_NAME.get(r["platform"], r["platform"]), r["c"]) for r in pl) or "مفيش بيانات لسه"))
        return reply(c, "\n".join(lines), back)
    if data == "a:tu":
        rows = q("SELECT u.id,u.name,u.username,u.total,"
                 "(SELECT COUNT(*) FROM history h WHERE h.uid=u.id AND h.ok=1 AND h.ts>?) w "
                 "FROM users u ORDER BY u.total DESC, u.last_seen DESC LIMIT 10", (now() - 7 * 86400,))
        txt = "🏅 <b>أكثر المستخدمين نشاطاً</b>\n(إجمالي التحميلات | آخر 7 أيام)\n\n" + ("\n".join(
            "%d. %s %s — <b>%d</b> | %d\n    🆔 <code>%d</code>" % (i, e((r["name"] or "-")[:20]),
            ("@" + r["username"]) if r["username"] else "", r["total"], r["w"], r["id"])
            for i, r in enumerate(rows, 1)) or "مفيش بيانات لسه")
        return reply(c, txt, back)
    if data == "a:err":
        try:
            with open(os.path.join(DATA_DIR, "elite_errors.log"), "r", encoding="utf-8", errors="replace") as fh:
                tail = fh.read()[-2500:]
        except Exception:
            tail = ""
        txt = "🧾 <b>آخر الأخطاء المسجلة</b>\n\n" + ("<pre>%s</pre>" % e(tail) if tail.strip() else "مفيش أخطاء مسجلة. 👌")
        return reply(c, txt, back)
    if data == "a:top":
        rows = q("SELECT platform, COUNT(*) c FROM history WHERE ok=1 GROUP BY platform ORDER BY c DESC")
        txt = "🏆 <b>أكثر المنصات</b>\n\n" + ("\n".join("%s %s: %d" % (PLAT_ICON.get(r["platform"], ""),
              PLAT_NAME.get(r["platform"], r["platform"]), r["c"]) for r in rows) or "مفيش بيانات لسه")
        return reply(c, txt, back)
    if data.startswith("a:rt:"):
        try:
            pg = int(data[5:])
        except ValueError:
            pg = 0
        return reply(c, *ratings_page(pg))
    if data.startswith("a:ul:"):
        try:
            pg = int(data[5:])
        except ValueError:
            pg = 0
        return reply(c, *users_page(pg))
    if data.startswith("a:ui:"):
        try:
            _, _, tid, pg = data.split(":")
            r = get_user(int(tid))
        except Exception:
            r, pg = None, "0"
        if not r:
            return reply(c, "❌ المستخدم مش موجود.", kb([[B("◀️ القائمة", "a:ul:0")]]))
        return reply(c, user_info_text(r), user_actions_kb(r, pg))
    if data.startswith(("a:bn:", "a:vd:", "a:vr:", "a:vs:")):
        try:
            parts = data.split(":") + ["0", "0", "0"]
            tid = int(parts[2])
            r = get_user(tid)
            if not r:
                return reply(c, "❌ المستخدم مش موجود.", back)
            if parts[1] == "bn":
                pg = parts[3]
                if is_admin(tid):
                    bot.send_message(cid, "❌ مينفعش تحظر مطور.")
                else:
                    q("UPDATE users SET banned=? WHERE id=?", (0 if r["banned"] else 1, tid), write=True)
                    log_admin(uid, "unban" if r["banned"] else "ban", tid)
            elif parts[1] == "vd":
                apply_vip(uid, tid, int(parts[3]))
                pg = parts[4]
            elif parts[1] == "vs":
                dur = {c: (n, sec) for c, n, sec in VIP_DURATIONS}.get(parts[3])
                if not dur:
                    return
                apply_vip_secs(uid, tid, dur[1], dur[0].split(" ", 1)[-1])
                pg = parts[4]
            else:
                pg = parts[3]
                q("UPDATE users SET vip_until=0 WHERE id=?", (tid,), write=True)
                log_admin(uid, "vip_remove", tid)
            r = get_user(tid)
            return reply(c, user_info_text(r), user_actions_kb(r, pg))
        except Exception:
            log.exception("user action failed")
            return
    if data == "a:uinfo":
        return ask_admin(c, "uinfo", "🔎 ابعت الاسم أو اليوزرنيم أو رقم المستخدم (Telegram ID):")
    if data == "a:bc":
        return ask_admin(c, "bc", "📣 ابعت نص الإذاعة (HTML بسيط مسموح). هتوصل للمستخدمين اللي إشعاراتهم شغالة.")
    if data == "a:ban":
        return ask_admin(c, "ban", "🚫 ابعت رقم المستخدم اللي عايز تحظره:")
    if data == "a:unban":
        return ask_admin(c, "unban", "✅ ابعت رقم المستخدم اللي عايز تفك حظره:")
    if data == "a:limits":
        return ask_admin(c, "limits", "⚙️ الحدود الحالية:\nعادي: %s تحميل/يوم، %s روابط/رسالة\nVIP: %s تحميل/يوم، %s روابط/رسالة\n\n"
                         "ابعت 4 أرقام بالترتيب بمسافة:\nعادي_يومي عادي_روابط VIP_يومي VIP_روابط\nمثال: 10 2 50 5" % (
                             setting("free_daily"), setting("free_links"), setting("vip_daily"), setting("vip_links")))
    if data == "a:maint":
        set_setting("maintenance", "0" if setting("maintenance") == "1" else "1")
        return reply(c, admin_stats_text(), admin_menu(uid))
    if data == "a:plats" or data.startswith("a:pt:"):
        off = [x for x in (setting("off") or "").split(",") if x]
        if data.startswith("a:pt:"):
            p = data[5:]
            if p in PLATFORMS:
                off = [x for x in off if x != p] if p in off else off + [p]
                set_setting("off", ",".join(off))
        rows = [[B(("⛔ " if p in off else "✅ ") + PLAT_NAME[p], "a:pt:" + p)] for p in PLATFORMS]
        rows.append([B("🛠 رجوع", "a:home")])
        return reply(c, "🌐 <b>التحكم في المنصات</b>\n✅ شغالة  /  ⛔ موقوفة\nاضغط عشان تبدّل:", kb(rows))
    if data.startswith("a:tk:"):
        return reply(c, *admin_tickets_view(int(data[5:] or 0)))
    if data.startswith("a:tkv:"):
        txt_, mk_ = admin_ticket_detail(int(data[6:] or 0))
        return reply(c, txt_ or "❌ مفيش بلاغ بالرقم ده.", mk_ or back)
    if data.startswith("a:tkc:"):
        tid_ = int(data[6:] or 0)
        q("UPDATE tickets SET status='closed' WHERE id=?", (tid_,), write=True)
        log_admin(uid, "tk_close", str(tid_))
        txt_, mk_ = admin_ticket_detail(tid_)
        return reply(c, txt_ or "تم.", mk_ or back)
    if data.startswith("a:tkr:"):
        tid_ = int(data[6:] or 0)
        if not q("SELECT id FROM tickets WHERE id=?", (tid_,), one=True):
            return reply(c, "❌ مفيش بلاغ بالرقم ده.", back)
        ask_admin(c, "tkreply", "✍️ اكتب ردك على البلاغ #%d (هيوصل للمستخدم):" % tid_)
        ADMIN_STATE[uid]["tid"] = tid_
        return
    if data == "a:fb":
        return reply(c, feedback_admin_text(), back)
    if data == "a:vst":
        return reply(c, vip_stats_text(), kb([[B("👑 إدارة VIP", "a:vip"), B("🛠 رجوع", "a:home")]]))
    if data == "a:vip":
        return reply(c, "👑 <b>إدارة VIP</b>", kb([
            [B("➕ تفعيل / تمديد", "a:vipadd"), B("➖ إلغاء", "a:viprm")],
            [B("📋 قائمة VIP", "a:viplist"), B("📊 إحصائيات VIP", "a:vst")], [B("🛠 رجوع", "a:home")]]))
    if data == "a:vipadd":
        return ask_admin(c, "vipadd", "➕ ابعت رقم المستخدم وهتختار المدة (ساعة / يوم / أسبوع / شهر / 3 شهور / سنة).\nأو ابعت: رقم_المستخدم عدد_الأيام\nمثال: 123456789 30")
    if data == "a:viprm":
        return ask_admin(c, "viprm", "➖ ابعت رقم المستخدم اللي عايز تلغي VIP بتاعه:")
    if data == "a:viplist":
        rows = q("SELECT * FROM users WHERE vip_until>? ORDER BY vip_until DESC LIMIT 40", (now(),))
        txt = "📋 <b>أعضاء VIP</b>\n\n" + ("\n".join("<code>%d</code> %s  لحد %s" % (
            r["id"], e(r["name"][:20]), fmt_until(r["vip_until"])) for r in rows)
            or "مفيش أعضاء VIP دلوقتي")
        return reply(c, txt, back)
    if data == "a:ads" or data == "a:adclr":
        if data == "a:adclr":
            set_setting("ad", "")
        ad = setting("ad").strip()
        return reply(c, "📢 <b>الإعلانات</b>\nالإعلان الحالي:\n%s\n\nبيظهر بعد كل تحميل لغير الـ VIP." % (e(ad) if ad else "— مفيش —"),
                     kb([[B("✏️ تعديل الإعلان", "a:adset"), B("🗑 مسح", "a:adclr")], [B("🛠 رجوع", "a:home")]]))
    if data == "a:adset":
        return ask_admin(c, "adset", "✏️ ابعت نص الإعلان:")
    if data == "a:backup":
        send_backup(cid)
        return
    if data == "a:restore":
        return reply(c, "♻️ ابعتلي ملف النسخة الاحتياطية (.json) هنا وأنا هرجّع كل حاجة.", back)
    if data == "a:bcgo":
        txt = ADMIN_BC.pop(uid, None)
        if not txt:
            return reply(c, "مفيش إذاعة معلقة.", back)
        threading.Thread(target=do_broadcast, args=(cid, txt), daemon=True).start()
        return reply(c, "📣 بدأت الإذاعة... هبعتلك النتيجة.", back)
    if data == "a:bcno":
        ADMIN_BC.pop(uid, None)
        return reply(c, "اتلغت الإذاعة.", back)

ADMIN_BC = {}

def do_broadcast(cid, txt):
    ok = fail = 0
    for r in q("SELECT id FROM users WHERE banned=0 AND notify=1"):
        try:
            bot.send_message(r["id"], txt)
            ok += 1
        except Exception:
            fail += 1
        time.sleep(0.06)
    try:
        bot.send_message(cid, "📣 خلصت الإذاعة\n✅ وصلت: %d\n❌ فشلت: %d" % (ok, fail))
    except Exception:
        pass

def parse_uid(txt):
    m = re.search(r"\d{5,}", txt or "")
    return int(m.group(0)) if m else None

def admin_input(m):
    """نص من الأدمن وهو في وسط خطوة (إذاعة/حظر/...). True لو اتعالج"""
    uid = m.from_user.id
    st = ADMIN_STATE.get(uid)
    if not st:
        return False
    txt = (m.text or "").strip()
    if txt.lower() in ("/cancel", "/start"):
        ADMIN_STATE.pop(uid, None)
        bot.send_message(m.chat.id, "اتلغت العملية.", reply_markup=admin_menu(uid))
        return txt.lower() == "/cancel"
    ADMIN_STATE.pop(uid, None)
    act = st["act"]
    if act in ("ban", "unban", "limits", "adset", "workers", "fschan", "bc", "viprm"):
        log_admin(uid, act, txt[:80])
    back = admin_menu(uid)
    if act == "tkreply":
        tid_ = st.get("tid", 0)
        r_ = q("SELECT * FROM tickets WHERE id=?", (tid_,), one=True)
        if not r_:
            bot.send_message(m.chat.id, "❌ مفيش بلاغ بالرقم ده.", reply_markup=back)
            return True
        q("UPDATE tickets SET reply=?, reply_ts=?, status='answered', seen=0 WHERE id=?", (txt[:1500], now(), tid_), write=True)
        log_admin(uid, "tk_reply", "#%d" % tid_)
        try:
            bot.send_message(r_["uid"], t(r_["uid"], "sup_reply_notice") % (tid_, e(txt[:1500])),
                             reply_markup=kb([[B(t(r_["uid"], "sup_b_my"), "sup:my")]]))
            msg_ = "✅ الرد وصل للمستخدم (بلاغ #%d)." % tid_
        except Exception:
            msg_ = "⚠️ الرد اتحفظ لكن المستخدم مش مستلم رسايل (ممكن يكون حظر البوت). هيشوفه في بلاغاتي."
        bot.send_message(m.chat.id, msg_, reply_markup=kb([[B("🛟 البلاغات", "a:tk:0"), B("🛠 رجوع", "a:home")]]))
        return True
    if act == "bc":
        ADMIN_BC[uid] = txt
        n = q("SELECT COUNT(*) c FROM users WHERE banned=0 AND notify=1", one=True)["c"]
        bot.send_message(m.chat.id, "📣 معاينة الإذاعة (هتوصل لـ %d مستخدم):\n\n%s" % (n, txt),
                         reply_markup=kb([[B("✅ ابعت", "a:bcgo"), B("❌ إلغاء", "a:bcno")]]))
    elif act == "uinfo" and not parse_uid(txt):
        key_ = "%" + txt.strip().lstrip("@").replace("%", "").replace("_", "") + "%"
        found = q("SELECT * FROM users WHERE name LIKE ? OR username LIKE ? ORDER BY last_seen DESC LIMIT 8", (key_, key_))
        if not found:
            bot.send_message(m.chat.id, "❌ مفيش مستخدم بالاسم ده.", reply_markup=back)
        elif len(found) == 1:
            bot.send_message(m.chat.id, user_info_text(found[0]), reply_markup=user_actions_kb(found[0], "0"))
        else:
            bot.send_message(m.chat.id, "🔎 لقيت %d مستخدمين، اختار:" % len(found), reply_markup=kb(
                [[B("%s  @%s  (%d)" % ((r["name"] or "-")[:18], r["username"] or "-", r["id"]), "a:ui:%d:0" % r["id"])]
                 for r in found] + [[B("🛠 رجوع", "a:home")]]))
    elif act in ("ban", "unban", "uinfo"):
        tid = parse_uid(txt)
        r = get_user(tid) if tid else None
        if not r:
            bot.send_message(m.chat.id, "❌ مفيش مستخدم بالرقم ده في قاعدة البيانات.", reply_markup=back)
        elif act == "uinfo":
            bot.send_message(m.chat.id, user_info_text(r), reply_markup=back)
        elif act == "ban" and is_admin(tid):
            bot.send_message(m.chat.id, "❌ مينفعش تحظر مطور.", reply_markup=back)
        else:
            q("UPDATE users SET banned=? WHERE id=?", (1 if act == "ban" else 0, tid), write=True)
            bot.send_message(m.chat.id, ("🚫 اتحظر " if act == "ban" else "✅ اتفك الحظر عن ") + str(tid), reply_markup=back)
    elif act == "limits":
        nums = re.findall(r"\d+", txt)
        if len(nums) != 4 or any(int(x) < 1 or int(x) > 1000 for x in nums):
            bot.send_message(m.chat.id, "❌ لازم 4 أرقام بين 1 و 1000. مثال: 10 2 50 5", reply_markup=back)
        else:
            for k, v in zip(("free_daily", "free_links", "vip_daily", "vip_links"), nums):
                set_setting(k, int(v))
            bot.send_message(m.chat.id, "✅ اتحفظت الحدود الجديدة.", reply_markup=back)
    elif act == "vipadd":
        nums = re.findall(r"\d+", txt)
        tid = int(nums[0]) if nums and len(nums[0]) >= 5 else None
        r = get_user(tid) if tid else None
        if not r:
            bot.send_message(m.chat.id, "❌ مفيش مستخدم بالرقم ده (لازم يكون استخدم البوت قبل كده).", reply_markup=back)
        elif len(nums) < 2:
            bot.send_message(m.chat.id, "👑 اختار مدة العضوية لـ <code>%d</code>:" % tid, reply_markup=kb(
                vip_buttons(tid, "0") + [[B("🛠 رجوع", "a:home")]]))
        else:
            days = int(nums[1])
            if days < 1 or days > 3650:
                bot.send_message(m.chat.id, "❌ عدد الأيام بين 1 و 3650.", reply_markup=back)
            else:
                until = apply_vip(uid, tid, days)
                bot.send_message(m.chat.id, "👑 اتفعّل VIP لـ %d لحد %s" % (tid, until), reply_markup=back)
    elif act == "viprm":
        tid = parse_uid(txt)
        if tid and get_user(tid):
            q("UPDATE users SET vip_until=0 WHERE id=?", (tid,), write=True)
            bot.send_message(m.chat.id, "➖ اتلغى VIP عن %d" % tid, reply_markup=back)
        else:
            bot.send_message(m.chat.id, "❌ مفيش مستخدم بالرقم ده.", reply_markup=back)
    elif act == "workers":
        nums = re.findall(r"\d+", txt)
        if not nums or not 1 <= int(nums[0]) <= 6:
            bot.send_message(m.chat.id, "❌ ابعت رقم من 1 لـ 6.", reply_markup=back)
        else:
            set_setting("workers", int(nums[0]))
            with COND:
                COND.notify_all()
            bot.send_message(m.chat.id, "✅ المهام المتزامنة: %d" % int(nums[0]), reply_markup=back)
    elif act == "fschan":
        ch = re.sub(r"^https?://t\.me/", "", txt.strip())
        if ch and not ch.startswith(("@", "-100")):
            ch = "@" + ch
        res = fs_diagnose(uid, ch, strict=True)
        if res.startswith("✅"):
            set_setting("force_channel", ch)
            FS_CACHE.clear()
            bot.send_message(m.chat.id, "🔐 اتحفظت قناة الاشتراك الإجباري: %s\n\n%s" % (e(ch), res), reply_markup=back)
        else:
            bot.send_message(m.chat.id, "❌ ماتحفظتش.\n\n%s" % res, reply_markup=back)
    elif act == "adset":
        set_setting("ad", txt[:500])
        bot.send_message(m.chat.id, "✅ اتحفظ الإعلان.", reply_markup=back)
    return True

# ====================== استقبال الرسائل ======================
def convert_upload(m, media, uid, kind):
    """تحويل فيديو المستخدم نفسه: MP3 أو صورة غلاف. (حد تيليجرام للبوت 20MB)"""
    cid = m.chat.id
    u = get_user(uid)
    if used_today(u) >= daily_limit(u):
        bot.send_message(cid, t(uid, "limit") % daily_limit(u))
        return
    if (getattr(media, "file_size", 0) or 0) > 20 * 1024 * 1024:
        bot.send_message(cid, t(uid, "up_big"))
        return
    with LOCK:
        if uid in ACTIVE:
            busy = True
        else:
            busy = False
            ACTIVE.add(uid)
    if busy:
        bot.send_message(cid, t(uid, "busy"))
        return
    wait = bot.send_message(cid, t(uid, "up_work"))
    def job():
        tmp = tempfile.mkdtemp(prefix="ed_")
        try:
            fi = bot.get_file(media.file_id)
            raw = bot.download_file(fi.file_path)
            src = os.path.join(tmp, "in.bin")
            with open(src, "wb") as fh:
                fh.write(raw)
            if kind == "thumb":
                out, typ = video_frame(src, tmp), "photo"
            else:
                out, typ = extract_audio(src, tmp), "audio"
            if not out or os.path.getsize(out) > MAX_BYTES:
                edit_any(cid, wait.message_id, t(uid, "up_fail") if not out else t(uid, "too_big") % MAX_MB)
                return
            title = (getattr(media, "file_name", None) or "ELITE").rsplit(".", 1)[0]
            sent = send_media(cid, out, typ, title, kb([[B("📩 @" + BOT_USERNAME, url=BOT_LINK)]]), t(uid, "done_cap"))
            fid, ft = msg_fid(sent, typ)
            add_history(uid, "direct", "audio" if kind == "audio" else "thumb", title, "upload", ok=True,
                        fid=fid, ftype=ft, size=os.path.getsize(out))
            try:
                bot.delete_message(cid, wait.message_id)
            except Exception:
                pass
        except Exception:
            log.exception("upload convert failed")
            edit_any(cid, wait.message_id, t(uid, "up_fail"))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
            with LOCK:
                ACTIVE.discard(uid)
    submit(0 if is_vip(u) else 1, job)

@bot.message_handler(content_types=["video", "animation"], func=lambda m: m.chat.type == "private")
def on_video(m):
    """الأدمن يبعت فيديو → file_id بتاعه (لفيديو الترحيب)"""
    u = touch_user(m.from_user)
    uid = m.from_user.id
    media = m.video or m.animation
    if not gate(uid, u, m.chat.id):
        return
    if (not is_admin(uid)) or MODE.get(uid) in ("mp3", "thumb"):
        return convert_upload(m, media, uid, "thumb" if MODE.get(uid) == "thumb" else "audio")
    fid = getattr(media, "file_id", "") or ""
    bot.send_message(m.chat.id, "🆔 file_id:\n<code>%s</code>\n\n🎬 ده file_id فيديو: حطه في سطر WELCOME_VIDEO_FALLBACK في الكود (أو WELCOME_VIDEO_ID في الاستضافة لو فيها خانة)." % fid)

@bot.message_handler(content_types=["photo"], func=lambda m: m.chat.type == "private")
def on_photo(m):
    """الأدمن يبعت صورة → file_id بتاعها (لصورة الترحيب WELCOME_PHOTO_FALLBACK)"""
    u = touch_user(m.from_user)
    uid = m.from_user.id
    if not gate(uid, u, m.chat.id) or not is_admin(uid):
        return
    fid = m.photo[-1].file_id
    bot.send_message(m.chat.id, "🆔 file_id:\n<code>%s</code>\n\n🖼 ده file_id صورة: حطه في سطر WELCOME_PHOTO_FALLBACK في الكود (أو WELCOME_PHOTO_ID في الاستضافة لو فيها خانة).\n"
                     "⚠️ ابعت الصورة كـ«صورة» مش كـ«ملف»، وإلا الـ file_id مش هيشتغل." % fid)

@bot.message_handler(content_types=["document"], func=lambda m: m.chat.type == "private")
def on_document(m):
    touch_user(m.from_user)
    uid = m.from_user.id
    doc = m.document
    if doc and (doc.mime_type or "").startswith("video/") and not (is_admin(uid) and MODE.get(uid) not in ("mp3", "thumb")):
        u_ = get_user(uid)
        if gate(uid, u_, m.chat.id):
            convert_upload(m, doc, uid, "thumb" if MODE.get(uid) == "thumb" else "audio")
        return
    if not is_admin(uid):
        return
    if not doc or not (doc.file_name or "").lower().endswith(".json"):
        bot.send_message(m.chat.id, "ابعتلي ملف .json (النسخة الاحتياطية).")
        return
    try:
        fi = bot.get_file(doc.file_id)
        raw = bot.download_file(fi.file_path)
        d = json.loads(raw.decode("utf-8"))
        restore_backup(d)
        log_admin(uid, "restore", "")
        q("INSERT OR IGNORE INTO admins(id) VALUES(?)", (uid,), write=True)
    except Exception:
        log.exception("restore failed")
        bot.send_message(m.chat.id, "الملف ده مش نسخة احتياطية صالحة ❌")
        return
    n = q("SELECT COUNT(*) c FROM users", one=True)["c"]
    h = q("SELECT COUNT(*) c FROM history WHERE ok=1", one=True)["c"]
    bot.send_message(m.chat.id, "✅ تم استرجاع النسخة الاحتياطية\n👥 المستخدمين: %d\n📥 التحميلات: %d" % (n, h),
                     reply_markup=main_menu(uid))

@bot.message_handler(content_types=["text"], func=lambda m: m.chat.type == "private")
def on_text(m):
    u = touch_user(m.from_user)
    uid = m.from_user.id
    if not gate(uid, u, m.chat.id):
        return
    if is_admin(uid) and admin_input(m):
        return
    if (m.text or "").startswith("/"):
        return
    md = MODE.get(uid)
    if md and (md.startswith("sup_") or md.startswith("fbnote:")):
        return support_input(m, uid, md)
    if md == "ytsearch":
        return yt_search_input(m, uid)
    if not rate_ok(uid, 1.5):
        bot.send_message(m.chat.id, t(uid, "slow"))
        return
    handle_links(m, m.text)

# ================================================================
# ===== Vid Kraken API (YouTube + TikTok / Instagram / Facebook) =====
# ================================================================
# Vid Kraken is a paid job API, not a one-shot call:
#   YouTube        -> POST /api/v2/download        then GET /api/v2/download/{jobId}
#   TikTok/IG/FB   -> POST /api/v2/client-download then GET /api/v2/client-download/{jobId}
# The job ends COMPLETED (file URL) or FAILED (errorCode), and only then do we
# fetch the file. Billing is bandwidth per finished file (20 MB minimum), so a
# job is only created when this provider actually runs.
# The key comes from VIDKRAKEN_API_KEY only. Without it nothing here is enabled
# and the bot behaves exactly as it did before.
VK_KEY = VIDKRAKEN_API_KEY
VK_BASE = "https://vidkraken.com/api/v2"
VK_TIMEOUT = 240            # max seconds to wait for one job
VK_POLL_FIRST = 2.0
VK_POLL_MAX = 5.0
VK_COOL = 600               # pause after the API refuses the key or the balance
VK_COOL_UNTIL = [0.0]
VK_FORMATS = {"audio": "audio", "lite": "480", "hd": "720", "best": "1080"}
VK_PLATS = ("tiktok", "instagram", "facebook")
# Video-level failures: no other provider can fix them, so stop the chain.
VK_FINAL = ("AGE_RESTRICTED", "MEMBERS_ONLY", "PAYMENT_REQUIRED", "PRIVATE_VIDEO",
            "VIDEO_NOT_FOUND", "DRM_PROTECTED", "COPYRIGHTED_MUSIC",
            "NO_DOWNLOAD_OPT_OUT", "GEO_RESTRICTED")


def vk_ready():
    return bool(VK_KEY)


def vk_cooling():
    return VK_COOL_UNTIL[0] > time.time()


def vk_cool(reason):
    VK_COOL_UNTIL[0] = time.time() + VK_COOL
    log.warning("vidkraken paused for %ds: %s", VK_COOL, reason)


class VKError(Exception):
    """An answer from the API we have to branch on: code, HTTP status, Retry-After."""

    def __init__(self, code, http, msg="", retry_after=0):
        super().__init__("%s (http %s)" % (code or "NO_CODE", http))
        self.code = code or ""
        self.http = http
        self.msg = msg or ""
        self.retry_after = retry_after


def vk_headers(idem=None):
    head = {"Authorization": "Bearer " + VK_KEY,
            "Accept": "application/json",
            "User-Agent": "EliteDownload/5"}
    if idem:
        head["Idempotency-Key"] = idem
    return head


def vk_retry_after(resp):
    try:
        return max(0, int(resp.headers.get("Retry-After") or 0))
    except Exception:
        return 0


def vk_call(method, path, payload=None, idem=None, timeout=40):
    """One HTTP call. Raises VKError with the documented code. Never logs the key."""
    try:
        r = requests.request(method, VK_BASE + path, json=payload,
                             headers=vk_headers(idem), timeout=timeout)
    except requests.Timeout:
        raise VKError("TIMEOUT", 0, "request timed out")
    except requests.RequestException as ex:
        raise VKError("NETWORK", 0, type(ex).__name__)
    try:
        data = r.json()
    except Exception:
        data = {}
    if not isinstance(data, dict):
        data = {}
    if r.status_code >= 400:
        raise VKError(data.get("code"), r.status_code, data.get("error") or "",
                      vk_retry_after(r))
    return data


def vk_submit(path, payload):
    """POST a job. One Idempotency-Key per submit, reused by every retry of it,
    so a dropped connection can never start (and bill) a second job."""
    idem = secrets.token_hex(16)
    attempt = 0
    while True:
        attempt += 1
        try:
            return vk_call("POST", path, payload, idem=idem)
        except VKError as ex:
            # 409: our own request is still being processed -> same key, wait.
            if ex.code == "IDEMPOTENCY_CONFLICT" or ex.http == 409:
                wait = ex.retry_after or 2
                if attempt >= 3 or wait > 20:
                    raise
                time.sleep(wait)
                continue
            # 429: the pending-jobs cap -> honour Retry-After, never spin.
            if ex.code == "TOO_MANY_PENDING" or ex.http == 429:
                wait = ex.retry_after or 5
                if attempt >= 2 or wait > 15:
                    raise
                time.sleep(wait)
                continue
            # 500/503: their fault, retry the same key with a short backoff.
            if ex.code in ("INTERNAL_ERROR", "UNAVAILABLE") or ex.http in (500, 502, 503, 504):
                if attempt >= 3:
                    raise
                time.sleep(min(2 * attempt, 6))
                continue
            raise


def vk_poll(path, job_id, want):
    """Poll until a terminal status. Polling is free, so this is cheap."""
    end = time.time() + VK_TIMEOUT
    delay = VK_POLL_FIRST
    while time.time() < end:
        try:
            data = vk_call("GET", "%s/%s" % (path, job_id), timeout=30)
        except VKError as ex:
            if ex.code in ("INTERNAL_ERROR", "UNAVAILABLE") or ex.http in (500, 503):
                time.sleep(delay)
                delay = min(delay + 1, VK_POLL_MAX)
                continue
            raise
        status = (data.get("status") or "").upper()
        pr = data.get("progress") or {}
        if isinstance(pr.get("percent"), (int, float)):
            progress(pr["percent"])
        if status in want:
            return data
        time.sleep(delay)
        delay = min(delay + 1, VK_POLL_MAX)
    raise VKError("TIMEOUT", 0, "job did not finish in time")


def vk_fail(ex, plat):
    """Turns a VKError into a Fail the provider chain understands."""
    code, http = ex.code, ex.http
    if code in ("UNAUTHORIZED", "LIMIT_REACHED") or http in (401, 403):
        vk_cool(code or http)          # wrong key or empty balance: stop calling
        return Fail("vidkraken: %s" % (code or http))
    if code == "VIDEO_NOT_FOUND":
        return Fail("vidkraken: video not found", user="vk_video")
    if code == "INVALID_REQUEST":
        log.info("vidkraken %s: invalid request: %s", plat, ex.msg[:120])
        return Fail("vidkraken: invalid request")
    if code == "IDEMPOTENCY_KEY_REUSED":
        return Fail("vidkraken: idempotency key reused")
    return Fail("vidkraken: %s" % (code or ("http %s" % http)))


def vk_job_fail(code, plat):
    """A finished job that failed: branch on errorCode, never on the message."""
    code = (code or "").upper()
    if code in VK_FINAL:
        log.info("vidkraken %s: job failed %s", plat, code)
        return Fail("vidkraken: %s" % code, user="vk_video")
    return Fail("vidkraken: %s" % (code or "failed"))


def vk_ext(actual, kind):
    a = (actual or "").lower()
    if a == "audio-mp3":
        return ".mp3"
    if a.startswith("audio"):
        return ".m4a"
    return ".mp4"


def vk_grab(link, tmp, ext, size=0):
    """Downloads the finished file to tmp, with the bot's usual size guard."""
    if size and int(size) > MAX_BYTES:
        raise Fail("big")
    path = os.path.join(tmp, "vk_%s%s" % (secrets.token_hex(3), ext))
    fetch(link, path)
    if not os.path.exists(path) or os.path.getsize(path) < 1024:
        raise Fail("vidkraken: empty file")
    return path


def vk_pick(links, kind):
    """Chooses one link from client-download downloadLinks. (url, type) or None."""
    good = [x for x in (links or []) if isinstance(x, dict) and x.get("url")]
    if kind == "audio":
        aud = [x for x in good if x.get("type") == "audio"]
        if aud:
            best = max(aud, key=lambda x: int(x.get("audioBitrate") or 0))
            return best["url"], "audio"
        vid = [x for x in good if x.get("type") == "video" and x.get("hasAudio")]
        if vid:
            small = min(vid, key=lambda x: int(x.get("height") or 0))
            return small["url"], "video"
        return None
    vid = [x for x in good if x.get("type") == "video" and x.get("hasAudio")]
    if not vid:
        return None                     # a silent stream is worse than another provider
    fits = [x for x in vid
            if not x.get("sizeBytes") or int(x.get("sizeBytes") or 0) <= MAX_BYTES]
    pool = fits or vid
    return max(pool, key=lambda x: int(x.get("height") or 0))["url"], "video"


def vk_download(url, kind, tmp):
    """YouTube path: submit a job, poll it, fetch the finished file."""
    if not vk_ready():
        raise Fail("vidkraken: no api key")
    if vk_cooling():
        raise Fail("vidkraken: paused")
    fmt = VK_FORMATS.get(kind)
    if not fmt:
        raise Fail("vidkraken: unsupported kind")
    try:
        sub = vk_submit("/download", {"url": yt_canon(url), "format": fmt})
        job_id = sub.get("jobId")
        if not job_id:
            raise VKError("NO_JOB_ID", 200)
        final = vk_poll("/download", job_id, ("COMPLETED", "FAILED"))
    except VKError as ex:
        raise vk_fail(ex, "youtube")
    if (final.get("status") or "").upper() != "COMPLETED":
        raise vk_job_fail(final.get("errorCode"), "youtube")
    link = final.get("downloadUrl")
    if not link:
        raise Fail("vidkraken: no download url")
    path = vk_grab(link, tmp, vk_ext(final.get("actualFormat"), kind),
                   int(final.get("fileSize") or 0))
    log.info("vidkraken youtube: served %s as %s", yt_vid(url) or "?", final.get("actualFormat"))
    return path, ("audio" if kind == "audio" else "video")


def vk_client(url, kind, tmp):
    """TikTok / Instagram / Facebook path (client-download add-on)."""
    if not vk_ready() or vk_cooling():
        raise Fail("vidkraken: off")
    try:
        sub = vk_submit("/client-download", {"url": url})
        job_id = sub.get("jobId")
        if not job_id:
            raise VKError("NO_JOB_ID", 200)
        final = vk_poll("/client-download", job_id, ("SUCCESS", "FAILED"))
    except VKError as ex:
        raise vk_fail(ex, "client")
    if (final.get("status") or "").upper() == "FAILED":
        raise Fail("vidkraken: " + str(final.get("error") or "failed")[:60])
    result = final.get("result") or {}
    picked = vk_pick(result.get("downloadLinks") or [], kind)
    if not picked:
        raise Fail("vidkraken: no usable link")
    link, typ = picked
    path = vk_grab(link, tmp, ".mp4" if typ == "video" else ".m4a")
    log.info("vidkraken %s: served %s", urlparse(url).hostname or "?", typ)
    return path, typ


# نصوص Vid Kraken
TX["ar"]["vk_note"] = ("Vid Kraken بيغطي يوتيوب و TikTok و Instagram و Facebook، "
                       "وبيستهلك من رصيد الـAPI بتاعك.")
TX["en"]["vk_note"] = ("Vid Kraken covers YouTube, TikTok, Instagram and Facebook "
                       "and uses your API balance.")
TX["ar"]["r_vk_video"] = "الفيديو ده مش متاح للتحميل: خاص، أو محذوف، أو محتاج تسجيل دخول."
TX["en"]["r_vk_video"] = "This video cannot be downloaded: private, deleted or sign-in only."


# ================================================================
# ========== إضافة V5: تحميل فيديوهات يوتيوب (YouTube) ==========
# ================================================================
# الترتيب: مواقع صاحب البوت الأول (بالترتيب اللي هو شايفه في الإعدادات)،
# و yt-dlp آخر واحد احتياطي. كل مزوّد بيتفعّل/يتقفل من:
#   الإعدادات > ⬇️ مزوّدو يوتيوب   (التغيير بيتحفظ في قاعدة البيانات فورًا)
# أي مزوّد يفشل (حجب 403 / Cloudflare / مفيش لينكات / ملف كبير) بيتخطّى
# بهدوء والتالي بيشتغل مكانه، والسبب بيتسجل في اللوج وبيوصل للمطور.
from urllib.parse import quote, parse_qs

YT_PROVIDERS = ["vidkraken", "ssyoutube", "vidssave", "turboscribe", "ytdlp"]
YT_DESC = {"vidkraken": "vidkraken.com (API)", "ssyoutube": "ar.ssyoutube.com",
           "vidssave": "vidssave.com", "turboscribe": "turboscribe.ai",
           "ytdlp": "yt-dlp (احتياطي)"}
YT_SITES = {
    "ssyoutube": {"get": "https://ar.ssyoutube.com/watch?v={vid}",
                  "post": "https://savefrom.net/analyze/ajax",
                  "ref": "https://ar.ssyoutube.com/"},
    "vidssave": {"get": "https://vidssave.com/ar/yt?url={enc}",
                 "post": "https://vidssave.com/ar/yt",
                 "ref": "https://vidssave.com/ar/yt"},
    "turboscribe": {"get": "https://turboscribe.ai/ar/downloader/youtube/video?url={enc}",
                    "post": "https://turboscribe.ai/ar/downloader/youtube/video",
                    "ref": "https://turboscribe.ai/ar/downloader/youtube/video"},
}
YT_LAST = {}          # آخر مزوّد نجح لكل رابط (بيظهر في كابشن الملف)
YT_FAILS = {}         # أوقات فشل كل مزوّد
YT_COOL_UNTIL = {}    # مزوّد فشل 3 مرات ورا بعض = تبريد مؤقت
YT_COOL = 300         # ثواني التبريد


def yt_order():
    """ترتيب المزوّدين المحفوظ في قاعدة البيانات"""
    raw = (setting("yt_order") or "").replace(" ", "")
    lst = [x for x in raw.split(",") if x in YT_PROVIDERS]
    if "vidkraken" in YT_PROVIDERS and "vidkraken" not in lst:
        lst.insert(0, "vidkraken")      # Vid Kraken is the primary provider
    for p in YT_PROVIDERS:
        if p not in lst:
            lst.append(p)
    return lst


def yt_on(p):
    if p == "vidkraken" and not vk_ready():
        return False            # بلا مفتاح المزوّد مقفول تمامًا: نفس سلوك البوت القديم
    return (setting("yt_on_" + p) or "1") != "0"


def yt_enabled():
    return [p for p in yt_order() if yt_on(p)]


def yt_cooling(p):
    return YT_COOL_UNTIL.get(p, 0) > time.time()


def yt_mark_fail(p):
    n = time.time()
    lst = [x for x in YT_FAILS.get(p, []) if n - x < 900]
    lst.append(n)
    YT_FAILS[p] = lst[-10:]
    if len(lst) >= 3:
        YT_COOL_UNTIL[p] = n + YT_COOL


def yt_mark_ok(p):
    YT_FAILS.pop(p, None)
    YT_COOL_UNTIL.pop(p, None)


def yt_vid(url):
    """رقم الفيديو من أي شكل لينك يوتيوب"""
    try:
        u = urlparse(url)
        h = (u.hostname or "").lower()
        if h == "youtu.be" or h.endswith(".youtu.be"):
            v = u.path.strip("/").split("/")[0]
            return v if re.match(r"^[A-Za-z0-9_-]{6,}$", v or "") else None
        qs = parse_qs(u.query)
        if qs.get("v"):
            v = qs["v"][0]
            return v if re.match(r"^[A-Za-z0-9_-]{6,}$", v or "") else None
        m = re.search(r"/(?:shorts|embed|live|v|watch)/([A-Za-z0-9_-]{6,})", u.path or "")
        if m:
            return m.group(1)
    except Exception:
        pass
    return None


def yt_canon(url):
    v = yt_vid(url)
    return ("https://www.youtube.com/watch?v=" + v) if v else url


def yt_links_from(text):
    """كل لينكات الميديا المباشرة اللي في صفحة/رد JSON"""
    t_ = (text or "").replace("\\/", "/").replace("\\u0026", "&")
    t_ = t_.replace("&amp;", "&").replace("\\u003d", "=").replace("\\u003f", "?")
    out = []
    for m in re.findall(r"https?://[^\s\"'<>\\]+", t_):
        low = m.lower()
        if ("googlevideo.com" in low or ".mp4" in low or ".m4a" in low or ".webm" in low
                or "mime=video" in low or "mime=audio" in low):
            m = m.rstrip(",;)]")
            if len(m) > 40 and m not in out:
                out.append(m)
    return out


def yt_pick(links, kind):
    """أفضل لينك حسب النوع المطلوب (فيديو / صوت)"""
    def score(link):
        low = link.lower()
        s = 0
        if "googlevideo.com" in low:
            s += 100
        if kind == "audio":
            if ".m4a" in low or "mime=audio" in low or "itag=140" in low:
                s += 60
            if "mime=video" in low or ".mp4" in low:
                s -= 20
        else:
            if "mime=video" in low or ".mp4" in low or "itag=22" in low or "itag=18" in low:
                s += 60
            if "mime=audio" in low or ".m4a" in low or "itag=140" in low:
                s -= 80
        m = re.search(r"[?&](?:clen|content-length|size|filesize)=(\d+)", low)
        if m:
            s += min(30.0, int(m.group(1)) / 5000000.0)
        return s
    if not links:
        return None
    return max(links, key=score)


def yt_blocked(r):
    """هل الرد صفحة حجب/تحقق بدل صفحة تحميل؟ بيرجع سبب أو نص فاضي"""
    if r.status_code in (401, 403, 429, 451, 503):
        return "http %d" % r.status_code
    low = (r.text or "")[:5000].lower()
    if "just a moment" in low or "cf-browser-verification" in low or "attention required" in low:
        return "cloudflare"
    if "captcha" in low and len(r.text or "") < 8000:
        return "captcha"
    if "enable javascript" in low and len(r.text or "") < 4000:
        return "js only"
    return ""


def yt_grab(link, kind, tmp, tag):
    """تنزيل لينك ميديا مباشر (بحد أقصى حجم تليجرام)"""
    ext = ".m4a" if kind == "audio" else ".mp4"
    low = link.lower()
    if ".webm" in low:
        ext = ".webm"
    elif kind == "audio" and ".mp3" in low:
        ext = ".mp3"
    path = os.path.join(tmp, "yt_%s%s" % (tag, ext))
    last = ""
    for attempt in (0, 1):
        u = link
        if attempt == 1:
            # بعض لينكات جوجل بترفض لو فيها range: بنجرب من غيرها
            u2 = re.sub(r"([?&])range=[^&]*", r"\1", link)
            if u2 == link:
                break
            u = u2
        try:
            with requests.get(u, stream=True, timeout=90, headers=UA) as r:
                if r.status_code in (401, 403):
                    last = "http %d" % r.status_code
                    continue
                if r.status_code != 200:
                    raise Fail("http %s" % r.status_code)
                total = int(r.headers.get("Content-Length") or 0)
                if total > MAX_BYTES:
                    raise Fail("big")
                n = 0
                with open(path, "wb") as fh:
                    for c in r.iter_content(262144):
                        n += len(c)
                        if n > MAX_BYTES:
                            raise Fail("big")
                        fh.write(c)
                        if total:
                            progress(n * 100 / total)
                if n < 10240:
                    raise Fail("empty file")
                return path
        except Fail:
            raise
        except Cancelled:
            raise
        except Exception as ex:
            last = str(ex)[:60]
    raise Fail("dl: " + (last or "failed"))


def yt_provider_site(name, url, kind, tmp):
    """مزوّد من المواقع: بنجيب الصفحة، ولو مفيش لينكات بنجرب POST، وبعدين ننزّل"""
    cfg = YT_SITES[name]
    canon = yt_canon(url)
    vid = yt_vid(url) or ""
    if not vid and "{vid}" in (cfg.get("get") or ""):
        raise Fail("no video id")
    links = []
    ref = cfg.get("ref") or ""
    hdr = dict(UA)
    if ref:
        hdr["Referer"] = ref
    try:
        r = requests.get(cfg["get"].format(vid=quote(vid, safe=""), enc=quote(canon, safe="")),
                         headers=hdr, timeout=30, allow_redirects=True)
        bad = yt_blocked(r)
        if bad:
            raise Fail("page " + bad)
        links += yt_links_from(r.text)
    except Fail:
        raise
    except Exception as ex:
        raise Fail("page: %s" % str(ex)[:60])
    if not links:
        try:
            r = requests.post(cfg["post"], data={"url": canon, "ajax": "1", "lang": "ar"},
                              headers=dict(hdr, **{"X-Requested-With": "XMLHttpRequest"}),
                              timeout=35)
            bad = yt_blocked(r)
            if bad:
                raise Fail("analyze " + bad)
            body = r.text or ""
            try:
                j = r.json()
            except Exception:
                j = None
            if isinstance(j, dict):
                if j.get("type") not in (None, "success", "ok"):
                    raise Fail("analyze: %s" % str(j.get("type"))[:40])
                links += yt_links_from(json.dumps(j, ensure_ascii=False))
            links += yt_links_from(body)
        except Fail:
            raise
        except Exception as ex:
            raise Fail("analyze: %s" % str(ex)[:60])
    link = yt_pick(links, kind)
    if not link:
        raise Fail("no links")
    return yt_grab(link, kind, tmp, name[:3]), ("audio" if kind == "audio" else "video")


def yt_provider_ytdlp(url, kind, tmp):
    _tl.proxy = YT_PROXY or None      # البروكسي ليوتيوب بس، باقي المنصات زي ما هي
    try:
        return ytdlp(url, kind, tmp)
    finally:
        _tl.proxy = None


YT_FUNCS = {"vidkraken": vk_download,
            "ssyoutube": lambda u, k, t_: yt_provider_site("ssyoutube", u, k, t_),
            "vidssave": lambda u, k, t_: yt_provider_site("vidssave", u, k, t_),
            "turboscribe": lambda u, k, t_: yt_provider_site("turboscribe", u, k, t_),
            "ytdlp": yt_provider_ytdlp}


def yt_download(url, kind, tmp):
    """يجرّب المزوّدين بالترتيب: مواقع صاحب البوت الأول، و yt-dlp احتياطي أخير"""
    reasons = []
    for p in yt_enabled():
        if yt_cooling(p):
            reasons.append("%s: cooldown" % p)
            continue
        try:
            path, typ = YT_FUNCS[p](url, kind, tmp)
            if not path or not os.path.exists(path) or os.path.getsize(path) < 1024:
                raise Fail("empty file")
            yt_mark_ok(p)
            YT_LAST[url] = YT_DESC.get(p, p)
            log.info("youtube %s: served by %s", url[:60], p)
            return path, typ
        except Cancelled:
            raise
        except Exception as ex:
            if str(ex) == "big":
                raise
            why = re.sub(r"\s+", " ", str(ex))[:70]
            reasons.append("%s: %s" % (p, why))
            yt_mark_fail(p)
            log.info("youtube provider %s failed: %s", p, why)
    raise Fail("youtube failed: " + (" | ".join(reasons) or "no provider enabled"),
               user="yt_all_fail")


def yt_info(url):
    """معلومات الفيديو للكارت: العنوان والغلاف من oEmbed (بيشتغل غالبًا)،
    وبعدها محاولة سريعة من yt-dlp للمدة والأحجام (لو اتحجب بنكمل من غيره)"""
    info = {"title": "", "duration": None, "thumb": "", "height": 0, "sizes": {}, "photo": False, "ok": False}
    vid = yt_vid(url)
    if yt_api_ready() and vid:
        try:
            d = yt_api_video(vid)
            info.update(title=d.get("title") or "", duration=d.get("duration"),
                        thumb=d.get("thumb") or "", ok=bool(d.get("title")))
            if d.get("channel"):
                info["channel"] = d["channel"]
        except Exception as ex:
            log.info("yt api video: %s", str(ex)[:90])
    if not info.get("ok"):
        try:
            r = requests.get("https://www.youtube.com/oembed",
                             params={"url": yt_canon(url), "format": "json"}, headers=UA, timeout=12)
            if r.status_code == 200:
                d = r.json()
                info.update(title=d.get("title") or "", thumb=d.get("thumbnail_url") or "", ok=True)
        except Exception as ex:
            log.info("yt oembed: %s", ex)
    try:
        i, npl = ytinfo(yt_canon(url), timeout=10)
        apply_ytinfo(info, i, npl)
    except Exception as ex:
        log.info("yt info ytdlp: %s", ex)
    if info.get("duration") and "audio" not in info["sizes"]:
        info["sizes"]["audio"] = int(info["duration"] * 128000 / 8)
    return info


def yt_view(uid):
    """شاشة الإعدادات: ترتيب المزوّدين وتشغيل/إيقاف كل واحد"""
    L = lambda k: t(uid, k)
    order = [p for p in yt_order() if p != "vidkraken" or vk_ready()]
    lines = [L("yt_head")]
    for i, p in enumerate(order, 1):
        mark = "✅" if yt_on(p) else "⛔"
        extra = L("yt_cool") if yt_cooling(p) else ""
        lines.append("%d. %s <b>%s</b> — %s%s" % (i, mark, e(YT_DESC.get(p, p)),
                                                  L("yt_st_on") if yt_on(p) else L("yt_st_off"), extra))
    lines.append("\n" + (L("yt_api_on") if yt_api_ready() else L("yt_api_off")))
    lines.append("\n" + L("yt_note"))
    if vk_ready():
        lines.append("\n" + L("vk_note"))
    rows = []
    for p in order:
        rows.append([B(("✅ " if yt_on(p) else "⛔ ") + YT_DESC.get(p, p), "st:yt:t:" + p),
                     B("⬆️", "st:yt:u:" + p), B("⬇️", "st:yt:d:" + p)])
    rows.append([B(L("yt_reset"), "st:yt:r")])
    if yt_api_ready():
        rows.append([B(L("yt_search_b"), "st:yt:search")])
    rows.append([B(L("yt_api_b"), "st:yt:api")])
    rows.append([B(L("b_set"), "m:set"), B(L("b_home"), "m:home")])
    return "\n".join(lines), kb(rows)


TX["ar"].update({
    "yt_set": "⬇️ مزوّدو يوتيوب",
    "yt_head": "⬇️ <b>مزوّدو تحميل يوتيوب</b>\n\nالبوت بيجرّب المزوّدين بالترتيب ده، وأول واحد ينجح هو اللي بيبعت الملف:",
    "yt_note": ("اضغط على اسم المزوّد لتفعيله أو إيقافه، والأسهم ⬆️⬇️ لتغيير الترتيب. "
                "الإعداد بيتحفظ فورًا في قاعدة البيانات ومحتاجش تعديل كود.\n"
                "لو مزوّد فشل 3 مرات ورا بعض بيتوقف 5 دقايق لوحده وبعدها بيرجع تاني."),
    "yt_reset": "🔄 رجّع الترتيب الافتراضي وشغّل الكل",
    "yt_cool": " (متوقف مؤقتًا)",
    "yt_st_on": "مفعّل ✅", "yt_st_off": "مقفول ⛔",
    "yt_src": "المصدر: %s",
    "r_yt_all_fail": ("كل مزوّدين يوتيوب فشلوا دلوقتي: المواقع ممكن تكون حاجبة السيرفر، "
                      "أو يوتيوب رافض التحميل من IP السيرفر."),
    "hint_youtube": ("\n\n💡 لو يوتيوب رافض التحميل من السيرفر، الحل ملف cookies.txt أو بروكسي — كلّم المطور."),
})
TX["en"].update({
    "yt_set": "⬇️ YouTube providers",
    "yt_head": "⬇️ <b>YouTube download providers</b>\n\nThe bot tries these in order and the first one that works sends the file:",
    "yt_note": ("Tap a provider name to enable or disable it, and the arrows ⬆️⬇️ to change the order. "
                "Saved in the database right away, no code editing needed.\n"
                "A provider that fails 3 times in a row pauses itself for 5 minutes, then tries again."),
    "yt_reset": "🔄 Default order, all on",
    "yt_cool": " (paused for now)",
    "yt_st_on": "ON ✅", "yt_st_off": "OFF ⛔",
    "yt_src": "Source: %s",
    "r_yt_all_fail": ("All YouTube providers failed right now: the sites may be blocking the server, "
                      "or YouTube is refusing downloads from the server IP."),
    "hint_youtube": ("\n\n💡 If YouTube refuses downloads from the server, the fix is a cookies.txt file or a proxy — ask the developer."),
})

# ---------- إضافة: YouTube Data API (معلومات وبحث بس — مش تحميل) ----------
# مفتاح اختياري في متغير YOUTUBE_API_KEY. لو مش موجود، البوت شغال زي ما هو بالظبط
# (المعلومات من oEmbed). الـ Data API بترجّع بيانات الفيديو فقط ومفيهاش أي تنزيل.
YT_API_KEY = (os.environ.get("YOUTUBE_API_KEY", "") or os.environ.get("YT_API_KEY", "")).strip()
YT_SEARCH = {}
# بروكسي اختياري لـ yt-dlp (مثال: http://user:pass@host:port). لو فاضي مفيش أي تغيير
YT_PROXY = os.environ.get("YT_PROXY", "").strip()


def yt_api_ready():
    return bool(YT_API_KEY)


def yt_api_url(url):
    """هل اللينك ده حاجة من قائمة الـ API/مكتبات/أدوات جوجل بدل لينك فيديو؟"""
    try:
        u = urlparse(url)
        h = (u.hostname or "").lower()
        p = (u.path or "").lower()
        q = (u.query or "").lower()
        if h.endswith("googleapis.com") and "/youtube/v3" in p:
            return True
        if h == "developers.google.com" and "youtube" in p:
            return True
        if h.endswith("youtube.com") and ("iframe_api" in p or "iframe_api" in q):
            return True
        if h == "studio.youtube.com" or h.endswith(".studio.youtube.com"):
            return True
        if h == "takeout.google.com":
            return True
        if h == "pypi.org" and "/project/" in p:
            return True
    except Exception:
        pass
    return False


def yt_api_note(uid):
    return t(uid, "yt_api_note") + ("" if yt_api_ready() else "\n\n" + t(uid, "yt_api_note_nokey"))


def yt_api_get(path, params):
    """نداء YouTube Data API v3. بيستخدم مكتبة google-api-python-client لو موجودة،
    وإلا نفس النداء بـ REST مباشرة (عشان البوت يشتغل حتى لو المكتبة مش متسطبة)"""
    if not YT_API_KEY:
        raise Fail("no api key")
    p = dict(params)
    p["key"] = YT_API_KEY
    try:
        from googleapiclient.discovery import build as _gbuild
        lib = {k: v for k, v in p.items() if k != "key"}
        yt = _gbuild("youtube", "v3", developerKey=YT_API_KEY, cache_discovery=False)
        api = {"videos": yt.videos, "search": yt.search, "channels": yt.channels}.get(path)
        if api is None:
            raise Fail("bad path")
        return api().list(**lib).execute()
    except ImportError:
        pass
    except Fail:
        raise
    except Exception as ex:
        log.info("yt api lib: %s", str(ex)[:90])
    try:
        r = requests.get("https://www.googleapis.com/youtube/v3/" + path, params=p, timeout=20)
        if r.status_code != 200:
            msg = ""
            try:
                msg = ((r.json().get("error") or {}).get("message") or "")[:90]
            except Exception:
                pass
            raise Fail("api http %s %s" % (r.status_code, msg))
        return r.json()
    except Fail:
        raise
    except Exception as ex:
        raise Fail("api: %s" % str(ex)[:70])


def yt_iso_dur(s):
    """PT1M5S -> 65 ثانية"""
    m = re.match(r"P(?:(\d+)D)?T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", s or "")
    if not m:
        return None
    d, h, mi, se = [int(x or 0) for x in m.groups()]
    return d * 86400 + h * 3600 + mi * 60 + se


def yt_api_videos(ids):
    """معلومات فيديو/فيديوهات بالـ IDs"""
    r = yt_api_get("videos", {"part": "snippet,contentDetails", "id": ",".join(ids)})
    out = []
    for it in (r or {}).get("items") or []:
        sn = it.get("snippet") or {}
        cd = it.get("contentDetails") or {}
        th = sn.get("thumbnails") or {}
        thumb = ((th.get("maxres") or th.get("high") or th.get("medium") or th.get("default") or {}).get("url") or "")
        out.append({"id": it.get("id") or "", "title": sn.get("title") or "",
                    "channel": sn.get("channelTitle") or "", "thumb": thumb,
                    "duration": yt_iso_dur(cd.get("duration") or ""),
                    "published": (sn.get("publishedAt") or "")[:10]})
    return out


def yt_api_video(vid):
    items = yt_api_videos([vid])
    if not items:
        raise Fail("api: no item")
    return items[0]


def yt_api_search(q, n=5):
    r = yt_api_get("search", {"part": "snippet", "q": q, "type": "video", "maxResults": n})
    items, ids = [], []
    for it in (r or {}).get("items") or []:
        vid = ((it.get("id") or {}).get("videoId")) or ""
        if not vid:
            continue
        sn = it.get("snippet") or {}
        th = sn.get("thumbnails") or {}
        items.append({"id": vid, "title": sn.get("title") or "", "channel": sn.get("channelTitle") or "",
                      "thumb": ((th.get("medium") or th.get("default") or {}).get("url") or ""), "duration": None})
        ids.append(vid)
    if ids:
        try:
            full = {x["id"]: x for x in yt_api_videos(ids)}
            for it in items:
                d = full.get(it["id"]) or {}
                it["duration"] = d.get("duration")
                if not it.get("thumb"):
                    it["thumb"] = d.get("thumb") or ""
        except Exception as ex:
            log.info("yt api durations: %s", str(ex)[:80])
    return items


def yt_search_start(uid):
    MODE[uid] = "ytsearch"
    return t(uid, "yt_search_ask"), kb([[B(t(uid, "b_cancel"), "st:yt"), B(t(uid, "b_home"), "m:home")]])


def yt_search_input(m, uid):
    MODE.pop(uid, None)
    cid = m.chat.id
    q = (m.text or "").strip()[:120]
    if not q:
        bot.send_message(cid, t(uid, "yt_search_empty"))
        return
    if not yt_api_ready():
        bot.send_message(cid, t(uid, "yt_no_key"))
        return
    wait = bot.send_message(cid, t(uid, "yt_search_go"))
    try:
        items = yt_api_search(q, 5)
    except Exception as ex:
        log.info("yt search failed: %s", str(ex)[:120])
        try:
            bot.delete_message(cid, wait.message_id)
        except Exception:
            pass
        bot.send_message(cid, t(uid, "yt_search_fail") % e(str(ex)[:90]))
        return
    try:
        bot.delete_message(cid, wait.message_id)
    except Exception:
        pass
    if not items:
        bot.send_message(cid, t(uid, "yt_search_none"))
        return
    n = time.time()
    for k in [k for k, v in YT_SEARCH.items() if n - v["ts"] > 1800]:
        YT_SEARCH.pop(k, None)
    tok = secrets.token_hex(4)
    YT_SEARCH[tok] = {"uid": uid, "items": items, "ts": n}
    lines = [t(uid, "yt_search_head") % e(q)]
    rows = []
    for i, it in enumerate(items, 1):
        lines.append("%d. %s\n   <i>%s · %s</i>" % (i, e((it.get("title") or "")[:80]),
                                                   e((it.get("channel") or "")[:30]),
                                                   fmt_dur(it.get("duration")) or "?"))
        rows.append([B("%d. %s" % (i, (it.get("title") or "-")[:40]), "ys:%s:%d" % (tok, i - 1))])
    rows.append([B(t(uid, "b_home"), "m:home")])
    bot.send_message(cid, "\n".join(lines), reply_markup=kb(rows))


TX["ar"].update({
    "yt_api_b": "ℹ️ Data API بتنزّل فيديو؟",
    "yt_api_on": "🔑 مفتاح Data API: متسجل ✅ (بيستخدم للبحث والمعلومات)",
    "yt_api_off": "🔑 مفتاح Data API: مش متسجل (المعلومات من oEmbed)",
    "yt_search_b": "🔍 بحث يوتيوب",
    "yt_search_ask": "🔍 اكتب كلمة البحث عن فيديو يوتيوب:",
    "yt_search_go": "🔍 ببحث في يوتيوب...",
    "yt_search_head": "🔍 <b>نتايج البحث عن:</b> %s\n\nدوس على النتيجة عشان يفتح كارت التحميل:",
    "yt_search_none": "🔍 مفيش نتايج للبحث ده.",
    "yt_search_fail": "⚠️ البحث فشل: %s",
    "yt_search_empty": "🔍 اكتب كلمة البحث الأول.",
    "yt_no_key": "🔑 البحث محتاج مفتاح YouTube Data API في متغير YOUTUBE_API_KEY في الاستضافة.",
    "yt_api_note": ("ℹ️ <b>دي مش لينكات تحميل</b>\n\n"
                    "YouTube Data API (googleapis.com/youtube/v3) و developers.google.com/youtube/v3 "
                    "و iframe_api و studio.youtube.com و takeout.google.com و مكتبات PyPI زي yt-dlp "
                    "و google-api-python-client: دي حاجات معلومات وتطوير وتصدير بيانات، مش مصادر تنزيل فيديو.\n\n"
                    "• Data API بترجّع معلومات بس: العنوان، المدة، القناة، الصورة، ونتايج البحث. "
                    "مفيش فيها أي مسار بينزّل الفيديو، ومفيش API رسمي من يوتيوب للتنزيل.\n"
                    "• iframe_api = مشغل مدمج في المواقع، studio = استوديو صاحب القناة، takeout = تصدير بيانات حسابك.\n\n"
                    "التنزيل عندنا من المزوّدين اللي انت مختارهم في الإعدادات (ssyoutube / vidssave / turboscribe) "
                    "وبعدهم yt-dlp. الـ Data API بتستخدمها هنا للبحث والمعلومات بس."),
    "yt_api_note_nokey": ("\n\n🔑 لو عايز أشغّل البحث والمعلومات من الـ Data API، حط مفتاح في متغير "
                          "YOUTUBE_API_KEY في الاستضافة (اختياري — البوت شغال من غيره)."),
})
TX["en"].update({
    "yt_api_b": "ℹ️ Does the Data API download?",
    "yt_api_on": "🔑 Data API key: set ✅ (used for search and metadata)",
    "yt_api_off": "🔑 Data API key: not set (metadata comes from oEmbed)",
    "yt_search_b": "🔍 YouTube search",
    "yt_search_ask": "🔍 Type what to search for on YouTube:",
    "yt_search_go": "🔍 Searching YouTube...",
    "yt_search_head": "🔍 <b>Results for:</b> %s\n\nTap a result to open its download card:",
    "yt_search_none": "🔍 No results for that search.",
    "yt_search_fail": "⚠️ Search failed: %s",
    "yt_search_empty": "🔍 Type a search word first.",
    "yt_no_key": "🔑 Search needs a YouTube Data API key in the YOUTUBE_API_KEY variable.",
    "yt_api_note": ("ℹ️ <b>These are not download links</b>\n\n"
                    "YouTube Data API (googleapis.com/youtube/v3), developers.google.com/youtube/v3, "
                    "iframe_api, studio.youtube.com, takeout.google.com and PyPI libraries such as yt-dlp "
                    "and google-api-python-client are metadata, developer and data-export tools, not video download sources.\n\n"
                    "• The Data API returns information only: title, duration, channel, thumbnail and search results. "
                    "It has no path that downloads a video, and YouTube has no official download API.\n"
                    "• iframe_api is an embed player, studio is the creator studio, takeout exports your own data.\n\n"
                    "Downloads here come from the providers you chose in settings (ssyoutube / vidssave / turboscribe) "
                    "and then yt-dlp. The Data API is used here for search and metadata only."),
    "yt_api_note_nokey": ("\n\n🔑 To turn on Data API search and metadata, set a key in the YOUTUBE_API_KEY "
                          "variable on the host (optional — the bot works without it)."),
})

TX["ar"]["c_chan"] = "📺 القناة"
TX["en"]["c_chan"] = "📺 Channel"

# ====================== التشغيل ======================
def startup_notice():
    admins = set(ADMIN_IDS) | {r["id"] for r in q("SELECT id FROM admins")}
    if not admins or q("SELECT COUNT(*) c FROM users", one=True)["c"] > 0:
        return
    txt = ("✅ البوت شغّال.\n\n⚠️ مفيش بيانات محفوظة على السيرفر (بتتمسح مع كل تشغيل).\n"
           "لو عندك نسخة احتياطية ابعتها هنا كملف .json وأنا هرجّع كل حاجة.")
    for a in admins:
        try:
            bot.send_message(a, txt)
        except Exception as ex:
            log.info("startup msg %s: %s", a, ex)

def main():
    db_open()
    sweep_tmp()
    threading.Thread(target=worker, daemon=True).start()
    threading.Thread(target=background, daemon=True).start()
    try:
        bot.set_my_commands([types.BotCommand("start", "القائمة الرئيسية"),
                             types.BotCommand("id", "رقمك في تليجرام"),
                             types.BotCommand("admin", "لوحة المطور")])
    except Exception:
        pass
    startup_notice()
    def _bye(signum, frame):
        log.info("signal %s: sending safety backup and stopping", signum)
        try:
            if q("SELECT COUNT(*) c FROM users", one=True)["c"] > 0:
                for a in all_admins():
                    try:
                        send_backup(a)
                    except Exception:
                        pass
            bot.stop_polling()
        finally:
            os._exit(0)
    for sg in (signal.SIGTERM, signal.SIGINT):
        try:
            signal.signal(sg, _bye)
        except Exception:
            pass
    log.info("ELITE DOWNLOAD V5 %s starting", BOT_VERSION)
    bot.infinity_polling(skip_pending=True, timeout=30, long_polling_timeout=30)

if __name__ == "__main__":
    main()
