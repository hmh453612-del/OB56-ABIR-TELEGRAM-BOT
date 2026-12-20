# OB56 Telegram Admin — Render Web Service

এই প্যাকেজটি Telegram Admin Bot-এর সঙ্গে একটি ছোট HTTP health endpoint চালায়, যাতে Render-এর **Web Service** হিসেবে deploy করা যায়।

## Render settings
- New → Web Service (অথবা Blueprint দিয়ে `render.yaml`)
- Runtime: Python
- Build Command: `pip install -r requirements.txt`
- Start Command: `python bot.py`
- Environment Variables:
  - `BOT_TOKEN`: BotFather token
  - `ADMIN_IDS`: Telegram numeric user ID; একাধিক হলে comma দিয়ে
  - `DATA_FILE`: `data/state.json` (ঐচ্ছিক; default একই)

Render স্বয়ংক্রিয়ভাবে `PORT` দেয়; অ্যাপ `0.0.0.0:$PORT`-এ HTTP server চালায়।
Health check: `/health`

## গুরুত্বপূর্ণ সীমাবদ্ধতা
এই সংস্করণে Telegram Admin Panel, ১–৩০ স্কোয়াড কনফিগারেশন এবং HTTP health endpoint আছে। এটি মূল ZIP-এর Guest Account Generator, গেম সার্ভার লগইন, ম্যাচ চালানো বা Guild Glory পরিবর্তনের ইঞ্জিন সংযুক্ত করে না।

## Free plan note
Free Web Services ঘুমিয়ে যেতে পারে এবং local filesystem স্থায়ী নয়। তাই JSON state restart/redeploy হলে হারাতে পারে। Persistent Disk সাধারণত paid plan-এ পাওয়া যায়। বটের নিরবচ্ছিন্ন কাজ বা স্থায়ী state দরকার হলে উপযুক্ত paid hosting/storage বিবেচনা করুন।
