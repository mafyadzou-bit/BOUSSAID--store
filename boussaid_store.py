# -*- coding: utf-8 -*-
"""
متجر بوسعيد - تطبيق Flask يعمل على Pydroid 3
التشغيل المحلي: python boussaid_store.py
على Render: gunicorn boussaid_store:app
"""

from flask import Flask, render_template_string, request, redirect, url_for, session, flash
from datetime import datetime
import json
import os

app = Flask(__name__)
app.secret_key = "boussaid-boutique-change-this-secret"

ORDERS_FILE = "orders.json"

ALLOWED_NEIGHBORHOODS = [
    "حي 140",
    "حي 400",
    "حي بني وسكت",
    "حي الحطابة",
    "حي ڨراوي أحمد",
]

PRODUCTS = [
    {"id": 1, "name": "فستان أنيق", "category": "فساتين", "price": 4500, "sizes": ["S", "M", "L", "XL"], "colors": ["أسود", "وردي", "أبيض"], "emoji": "👗"},
    {"id": 2, "name": "فستان يومي", "category": "فساتين", "price": 3800, "sizes": ["S", "M", "L"], "colors": ["أزرق", "أسود"], "emoji": "👗"},
    {"id": 3, "name": "طقم نسائي", "category": "ملابس عصرية", "price": 5200, "sizes": ["M", "L", "XL"], "colors": ["بيج", "أسود"], "emoji": "👚"},
    {"id": 4, "name": "قميص نسائي", "category": "ملابس عصرية", "price": 2400, "sizes": ["S", "M", "L", "XL"], "colors": ["أبيض", "وردي"], "emoji": "👚"},
    {"id": 5, "name": "بيجامة منزلية", "category": "ملابس منزلية", "price": 3200, "sizes": ["M", "L", "XL"], "colors": ["وردي", "بنفسجي"], "emoji": "🩷"},
    {"id": 6, "name": "طقم محجبات", "category": "ملابس محجبات", "price": 4900, "sizes": ["M", "L", "XL"], "colors": ["أسود", "زيتي", "بني"], "emoji": "🧕"},
    {"id": 7, "name": "حقيبة نسائية", "category": "حقائب", "price": 3600, "sizes": ["مقاس واحد"], "colors": ["أسود", "بني", "بيج"], "emoji": "👜"},
    {"id": 8, "name": "حذاء نسائي", "category": "أحذية", "price": 4100, "sizes": ["36", "37", "38", "39", "40"], "colors": ["أسود", "أبيض"], "emoji": "👠"},
    {"id": 9, "name": "إكسسوارات", "category": "إكسسوارات", "price": 1200, "sizes": ["مقاس واحد"], "colors": ["ذهبي", "فضي"], "emoji": "💍"},
]

CATEGORIES = ["الكل", "فساتين", "ملابس عصرية", "ملابس منزلية", "ملابس محجبات", "حقائب", "أحذية", "إكسسوارات"]

BASE_STYLE = """
*{box-sizing:border-box}
body{margin:0;background:#fff8fa;color:#392b32;font-family:Arial,Tahoma,sans-serif;direction:rtl}
header{background:linear-gradient(135deg,#7d405d,#c47c9a);color:white;padding:22px 14px;text-align:center}
header h1{margin:0 0 7px;font-size:27px}
header p{margin:0;font-size:14px}
nav{display:flex;gap:8px;justify-content:center;flex-wrap:wrap;background:white;padding:12px;position:sticky;top:0;z-index:5;box-shadow:0 2px 8px #0001}
a,button{cursor:pointer}
nav a,.btn{background:#8c4e6b;color:white;text-decoration:none;border:0;border-radius:22px;padding:10px 15px;font-size:14px}
main{max-width:1000px;margin:auto;padding:16px}
.hero{background:#f6e5ec;border-radius:18px;padding:18px;text-align:center;margin-bottom:18px}
.hero h2{margin:4px 0 8px;color:#80445f}
.filters{display:flex;gap:7px;overflow-x:auto;padding:8px 0 15px}
.filters a{white-space:nowrap;text-decoration:none;background:white;color:#80445f;border:1px solid #e8cbd8;border-radius:18px;padding:8px 12px}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.card{background:white;border:1px solid #f0dce5;border-radius:16px;padding:12px;box-shadow:0 3px 10px #5b253510}
.pic{height:115px;background:#f9edf2;border-radius:12px;display:grid;place-items:center;font-size:58px}
.card h3{margin:10px 0 5px;font-size:16px}
.price{font-weight:bold;color:#984d70;margin:7px 0}
small{color:#786873}
label{display:block;margin:10px 0 5px;font-weight:bold}
input,select,textarea{width:100%;padding:12px;border:1px solid #dec6d1;border-radius:10px;background:white;font-size:16px}
button,.btn{font-family:inherit}
.add{width:100%;margin-top:10px;background:#8c4e6b;color:white;border:0;border-radius:10px;padding:11px;font-size:15px}
.panel{background:white;border:1px solid #efd9e3;border-radius:15px;padding:16px;margin:12px 0}
.row{display:flex;justify-content:space-between;gap:10px;align-items:center;border-bottom:1px solid #f1e4e9;padding:10px 0}
.notice{background:#fff0d9;padding:12px;border-radius:10px;margin:10px 0}
.success{background:#e8f7ec;padding:12px;border-radius:10px;margin:10px 0}
footer{text-align:center;color:#8a7480;padding:25px 10px}
@media(min-width:650px){.grid{grid-template-columns:repeat(3,minmax(0,1fr))}.pic{height:150px}}
"""

