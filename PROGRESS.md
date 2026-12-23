# PROGRESS

## وضعیت کلی
- مرحله‌ی فعلی: ۰ (راه‌اندازی، بدون کدنویسی)
- مرحله‌های تمام‌شده: —

## مرحله ۰ — راه‌اندازی
- [x] سؤال‌های سطح Python و سیستم‌عامل (Terminal/PowerShell: راحت؛ Git: نصب و وصل به پروژه؛ Python: آشنا با dict/list/venv/pytest؛ Windows 11)
- [x] نصب `uv` (نصب بود: نسخه 0.13.13؛ Git for Windows هم نصب است)
- [x] `uv run python data/download.py` (26278 ایمیل در `data/emails/emails.jsonl` باز شد)
- [x] `uv run pytest -q` — تست‌ها با `NotImplementedError` قرمز شدن (طبیعی)
- [x] نقشه‌ی پروژه: `cs329z_hw1/adapters.py`، `tests/`، `data/`، پوشه‌های خالی `pipelines/` و `agent/`
- [x] مفهوم workflow vs agent (بخش ۱.۷): جواب داد `priority` یک workflow است چون مسیر در کد ثابت است و مدل فقط یک بار جواب می‌دهد

## مرحله ۱ — priority (انجام شد؛ تست‌های deterministic)
- **ساختیم:** `cs329z_hw1/pipelines/priority.py` شامل `SYSTEM_PROMPT`، `classify_priority(email, lm)` (یک فراخوانی `lm` با پیام system شامل rubric و فرمت جواب + پیام user از فیلدهای ایمیل با `.get`) و `parse_priority_reply(reply)`. در `adapters.py` تابع `run_priority` به این دو وصل شد.
- **تست:** `uv run pytest tests/test_priority.py` → 25 passed, 1 deselected (live).
- **یاد گرفتم:** ساخت prompt از rubric؛ `ScriptedLM` مثل mock جواب ثابت می‌دهد؛ parse باید اول خط صریح `Category:` را بخواند و بعد fallback با regex کلمه‌ی کامل روی کل متن (`\b(urgent|normal|ignore)\b`) بزند؛ برای جواب خالی/multiple → `unknown` و reason غیرخالی fallback.
- **ضعف/نکته:** توضیح «سه جای محافظت‌شده» اول ناقص بود؛ تست live (دقت ۸۵٪) هنوز اجرا نشده و اجازه‌ی کلید می‌خواهد.

## یادگیری و ضعف‌ها
- regex و `re.MULTILINE` را تمرین کردیم؛ باید بیشتر تمرین کنم.
- تست live هنوز اجرا نشده.
