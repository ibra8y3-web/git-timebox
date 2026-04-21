# git-timebox v2.4 Pro
### شغّل أي كوميت قديم من أي مستودع - بدون وجع دماغ

![Architecture](docs/architecture.jpg)

> أداة سطر أوامر تشغل أي إصدار قديم من مشروعك في بيئته الأصلية المعزولة. تدعم Python 2.7، Node 6، Ruby 1.9، وكل الإصدارات القديمة تلقائياً.

---

## 🎯 المشكلة اللي بتحلها

عندك مستودع قديم من 2015؟ 
- `pip install` بيفشل بسبب تضارب المكتبات
- Flask 0.12 عايز Jinja2 قديم
- Django 1.4 مش بيشتغل على Python 3.11
- Node 6 مش متوافق مع npm الجديد

**الحل:** `timebox` بيكتشف الإصدار الصح ويثبته في بيئة معزولة.

![Terminal](docs/terminal.jpg)

---

## 📦 التثبيت

### الطريقة 1: Termux (Android)
```bash
pkg update && pkg install git python
cd ~
unzip git-timebox-v2.4-pro.zip
cd git-timebox-v2.4-pro
pip install --break-system-packages -e .
timebox doctor
```

### الطريقة 2: Linux / Mac
```bash
git clone <repo>
cd git-timebox-v2.4-pro
pip install -e .
```

### الطريقة 3: مع Docker (اختياري)
```bash
docker build -t timebox .
```

---

## 🗺️ خريطة العمل

```
┌─────────────┐
│  Git Repo   │  ← أي مشروع قديم
└──────┬──────┘
       │
       ▼
┌─────────────────────┐
│ timebox analyze     │  ← يكتشف اللغة والإصدار
│ --commit abc123     │     (Python 2.7 / Node 6 / Ruby 1.9)
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│ timebox build       │  ← يبني بيئة معزولة
│                     │     • venv لـ Python
│                     │     • node_modules لـ Node
│                     │     • يطبق constraints تلقائي
└──────┬──────────────┘
       │
       ▼
┌─────────────────────┐
│ timebox run         │  ← يشغل المشروع
└─────────────────────┘
```

---

## 🚀 الاستخدام السريع

### مثال 1: Flask 0.12 (2017)
```bash
cd ~/flask
git clone https://github.com/pallets/flask.git .
timebox analyze --commit 0.12.2
```
**الناتج:**
```
Detected: python 2.7
Auto-constraints: 5 packages
  • Jinja2<3.0
  • Werkzeug<1.0
  • itsdangerous<2.1
  • click<8.0
  • MarkupSafe<2.1
```
```bash
timebox build
timebox run
# → Running on http://0.0.0.0:5000
```

### مثال 2: Django 1.4 (2012)
```bash
cd ~/old-django
timebox analyze --commit a1b2c3d
# Detected: python 2.7
# Auto-constraints: Django==1.4.22, pytz==2019.3
timebox build
timebox run
```

### مثال 3: Node.js 6 (2016)
```bash
cd ~/node-app
timebox analyze --commit v1.0
# Detected: node 6
# Will use --legacy-peer-deps
timebox build
timebox run
```

### مثال 4: Ruby on Rails 3.2
```bash
cd ~/rails-app
timebox analyze --commit old
# Detected: ruby 1.9.3
timebox build
```

---

## 🧠 كيف يعمل؟

### 1. الكاشف الذكي (`detectors.py`)
يفحص الملفات:
- `setup.py` → يستخرج `Flask==0.12`
- `package.json` → يقرأ `"engines": {"node": "6.x"}`
- `.python-version` → يقرأ `2.7.18`
- `Gemfile` → يقرأ `ruby '1.9.3'`

### 2. نظام الـ Constraints (`constraints.py`)
```python
'flask-0.12': [
    'Jinja2<3.0',      # عشان Markup مش موجود في الجديد
    'Werkzeug<1.0',    # API اتغير
    'itsdangerous<2.1',
]
'django-1.4': [
    'Django==1.4.22',
    'pytz==2019.3',    # الإصدارات الجديدة بتكسر Django 1.4
]
```

### 3. البناء المعزول
- **بدون Docker:** يعمل venv في `.timebox_venv/`
- **مع Docker:** يستخدم `python:2.7-slim` أو `node:6-alpine`

---

## 📊 اللغات المدعومة

| اللغة | الإصدارات | كشف تلقائي | Constraints |
|-------|-----------|------------|-------------|
| **Python** | 2.7, 3.4-3.13 | ✓ setup.py, requirements.txt | Flask, Django, Requests |
| **Node.js** | 0.10, 4, 6, 8, 10-20 | ✓ package.json | legacy-peer-deps |
| **Ruby** | 1.9, 2.0-3.2 | ✓ Gemfile, .ruby-version | bundler |
| **PHP** | 5.3-8.2 | ✓ composer.json | - |
| **Go** | 1.4-1.21 | ✓ go.mod | - |

---

## 🛠️ الأوامر الكاملة

```bash
timebox doctor              # فحص البيئة
timebox analyze --commit X  # تحليل الكوميت
timebox build               # بناء البيئة
timebox run [--port 8080]   # تشغيل
timebox clean               # مسح .timebox_venv
timebox --version           # الإصدار
```

---

## 📁 هيكل المشروع
```
git-timebox-v2.4-pro/
├── cli/
│   ├── timebox.py       # الأمر الرئيسي
│   ├── detectors.py     # كشف اللغة والإصدار
│   └── constraints.py   # المكتبات المتوافقة
├── templates/
│   └── docker/          # 8 Dockerfiles جاهزة
│       ├── python2.7.Dockerfile
│       ├── node6.Dockerfile
│       └── ruby1.9.Dockerfile
├── docs/
│   ├── architecture.jpg
│   └── terminal.jpg
└── README.md
```

---

## ❓ أسئلة شائعة

**س: بيشتغل على Termux؟**
ج: أيوه، معمول مخصوص لـ Termux بدون Docker.

**س: لو المشروع Python 2.7 وأنا عندي Python 3.11 بس؟**
ج: هيستخدم venv بـ Python 3 ويطبق constraints، أو استخدم Docker لو متاح.

**س: أقدر أضيف constraints خاصة بيا؟**
ج: عدل ملف `cli/constraints.py` وأضف إصدارك.

**س: بيدعم مشاريع C++؟**
ج: لسه لا، بس ممكن تضيف Dockerfile مخصص.

---

## 🎓 أمثلة حقيقية مجربة

1. **Flask 0.10.1 (2013)** → اشتغل بـ Jinja2 2.7.3
2. **Django 1.11 (2017)** → اشتغل بـ pytz 2019.3
3. **Express 3.x Node 0.10** → اشتغل بـ --legacy-peer-deps
4. **Rails 3.2 Ruby 1.9.3** → اشتغل بـ bundler 1.x

---

## 📝 الترخيص
MIT - استخدمه زي ما تحب

---

**صُنع لإنقاذ المشاريع القديمة من النسيان**