LAYOUT = """
<!doctype html><html lang="ar"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{ title }} - بوسعيد</title>
<style>""" + BASE_STYLE + """</style></head><body>
<header><h1>بوسعيد</h1><p>متجر الأناقة والجمال للملابس النسائية</p></header>
<nav><a href="{{ url_for('home') }}">الرئيسية</a><a href="{{ url_for('cart') }}">🛒 السلة ({{ cart_count }})</a></nav>
<main>
{% with messages = get_flashed_messages() %}{% if messages %}{% for m in messages %}<div class="notice">{{m}}</div>{% endfor %}{% endif %}{% endwith %}
{{ content|safe }}
</main><footer>بوسعيد · شكراً لزيارتكم متجرنا 💗</footer></body></html>
"""

def cart_data():
    return session.get("cart", [])

def count_cart():
    return sum(item.get("qty", 0) for item in cart_data())

def total_cart():
    return sum(item.get("price", 0) * item.get("qty", 0) for item in cart_data())

def save_order(order):
    orders = []
    if os.path.exists(ORDERS_FILE):
        try:
            with open(ORDERS_FILE, "r", encoding="utf-8") as f:
                orders = json.load(f)
        except (json.JSONDecodeError, OSError):
            orders = []
    orders.append(order)
    with open(ORDERS_FILE, "w", encoding="utf-8") as f:
        json.dump(orders, f, ensure_ascii=False, indent=2)

@app.route("/")
def home():
    category = request.args.get("category", "الكل")
    shown = PRODUCTS if category == "الكل" else [p for p in PRODUCTS if p["category"] == category]
    content = render_template_string("""
    <section class="hero"><h2>مرحباً بكِ في متجرنا 🌸</h2>
    <p>اكتشفي تشكيلتنا من الأزياء النسائية. اختاري المنتج والمقاس واللون ثم أضيفيه إلى السلة.</p></section>
    <div class="filters">{% for c in categories %}<a href="{{url_for('home',category=c)}}">{{c}}</a>{% endfor %}</div>
    <section class="grid">
    {% for p in products %}
      <article class="card"><div class="pic">{{p.emoji}}</div><h3>{{p.name}}</h3>
      <small>{{p.category}}</small><div class="price">{{"{:,}".format(p.price)}} دج</div>
      <form method="post" action="{{url_for('add_to_cart',product_id=p.id)}}">
        <label>المقاس</label><select name="size">{% for s in p.sizes %}<option>{{s}}</option>{% endfor %}</select>
        <label>اللون</label><select name="color">{% for c in p.colors %}<option>{{c}}</option>{% endfor %}</select>
        <button class="add" type="submit">أضيفي إلى السلة</button>
      </form></article>
    {% endfor %}</section>
    <div class="panel"><b>التوصيل متاح فقط إلى:</b><p>{{ neighborhoods|join(" · ") }}</p></div>
    """, products=shown, categories=CATEGORIES, neighborhoods=ALLOWED_NEIGHBORHOODS)
    return render_template_string(LAYOUT, title="الرئيسية", content=content, cart_count=count_cart())

