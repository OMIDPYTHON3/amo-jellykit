# 🤖 با کمک هوش مصنوعی (AI) کلون و برای اجرای آفلاین آماده شد — Jellykit offline (Raspberry Pi / Ubuntu 24.04 ARM64)

آینه کامل و محلی وبسایت عمومی `https://jellykit.site/` برای اجرای بدون اینترنت.

## محتویات

| مسیر | توضیح |
|---|---|
| `jellykit-offline/` | ریشه سایت (561 صفحه + تمام چانکها، فونتها و تصاویر) |
| `nginx-jellykit.conf` | تنظیمات nginx سبک (پورت 80، `server_name amo.local`) |
| `nginx-jellykit-test.conf` | تنظیمات تست روی پورت 8080 |
| `jellykit.service` | واحد systemd برای اجرای دائمی |
| `run.sh` | اسکریپت start/stop/status محلی |
| `install.sh` | نصب نهایی در `/opt/amo/jellykit/` + hosts + systemd |
| `tools/` | اسکریپتهای استخراج، localization و تست |
| `REPORT-INVESTIGATION.md` | گزارش بررسی و وابستگیهای خارجی |
| `TEST-RESULTS.md` | نتیجه تست آفلاین واقعی |

## نصب نهایی (روی Raspberry Pi)

```bash
sudo bash /root/opencode/pro3/install.sh
```

سپس:

```bash
curl -I http://amo.local/
systemctl status jellykit
```

`install.sh` موارد زیر را انجام میدهد:

1. کپی `jellykit-offline/` به `/opt/amo/jellykit/`
2. اضافه کردن `127.0.0.1 amo.local` به `/etc/hosts` (در صورت نبود)
3. نصب و فعالسازی `jellykit.service`

## اجرای دستی بدون systemd

```bash
BASE_DIR=/opt/amo/jellykit ./run.sh start
BASE_DIR=/opt/amo/jellykit ./run.sh status
BASE_DIR=/opt/amo/jellykit ./run.sh stop
```

## تست محلی (پیش از نصب)

```bash
nginx -p /root/opencode/pro3/jellykit-offline \
      -c /root/opencode/pro3/nginx-jellykit-test.conf
bash tools/verify_files.py
bash tools/smoke_test.sh
```

تست با Firefox headless انجام میشود در حالی که تمام درخواستهای خارجی به یک پروکسی مرده هدایت میشوند؛ بنابرین موفقیت تست به معنای کارکرد بدون اینترنت است.

## نکات

- تمام ابزارها در مرورگر اجرا میشوند؛ هیچ API یا سرویس خارجی لازم نیست.
- تنها وابستگی خارجی سایت اصلی (`Umami analytics`) حذف شد؛ هیچ ابزاری به آن وابسته نبود.
- لینکهای حمایت/اسپانسر (buymeacoffee, doomers.ai, context.dev, x.com) دستنخورده باقی ماندهاند و فقط با کلیک کاربر باز میشوند.
- مسیرهای `/settings/`, `/favorites/`, `/recent/` مطابق `robots.txt` استخراج نشدند (وضعیت محلی کاربر).
- ابزار `http-client` مانند سایت اصلی میتواند درخواست شبکه ارسال کند؛ این رفتار اصلی آن ابزار است و تغییری نکرده است.
