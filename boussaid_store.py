# -*- coding: utf-8 -*-
import os, json, uuid
from flask import Flask, request, redirect, url_for, session, render_template_string, flash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "boussaid-demo-secret-change-me")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "Yasou796501")
DATA_FILE = "products.json"
UPLOAD_FOLDER = os.path.join("static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
ALLOWED = {"png", "jpg", "jpeg", "webp"}

DEFAULT_PRODUCTS = [
    {"id":"1","name":"فستان أنيق","category":"فساتين","price":4500,"image":"","sizes":"S,M,L","colors":"أسود، أبيض"},
    {"id":"2","name":"فستان يومي","category":"فساتين","price":3800,"image":"","sizes":"S,M,L","colors":"وردي، أزرق"},
    {"id":"3","name":"طقم نسائي","category":"ملابس عصرية","price":5200,"image":"","sizes":"S,M,L","colors":"أسود، بيج"},
    {"id":"4","name":"قميص نسائي","category":"ملابس عصرية","price":2400,"image":"","sizes":"S,M,L","colors":"أبيض، أسود"},
    {"id":"5","name":"بيجامة منزلية","category":"ملابس منزلية","price":3200,"image":"","sizes":"S,M,L","colors":"وردي، بنفسجي"},
    {"id":"6","name":"طقم محجبات","category":"ملابس محجبات","price":4900,"image":"","sizes":"S,M,L","colors":"أسود، بني"},
    {"id":"7","name":"حقيبة نسائية","category":"حقائب","price":3600,"image":"","sizes":"واحد","colors":"أسود، بني"},
    {"id":"8","name":"حذاء نسائي","category":"أحذية","price":4100,"image":"","sizes":"36,37,38,39,40","colors":"أسود، أبيض"},
    {"id":"9","name":"إكسسوارات","category":"إكسسوارات","price":1200,"image":"","sizes":"واحد","colors":"ذهبي، فضي"},
]

def load_products():
    if not os.path.exists(DATA_FILE):
        save_products(DEFAULT_PRODUCTS)
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return DEFAULT_PRODUCTS.copy()

def save_products(products):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(products, f, ensure_ascii=False, indent=2)

def admin_required():
    return session.get("admin") is True

BASE = """
<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>متجر بوسعيد</title>
<style>
body{font-family:Arial,sans-serif;background:#f7f3f5;margin:0;color:#29212a}
header{background:#70264d;color:white;padding:18px;text-align:center}
nav{padding:12px;text-align:center;background:#fff}
a,button{background:#70264d;color:white;padding:10px 14px;border:0;border-radius:8px;text-decoration:none;display:inline-block;margin:4px;cursor:pointer}
main{max-width:1000px;margin:20px auto;padding:12px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px}
.card,.panel{background:white;padding:14px;border-radius:12px;box-shadow:0 2px 8px #0001}
.card img{width:100%;height:190px;object-fit:cover;border-radius:8px}
input,select,textarea{box-sizing:border-box;width:100%;padding:11px;margin:7px 0;border:1px solid #ccc;border-radius:7px}
label{display:block;margin-top:8px} .price{font-weight:bold;color:#70264d}
small{color:#666}.danger{background:#a32135}.notice{background:#fff3cd;padding:10px;border-radius:8px}
</style></head><body><header><h1>متجر بوسعيد</h1><p>أهلاً بكم في متجرنا</p></header>
<nav><a href="/">الرئيسية</a><a href="/admin">لوحة التحكم</a></nav>
<main>{% with messages=get_flashed_messages() %}{% for m in messages %}<p class="notice">{{m}}</p>{% endfor %}{% endwith %}{% block content %}{% endblock %}</main></body></html>
"""

@app.route("/")
def home():
    products = load_products()
    return render_template_string(BASE + """
    {% block content %}<h2>منتجاتنا</h2><div class="grid">
    {% for p in products %}<div class="card">
      {% if p.image %}<img src="{{url_for('static',filename=p.image)}}" alt="{{p.name}}">
      {% else %}<div style="height:190px;background:#f0e5eb;display:grid;place-items:center;border-radius:8px">صورة المنتج</div>{% endif %}
      <h3>{{p.name}}</h3><p>{{p.category}}</p><p class="price">{{p.price}} دج</p>
      <small>المقاسات: {{p.sizes}} | الألوان: {{p.colors}}</small>
    </div>{% endfor %}</div>{% endblock %}
    """, products=products)

@app.route("/admin/login", methods=["GET","POST"])
def admin_login():
    if request.method == "POST":
        if request.form.get("password") == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect(url_for("admin"))
        flash("كلمة المرور غير صحيحة")
    return render_template_string(BASE + """
    {% block content %}<div class="panel"><h2>دخول الإدارة</h2>
    <form method="post"><label>كلمة المرور</label><input type="password" name="password" required>
    <button>دخول</button></form></div>{% endblock %}""")

@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/admin")
def admin():
    if not admin_required(): return redirect(url_for("admin_login"))
    return render_template_string(BASE + """
    {% block content %}<h2>إدارة المنتجات</h2><a href="/admin/add">إضافة منتج جديد +</a>
    <a href="/admin/logout">تسجيل الخروج</a><div class="grid">
    {% for p in products %}<div class="card"><h3>{{p.name}}</h3><p>{{p.price}} دج</p>
    <a href="/admin/edit/{{p.id}}">تعديل</a>
    <form method="post" action="/admin/delete/{{p.id}}" onsubmit="return confirm('هل تريد حذف المنتج؟')">
    <button class="danger">حذف</button></form></div>{% endfor %}
    </div>{% endblock %}""", products=load_products())

def product_form(product=None):
    p = product or {"name":"","category":"فساتين","price":"","sizes":"S,M,L","colors":"","image":""}
    return render_template_string(BASE + """
    {% block content %}<div class="panel"><h2>{{heading}}</h2>
    <form method="post" enctype="multipart/form-data">
    <label>اسم المنتج</label><input name="name" value="{{p.name}}" required>
    <label>القسم</label><select name="category">
    {% for c in categories %}<option value="{{c}}" {% if p.category==c %}selected{% endif %}>{{c}}</option>{% endfor %}
    </select>
    <label>السعر بالدينار</label><input type="number" min="0" name="price" value="{{p.price}}" required>
    <label>المقاسات</label><input name="sizes" value="{{p.sizes}}">
    <label>الألوان</label><input name="colors" value="{{p.colors}}">
    <label>صورة المنتج (اختياري)</label><input type="file" name="image" accept=".jpg,.jpeg,.png,.webp">
    {% if p.image %}<p>توجد صورة حالية للمنتج.</p>{% endif %}
    <button>حفظ</button><a href="/admin">رجوع</a></form></div>{% endblock %}
    """, p=p, heading=("إضافة منتج" if not product else "تعديل المنتج"),
       categories=["فساتين","ملابس عصرية","ملابس منزلية","ملابس محجبات","حقائب","أحذية","إكسسوارات"])

def save_form(product):
    product["name"] = request.form.get("name","").strip()
    product["category"] = request.form.get("category","فساتين")
    product["price"] = int(request.form.get("price","0") or 0)
    product["sizes"] = request.form.get("sizes","")
    product["colors"] = request.form.get("colors","")
    file = request.files.get("image")
    if file and file.filename:
        ext = file.filename.rsplit(".",1)[-1].lower()
        if ext not in ALLOWED:
            flash("صيغة الصورة غير مدعومة. استخدم JPG أو PNG أو WEBP.")
        else:
            filename = secure_filename(uuid.uuid4().hex + "." + ext)
            file.save(os.path.join(UPLOAD_FOLDER, filename))
            product["image"] = "uploads/" + filename

@app.route("/admin/add", methods=["GET","POST"])
def admin_add():
    if not admin_required(): return redirect(url_for("admin_login"))
    if request.method == "POST":
        p = {"id":uuid.uuid4().hex[:10], "image":""}
        save_form(p)
        products = load_products()
        products.append(p)
        save_products(products)
        flash("تمت إضافة المنتج")
        return redirect(url_for("admin"))
    return product_form()

@app.route("/admin/edit/<product_id>", methods=["GET","POST"])
def admin_edit(product_id):
    if not admin_required(): return redirect(url_for("admin_login"))
    products = load_products()
    p = next((x for x in products if x["id"] == product_id), None)
    if not p: return "المنتج غير موجود", 404
    if request.method == "POST":
        save_form(p)
        save_products(products)
        flash("تم حفظ التعديلات")
        return redirect(url_for("admin"))
    return product_form(p)

@app.route("/admin/delete/<product_id>", methods=["POST"])
def admin_delete(product_id):
    if not admin_required(): return redirect(url_for("admin_login"))
    products = [p for p in load_products() if p["id"] != product_id]
    save_products(products)
    flash("تم حذف المنتج")
    return redirect(url_for("admin"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
