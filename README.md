# 🤖 کلون شده با AI — Jellykit آفلاین برای سرور لینوکسی

آینه کامل و محلی وبسایت عمومی `https://jellykit.site/` برای اجرای بدون اینترنت.

## محتویات

| مسیر | توضیح |
|---|---|
| `jellykit-offline/` | ریشه سایت (561 صفحه + تمام چانکها، فونتها، تصاویر و فایلهای RSC) |
| `nginx-jellykit.conf` | تنظیمات nginx سبک (پورت 80، `server_name amo.local`) |
| `nginx-jellykit-test.conf` | تنظیمات تست (پورت 80، لاگها داخل پوشه `logs/`) |
| `jellykit.service` | واحد systemd برای اجرای دائمی |
| `run.sh` | اسکریپت start/stop/status دستی |
| `tools/` | اسکریپتهای استخراج، localization و تست |
| `REPORT-INVESTIGATION.md` | گزارش بررسی و وابستگیهای خارجی |
| `TEST-RESULTS.md` | نتیجه تست آفلاین واقعی |

## نصب عمومی

1. nginx را نصب کنید:

```bash
sudo apt install -y nginx
```

2. فایلها را کپی کنید:

```bash
sudo mkdir -p /opt/amo/jellykit
sudo cp -a jellykit-offline nginx-jellykit.conf run.sh jellykit.service /opt/amo/jellykit/
sudo cp jellykit.service /etc/systemd/system/jellykit.service
```

3. **DNS** را طوری تنظیم کنید که `amo.local` به IP سرور شما اشاره کند (در DNS/network محلی یا هر سرویس DNS دیگری که استفاده میکنید). یعنی نیازی به دستکاری `/etc/hosts` هر کلاینت نیست.

4. سرویس را فعال کنید:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now jellykit
sudo systemctl status jellykit
```

5. تست:

```bash
curl -I http://amo.local/
```

## اجرای دستی بدون systemd

```bash
BASE_DIR=/opt/amo/jellykit ./run.sh start
BASE_DIR=/opt/amo/jellykit ./run.sh status
BASE_DIR=/opt/amo/jellykit ./run.sh stop
```

## تست محلی

```bash
nginx -p jellykit-offline -c nginx-jellykit-test.conf
python3 tools/verify_files.py
bash tools/smoke_test.sh
node tools/node-test/test-all.js
```

تست با Chrome headless و با مسدود کردن تمام درخواستهای خارجی انجام میشود؛ بنابرین موفقیت آن به معنای کارکرد بدون اینترنت است.

## نکات

- تمام ابزارها در مرورگر اجرا میشوند؛ هیچ API یا سرویس خارجی لازم نیست.
- تنها وابستگی خارجی سایت اصلی (`Umami analytics`) حذف شد؛ هیچ ابزاری به آن وابسته نبود.
- لینکهای حمایت/اسپانسر (buymeacoffee, doomers.ai, context.dev, x.com) دستنخورده باقی ماندهاند و فقط با کلیک کاربر باز میشوند.
- مسیرهای `/settings/`, `/favorites/`, `/recent/` مطابق `robots.txt` استخراج نشدند (وضعیت محلی کاربر).
- ابزار `http-client` مانند سایت اصلی میتواند درخواست شبکه ارسال کند؛ این رفتار اصلی آن ابزار است و تغییری نکرده است.
