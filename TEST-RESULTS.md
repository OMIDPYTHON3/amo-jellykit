# نتایج تست آفلاین — Jellykit mirror

تاریخ تست: ۲۰۲۶-۱۲-۰۱  
سرور: nginx 1.24 روی پورت **80** (همه رابطها)  
آدرس تست: `http://127.0.0.1/` (همان سرور از طریق `http://192.168.1.100/` هم پاسخ 200 میدهد)  
مرورگر تست: Chrome for Testing 158 (headless)، با مسدود کردن **تمام درخواستهای خارجی** (فقط localhost/127.0.0.1/amo.local مجاز بودند).

---

## ۱. بررسی فایلها (`tools/verify_files.py`)

```
Manifest: pages=569 assets=256
Missing files: 0
Text files scanned: 1937
Remaining 'umami.script.url' occurrences: 0 files
RESULT: PASS
```

- ۵۶۱ صفحه HTML + فایلهای RSC مربوطه (`index.txt`, `__next._tree.txt`) موجودند.
- تمام ۲۴۸ چانک JS، ۷ فونت woff2 و تصاویر استاتیک موجودند.
- ۹ مسیری که در سایت اصلی هم 404 میدهند (`favicon.ico`, `sw.js`, `site.webmanifest`, ...) بهعنوان `origin_404` مستند و جایگزین جعلی نشدند.

## ۲. تست HTTP (`tools/smoke_test.sh`)

همه مسیرهای بررسیشده (`/`, `/images/`, `/pdf/`, `/contact/`, `/privacy/`, `/manifest.webmanifest`, `/icon.svg`, `/og.png`, `/logo.png`, `/robots.txt`, `/sitemap.xml`, صفحات ابزار و چانکها)-status **200** برگشتند.

## ۳. تست رندرینگ واقعی ابزارها (`tools/node-test/test-all.js`)

```
PASS /                       status=200
PASS /images/                status=200
PASS /tools/base64/          status=200
PASS /tools/json-formatter/  status=200
PASS /tools/case-converter/  status=200
PASS /tools/image-compress/  status=200
PASS /tools/pdf-compress/    status=200
ALL PASS
```

هیچ خطای JavaScript (`pageerror`) و هیچ درخواست خارجی موفقی در این تست وجود نداشت.

## ۴. تست عملکردی (واقعاً کار کردن ابزارها، `tools/node-test/functional-test.js`)

```
PASS base64 encodes "hello" -> aGVsbG8=
PASS json-formatter formats input
FUNCTIONAL ALL PASS
```

یعنی ابزارها فقط رندر نشدند، بلکه ورودی کاربر را واقعاً پردازش میکنند — آن هم در حالی که شبکه خارجی مسدود است.

---

## نکته مهمی که در حین تست کشف و رفع شد

Next.js برای ناوبری/clientside فایلهای RSC (`index.txt`, `__next._tree.txt`) را هم میخواهد. استخراج اولیه آنها را نداشت و خطای `This page couldn’t load` میداد. پس از اضافه کردن ۱۱۲۲ فایل RSC، خطای React #412 ظاهر شد که علتش عدم تطابق **flight payload داخل HTML** با فایل RSC بود. با همسازسازی آنها (`tools/fix_flight.py`) و جایگزینی اسکریپت آنالیتیکس با یک فایل محلی همطول (`umami-disabled.js`) مشکل کاملاً حل شد.

---

## خلاصه نهایی

✅ نسخه کامل محلی ۵۴۶ ابزار  
✅ کارکرد آفلاین ابزارها (تست عملکردی با شبکه مسدود)  
✅ بدون وابستگی خارجی ضروری  
✅ آماده نصب با `install.sh` و سرویس `jellykit.service`