@app.route("/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    product = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if not product:
        flash("المنتج غير موجود.")
        return redirect(url_for("home"))
    size = request.form.get("size", product["sizes"][0])
    color = request.form.get("color", product["colors"][0])
    cart = cart_data()
    cart.append({"id": product["id"], "name": product["name"], "price": product["price"],
                 "size": size, "color": color, "qty": 1})
    session["cart"] = cart
    flash("تمت إضافة المنتج إلى السلة.")
    return redirect(url_for("home"))

@app.route("/cart")
def cart():
    items = cart_data()
    content = render_template_string("""
    <h2>سلة المشتريات 🛒</h2>
    {% if items %}
      <div class="panel">
      {% for item in items %}
        <div class="row"><div><b>{{item.name}}</b><br><small>المقاس: {{item.size}} · اللون: {{item.color}}</small><br><small>{{"{:,}".format(item.price)}} دج</small></div>
        <form method="post" action="{{url_for('remove_item',index=loop.index0)}}"><button class="btn" type="submit">حذف</button></form></div>
      {% endfor %}
      <h3>المجموع: {{"{:,}".format(total)}} دج</h3>
      </div><a class="btn" href="{{url_for('checkout')}}">متابعة وإتمام الطلب</a>
    {% else %}<div class="panel">السلة فارغة حالياً. <a href="{{url_for('home')}}">تصفحي المنتجات</a></div>{% endif %}
    """, items=items, total=total_cart())
    return render_template_string(LAYOUT, title="السلة", content=content, cart_count=count_cart())

@app.route("/remove/<int:index>", methods=["POST"])
def remove_item(index):
    cart = cart_data()
    if 0 <= index < len(cart):
        cart.pop(index)
        session["cart"] = cart
    return redirect(url_for("cart"))

@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    if not cart_data():
        flash("السلة فارغة.")
        return redirect(url_for("home"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        neighborhood = request.form.get("neighborhood", "")
        address = request.form.get("address", "").strip()
        if not name or not phone or not address:
            flash("يرجى ملء الاسم ورقم الهاتف والعنوان.")
        elif neighborhood not in ALLOWED_NEIGHBORHOODS:
            flash("عذراً، التوصيل متاح فقط في الأحياء المحددة.")
        else:
            order = {
                "order_number": datetime.now().strftime("%Y%m%d%H%M%S"),
                "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "customer": name,
                "phone": phone,
                "neighborhood": neighborhood,
                "address": address,
                "items": cart_data(),
                "total_dzd": total_cart(),
                "status": "جديد"
            }
            save_order(order)
            session["cart"] = []
            content = render_template_string("""
            <div class="success"><h2>تم تسجيل طلبك بنجاح 💗</h2>
            <p>رقم الطلب: <b>{{number}}</b></p><p>شكراً لكِ. سيتواصل المتجر معك لتأكيد الطلب.</p>
            <p>احتفظي برقم الطلب.</p></div><a class="btn" href="{{url_for('home')}}">العودة للمتجر</a>
            """, number=order["order_number"])
            return render_template_string(LAYOUT, title="تم الطلب", content=content, cart_count=0)
        return redirect(url_for("checkout"))
    content = render_template_string("""
    <h2>إتمام الطلب</h2><div class="panel"><b>المجموع: {{"{:,}".format(total)}} دج</b></div>
    <div class="notice">التوصيل حصرياً إلى الأحياء الخمسة الظاهرة في القائمة.</div>
    <form class="panel" method="post">
      <label>الاسم الكامل</label><input name="name" required>
      <label>رقم الهاتف</label><input name="phone" type="tel" required>
      <label>الحي</label><select name="neighborhood" required><option value="">اختاري الحي</option>{% for n in neighborhoods %}<option>{{n}}</option>{% endfor %}</select>
      <label>العنوان بالتفصيل</label><textarea name="address" rows="3" required></textarea>
      <button class="add" type="submit">تأكيد الطلب</button>
    </form>
    """, total=total_cart(), neighborhoods=ALLOWED_NEIGHBORHOODS)
    return render_template_string(LAYOUT, title="إتمام الطلب", content=content, cart_count=count_cart())

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print("متجر بوسعيد يعمل الآن")
    app.run(host="0.0.0.0", port=port, debug=False)
