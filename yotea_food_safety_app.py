
import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime, date, timedelta
from pathlib import Path
import uuid
import base64
from urllib.parse import urlencode

DB_PATH = "yotea_food_safety_v2.db"
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

YES_NO = ["Ja / 是", "Nej / 否"]
STAFF_DEFAULT = ["Dennis", "Nils", "员工A / Personal A", "员工B / Personal B", "其他 / Annat"]

SUPPLIERS = [
    "Snabbgross", "Metro", "Tingstad", "Martin & Servera", "Axfood",
    "Amazon Sweden", "Asia Livs", "茶原料供应商 / Televerantör",
    "包材供应商 / Förpackningsleverantör", "清洁用品供应商 / Rengöringsleverantör",
    "其他 / Annat"
]

PRODUCT_CATEGORIES = [
    "奶类 / Dairy", "茶底 / Tea base", "糖浆 / Syrup", "果酱 / Jam",
    "配料 / Topping", "冷冻水果 / Frozen fruit", "咖啡/粉类 / Coffee & powder",
    "包材 / Packaging", "清洁用品 / Cleaning", "其他 / Annat"
]

RAW_MATERIALS = {
    "奶类 / Dairy": ["Arla 全脂牛奶 / Whole milk", "燕麦奶 / Oat milk", "无乳糖牛奶 / Lactose-free milk", "淡奶油 / Whipping cream", "奶盖粉 / Cheese foam powder", "炼乳 / Condensed milk"],
    "茶底 / Tea base": ["Jasmine Tea", "Oolong Tea", "Honey Aroma Tea", "Matcha Powder"],
    "糖浆 / Syrup": ["Brown Sugar Syrup", "White Sugar Syrup", "Vanilla Syrup", "Chocolate Syrup", "Coconut Syrup", "Mango Syrup", "Strawberry Syrup"],
    "果酱 / Jam": ["Strawberry Jam", "Mango Jam", "Blueberry Jam", "Mixed Berry Jam"],
    "配料 / Topping": ["Boba", "Popping Boba", "Pudding", "Cheese Foam", "Oat Milk Add-on", "Lactose Free Milk Add-on"],
    "冷冻水果 / Frozen fruit": ["Mixed Berry", "Strawberry", "Mango", "Blueberry", "Avocado"],
    "咖啡/粉类 / Coffee & powder": ["Coffee Beans", "Cocoa Powder", "Taro Powder"],
    "包材 / Packaging": ["M cup", "L cup", "Lid", "Straw", "Sealing Film", "Napkins", "Gloves"],
    "清洁用品 / Cleaning": ["食品表面消毒剂 / Food surface disinfectant", "地面清洁剂 / Floor cleaner", "酒精喷雾 / Alcohol spray", "漂白剂 / Bleach", "洗手液 / Hand soap", "一次性手套 / Disposable gloves"]
}

MENU_PRODUCTS = [
    "Classic Bubble Tea", "Brown Sugar Bubble Tea", "Crème Brûlée Bubble Tea", "Pudding Bubble Tea", "Taro Bubble Tea", "Brown Sugar Cocoa Bubble Tea",
    "Original Milk Tea", "Pudding Milk Tea", "Taro Milk Tea", "Chocolate Milk Tea", "Strawberry Milk Tea", "Mango Milk Tea",
    "Matcha Latte", "Coconut Matcha Latte", "Mango Matcha Latte", "Strawberry Matcha Latte", "Brown Sugar Matcha Bubble Tea",
    "Cheese Foam Jasmine Tea", "Cheese Foam Oolong Tea", "Cheese Foam Honey Aroma Tea", "Cheese Foam Matcha Tea",
    "Orange Jasmine Tea", "Apple Jasmine Tea", "Apple Orange Jasmine Tea", "Mango Jasmine Tea", "Strawberry Mango Jasmine Tea", "Mixed Fruit Jasmine Tea", "Mixed Berry Jasmine Tea",
    "Americano", "Latte", "Cappuccino", "Vanilla Latte", "Mocha Latte", "Iced Coconut Latte", "Meteorite Coffee",
    "Mango Avocado Smoothie", "Strawberry Avocado Smoothie", "Coconut Avocado Smoothie",
    "Original Egg Waffle", "Mango Cream Egg Waffle", "Strawberry Cream Egg Waffle", "Mixed Berry Cream Egg Waffle",
    "其他 / Annat"
]

SHELF_RULES = {
    "牛奶 / Milk": 5, "淡奶油 / Whipping cream": 3, "茶底 / Tea base": 1,
    "珍珠 / Boba": 0, "奶盖 / Cheese Foam": 2, "果酱 / Jam": 14,
    "糖浆 / Syrup": 30, "冷冻水果解冻后 / Thawed frozen fruit": 7,
    "布丁 / Pudding": 2, "咖啡豆 / Coffee beans": 30, "其他 / Annat": 3
}

CORRECTIVE_ACTIONS = [
    "调低温度 / Sänk temperaturen", "检查门是否关闭 / Kontrollera dörren",
    "转移食材 / Flytta livsmedel", "联系维修 / Kontakta service",
    "丢弃产品 / Kassera produkt", "记录并继续观察 / Dokumentera och följ upp",
    "其他 / Annat"
]

CLEANING_AREAS = ["吧台 / Bar", "制冰机 / Ismaskin", "奶盖机 / Cheese foam machine", "封口机 / Sealing machine", "咖啡机 / Kaffemaskin", "冰箱 / Kyl", "冷冻柜 / Frys", "水槽 / Diskho", "地面 / Golv", "垃圾区 / Avfallsområde", "卫生间 / Toalett", "仓库 / Lager", "其他 / Annat"]
PEST_SIGNS = ["无异常 / Inga tecken", "果蝇 / Fruktflugor", "苍蝇 / Flugor", "小虫 / Små insekter", "老鼠迹象 / Tecken på möss", "不明虫害 / Okänt skadedjur", "其他 / Annat"]
WASTE_REASONS = ["过期 / Utgånget", "品质异常 / Kvalitetsproblem", "温度异常 / Temperaturavvikelse", "顾客退货 / Kundretur", "打翻 / Spill", "试做 / Testproduktion", "其他 / Annat"]

