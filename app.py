import sqlite3
import json
from http.server import SimpleHTTPRequestHandler, HTTPServer

# التأكد من إنشاء جدول المستخدمين داخل ملف ecolife.db
conn = sqlite3.connect('ecolife.db')
conn.execute('''CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    phone TEXT NOT NULL,
    created_at TEXT
)''')
conn.commit()
conn.close()

class EcoLifeHandler(SimpleHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        body = json.loads(self.rfile.read(content_length).decode('utf-8'))
        
        conn = sqlite3.connect('ecolife.db')
        cursor = conn.cursor()
        response = {}

        # 1. إنشاء حساب جديد وحفظه في ecolife.db
        if self.path == '/api/signup':
            try:
                cursor.execute(
                    "INSERT INTO users (email, password, phone, created_at) VALUES (?, ?, ?, date('now'))",
                    (body['email'].strip().lower(), body['password'].strip(), body['phone'].strip())
                )
                conn.commit()
                response = {'ok': True, 'msg': '✅ تم حفظ الحساب في ecolife.db بنجاح!'}
            except sqlite3.IntegrityError:
                response = {'ok': False, 'msg': '❌ هذا الإيميل مسجل بالفعل في قاعدة البيانات!'}

        # 2. التحقق عند تسجيل الدخول من ecolife.db
        elif self.path == '/api/login':
            cursor.execute("SELECT email, password, phone FROM users WHERE email = ?", (body['email'].strip().lower(),))
            user = cursor.fetchone()
            if not user:
                response = {'ok': False, 'msg': '❌ الإيميل غير موجود في قاعدة البيانات!'}
            elif user[1] != body['password'].strip():
                response = {'ok': False, 'msg': '❌ الباسورد غير صحيح!'}
            else:
                response = {'ok': True, 'email': user[0], 'phone': user[2]}

        # 3. تحديث الباسورد الجديد في ecolife.db
        elif self.path == '/api/reset':
            cursor.execute("SELECT id FROM users ORDER BY id DESC LIMIT 1")
            last_user = cursor.fetchone()
            if not last_user:
                response = {'ok': False, 'msg': '❌ لا يوجد حساب مسجل لتحديث الباسورد!'}
            else:
                cursor.execute("UPDATE users SET password = ? WHERE id = ?", (body['newPassword'].strip(), last_user[0]))
                conn.commit()
                response = {'ok': True, 'msg': '✅ تم تحديث الباسورد الجديد في ecolife.db!'}

        conn.close()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))

import os
port = int(os.environ.get("PORT", 8000))
print(f"🚀 السيرفر يعمل الآن على المنفذ {port}")
HTTPServer(('0.0.0.0', port), EcoLifeHandler).serve_forever()

