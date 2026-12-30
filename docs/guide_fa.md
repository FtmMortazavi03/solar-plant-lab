# راهنمای فارسی Solar Plant Lab

**Creator: Fatemehsadat Mortazavi**

[صفحه اصلی](../README.md) · [فهرست ۳۲ فصل](../examples/README.md) · [نمودارها و جدول‌ها](gallery/README.md)

## شروع در ویندوز

فایل ZIP را استخراج کنید و پوشه حاوی `pyproject.toml` را در VS Code باز کنید. در PowerShell دستورهای زیر را اجرا کنید. با استفاده مستقیم از پایتون محیط مجازی، نیازی به تغییر تنظیمات اجرای اسکریپت‌ها ندارید.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m solar_plant_lab --list
.\.venv\Scripts\python.exe -m solar_plant_lab --chapter 1
```

آخرین مقدار ستون `cumulative_kWh` در فایل `outputs/ch01_energy_power/results.csv` باید ۳۰۰۰ باشد. نمودار همان تمرین کنار آن ذخیره می‌شود. پس از نصب وابستگی‌ها، مطالعات پیش‌فرض آفلاین اجرا می‌شوند.

## مسیر یادگیری

| فصل‌ها | موضوع |
|---|---|
| ۱ تا ۷ | [مبانی انرژی، خورشید و سلول](../examples/01-07_foundations/README.md) |
| ۸ تا ۱۸ | [تجهیزات، تلفات و عملکرد](../examples/08-18_systems/README.md) |
| ۱۹ تا ۲۳ | [طراحی نیروگاه و PVsyst](../examples/19-23_design/README.md) |
| ۲۴ تا ۲۷ | [پژوهش، پایش و بهره‌برداری](../examples/24-27_operations/README.md) |
| ۲۸ تا ۳۲ | [اقتصاد، ذخیره‌سازی، پیش‌بینی، بهینه‌سازی و پروژه نهایی](../examples/28-32_planning/README.md) |

در بالای راهنمای هر فصل، لینک Source محاسبات همان فصل را باز می‌کند. برای فصل‌هایی که نمونه خروجی دارند، لینک Results هم وجود دارد.

## اجرای پروژه نهایی و آزمون‌ها

```powershell
.\.venv\Scripts\python.exe examples/28-32_planning/32_capstone/benchmark.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m solar_plant_lab --all
```

در پوشه `outputs/ch32_capstone/` ابتدا فایل خلاصه و سپس جدول تلفات و سناریوها را ببینید. [گزارش پروژه](capstone_report.md) مفروضات و بررسی‌های لازم برای یک سایت واقعی را توضیح می‌دهد.

## حدود استفاده

فصل‌های ابتدایی بر اساس موضوع بازسازی شده‌اند. [منشأ کدها](course_map.md) و [محدودیت مدل‌ها](model_limits.md) را پیش از استفاده پژوهشی بررسی کنید. ورودی‌های پیش‌فرض آموزشی هستند. اجرای واقعی PVsyst و اعتبارسنجی میدانی جداگانه انجام می‌شوند. داده‌های خصوصی را در پوشه‌های محلی داده نگه دارید و پیش از انتشار فایل‌های انتخاب‌شده در Git را بازبینی کنید.