def connect():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    conn = connect()
    cur = conn.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS staff (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE, role TEXT, active TEXT, created_at TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS equipment_settings (id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, equipment_name TEXT, equipment_type TEXT, min_temp REAL, max_temp REAL, location TEXT, active TEXT, notes TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS temperature_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, equipment TEXT, equipment_type TEXT, min_temp REAL, max_temp REAL, temperature REAL, checked_by TEXT, status TEXT, corrective_action TEXT, photo_path TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS opened_items (id INTEGER PRIMARY KEY AUTOINCREMENT, item_id TEXT UNIQUE, created_at TEXT, product_category TEXT, product_name TEXT, supplier TEXT, batch_no TEXT, opened_at TEXT, use_by TEXT, opened_by TEXT, status TEXT, notes TEXT, qr_url TEXT, photo_path TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS receiving_checks (id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, supplier TEXT, product_category TEXT, product TEXT, batch_no TEXT, expiry_date TEXT, delivery_temp REAL, packaging_ok TEXT, accepted TEXT, checked_by TEXT, notes TEXT, photo_path TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS product_recipe (id INTEGER PRIMARY KEY AUTOINCREMENT, menu_product TEXT, ingredient TEXT, category TEXT, notes TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS cleaning_disinfection (id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, area TEXT, task TEXT, chemical TEXT, completed TEXT, completed_by TEXT, notes TEXT, photo_path TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS allergens (id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, product TEXT, allergens TEXT, may_contain TEXT, updated_by TEXT, notes TEXT, photo_path TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS pest_control (id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, area TEXT, signs_found TEXT, action_taken TEXT, checked_by TEXT, notes TEXT, photo_path TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS waste_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, waste_type TEXT, product TEXT, quantity TEXT, reason TEXT, handled_by TEXT, notes TEXT, photo_path TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS staff_training (id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, staff_name TEXT, topic TEXT, training_date TEXT, trainer TEXT, confirmed TEXT, notes TEXT, photo_path TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS deviations (id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, category TEXT, description TEXT, risk_level TEXT, corrective_action TEXT, responsible_person TEXT, deadline TEXT, closed TEXT, closed_at TEXT, notes TEXT, photo_path TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS haccp_points (id INTEGER PRIMARY KEY AUTOINCREMENT, process_step TEXT, hazard TEXT, control_measure TEXT, limit_value TEXT, monitoring TEXT, corrective_action TEXT, responsible_person TEXT, photo_path TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS reminders (id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, title TEXT, module TEXT, frequency TEXT, start_date TEXT, reminder_time TEXT, responsible_person TEXT, active TEXT, last_completed_at TEXT, notes TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS reminder_completions (id INTEGER PRIMARY KEY AUTOINCREMENT, reminder_id INTEGER, completed_at TEXT, completed_by TEXT, notes TEXT, photo_path TEXT)""")
    cur.execute("""CREATE TABLE IF NOT EXISTS checklist_runs (id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, checklist_type TEXT, staff_name TEXT, completed TEXT, issues TEXT, photo_path TEXT)""")
    seed_defaults(cur)
    conn.commit()
    conn.close()

def seed_defaults(cur):
    for name, role in [("Dennis","Admin"),("Nils","Manager"),("员工A / Personal A","Staff"),("员工B / Personal B","Staff")]:
        cur.execute("INSERT OR IGNORE INTO staff (name, role, active, created_at) VALUES (?, ?, ?, ?)", (name, role, "Ja / 是", now()))
    devices = [
        ("冰箱1 / Kyl 1", "冰箱 / Kyl", 0, 8, "吧台后方 / Bakom baren"),
        ("冰箱2 / Kyl 2", "冰箱 / Kyl", 0, 8, "后厨 / Bakre kök"),
        ("冷冻柜1 / Frys 1", "冷冻柜 / Frys", -30, -18, "仓库 / Lager"),
        ("冷藏展示柜 / Kyldisk", "冷藏展示柜 / Kyldisk", 0, 8, "前台 / Front")
    ]
    for d in devices:
        cur.execute("INSERT OR IGNORE INTO equipment_settings (equipment_name, equipment_type, min_temp, max_temp, location, active, created_at, notes) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", (*d, "Ja / 是", now(), "Preset"))
    rec = [
        ("Brown Sugar Bubble Tea", "Jasmine Tea", "茶底 / Tea base"), ("Brown Sugar Bubble Tea", "Brown Sugar Syrup", "糖浆 / Syrup"), ("Brown Sugar Bubble Tea", "Boba", "配料 / Topping"), ("Brown Sugar Bubble Tea", "Arla 全脂牛奶 / Whole milk", "奶类 / Dairy"),
        ("Matcha Latte", "Matcha Powder", "茶底 / Tea base"), ("Matcha Latte", "Arla 全脂牛奶 / Whole milk", "奶类 / Dairy"),
        ("Cheese Foam Jasmine Tea", "Jasmine Tea", "茶底 / Tea base"), ("Cheese Foam Jasmine Tea", "Cheese Foam", "配料 / Topping"),
        ("Mango Avocado Smoothie", "Mango", "冷冻水果 / Frozen fruit"), ("Mango Avocado Smoothie", "Avocado", "冷冻水果 / Frozen fruit")
    ]
    for menu, ing, cat in rec:
        cur.execute("INSERT OR IGNORE INTO product_recipe (menu_product, ingredient, category, notes) VALUES (?, ?, ?, ?)", (menu, ing, cat, "Preset"))
    haccp = [
        ("收货 / Varumottagning", "冷藏品温度过高 / För hög temperatur", "检查温度与包装 / Kontrollera temperatur och förpackning", "冷藏≤8°C，冷冻≤-18°C", "每次收货 / Vid varje leverans", "拒收或转移并记录偏差 / Avvisa eller åtgärda och dokumentera", "Dennis/Nils"),
        ("开封管理 / Öppnade produkter", "过期使用 / Användning efter hållbarhet", "开封标签与效期 / Öppningsetikett och use-by", "不得超过系统 use by", "每日检查 / Daglig kontroll", "丢弃并记录 / Kassera och dokumentera", "Dennis/Nils")
    ]
    for row in haccp:
        cur.execute("INSERT OR IGNORE INTO haccp_points (process_step, hazard, control_measure, limit_value, monitoring, corrective_action, responsible_person, photo_path) VALUES (?, ?, ?, ?, ?, ?, ?, '')", row)

def now():
    return datetime.now().isoformat(timespec="minutes")

def today_str():
    return date.today().isoformat()

def insert(table, data):
    conn = connect()
    keys = list(data.keys())
    conn.execute(f"INSERT INTO {table} ({', '.join(keys)}) VALUES ({', '.join(['?']*len(keys))})", [data[k] for k in keys])
    conn.commit()
    conn.close()

def read_table(table, order="id DESC"):
    conn = connect()
    df = pd.read_sql_query(f"SELECT * FROM {table} ORDER BY {order}", conn)
    conn.close()
    return df

def save_uploaded_file(uploaded_file, prefix):
    if uploaded_file is None:
        return ""
    suffix = Path(uploaded_file.name).suffix.lower()
    filename = f"{prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}{suffix}"
    path = UPLOAD_DIR / filename
    path.write_bytes(uploaded_file.getbuffer())
    return str(path)

def photo_uploader(key):
    return st.file_uploader("上传照片证据 / Ladda upp bildbevis", type=["jpg","jpeg","png","webp"], key=key)

def show_table(table_name, title):
    df = read_table(table_name)
    st.subheader(title)
    st.dataframe(df, width="stretch")
    if not df.empty:
        st.download_button("下载 CSV / Ladda ner CSV", df.to_csv(index=False).encode("utf-8-sig"), f"{table_name}.csv", "text/csv", key=f"dl_{table_name}")

def active_staff_options():
    df = read_table("staff")
    opts = df[df["active"]=="Ja / 是"]["name"].tolist() if not df.empty else []
    return opts + ["其他 / Annat"]

def select_with_other(label, options, key):
    v = st.selectbox(label, options, key=key)
    if v == "其他 / Annat":
        return st.text_input(label + " - 其他 / Annat", key=key+"_other")
    return v

def material_options():
    opts = []
    for cat, items in RAW_MATERIALS.items():
        opts += [f"{i} [{cat}]" for i in items]
    opts += ["其他 / Annat"]
    return opts

def base_url():
    # Works for cloud/local display; can be replaced by safety.yotea.se later.
    return st.session_state.get("base_url", "http://localhost:8501")

def item_status(use_by):
    try:
        d = datetime.fromisoformat(use_by).date()
    except Exception:
        return "未知 / Unknown"
    days = (d - date.today()).days
    if days < 0: return "🔴 已过期 / Utgånget"
    if days <= 3: return "🟠 快到期 / Går snart ut"
    return "🟢 可使用 / OK"

def make_item_id(product_name):
    prefix = ''.join([c for c in product_name.upper() if c.isalnum()])[:4] or "ITEM"
    return f"{prefix}{datetime.now().strftime('%y%m%d')}{uuid.uuid4().hex[:4].upper()}"

def qr_img_data_url(text):
    import qrcode
    from io import BytesIO
    img = qrcode.make(text)
    buf = BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("utf-8")

def print_label_html(product, opened_at, use_by, staff, batch, item_id, qr_url):
    qr = qr_img_data_url(qr_url)
    return f"""
    <html>
    <head>
    <style>
    @page {{ size: 40mm 60mm; margin: 2mm; }}
    body {{ width: 40mm; height: 60mm; font-family: Arial, sans-serif; margin: 0; padding: 2mm; box-sizing: border-box; }}
    .brand {{ text-align:center; font-size:13px; font-weight:bold; letter-spacing:1px; }}
    .product {{ text-align:center; font-size:11px; font-weight:bold; margin:2mm 0; }}
    .row {{ font-size:8px; margin:1mm 0; }}
    .big {{ font-size:10px; font-weight:bold; }}
    .qr {{ text-align:center; margin-top:1mm; }}
    img {{ width:16mm; height:16mm; }}
    .small {{ font-size:6px; text-align:center; }}
    </style>
    </head>
    <body>
      <div class="brand">YOTEA</div>
      <div class="product">{product}</div>
      <div class="row">OPEN / 开封:<br><span class="big">{opened_at}</span></div>
      <div class="row">USE BY / 效期:<br><span class="big">{use_by}</span></div>
      <div class="row">STAFF: {staff}</div>
      <div class="row">BATCH: {batch}</div>
      <div class="qr"><img src="{qr}"/></div>
      <div class="small">{item_id}</div>
      <script>window.print();</script>
    </body>
    </html>
    """

def get_active_equipment():
    df = read_table("equipment_settings")
    return df[df["active"]=="Ja / 是"].sort_values("equipment_name") if not df.empty else df

def temp_status(temp, min_temp, max_temp):
    return "OK" if min_temp <= temp <= max_temp else "偏差 / Avvikelse"

def create_temperature_record(equipment_row, temp, checked_by, action, photo):
    status = temp_status(float(temp), float(equipment_row["min_temp"]), float(equipment_row["max_temp"]))
    if status != "OK" and not action.strip():
        st.error("温度超限时必须填写纠正措施 / Vid temperaturavvikelse måste korrigerande åtgärd anges.")
        return
    insert("temperature_logs", {
        "created_at": now(), "equipment": equipment_row["equipment_name"], "equipment_type": equipment_row["equipment_type"],
        "min_temp": equipment_row["min_temp"], "max_temp": equipment_row["max_temp"], "temperature": temp,
        "checked_by": checked_by, "status": status, "corrective_action": action, "photo_path": photo
    })
    st.success(f"已保存 / Sparad. 状态 / Status: {status}")

def opened_due_df():
    df = read_table("opened_items")
    if df.empty: return df
    df["status_now"] = df["use_by"].apply(item_status)
    return df

def get_reminder_status(row):
    if row["active"] != "Ja / 是": return "未启用 / Inaktiv"
    today = date.today()
    try: start = datetime.strptime(row["start_date"], "%Y-%m-%d").date()
    except Exception: start = today
    if today < start: return "未开始 / Inte startad"
    last_done = None
    if row["last_completed_at"]:
        try: last_done = datetime.fromisoformat(row["last_completed_at"]).date()
        except Exception: pass
    if row["frequency"] == "每日 / Dagligen":
        return "今日已完成 / Klar idag" if last_done == today else "今日待完成 / Ska göras idag"
    if row["frequency"] == "每周 / Varje vecka":
        return "本周已完成 / Klar denna vecka" if last_done and (today-last_done).days < 7 else "待完成 / Ska göras"
    if row["frequency"] == "每月 / Varje månad":
        return "本月已完成 / Klar denna månad" if last_done and last_done.year==today.year and last_done.month==today.month else "待完成 / Ska göras"
    return "需检查 / Kontrollera"

def mark_reminder_completed(reminder_id, staff, notes, photo):
    conn = connect()
    t = now()
    conn.execute("INSERT INTO reminder_completions (reminder_id, completed_at, completed_by, notes, photo_path) VALUES (?, ?, ?, ?, ?)", (reminder_id, t, staff, notes, photo))
    conn.execute("UPDATE reminders SET last_completed_at=? WHERE id=?", (t, reminder_id))
    conn.commit(); conn.close()

init_db()
st.set_page_config(page_title="YOTEA Food Safety v2", layout="wide")
st.title("YOTEA Professional v2 食品安全系统 / Egenkontroll")
st.caption("奶茶店实战版：开店/闭店、温度、开封效期、QR 溯源、40×60 标签、照片、Kommun 检查模式。")

menu = st.sidebar.radio("模块 / Modul", [
    "首页 / Dashboard", "开店/闭店检查 / Opening & Closing", "员工管理 / Personal",
    "设备设置 / Utrustning", "温度记录 / Temperatur", "开封效期标签 / Öppningsetiketter",
    "QR 溯源 / QR Spårbarhet", "收货检查 / Varumottagning", "产品配方追溯 / Receptspårbarhet",
    "清洁消毒 / Rengöring", "过敏原 / Allergener", "虫害检查 / Skadedjur",
    "废弃物 / Avfall", "员工培训 / Utbildning", "偏差整改 / Avvikelser",
    "HACCP", "提醒 / Påminnelser", "Kommun 检查模式 / Kontrollvy", "导出 / Export"
])

if menu == "首页 / Dashboard":
    st.header("今日状态 / Dagens status")
    c1,c2,c3,c4 = st.columns(4)
    temp = read_table("temperature_logs")
    today_temp = temp[temp["created_at"].str.startswith(today_str())] if not temp.empty else temp
    c1.metric("今日温度记录 / Temperatur idag", len(today_temp))
    openitems = opened_due_df()
    expiring = 0 if openitems.empty else len(openitems[openitems["status_now"].str.contains("快到期|已过期", regex=True)])
    c2.metric("快到期/过期 / Går ut", expiring)
    checklist = read_table("checklist_runs")
    today_checks = checklist[checklist["created_at"].str.startswith(today_str())] if not checklist.empty else checklist
    c3.metric("今日开闭店检查 / Checklistor idag", len(today_checks))
    dev = read_table("deviations")
    c4.metric("未关闭偏差 / Öppna avvikelser", 0 if dev.empty else len(dev[dev["closed"]!="Ja / 是"]))

    if expiring:
        st.warning("有产品快到期或已过期 / Det finns produkter som går ut snart eller redan gått ut.")
        st.dataframe(openitems[openitems["status_now"].str.contains("快到期|已过期", regex=True)][["item_id","product_name","use_by","opened_by","status_now"]], width="stretch")
    show_table("temperature_logs", "最近温度记录 / Senaste temperaturjournal")

elif menu == "员工管理 / Personal":
    st.header("员工管理 / Personalhantering")
    with st.form("staff_form"):
        name = st.text_input("员工姓名 / Namn")
        role = st.selectbox("角色 / Roll", ["Admin", "Manager", "Staff"])
        active = st.selectbox("启用 / Aktiv?", YES_NO)
        if st.form_submit_button("保存员工 / Spara personal"):
            if name.strip():
                insert("staff", {"name": name.strip(), "role": role, "active": active, "created_at": now()})
                st.success("已保存 / Sparad.")
    show_table("staff", "员工列表 / Personallista")

elif menu == "设备设置 / Utrustning":
    st.header("设备设置 / Utrustningsinställningar")
    with st.form("equipment_form"):
        equipment_name = st.text_input("设备名称 / Utrustningsnamn", "冰箱 1 / Kyl 1")
        equipment_type = st.selectbox("设备类型 / Typ", ["冰箱 / Kyl", "冷冻柜 / Frys", "冷藏展示柜 / Kyldisk", "制冰机 / Ismaskin", "奶盖机 / Cheese foam machine", "封口机 / Sealing machine", "咖啡机 / Kaffemaskin", "其他 / Annat"])
        default_min, default_max = (-30.0, -18.0) if equipment_type=="冷冻柜 / Frys" else (0.0, 8.0)
        col1,col2 = st.columns(2)
        min_temp = col1.number_input("最低允许温度 °C / Lägsta temperatur", value=default_min, step=0.5)
        max_temp = col2.number_input("最高允许温度 °C / Högsta temperatur", value=default_max, step=0.5)
        location = st.text_input("位置 / Placering")
        active = st.selectbox("启用 / Aktiv?", YES_NO)
        notes = st.text_area("备注 / Anteckningar")
        if st.form_submit_button("保存 / Spara"):
            if min_temp > max_temp: st.error("温度范围错误 / Fel temperaturintervall.")
            else:
                insert("equipment_settings", {"created_at":now(),"equipment_name":equipment_name,"equipment_type":equipment_type,"min_temp":min_temp,"max_temp":max_temp,"location":location,"active":active,"notes":notes})
                st.success("已保存 / Sparad.")
    show_table("equipment_settings", "设备列表 / Utrustningslista")

elif menu == "温度记录 / Temperatur":
    st.header("温度记录 / Temperaturkontroll")
    eq = get_active_equipment()
    if eq.empty:
        st.warning("请先添加设备 / Lägg först till utrustning.")
    else:
        with st.form("temp_form"):
            options = [f"{r['equipment_name']} | {r['equipment_type']} | {r['min_temp']}–{r['max_temp']}°C" for _, r in eq.iterrows()]
            selected = st.selectbox("设备 / Utrustning", options)
            row = eq.iloc[options.index(selected)]
            temp = st.number_input("实际温度 °C / Uppmätt temperatur", value=4.0, step=0.1)
            staff = select_with_other("检查人 / Kontrollerad av", active_staff_options(), "temp_staff")
            predicted = temp_status(float(temp), float(row["min_temp"]), float(row["max_temp"]))
            st.info(f"自动判断 / Automatisk status: {predicted}")
            action = ""
            if predicted != "OK":
                action = select_with_other("纠正措施 / Korrigerande åtgärd", CORRECTIVE_ACTIONS, "temp_action")
            else:
                action = st.text_area("备注/可选纠正措施 / Anteckning", "")
            photo = photo_uploader("temp_photo")
            if st.form_submit_button("保存 / Spara"):
                create_temperature_record(row, temp, staff, action, save_uploaded_file(photo, "temperature"))
    show_table("temperature_logs", "温度记录 / Temperaturjournal")

elif menu == "开店/闭店检查 / Opening & Closing":
    st.header("开店/闭店一键检查 / Opening & Closing Checklist")
    checklist_type = st.radio("类型 / Typ", ["开店检查 / Opening check", "闭店检查 / Closing check"])
    staff = select_with_other("负责人 / Ansvarig", active_staff_options(), "check_staff")
    items_open = ["冰箱温度 / Kyltemperatur", "冷冻柜温度 / Frystemperatur", "制冰机检查 / Ismaskin", "奶盖机检查 / Cheese foam machine", "原料日期检查 / Datumkontroll", "吧台卫生 / Barhygien"]
    items_close = ["地面清洁 / Golvrengöring", "垃圾处理 / Avfall", "原料封存 / Förslut ingredienser", "冰箱复查 / Kylkontroll", "消毒确认 / Desinfektion"]
    items = items_open if checklist_type.startswith("开店") else items_close
    completed_items = []
    for item in items:
        if st.checkbox(item, key=item):
            completed_items.append(item)
    issues = st.text_area("问题/偏差 / Problem eller avvikelser")
    photo = photo_uploader("checklist_photo")
    if st.button("保存检查 / Spara checklist"):
        completed = "Ja / 是" if len(completed_items)==len(items) and not issues.strip() else "Nej / 否"
        insert("checklist_runs", {"created_at":now(),"checklist_type":checklist_type,"staff_name":staff,"completed":completed,"issues":issues,"photo_path":save_uploaded_file(photo,"checklist")})
        st.success("已保存 / Sparad.")
    show_table("checklist_runs", "开闭店记录 / Checklistjournal")

elif menu == "开封效期标签 / Öppningsetiketter":
    st.header("开封效期标签 / Öppningsetiketter")
    st.session_state["base_url"] = st.text_input("系统网址 / System URL", value=base_url(), help="本地可用 http://localhost:8501；上线后改成 Streamlit/GitHub 部署网址或 safety.yotea.se")
    with st.form("open_item_form"):
        category_rule = st.selectbox("效期规则 / Hållbarhetsregel", list(SHELF_RULES.keys()))
        days = st.number_input("开封后有效天数 / Dagar efter öppning", value=int(SHELF_RULES[category_rule]), min_value=0, step=1)
        product_name = select_with_other("产品 / Produkt", material_options(), "open_product")
        supplier = select_with_other("供应商 / Leverantör", SUPPLIERS, "open_supplier")
        batch_no = st.text_input("批次号 / Batchnummer", value=datetime.now().strftime("%y%m%d"))
        opened_at = st.datetime_input("开封时间 / Öppningstid", datetime.now())
        use_by = opened_at + timedelta(days=int(days))
        opened_by = select_with_other("开封人 / Öppnad av", active_staff_options(), "open_staff")
        notes = st.text_area("备注 / Anteckningar")
        photo = photo_uploader("open_photo")
        if st.form_submit_button("生成记录和标签 / Skapa post och etikett"):
            item_id = make_item_id(product_name)
            qr_url = base_url() + "?" + urlencode({"trace": item_id})
            insert("opened_items", {"item_id":item_id,"created_at":now(),"product_category":category_rule,"product_name":product_name,"supplier":supplier,"batch_no":batch_no,"opened_at":opened_at.isoformat(timespec="minutes"),"use_by":use_by.isoformat(timespec="minutes"),"opened_by":opened_by,"status":item_status(use_by.isoformat(timespec="minutes")),"notes":notes,"qr_url":qr_url,"photo_path":save_uploaded_file(photo,"opened")})
            st.session_state["last_label"] = {"product":product_name,"opened_at":opened_at.strftime("%Y-%m-%d %H:%M"),"use_by":use_by.strftime("%Y-%m-%d %H:%M"),"staff":opened_by,"batch":batch_no,"item_id":item_id,"qr_url":qr_url}
            st.success(f"已生成 / Skapad: {item_id}")

    if "last_label" in st.session_state:
        lab = st.session_state["last_label"]
        st.subheader("40×60 标签预览 / Etikettförhandsvisning")
        st.markdown(print_label_html(**lab), unsafe_allow_html=True)
        html = print_label_html(**lab)
        st.download_button("下载打印 HTML / Ladda ner utskriftsfil", html.encode("utf-8"), f"label_{lab['item_id']}.html", "text/html")
        st.info("XP-80T：下载 HTML 后用浏览器打开并打印，纸张设为 40×60mm。云端网页不能直接控制本地 USB 打印机，这是浏览器安全限制。")
    df = opened_due_df()
    if not df.empty:
        st.dataframe(df, width="stretch")

elif menu == "QR 溯源 / QR Spårbarhet":
    st.header("QR 溯源 / QR Spårbarhet")
    trace_id = st.query_params.get("trace", "")
    manual = st.text_input("输入/扫码得到的 ID / Ange ID", value=trace_id)
    df = opened_due_df()
    if manual and not df.empty:
        hit = df[df["item_id"]==manual]
        if not hit.empty:
            r = hit.iloc[0]
            st.success(r["status_now"])
            st.write(f"**产品 / Produkt:** {r['product_name']}")
            st.write(f"**批次 / Batch:** {r['batch_no']}")
            st.write(f"**供应商 / Leverantör:** {r['supplier']}")
            st.write(f"**开封 / Öppnad:** {r['opened_at']}")
            st.write(f"**效期 / Use by:** {r['use_by']}")
            st.write(f"**员工 / Personal:** {r['opened_by']}")
            st.write(f"**备注 / Anteckningar:** {r['notes']}")
        else:
            st.error("未找到记录 / Ingen post hittades.")
    show_table("opened_items", "开封记录 / Öppnade produkter")

elif menu == "收货检查 / Varumottagning":
    st.header("收货检查 / Varumottagning")
    with st.form("receiving_form"):
        supplier = select_with_other("供应商 / Leverantör", SUPPLIERS, "rec_supplier")
        cat = st.selectbox("类别 / Kategori", PRODUCT_CATEGORIES)
        product = select_with_other("产品 / Produkt", RAW_MATERIALS.get(cat, []) + ["其他 / Annat"], "rec_product")
        batch = st.text_input("批次号 / Batchnummer")
        expiry = st.date_input("保质期 / Bäst före")
        delivery_temp = st.number_input("到货温度 / Leveranstemperatur", value=4.0, step=0.1)
        packaging = st.selectbox("包装 / Förpackning", ["完好 / OK", "轻微损坏 / Mindre skada", "严重损坏 / Allvarlig skada"])
        accepted = st.selectbox("是否接收 / Godkänd?", YES_NO)
        staff = select_with_other("检查人 / Kontrollerad av", active_staff_options(), "rec_staff")
        notes = st.text_area("备注 / Anteckningar")
        photo = photo_uploader("rec_photo")
        if st.form_submit_button("保存 / Spara"):
            insert("receiving_checks", {"created_at":now(),"supplier":supplier,"product_category":cat,"product":product,"batch_no":batch,"expiry_date":str(expiry),"delivery_temp":delivery_temp,"packaging_ok":packaging,"accepted":accepted,"checked_by":staff,"notes":notes,"photo_path":save_uploaded_file(photo,"receiving")})
            st.success("已保存 / Sparad.")
    show_table("receiving_checks", "收货记录 / Varumottagning")

elif menu == "产品配方追溯 / Receptspårbarhet":
    st.header("产品配方追溯 / Receptspårbarhet")
    with st.form("recipe_form"):
        menu_product = select_with_other("菜单产品 / Menyprodukt", MENU_PRODUCTS, "recipe_menu")
        ingredient = select_with_other("原料 / Ingrediens", material_options(), "recipe_ing")
        category = st.selectbox("类别 / Kategori", PRODUCT_CATEGORIES)
        notes = st.text_area("备注 / Anteckningar")
        if st.form_submit_button("保存关联 / Spara koppling"):
            insert("product_recipe", {"menu_product":menu_product,"ingredient":ingredient,"category":category,"notes":notes})
            st.success("已保存 / Sparad.")
    batch_search = st.text_input("按原料/批次搜索影响产品 / Sök påverkat sortiment")
    if batch_search:
        rec = read_table("product_recipe")
        openitems = read_table("opened_items")
        st.subheader("相关菜单产品 / Relaterade menyprodukter")
        st.dataframe(rec[rec.apply(lambda x: batch_search.lower() in str(x).lower(), axis=1)], width="stretch")
        st.subheader("相关开封批次 / Relaterade öppnade batcher")
        st.dataframe(openitems[openitems.apply(lambda x: batch_search.lower() in str(x).lower(), axis=1)], width="stretch")
    show_table("product_recipe", "产品-原料关联 / Receptkopplingar")

elif menu == "清洁消毒 / Rengöring":
    st.header("清洁消毒 / Rengöring")
    with st.form("cleaning_form"):
        area = select_with_other("区域 / Område", CLEANING_AREAS, "clean_area")
        task = select_with_other("任务 / Uppgift", ["表面清洁 / Ytrengöring", "消毒 / Desinfektion", "深度清洁 / Djuprengöring", "排水口清洁 / Avlopp", "制冰机清洁 / Ismaskin", "垃圾桶清洁 / Avfallskärl", "其他 / Annat"], "clean_task")
        chemical = select_with_other("清洁剂 / Rengöringsmedel", ["食品表面消毒剂 / Food surface disinfectant", "酒精喷雾 / Alcohol spray", "地面清洁剂 / Floor cleaner", "漂白剂 / Bleach", "其他 / Annat"], "clean_chem")
        completed = st.selectbox("完成 / Utförd?", YES_NO)
        staff = select_with_other("完成人 / Utförd av", active_staff_options(), "clean_staff")
        notes = st.text_area("备注 / Anteckningar")
        photo = photo_uploader("clean_photo")
        if st.form_submit_button("保存 / Spara"):
            insert("cleaning_disinfection", {"created_at":now(),"area":area,"task":task,"chemical":chemical,"completed":completed,"completed_by":staff,"notes":notes,"photo_path":save_uploaded_file(photo,"clean")})
            st.success("已保存 / Sparad.")
    show_table("cleaning_disinfection", "清洁记录 / Rengöringsjournal")

elif menu == "过敏原 / Allergener":
    st.header("过敏原 / Allergener")
    with st.form("allergen_form"):
        product = select_with_other("产品 / Produkt", MENU_PRODUCTS, "allergen_product")
        allergens = st.multiselect("EU 过敏原 / Allergener", ["牛奶 / Mjölk","鸡蛋 / Ägg","麸质 / Gluten","坚果 / Nötter","花生 / Jordnötter","大豆 / Soja","芝麻 / Sesam","亚硫酸盐 / Sulfit","鱼 / Fisk","甲壳类 / Skaldjur","芹菜 / Selleri","芥末 / Senap","羽扇豆 / Lupin","软体动物 / Blötdjur"])
        may = st.text_input("可能含有 / Kan innehålla")
        staff = select_with_other("更新人 / Uppdaterad av", active_staff_options(), "allergen_staff")
        notes = st.text_area("备注 / Anteckningar")
        photo = photo_uploader("allergen_photo")
        if st.form_submit_button("保存 / Spara"):
            insert("allergens", {"created_at":now(),"product":product,"allergens":", ".join(allergens),"may_contain":may,"updated_by":staff,"notes":notes,"photo_path":save_uploaded_file(photo,"allergen")})
            st.success("已保存 / Sparad.")
    show_table("allergens", "过敏原记录 / Allergenregister")

elif menu == "虫害检查 / Skadedjur":
    st.header("虫害检查 / Skadedjur")
    with st.form("pest_form"):
        area = select_with_other("区域 / Område", CLEANING_AREAS, "pest_area")
        signs = select_with_other("发现情况 / Tecken", PEST_SIGNS, "pest_signs")
        action = select_with_other("措施 / Åtgärd", ["无需措施 / Ingen åtgärd", "已清洁 / Rengjort", "放置诱捕 / Fälla placerad", "联系 pest control / Kontakta skadedjursfirma", "丢弃产品 / Kassera produkt", "加强监控 / Ökad kontroll", "其他 / Annat"], "pest_action")
        staff = select_with_other("检查人 / Kontrollerad av", active_staff_options(), "pest_staff")
        notes = st.text_area("备注 / Anteckningar")
        photo = photo_uploader("pest_photo")
        if st.form_submit_button("保存 / Spara"):
            insert("pest_control", {"created_at":now(),"area":area,"signs_found":signs,"action_taken":action,"checked_by":staff,"notes":notes,"photo_path":save_uploaded_file(photo,"pest")})
            st.success("已保存 / Sparad.")
    show_table("pest_control", "虫害记录 / Skadedjursjournal")

elif menu == "废弃物 / Avfall":
    st.header("废弃物 / Avfall")
    with st.form("waste_form"):
        waste_type = st.selectbox("类型 / Typ", ["食品废弃物 / Matavfall", "包装 / Förpackning", "过期产品 / Utgången produkt", "其他 / Annat"])
        product = select_with_other("产品 / Produkt", material_options()+MENU_PRODUCTS, "waste_prod")
        qty = st.text_input("数量 / Mängd")
        reason = select_with_other("原因 / Orsak", WASTE_REASONS, "waste_reason")
        staff = select_with_other("处理人 / Hanterad av", active_staff_options(), "waste_staff")
        notes = st.text_area("备注 / Anteckningar")
        photo = photo_uploader("waste_photo")
        if st.form_submit_button("保存 / Spara"):
            insert("waste_logs", {"created_at":now(),"waste_type":waste_type,"product":product,"quantity":qty,"reason":reason,"handled_by":staff,"notes":notes,"photo_path":save_uploaded_file(photo,"waste")})
            st.success("已保存 / Sparad.")
    show_table("waste_logs", "废弃物记录 / Avfallsjournal")

elif menu == "员工培训 / Utbildning":
    st.header("员工培训 / Personalutbildning")
    with st.form("training_form"):
        staff_name = select_with_other("员工 / Personal", active_staff_options(), "train_staff")
        topic = select_with_other("主题 / Ämne", ["食品卫生 / Livsmedelshygien","手部卫生 / Handhygien","温度控制 / Temperaturkontroll","HACCP","过敏原 / Allergener","清洁消毒 / Rengöring","虫害控制 / Skadedjur","收货流程 / Varumottagning","追溯流程 / Spårbarhet","其他 / Annat"], "train_topic")
        training_date = st.date_input("日期 / Datum", date.today())
        trainer = select_with_other("培训人 / Utbildare", active_staff_options(), "trainer")
        confirmed = st.selectbox("确认 / Bekräftad?", YES_NO)
        notes = st.text_area("备注 / Anteckningar")
        photo = photo_uploader("train_photo")
        if st.form_submit_button("保存 / Spara"):
            insert("staff_training", {"created_at":now(),"staff_name":staff_name,"topic":topic,"training_date":str(training_date),"trainer":trainer,"confirmed":confirmed,"notes":notes,"photo_path":save_uploaded_file(photo,"training")})
            st.success("已保存 / Sparad.")
    show_table("staff_training", "培训记录 / Utbildningsjournal")

elif menu == "偏差整改 / Avvikelser":
    st.header("偏差与纠正措施 / Avvikelser")
    with st.form("dev_form"):
        cat = st.selectbox("类别 / Kategori", ["温度 / Temperatur","收货 / Varumottagning","清洁 / Rengöring","追溯 / Spårbarhet","过敏原 / Allergener","虫害 / Skadedjur","废弃物 / Avfall","HACCP","其他 / Annat"])
        desc = st.text_area("描述 / Beskrivning")
        risk = st.selectbox("风险 / Risk", ["🟢 低 / Låg","🟠 中 / Medel","🔴 高 / Hög"])
        action = select_with_other("纠正措施 / Korrigerande åtgärd", CORRECTIVE_ACTIONS, "dev_action")
        resp = select_with_other("负责人 / Ansvarig", active_staff_options(), "dev_resp")
        deadline = st.date_input("截止 / Deadline")
        closed = st.selectbox("关闭 / Stängd?", ["Nej / 否","Ja / 是"])
        notes = st.text_area("备注 / Anteckningar")
        photo = photo_uploader("dev_photo")
        if st.form_submit_button("保存 / Spara"):
            insert("deviations", {"created_at":now(),"category":cat,"description":desc,"risk_level":risk,"corrective_action":action,"responsible_person":resp,"deadline":str(deadline),"closed":closed,"closed_at":now() if closed=="Ja / 是" else "","notes":notes,"photo_path":save_uploaded_file(photo,"deviation")})
            st.success("已保存 / Sparad.")
    show_table("deviations", "偏差记录 / Avvikelsejournal")

elif menu == "HACCP":
    st.header("HACCP 控制点 / HACCP-kontrollpunkter")
    with st.form("haccp_form"):
        step = st.text_input("流程 / Processteg")
        hazard = st.text_area("危害 / Fara")
        control = st.text_area("控制措施 / Kontrollåtgärd")
        limit = st.text_input("限值 / Gränsvärde")
        monitoring = st.text_area("监控 / Övervakning")
        action = st.text_area("纠正措施 / Korrigerande åtgärd")
        resp = select_with_other("负责人 / Ansvarig", active_staff_options(), "haccp_resp")
        photo = photo_uploader("haccp_photo")
        if st.form_submit_button("保存 / Spara"):
            insert("haccp_points", {"process_step":step,"hazard":hazard,"control_measure":control,"limit_value":limit,"monitoring":monitoring,"corrective_action":action,"responsible_person":resp,"photo_path":save_uploaded_file(photo,"haccp")})
            st.success("已保存 / Sparad.")
    show_table("haccp_points", "HACCP 记录 / HACCP-journal")

elif menu == "提醒 / Påminnelser":
    st.header("提醒 / Påminnelser")
    with st.form("reminder_form"):
        title = st.text_input("标题 / Titel")
        module = st.selectbox("模块 / Modul", ["温度 / Temperatur","开店 / Opening","闭店 / Closing","清洁 / Rengöring","虫害 / Skadedjur","库存日期 / Datumkontroll","HACCP","其他 / Annat"])
        freq = st.selectbox("频率 / Frekvens", ["每日 / Dagligen","每周 / Varje vecka","每月 / Varje månad"])
        start = st.date_input("开始 / Start", date.today())
        timev = st.time_input("时间 / Tid")
        resp = select_with_other("负责人 / Ansvarig", active_staff_options(), "rem_resp")
        active = st.selectbox("启用 / Aktiv?", YES_NO)
        notes = st.text_area("备注 / Anteckningar")
        if st.form_submit_button("保存 / Spara"):
            insert("reminders", {"created_at":now(),"title":title,"module":module,"frequency":freq,"start_date":str(start),"reminder_time":str(timev),"responsible_person":resp,"active":active,"last_completed_at":"","notes":notes})
            st.success("已保存 / Sparad.")
    df = read_table("reminders")
    if not df.empty:
        df["status"] = df.apply(get_reminder_status, axis=1)
        st.dataframe(df, width="stretch")
        rid = st.selectbox("完成提醒 ID / Markera ID", df["id"].tolist())
        staff = select_with_other("完成人 / Utförd av", active_staff_options(), "rem_done_staff")
        note = st.text_area("完成备注 / Anteckning")
        photo = photo_uploader("rem_photo")
        if st.button("标记完成 / Markera klar"):
            mark_reminder_completed(rid, staff, note, save_uploaded_file(photo,"reminder"))
            st.success("已完成 / Klar.")
    show_table("reminder_completions", "提醒完成记录 / Utförda påminnelser")

elif menu == "Kommun 检查模式 / Kontrollvy":
    st.header("Kommun 检查模式 / Kontrollvy")
    days = st.slider("显示最近天数 / Visa senaste dagar", 7, 90, 30)
    cutoff = datetime.now() - timedelta(days=days)
    for table, title, col in [
        ("temperature_logs","温度记录 / Temperatur","created_at"), ("cleaning_disinfection","清洁消毒 / Rengöring","created_at"),
        ("deviations","偏差整改 / Avvikelser","created_at"), ("staff_training","员工培训 / Utbildning","created_at"),
        ("pest_control","虫害检查 / Skadedjur","created_at"), ("opened_items","开封效期 / Öppnade produkter","created_at"),
        ("receiving_checks","收货检查 / Varumottagning","created_at")
    ]:
        df = read_table(table)
        if not df.empty and col in df.columns:
            df2 = df[pd.to_datetime(df[col], errors="coerce") >= cutoff]
        else:
            df2 = df
        st.subheader(title)
        st.dataframe(df2, width="stretch")

elif menu == "导出 / Export":
    st.header("导出全部记录 / Exportera alla journaler")
    for t in ["staff","equipment_settings","temperature_logs","opened_items","receiving_checks","product_recipe","cleaning_disinfection","allergens","pest_control","waste_logs","staff_training","deviations","haccp_points","reminders","reminder_completions","checklist_runs"]:
        show_table(t, t)
