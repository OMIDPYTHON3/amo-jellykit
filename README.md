# 🤖 کلون شده با AI — Jellykit آفلاین

**کافی است فولدر `jellykit-offline` را با یک وب سرور استاتیک باز کنید. تمام.**

```bash
python3 -m http.server 8000 --directory jellykit-offline

php -S 0.0.0.0:8000
# سپس: http://IP-سرور:8000/
```

همین است؛ نیازی به نصب چیز دیگری نیست. تمام ابزارها در مرورگر کار میکنند و بدون اینترنت اجرا میشوند.

## با nginx (اختیاری)

```nginx
server {
    listen 80;
    server_name amo.local;
    root /path/to/jellykit-offline;
    index index.html;
    location / { try_files $uri $uri/index.html =404; }
}
```

فایل [`nginx-jellykit.conf`](nginx-jellykit.conf) آماده است. برای اجرای دائمی هم [`jellykit.service`](jellykit.service) را در `/etc/systemd/system/` کپی و `systemctl enable --now jellykit` کنید.

اگر میخواهید از نام `amo.local` استفاده کنید، کافی است در DNS شبکهتان آن نام را به IP سرور متصل کنید (نیازی به `/etc/hosts` نیست).

## تست

```bash
python3 tools/verify_files.py
node tools/node-test/test-all.js        # با BASE=http://127.0.0.1:8000
```

نتیجه تست آفلاین (با شبکه مسدود) در [`TEST-RESULTS.md`](TEST-RESULTS.md) است.

## نکات

- ۵۴۶ ابزار، ۵۶۱ صفحه و تمام چانکها/فونتها/فایلهای RSC داخل فولدر است.
- تنها وابستگی خارجی سایت اصلی (Umami analytics) حذف شده و جایگزین محلی دارد.
- مسیرهای `/settings/`, `/favorites/`, `/recent/` مطابق `robots.txt` استخراج نشدند.
- جزئیات کامل در [`REPORT-INVESTIGATION.md`](REPORT-INVESTIGATION.md).
