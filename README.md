# Internet-do‘kon veb-tizimi (Django + PostgreSQL)

Kurs loyihasi: «Internet-do‘kon faoliyatini tashkil etish va mahsulotlarni boshqarish veb-tizimi».

## Ishga tushirish (Windows)
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations shop
python manage.py migrate
python manage.py seed
python manage.py runserver
```
Sayt: http://127.0.0.1:8000/  ·  Admin panel: http://127.0.0.1:8000/admin/  (admin / admin12345, faqat sinov uchun)

## Testlar
`python manage.py test`

## PostgreSQL
Muhit o‘zgaruvchilarini bering: `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT`.
Berilmasa, SQLite ishlatiladi.

## Imkoniyatlar
- Katalog: qidiruv, turkum, narx oralig‘i, saralash, sahifalash
- Savatcha (sessiya), zaxira tekshiruvi
- Buyurtma: telefon/manzil validatsiyasi, atomar tranzaksiya + qator bloklash (`select_for_update`), zaxira avtomatik kamayadi
- Buyurtma bandida sotilgan narx (`unit_price`) saqlanadi
- Rollar: xaridor (ro‘yxatdan o‘tish, buyurtmalar tarixi) va administrator (Django admin)
- Admin: narx va zaxirani jadvalda tahrirlash, kam/tugagan zaxira filtri, buyurtma holati, bekor qilishda zaxirani qaytarish
