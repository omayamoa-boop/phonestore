import os
import sqlite3
from flask import Flask, render_template_string, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = 'phone_store_secret_key'
DB_NAME = 'store.db'
CONFIG_FILE = 'store_config.txt'

def get_store_name():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return f.read().strip()
    return "متجر الأجهزة الذكية"

def save_store_name(name):
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        f.write(name)

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS products (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        price TEXT NOT NULL,
                        media_type TEXT,
                        media_url TEXT,
                        description TEXT
                    )''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS orders (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        customer_name TEXT,
                        phone TEXT,
                        city TEXT,
                        quantity INTEGER,
                        product_name TEXT
                    )''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS reviews (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        author TEXT,
                        comment TEXT,
                        rating INTEGER
                    )''')
    conn.commit()
    conn.close()

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ store_name }}</title>
    <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@300;400;600;700;900&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        :root {
            --bg-color: #0d1117;
            --card-bg: #161b22;
            --accent-color: #00f2fe;
            --secondary-accent: #4facfe;
            --text-color: #e6edf3;
            --text-muted: #8b949e;
            --shadow-3d: 0 10px 30px rgba(0, 242, 254, 0.15);
        }
        * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Cairo', sans-serif; text-align: right; direction: rtl; }
        body { background-color: var(--bg-color); color: var(--text-color); line-height: 1.6; }
        header { background: linear-gradient(135deg, #161b22, #090d16); padding: 30px 20px; text-align: center; border-bottom: 2px solid rgba(0, 242, 254, 0.2); }
        h1 { font-size: 2.3rem; color: var(--accent-color); margin-bottom: 10px; }
        .container { max-width: 1200px; margin: 30px auto; padding: 0 20px; }
        .card-3d { background: var(--card-bg); border-radius: 16px; padding: 25px; margin-bottom: 30px; box-shadow: var(--shadow-3d); border: 1px solid rgba(255, 255, 255, 0.05); }
        h2 { color: var(--secondary-accent); margin-bottom: 20px; font-size: 1.4rem; border-bottom: 1px solid rgba(255,255,255,0.1); padding-bottom: 8px; }
        .products-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 20px; }
        .product-card { background: #1f242d; border-radius: 12px; overflow: hidden; border: 1px solid rgba(255,255,255,0.08); display: flex; flex-direction: column; justify-content: space-between; }
        .product-media { width: 100%; height: 200px; object-fit: cover; background: #000; }
        .product-info { padding: 15px; }
        .price { color: var(--accent-color); font-weight: bold; font-size: 1.2rem; margin: 10px 0; }
        form input, form textarea, form select { width: 100%; padding: 12px; margin: 10px 0; background: #0d1117; border: 1px solid #30363d; color: white; border-radius: 8px; font-size: 1rem; }
        button, .btn { background: linear-gradient(135deg, var(--secondary-accent), var(--accent-color)); color: #0d1117; font-weight: bold; padding: 12px 20px; border: none; border-radius: 8px; cursor: pointer; text-decoration: none; display: inline-block; text-align: center; width: 100%; }
        button:hover, .btn:hover { opacity: 0.9; }
        .btn-danger { background: #f85149; color: white; margin-top: 10px; }
        .social-icons { display: flex; gap: 15px; justify-content: center; font-size: 1.8rem; margin-top: 15px; }
        .social-icons a { color: var(--text-color); }
        .social-icons a:hover { color: var(--accent-color); }
        .alert { background: rgba(46, 160, 67, 0.2); border: 1px solid #2ea043; color: #3fb950; padding: 12px; border-radius: 8px; margin-bottom: 20px; text-align: center; }
        footer { text-align: center; padding: 30px; color: var(--text-muted); border-top: 1px solid #30363d; margin-top: 50px; }
    </style>
</head>
<body>
    <header>
        <h1><i class="fa-solid fa-mobile-screen-button"></i> {{ store_name }}</h1>
        <p>وجهتك الأولى لأحدث الهواتف الذكية والإكسسوارات</p>
    </header>
    <div class="container">
        {% with messages = get_flashed_messages(with_categories=true) %}
          {% if messages %}
            {% for category, message in messages %}
              <div class="alert">{{ message }}</div>
            {% endfor %}
          {% endif %}
        {% endwith %}

        <div class="card-3d">
            <h2><i class="fa-solid fa-store"></i> حول المتجر وتفاصيله</h2>
            <p>متجر متخصص في توفير أحدث الهواتف الذكية الأصلية بأفضل الأسعار وأعلى جودة مع ضمان حقيقي لجميع العملات والمدن.</p>
        </div>

        <div class="card-3d" style="text-align: center;">
            <h2><i class="fa-solid fa-address-book"></i> أرقام ووسائل التواصل</h2>
            <p>الهاتف: <b dir="ltr">+218 90 000 0000</b> | البريد: <b>support@phonestore.com</b></p>
            <div class="social-icons">
                <a href="https://wa.me/218000000000" target="_blank"><i class="fa-brands fa-whatsapp"></i></a>
                <a href="https://facebook.com" target="_blank"><i class="fa-brands fa-facebook"></i></a>
                <a href="https://instagram.com" target="_blank"><i class="fa-brands fa-instagram"></i></a>
                <a href="https://tiktok.com" target="_blank"><i class="fa-brands fa-tiktok"></i></a>
                <a href="mailto:support@phonestore.com"><i class="fa-solid fa-envelope"></i></a>
            </div>
        </div>

        <div class="card-3d">
            <h2><i class="fa-solid fa-box-open"></i> المنتجات المتوفرة</h2>
            {% if products %}
                <div class="products-grid">
                    {% for p in products %}
                    <div class="product-card">
                        <div>
                            {% if p[3] == 'image' %}
                                <img src="{{ p[4] }}" alt="{{ p[1] }}" class="product-media">
                            {% elif p[3] == 'video' %}
                                <video src="{{ p[4] }}" controls class="product-media"></video>
                            {% endif %}
                            <div class="product-info">
                                <h3>{{ p[1] }}</h3>
                                <div class="price">{{ p[2] }} د.ل</div>
                                <p style="font-size: 0.9rem; color: var(--text-muted);">{{ p[5] }}</p>
                            </div>
                        </div>
                        <div style="padding: 15px; border-top: 1px solid rgba(255,255,255,0.05);">
                            <a href="#order-section" onclick="document.getElementById('product_name_input').value='{{ p[1] }}';" class="btn"><i class="fa-solid fa-cart-shopping"></i> طلب شراء</a>
                            <a href="/delete_product/{{ p[0] }}" class="btn btn-danger"><i class="fa-solid fa-trash"></i> حذف المنتج</a>
                        </div>
                    </div>
                    {% endfor %}
                </div>
            {% else %}
                <p style="text-align: center; color: var(--text-muted);">لا توجد منتجات مضافة حالياً.</p>
            {% endif %}
        </div>

        <div class="card-3d" id="order-section">
            <h2><i class="fa-solid fa-bag-shopping"></i> أيقونة طلب الشراء السريع</h2>
            <form method="POST">
                <input type="hidden" name="submit_order" value="1">
                <label>اسم المنتج المطلوب:</label>
                <input type="text" id="product_name_input" name="product_name" placeholder="اختر من المنتجات بالأعلى" required>
                <label>اسم العميل بالكامل:</label>
                <input type="text" name="customer_name" placeholder="الاسم الثلاثي" required>
                <label>رقم التلفون:</label>
                <input type="text" name="phone" placeholder="09xxxxxxxx" required>
                <label>عنوان المدينة:</label>
                <input type="text" name="city" placeholder="اسم المدينة والمنطقة" required>
                <label>الكمية المطلوبة:</label>
                <input type="number" name="quantity" value="1" min="1" required>
                <button type="submit"><i class="fa-solid fa-paper-plane"></i> إرسال الطلب</button>
            </form>
        </div>

        <div class="card-3d">
            <h2><i class="fa-solid fa-plus-circle"></i> لوحة إدارة المنتجات (إضافة)</h2>
            <form method="POST">
                <input type="hidden" name="add_product" value="1">
                <input type="text" name="name" placeholder="اسم الهاتف" required>
                <input type="text" name="price" placeholder="السعر" required>
                <select name="media_type" required>
                    <option value="image">صورة (رابط URL مباشر)</option>
                    <option value="video">فيديو (رابط URL مباشر)</option>
                </select>
                <input type="text" name="media_url" placeholder="رابط الوسائط" required>
                <textarea name="description" placeholder="وصف المنتج" rows="2" required></textarea>
                <button type="submit">إضافة المنتج للمتجر</button>
            </form>
        </div>

        <div class="card-3d">
            <h2><i class="fa-solid fa-pen-to-square"></i> تعديل اسم الموقع</h2>
            <form method="POST">
                <input type="hidden" name="update_store_name" value="1">
                <input type="text" name="store_name" value="{{ store_name }}" required>
                <button type="submit">تحديث الاسم</button>
            </form>
        </div>

        <div class="card-3d">
            <h2><i class="fa-solid fa-comments"></i> آراء العملاء والتقييمات</h2>
            <form method="POST">
                <input type="hidden" name="submit_review" value="1">
                <input type="text" name="author" placeholder="اسمك الكريم" required>
                <textarea name="comment" placeholder="أضف ملاحظتك أو تقييمك..." rows="2" required></textarea>
                <select name="rating">
                    <option value="5">⭐⭐⭐⭐⭐ (ممتاز)</option>
                    <option value="4">⭐⭐⭐⭐ (جيد جداً)</option>
                </select>
                <button type="submit">إرسال التقييم</button>
            </form>
            <div style="margin-top: 20px;">
                {% for r in reviews %}
                <div style="background: #0d1117; padding: 12px; border-radius: 8px; margin-bottom: 10px; border-right: 3px solid var(--accent-color);">
                    <b>{{ r[1] }}</b> - <span style="color: gold;">{% for i in range(r[3]) %}★{% endfor %}</span>
                    <p style="color: var(--text-muted); margin-top: 5px;">{{ r[2] }}</p>
                </div>
                {% endfor %}
            </div>
        </div>
    </div>
    <footer>
        <p>جميع الحقوق المحفوظة لـ {{ store_name }} © 2026</p>
    </footer>
</body>
</html>
"""

@app.route('/', methods=['GET', 'POST'])
def index():
    init_db()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    store_name = get_store_name()
    
    if request.method == 'POST':
        if 'update_store_name' in request.form:
            new_name = request.form.get('store_name')
            if new_name:
                save_store_name(new_name)
                flash('تم تحديث اسم المتجر بنجاح!', 'success')
                return redirect(url_for('index'))
        elif 'add_product' in request.form:
            cursor.execute("INSERT INTO products (name, price, media_type, media_url, description) VALUES (?, ?, ?, ?, ?)",
                           (request.form.get('name'), request.form.get('price'), request.form.get('media_type'), request.form.get('media_url'), request.form.get('description')))
            conn.commit()
            flash('تمت إضافة المنتج بنجاح!', 'success')
            return redirect(url_for('index'))
        elif 'submit_order' in request.form:
            cursor.execute("INSERT INTO orders (customer_name, phone, city, quantity, product_name) VALUES (?, ?, ?, ?, ?)",
                           (request.form.get('customer_name'), request.form.get('phone'), request.form.get('city'), request.form.get('quantity'), request.form.get('product_name')))
            conn.commit()
            flash('تم إرسال طلب الشراء بنجاح!', 'success')
            return redirect(url_for('index'))
        elif 'submit_review' in request.form:
            cursor.execute("INSERT INTO reviews (author, comment, rating) VALUES (?, ?, ?)",
                           (request.form.get('author'), request.form.get('comment'), request.form.get('rating')))
            conn.commit()
            flash('شكراً لك، تم إضافة رأيك بنجاح!', 'success')
            return redirect(url_for('index'))

    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()
    cursor.execute("SELECT * FROM reviews")
    reviews = cursor.fetchall()
    conn.close()
    return render_template_string(HTML_TEMPLATE, store_name=store_name, products=products, reviews=reviews)

@app.route('/delete_product/<int:id>')
def delete_product(id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM products WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash('تم حذف المنتج بنجاح', 'success')
    return redirect(url_for('index'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)