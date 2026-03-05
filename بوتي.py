import telebot
import requests
import json
import io
import re
import os
import time
import uuid
from datetime import datetime, timedelta
from telebot import types
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from flask import Flask, request  # <--- التعديل: إضافة Flask

# --- Configuration ---
BOT_TOKEN = '8403487819:AAGXtTYPfDWoSChmjndw1Vp4RqYMiXGrkUI'
ADMIN_ID = 7785890104  # This is the Owner ID
DEV_RIGHTS = "@Lib_Devil"
DB_FILE = "bot_database.json"
CHANNEL_ID = "@khtab_python" 
CHANNEL_URL = "https://t.me/khtab_python"
WEB_URL = "https://devil.kesug.com/MyBOT.php"

# --- Initialize Bot ---
bot = telebot.TeleBot(BOT_TOKEN, threaded=True, num_threads=40)

# ------------------ Webhook Setup for Railway ------------------
# <--- التعديل: إعداد Flask و Webhook
app = Flask(__name__)

@app.route('/')
def index():
    return "البوت شغال!"

@app.route(f'/{BOT_TOKEN}', methods=['POST'])
def webhook():
    json_str = request.get_data().decode('UTF-8')
    update = telebot.types.Update.de_json(json_str)
    bot.process_new_updates([update])
    return 'OK', 200
# --------------------------------------------------------------

# --- Database Management ---
def load_db():
    if not os.path.exists(DB_FILE):
        return {
            "users": {}, 
            "stats": {"total_generations": 0, "langs": {}}, 
            "banned": [], 
            "reports": [],
            "vip_users": [],
            "promo_codes": [],
            "admins": [ADMIN_ID],
            "settings": {
                "maintenance": False,
                "force_sub": True
            }
        }
    with open(DB_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
        # Ensure all keys exist for backward compatibility
        if "vip_users" not in data: data["vip_users"] = []
        if "promo_codes" not in data: data["promo_codes"] = []
        if "admins" not in data: data["admins"] = [ADMIN_ID]
        if "settings" not in data: data["settings"] = {"maintenance": False, "force_sub": True}
        if "reports" not in data: data["reports"] = []
        if "banned" not in data: data["banned"] = []
        return data

def save_db(data):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

db = load_db()
user_data = {}

# --- Session for API Requests ---
session = requests.Session()
retry = Retry(connect=5, backoff_factor=0.5)
adapter = HTTPAdapter(pool_connections=100, pool_maxsize=100, max_retries=retry)
session.mount('http://', adapter)
session.mount('https://', adapter)

# --- Constants ---
EXTENSIONS = {
    "Python": "py", "Python 2.8": "py", "JavaScript": "js", "CoffeeScript": "coffee", "Java": "java",
    "C++": "cpp", "C#": "cs", "PHP": "php", "Ruby": "rb", "Go": "go",
    "Swift": "swift", "Kotlin": "kt", "TypeScript": "ts", "C": "c",
    "Objective-C": "m", "Objective-C++": "mm", "Dart": "dart", "Rust": "rs",
    "Haskell": "hs", "Elixir": "ex", "Elm": "elm", "Scala": "scala",
    "Groovy": "groovy", "Perl": "pl", "Lua": "lua", "Shell": "sh",
    "Bash": "bash", "PowerShell": "ps1", "R": "r", "MATLAB": "m",
    "VBA": "vba", "Fortran": "f90", "COBOL": "cbl", "Assembly": "asm",
    "Scratch": "sb3", "Visual Basic": "vb", "F#": "fs", "OCaml": "ml",
    "Crystal": "cr", "Nim": "nim", "Zig": "zig", "Solidity": "sol",
    "V": "v", "Hack": "hack", "Haxe": "hx", "GDScript": "gd",
    "Julia": "jl", "Tcl": "tcl", "Ada": "adb", "Awk": "awk", "ABAP": "abap", 
    "Apex": "cls", "Smalltalk": "st", "PostScript": "ps", "Prolog": "pl", 
    "Scheme": "scm", "Lisp": "lisp", "Common Lisp": "lisp", "Racket": "rkt", 
    "Squirrel": "nut", "Red": "red", "Ring": "ring", "ReasonML": "re", 
    "ReScript": "res", "Fish": "fish", "Batchfile": "bat", "Vala": "vala",
    "WebAssembly": "wasm", "GAMS": "gms", "Modula-2": "mod", "Chapel": "chpl", 
    "Io": "io", "LiveScript": "ls", "OpenCL": "cl", "Oz": "oz", "Pawn": "pwn", 
    "PureScript": "purs", "Q#": "qs", "RPG": "rpgle", "SAS": "sas",
    "Seed7": "sd7", "Simula": "sim", "Verilog": "v", "VHDL": "vhdl", 
    "Wolfram": "wl", "Xtend": "xtend", "Zsh": "zsh", "Gherkin": "feature", 
    "AutoHotkey": "ahk", "AutoIt": "au3", "Clojure": "clj", "Erlang": "erl",
    "Fantom": "fan", "Forth": "fth", "Icon": "icn", "J": "j", "JSL": "jsl",
    "LabVIEW": "vi", "Ladder Logic": "ld", "Logo": "lgo", "MQL4": "mq4",
    "MQL5": "mq5", "Natural": "nat", "OpenEdge": "p", "Pascal": "pas",
    "PostgreSQL": "sql", "Rexx": "rexx", "SPARQL": "rq", "SQL": "sql",
    "Turing": "t", "XQuery": "xq", "YAML": "yml", "ActionScript": "as",
    "Agda": "agda", "Alloy": "als", "Ampl": "mod", "ANTLR": "g4",
    "ApacheConf": "conf", "AppleScript": "applescript", "Arc": "arc",
    "Arduino": "ino", "AsciiDoc": "adoc", "ASP.NET": "aspx", "AspectJ": "aj",
    "Augeas": "aug", "Avenue": "ave", "Ballerina": "bal", "Befunge": "be",
    "Bison": "y", "BitBake": "bb", "Blade": "blade.php", "BlitzBasic": "bb",
    "Brightscript": "brs", "Bro": "bro", "C-ObjDump": "c-objdump", "C2hs": "chs",
    "Cap'n Proto": "capnp", "CartoCSS": "mss", "Ceylon": "ceylon", "Chapel": "chpl",
    "Charity": "ch", "ChucK": "ck", "Cirru": "cirru", "Clarion": "clw",
    "Clean": "icl", "Click": "click", "CLIPS": "clp", "CMake": "cmake",
    "ColdFusion": "cfm", "Cool": "cl", "Coq": "v", "Creole": "creole",
    "Csound": "orc", "CSS": "css", "CSV": "csv", "Cuda": "cu", "Cycript": "cy",
    "Cython": "pyx", "D": "d", "Darcs Patch": "dpatch", "Diff": "diff",
    "DIGITAL Command Language": "com", "DM": "dm", "Docker": "dockerfile",
    "Dogescript": "djs", "DTrace": "d", "Dylan": "dylan", "E": "e",
    "EBNF": "ebnf", "ECL": "ecl", "Eiffel": "e", "EJS": "ejs", "EQ": "eq",
    "Factor": "factor", "Fancy": "fy", "Fgl": "fgl", "FLUX": "fx",
    "Formatted": "for", "FreeMarker": "ftl", "G-Code": "gcode", "Genshi": "gms",
    "Gentoo Ebuild": "ebuild", "GLSL": "glsl", "Gnuplot": "p", "Golo": "golo",
    "Gosu": "gs", "Grace": "grace", "GraphQL": "graphql", "Graphviz": "dot",
    "Haml": "haml", "Handlebars": "hbs", "Harbour": "prg", "Haxe": "hx",
    "HCL": "hcl", "HLSL": "hlsl", "HTML": "html", "Hy": "hy", "HyPhy": "bf",
    "IDL": "idl", "Idris": "idr", "Inform 7": "ni", "Inno Setup": "iss",
    "Ioke": "ik", "Isabelle": "thy", "JFlex": "flex", "JSON": "json",
    "JSX": "jsx", "Julia": "jl", "Kaitai Struct": "ksy", "KiCad": "kicad_pcb",
    "Kit": "kit", "KRL": "krl", "Lasso": "lasso", "Latte": "latte",
    "Lean": "lean", "Less": "less", "Lex": "l", "LFE": "lfe", "Lighttpd": "conf",
    "LilyPond": "ly", "Limbo": "b", "Liquid": "liquid", "LiveScript": "ls",
    "LLVM": "ll", "Logos": "xm", "Logtalk": "lgt", "LookML": "lookml",
    "LoomScript": "ls", "LSL": "lsl", "M": "m", "M4": "m4", "Makefile": "mk",
    "Mako": "mako", "Markdown": "md", "Marko": "marko", "Mask": "mask",
    "Max": "maxpat", "MediaWiki": "mediawiki", "Mercury": "m", "Meson": "meson",
    "Metal": "metal", "MiniD": "minid", "Mirah": "druby", "Modelica": "mo",
    "Module Management System": "mms", "Monkey": "monkey", "Moocode": "moo",
    "MoonScript": "moon", "MTML": "mtml", "mupad": "mu", "Myghty": "myt",
    "NCL": "ncl", "Nearley": "ne", "Nemerle": "n", "NetLinx": "axs",
    "NetLogo": "nlogo", "Nextflow": "nf", "Nginx": "conf", "Nit": "nit",
    "Nix": "nix", "NSIS": "nsi", "Nu": "nu", "NumPy": "numpy", "ObjDump": "objdump",
    "Omgrofl": "omgrofl", "Opa": "opa", "Opal": "opal", "OpenRC": "openrc",
    "OpenSCAD": "scad", "Org": "org", "Ox": "ox", "Oxygene": "oxygene",
    "P4": "p4", "Pan": "pan", "Papyrus": "psc", "Parrot": "pir", "Pep8": "pep",
    "Pic": "pic", "Pickle": "pkl", "PicoLisp": "l", "PigLatin": "pig",
    "Pike": "pike", "PLpgSQL": "sql", "PLSQL": "sql", "PogoScript": "pogo",
    "Pony": "pony", "POV-Ray": "pov", "Processing": "pde", "Propeller Spin": "spin",
    "Puppet": "pp", "Pure Data": "pd", "PureBasic": "pb", "Python console": "pycon",
    "QMake": "pro", "QML": "qml", "Quake": "qc", "RDoc": "rdoc", "REALbasic": "rbbas",
    "Reason": "re", "Rebol": "reb", "RenderScript": "rs", "RobotFramework": "robot",
    "Roff": "roff", "Rouge": "rg", "RPC": "x", "RPM Spec": "spec", "RUNOFF": "rno",
    "Sage": "sage", "SaltStack": "sls", "Sass": "sass", "Scaml": "scaml",
    "SCSS": "scss", "Sed": "sed", "Self": "self", "ShaderLab": "shader",
    "Singularity": "def", "Slash": "slash", "Slice": "ice", "Slim": "slim",
    "Smali": "smali", "Smarty": "tpl", "SMT": "smt2", "SourcePawn": "sp",
    "SQF": "sqf", "SQLPL": "sql", "STON": "ston", "Stylus": "styl",
    "SuperCollider": "sc", "SVG": "svg", "SystemVerilog": "sv", "Tads": "t",
    "Tea": "tea", "Terra": "t", "TeX": "tex", "Textile": "textile",
    "Thrift": "thrift", "TI Program": "8xp", "TLA": "tla", "TOML": "toml",
    "TXL": "txl", "TypeScript": "ts", "Unified Parallel C": "upc", "Uno": "uno",
    "UnrealScript": "uc", "UrWeb": "ur", "Vala": "vala", "VCL": "vcl",
    "VHDL": "vhd", "Vim script": "vim", "Volt": "volt", "Vue": "vue",
    "Wavefront Material": "mtl", "Wavefront Object": "obj", "WebIDL": "webidl",
    "Windows Registry": "reg", "X BitMap": "xbm", "X Font Directory": "ad",
    "X PixMap": "xpm", "X10": "x10", "xBase": "prg", "XC": "xc", "XML": "xml",
    "Xojo": "xojo_code", "XPages": "xsp", "XProc": "xpl", "XSD": "xsd",
    "XSLT": "xslt", "Xtend": "xtend", "Yacc": "y", "Zephir": "zep", "Zig": "zig"
}

# --- Helper Functions ---
def format_notes(notes):
    notes = re.sub(r'`(.*?)`', r'<code>\1</code>', notes)
    return notes

def is_admin(user_id):
    return user_id == ADMIN_ID or user_id in db.get("admins", [])

def check_subscription(user_id):
    if not db["settings"].get("force_sub", True): return True
    if user_id == ADMIN_ID: return True
    try:
        status = bot.get_chat_member(CHANNEL_ID, user_id).status
        return status in ['member', 'administrator', 'creator']
    except Exception:
        return False

def check_usage_limit(user_id):
    uid = str(user_id)
    if user_id == ADMIN_ID or user_id in db.get("vip_users", []):
        return True, 0

    user = db["users"].get(uid)
    if not user: return True, 0

    now = datetime.now()
    last_reset_str = user.get("last_reset")
    
    if not last_reset_str:
        user["last_reset"] = now.strftime("%Y-%m-%d %H:%M:%S")
        user["daily_count"] = 0
        save_db(db)
        return True, 0

    last_reset = datetime.strptime(last_reset_str, "%Y-%m-%d %H:%M:%S")
    if now - last_reset >= timedelta(hours=12):
        user["last_reset"] = now.strftime("%Y-%m-%d %H:%M:%S")
        user["daily_count"] = 0
        save_db(db)
        return True, 0

    if user.get("daily_count", 0) >= 5:
        return False, user.get("daily_count", 0)
    
    return True, user.get("daily_count", 0)

# --- Keyboards ---
def get_subscribe_keyboard():
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("Join Channel | انضم للقناة 📢", url=CHANNEL_URL))
    markup.add(types.InlineKeyboardButton("Check Join | تحقق من الانضمام ✅", callback_data="check_sub"))
    return markup

def get_start_keyboard():
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("🌐 Visit Web Portal | زيارة الموقع", url=WEB_URL),
        types.InlineKeyboardButton("💻 Select Language | اختر لغة البرمجة", callback_data="open_langs")
    )
    return markup

def get_languages_keyboard():
    markup = types.InlineKeyboardMarkup(row_width=2)
    priority = ['Python', 'Python 2.8', 'JavaScript', 'CoffeeScript', 'Java', 'C++', 'C#', 'PHP', 'Ruby', 'Go', 'Swift', 'Kotlin', 'TypeScript', 'C', 'Objective-C', 'Objective-C++', 'Dart', 'Rust', 'Haskell', 'Elixir', 'Elm', 'Scala', 'Groovy', 'Perl', 'Lua', 'Shell', 'Bash', 'PowerShell', 'R', 'MATLAB', 'VBA', 'Fortran', 'COBOL', 'Assembly', 'Scratch', 'Visual Basic', 'F#', 'OCaml', 'Crystal', 'Nim', 'Zig', 'Solidity', 'V', 'Hack', 'Haxe', 'GDScript', 'Julia', 'Tcl', 'Ada', 'Awk', 'ABAP', 'Apex', 'Smalltalk', 'PostScript', 'Prolog', 'Scheme', 'Lisp', 'Common Lisp', 'Racket', 'Squirrel', 'Red', 'Ring', 'ReasonML', 'ReScript', 'Fish', 'Batchfile', 'Vala', 'WebAssembly', 'GAMS', 'GAMS', 'Modula-2', 'Chapel', 'Io', 'LiveScript', 'OpenCL', 'Oz', 'Pawn', 'PureScript', 'Q#', 'RPG', 'SAS', 'Seed7', 'Simula', 'Verilog', 'VHDL', 'Wolfram', 'Xtend', 'Zsh', 'Gherkin', 'AutoHotkey', 'AutoIt', 'Clojure', 'Erlang', 'Fantom', 'Forth', 'Icon', 'J', 'JSL', 'LabVIEW', 'Ladder Logic', 'Logo', 'MQL4', 'MQL5', 'Natural', 'OpenEdge', 'Pascal', 'PostgreSQL', 'Rexx', 'SPARQL', 'SQL', 'Turing', 'XQuery', 'YAML', 'ActionScript', 'Agda', 'Alloy', 'Ampl', 'ANTLR', 'ApacheConf', 'AppleScript', 'Arc', 'Arduino', 'AsciiDoc', 'ASP.NET', 'AspectJ', 'Augeas', 'Avenue', 'Ballerina', 'Befunge', 'Bison', 'BitBake', 'Blade', 'BlitzBasic', 'Brightscript', 'Bro', 'C-ObjDump', 'C2hs', "Cap'n Proto", 'CartoCSS', 'Ceylon', 'Charity', 'ChucK', 'Cirru', 'Clarion', 'Clean', 'Click', 'CLIPS', 'CMake', 'ColdFusion', 'Cool', 'Coq', 'Creole', 'Csound', 'CSS', 'CSV', 'Cuda', 'Cycript', 'Cython', 'D', 'Darcs Patch', 'Diff', 'DIGITAL Command Language', 'DM', 'Docker', 'Dogescript', 'DTrace', 'Dylan', 'E', 'EBNF', 'ECL', 'Eiffel', 'EJS', 'EQ', 'Factor', 'Fancy', 'Fgl', 'FLUX', 'Formatted', 'FreeMarker', 'G-Code', 'Genshi', 'Gentoo Ebuild', 'GLSL', 'Gnuplot', 'Golo', 'Gosu', 'Grace', 'GraphQL', 'Graphviz', 'Haml', 'Handlebars', 'Harbour', 'HCL', 'HLSL', 'HTML', 'Hy', 'HyPhy', 'IDL', 'Idris', 'Inform 7', 'Inno Setup', 'Ioke', 'Isabelle', 'JFlex', 'JSON', 'JSX', 'Kaitai Struct', 'KiCad', 'Kit', 'KRL', 'Lasso', 'Latte', 'Lean', 'Less', 'Lex', 'LFE', 'Lighttpd', 'LilyPond', 'Limbo', 'Liquid', 'LLVM', 'Logos', 'Logtalk', 'LookML', 'LoomScript', 'LSL', 'M', 'M4', 'Makefile', 'Mako', 'Markdown', 'Marko', 'Mask', 'Max', 'MediaWiki', 'Mercury', 'Meson', 'Metal', 'MiniD', 'Mirah', 'Modelica', 'Module Management System', 'Monkey', 'Moocode', 'MoonScript', 'MTML', 'mupad', 'Myghty', 'NCL', 'Nearley', 'Nemerle', 'NetLinx', 'NetLogo', 'Nextflow', 'Nginx', 'Nit', 'Nix', 'NSIS', 'Nu', 'NumPy', 'ObjDump', 'Omgrofl', 'Opa', 'Opal', 'OpenRC', 'OpenSCAD', 'Org', 'Ox', 'Oxygene', 'P4', 'Pan', 'Papyrus', 'Parrot', 'Pep8', 'Pic', 'Pickle', 'PicoLisp', 'PigLatin', 'Pike', 'PLpgSQL', 'PLSQL', 'PogoScript', 'Pony', 'POV-Ray', 'Processing', 'Propeller Spin', 'Puppet', 'Pure Data', 'PureBasic', 'Python console', 'QMake', 'QML', 'Quake', 'RDoc', 'REALbasic', 'Reason', 'Rebol', 'RenderScript', 'RobotFramework', 'Roff', 'Rouge', 'RPC', 'RPM Spec', 'RUNOFF', 'Sage', 'SaltStack', 'Sass', 'Scaml', 'SCSS', 'Sed', 'Self', 'ShaderLab', 'Singularity', 'Slash', 'Slice', 'Slim', 'Smali', 'Smarty', 'SMT', 'SourcePawn', 'SQF', 'SQLPL', 'STON', 'Stylus', 'SuperCollider', 'SVG', 'SystemVerilog', 'Tads', 'Tea', 'Terra', 'TeX', 'Textile', 'Thrift', 'TI Program', 'TLA', 'TOML', 'TXL', 'Unified Parallel C', 'Uno', 'UnrealScript', 'UrWeb', 'VCL', 'Vim script', 'Volt', 'Vue', 'Wavefront Material', 'Wavefront Object', 'WebIDL', 'Windows Registry', 'X BitMap', 'X Font Directory', 'X PixMap', 'X10', 'xBase', 'XC', 'XML', 'Xojo', 'XPages', 'XProc', 'XSD', 'XSLT', 'Yacc', 'Zephir']
    others = sorted([l for l in EXTENSIONS.keys() if l not in priority])
    all_langs = priority + others
    
    buttons = [types.InlineKeyboardButton(text=f"✨ {lang}", callback_data=f"lang_{lang}") for lang in all_langs]
    markup.add(*buttons)
    markup.add(types.InlineKeyboardButton("⬅️ Back | رجوع", callback_data="main_start"))
    return markup

def get_admin_keyboard():
    markup = types.InlineKeyboardMarkup(row_width=2)
    btns = [
        types.InlineKeyboardButton("📊 Stats", callback_data="adm_cat_1"),
        types.InlineKeyboardButton("🔍 Search User", callback_data="adm_cat_2"),
        types.InlineKeyboardButton("📢 Broadcast", callback_data="adm_cat_3"),
        types.InlineKeyboardButton("💬 Msg User", callback_data="adm_cat_8"),
        types.InlineKeyboardButton("🚫 Bans", callback_data="adm_cat_4"),
        types.InlineKeyboardButton("💎 VIP", callback_data="adm_cat_6"),
        types.InlineKeyboardButton("👑 Admins", callback_data="adm_cat_9"),
        types.InlineKeyboardButton("🎫 Promo", callback_data="adm_cat_5"),
        types.InlineKeyboardButton("⚙️ Settings", callback_data="adm_cat_7"),
        types.InlineKeyboardButton("📩 Reports", callback_data="adm_cat_10"),
        types.InlineKeyboardButton("❌ Close", callback_data="adm_close")
    ]
    markup.add(*btns)
    return markup

def get_admin_sub_keyboard(category):
    markup = types.InlineKeyboardMarkup(row_width=2)
    options = {
        "1": [("Users Count", "1_1"), ("Gen Count", "1_2"), ("Daily Active", "1_3"), ("Reset All", "1_10")],
        "2": [("By ID", "2_1"), ("By Username", "2_2"), ("List All", "2_4")],
        "3": [("Text Msg", "3_1"), ("Photo Msg", "3_2")],
        "4": [("Ban User", "4_1"), ("Unban User", "4_2")],
        "5": [("Generate UUID", "5_1"), ("View Codes", "5_2"), ("Clear Codes", "5_3")],
        "6": [("Set VIP", "4_6"), ("Remove VIP", "4_7")],
        "7": [("Toggle Maint.", "7_1"), ("Toggle Force Sub", "7_2")],
        "8": [("Send Direct Msg", "8_1")],
        "9": [("Add Admin", "9_1"), ("Remove Admin", "9_2")],
        "10": [("View Reports", "10_1"), ("Reply Report", "10_2")]
    }
    btns = [types.InlineKeyboardButton(text=opt[0], callback_data=f"adm_opt_{opt[1]}") for opt in options.get(category, [])]
    markup.add(*btns)
    markup.add(types.InlineKeyboardButton("⬅️ Back | رجوع", callback_data="adm_back"))
    return markup

# --- Command Handlers ---
@bot.message_handler(commands=['start'])
def start_message(message):
    uid = str(message.from_user.id)
    
    if db["settings"].get("maintenance") and not is_admin(message.from_user.id):
        bot.send_message(message.chat.id, "🛠 <b>Bot is under Maintenance.</b>\nعذراً، البوت في وضع الصيانة حالياً.", parse_mode="HTML")
        return

    if uid not in db["users"]:
        db["users"][uid] = {
            "id": message.from_user.id,
            "username": message.from_user.username,
            "first_name": message.from_user.first_name,
            "joined": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "gen_count": 0,
            "daily_count": 0,
            "last_reset": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        save_db(db)

    if not check_subscription(message.from_user.id):
        bot.send_message(message.chat.id, "⚠️ <b>Join our channel to use this bot!</b>\nيجب عليك الانضمام لقناتنا لاستخدام البوت!", parse_mode="HTML", reply_markup=get_subscribe_keyboard())
        return

    welcome_text = (
        "<b>Welcome to AI Code Generator | مرحباً بك في مبرمج الأكواد</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "I can generate high-quality code in various languages.\n"
        "أستطيع توليد أكواد برمجية عالية الجودة بمختلف اللغات.\n\n"
        f"Developer | المطور: {DEV_RIGHTS}"
    )
    bot.send_message(message.chat.id, welcome_text, parse_mode="HTML", reply_markup=get_start_keyboard())

@bot.message_handler(commands=['get'])
def redeem_code(message):
    uid = str(message.from_user.id)
    args = message.text.split()
    if len(args) < 2:
        bot.reply_to(message, "❌ Use: /get <code>\nاستخدم: /get الكود")
        return
    
    code = args[1]
    if code in db.get("promo_codes", []):
        db["promo_codes"].remove(code)
        if uid in db["users"]:
            db["users"][uid]["daily_count"] = 0
            db["users"][uid]["last_reset"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            save_db(db)
            bot.reply_to(message, "✅ Code redeemed! Reset complete.\nتم تفعيل الكود! تم تصفير العداد.")
        else:
            bot.reply_to(message, "❌ Please /start first.\nيرجى البدء أولاً.")
    else:
        bot.reply_to(message, "❌ Invalid code.\nكود غير صالح.")

@bot.message_handler(commands=['report'])
def handle_report_cmd(message):
    uid = message.from_user.id
    text = message.text.replace("/report", "").strip()
    if not text:
        bot.reply_to(message, "❌ Please write your report after the command.\nيرجى كتابة بلاغك بعد الأمر. (مثال: /report البوت بطيء)")
        return
    
    report_id = str(uuid.uuid4())[:8]
    report_entry = {
        "report_id": report_id,
        "user_id": uid,
        "username": message.from_user.username,
        "text": text,
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    db["reports"].append(report_entry)
    save_db(db)
    
    bot.reply_to(message, f"✅ Report sent to admin! ID: <code>{report_id}</code>\nتم إرسال بلاغك للمالك! رقم البلاغ: <code>{report_id}</code>", parse_mode="HTML")
    
    # Notify Admin
    admin_text = f"🚨 <b>New Report!</b>\nFrom: {uid} (@{message.from_user.username})\nID: <code>{report_id}</code>\n\nMsg: {text}"
    bot.send_message(ADMIN_ID, admin_text, parse_mode="HTML")

@bot.message_handler(commands=['admin'])
def admin_panel(message):
    if not is_admin(message.from_user.id): return
    bot.send_message(message.chat.id, "⚙️ <b>Admin Control Center | لوحة التحكم</b>", parse_mode="HTML", reply_markup=get_admin_keyboard())

# --- Callback Handlers ---
@bot.callback_query_handler(func=lambda call: call.data == "check_sub")
def handle_check_sub(call):
    if check_subscription(call.from_user.id):
        bot.answer_callback_query(call.id, "✅ Access Granted!")
        start_message(call.message)
        bot.delete_message(call.message.chat.id, call.message.message_id)
    else:
        bot.answer_callback_query(call.id, "❌ Not joined yet!\nلم تنضم بعد!", show_alert=True)

@bot.callback_query_handler(func=lambda call: call.data == "open_langs")
def handle_open_langs(call):
    bot.edit_message_text("💻 <b>Select Output Language:</b>\nاختر لغة البرمجة المطلوبة:", call.message.chat.id, call.message.message_id, parse_mode="HTML", reply_markup=get_languages_keyboard())

@bot.callback_query_handler(func=lambda call: call.data == "main_start")
def handle_main_start_back(call):
    welcome_text = (
        "<b>Welcome to AI Code Generator | مرحباً بك في مولد الأكواد</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        f"Developer | المطور: {DEV_RIGHTS}"
    )
    bot.edit_message_text(welcome_text, call.message.chat.id, call.message.message_id, parse_mode="HTML", reply_markup=get_start_keyboard())

@bot.callback_query_handler(func=lambda call: call.data.startswith("adm_"))
def handle_admin_queries(call):
    if not is_admin(call.from_user.id): return

    if call.data == "adm_back":
        bot.edit_message_text("⚙️ <b>Admin Control Center</b>", call.message.chat.id, call.message.message_id, parse_mode="HTML", reply_markup=get_admin_keyboard())
    elif call.data.startswith("adm_cat_"):
        cat = call.data.split("_")[2]
        bot.edit_message_text(f"📁 <b>Category {cat} Options</b>", call.message.chat.id, call.message.message_id, parse_mode="HTML", reply_markup=get_admin_sub_keyboard(cat))
    elif call.data.startswith("adm_opt_"):
        opt_id = call.data.replace("adm_opt_", "")
        handle_admin_options(call, opt_id)
    elif call.data == "adm_close":
        bot.delete_message(call.message.chat.id, call.message.message_id)

def handle_admin_options(call, opt_id):
    chat_id = call.message.chat.id
    # Stats
    if opt_id == "1_1":
        bot.answer_callback_query(call.id, f"Users: {len(db['users'])}", show_alert=True)
    elif opt_id == "1_2":
        bot.answer_callback_query(call.id, f"Gens: {db['stats']['total_generations']}", show_alert=True)
    elif opt_id == "1_3":
        active = sum(1 for u in db["users"].values() if u.get("daily_count", 0) > 0)
        bot.answer_callback_query(call.id, f"Active Today: {active}", show_alert=True)
    elif opt_id == "1_10":
        for u in db["users"]: db["users"][u]["daily_count"] = 0
        save_db(db)
        bot.answer_callback_query(call.id, "All limits reset.", show_alert=True)
    
    # Search
    elif opt_id == "2_1":
        msg = bot.send_message(chat_id, "Send User ID:")
        bot.register_next_step_handler(msg, process_search_id)
    elif opt_id == "2_4":
        user_list = "\n".join([f"{u}: @{db['users'][u].get('username')}" for u in db["users"]])
        bio = io.BytesIO(user_list.encode())
        bio.name = "users.txt"
        bot.send_document(chat_id, bio)

    # Broadcast
    elif opt_id == "3_1":
        msg = bot.send_message(chat_id, "Send Broadcast Text:")
        bot.register_next_step_handler(msg, process_broadcast)
    
    # Message User
    elif opt_id == "8_1":
        msg = bot.send_message(chat_id, "Send ID and Message (e.g. 12345 Hello):")
        bot.register_next_step_handler(msg, process_message_user)

    # Ban/VIP/Admins
    elif opt_id == "4_1":
        msg = bot.send_message(chat_id, "ID to Ban:")
        bot.register_next_step_handler(msg, process_ban_user)
    elif opt_id == "4_2":
        msg = bot.send_message(chat_id, "ID to Unban:")
        bot.register_next_step_handler(msg, process_unban_user)
    elif opt_id == "4_6":
        msg = bot.send_message(chat_id, "ID to Set VIP:")
        bot.register_next_step_handler(msg, process_set_vip)
    elif opt_id == "4_7":
        msg = bot.send_message(chat_id, "ID to Remove VIP:")
        bot.register_next_step_handler(msg, process_remove_vip)
    elif opt_id == "9_1":
        msg = bot.send_message(chat_id, "ID to Promote to Admin:")
        bot.register_next_step_handler(msg, process_add_admin)
    elif opt_id == "9_2":
        msg = bot.send_message(chat_id, "ID to Remove from Admins:")
        bot.register_next_step_handler(msg, process_remove_admin)

    # Codes
    elif opt_id == "5_1":
        new_code = str(uuid.uuid4())[:8]
        db["promo_codes"].append(new_code)
        save_db(db)
        bot.send_message(chat_id, f"Code: <code>{new_code}</code>", parse_mode="HTML")
    
    # Settings
    elif opt_id == "7_1":
        db["settings"]["maintenance"] = not db["settings"].get("maintenance", False)
        save_db(db)
        bot.answer_callback_query(call.id, f"Maintenance: {db['settings']['maintenance']}", show_alert=True)
    elif opt_id == "7_2":
        db["settings"]["force_sub"] = not db["settings"].get("force_sub", True)
        save_db(db)
        bot.answer_callback_query(call.id, f"Force Sub: {db['settings']['force_sub']}", show_alert=True)
    
    # Reports
    elif opt_id == "10_1":
        if not db["reports"]:
            bot.answer_callback_query(call.id, "No reports available.", show_alert=True)
            return
        report_txt = "📄 <b>Recent Reports:</b>\n\n"
        for r in db["reports"][-10:]:
            report_txt += f"ID: <code>{r['report_id']}</code> | User: {r['user_id']}\nMsg: {r['text']}\n---\n"
        bot.send_message(chat_id, report_txt, parse_mode="HTML")
    elif opt_id == "10_2":
        msg = bot.send_message(chat_id, "Send ReportID and Reply (e.g. 1a2b3c4d Done fixed):")
        bot.register_next_step_handler(msg, process_reply_report)

# --- Process Steps ---
def process_search_id(message):
    uid = message.text.strip()
    if uid in db["users"]:
        u = db["users"][uid]
        is_v = "✅" if int(uid) in db.get("vip_users", []) else "❌"
        is_a = "👑" if int(uid) in db.get("admins", []) else "👤"
        info = f"ID: {u['id']}\nUser: @{u.get('username')}\nRole: {is_a}\nVIP: {is_v}\nGens: {u.get('gen_count', 0)}"
        bot.send_message(message.chat.id, info)
    else:
        bot.send_message(message.chat.id, "Not found.")

def process_broadcast(message):
    users = list(db["users"].keys())
    success = 0
    msg_text = message.text
    for u in users:
        try:
            bot.send_message(int(u), msg_text)
            success += 1
            time.sleep(0.05)
        except: continue
    bot.send_message(message.chat.id, f"Finished: {success}/{len(users)}")

def process_message_user(message):
    try:
        parts = message.text.split(maxsplit=1)
        target_id = int(parts[0])
        txt = parts[1]
        bot.send_message(target_id, f"📩 <b>Admin Message:</b>\n{txt}", parse_mode="HTML")
        bot.send_message(message.chat.id, "✅ Message sent.")
    except: bot.send_message(message.chat.id, "❌ Error. Use format: ID Message")

def process_ban_user(message):
    try:
        uid = int(message.text)
        if uid not in db["banned"]: 
            db["banned"].append(uid)
            save_db(db)
        bot.send_message(message.chat.id, "Banned.")
    except: bot.send_message(message.chat.id, "Invalid ID.")

def process_unban_user(message):
    try:
        uid = int(message.text)
        if uid in db["banned"]: 
            db["banned"].remove(uid)
            save_db(db)
        bot.send_message(message.chat.id, "Unbanned.")
    except: bot.send_message(message.chat.id, "Invalid ID.")

def process_set_vip(message):
    try:
        uid = int(message.text)
        if uid not in db["vip_users"]:
            db["vip_users"].append(uid)
            save_db(db)
        bot.send_message(message.chat.id, f"User {uid} is now VIP.")
    except: bot.send_message(message.chat.id, "Invalid ID.")

def process_remove_vip(message):
    try:
        uid = int(message.text)
        if uid in db["vip_users"]:
            db["vip_users"].remove(uid)
            save_db(db)
        bot.send_message(message.chat.id, f"User {uid} removed from VIP.")
    except: bot.send_message(message.chat.id, "Invalid ID.")

def process_add_admin(message):
    try:
        uid = int(message.text)
        if uid not in db["admins"]:
            db["admins"].append(uid)
            save_db(db)
        bot.send_message(message.chat.id, f"User {uid} is now Admin.")
    except: bot.send_message(message.chat.id, "Invalid ID.")

def process_remove_admin(message):
    try:
        uid = int(message.text)
        if uid == ADMIN_ID:
            bot.send_message(message.chat.id, "Cannot remove Owner.")
            return
        if uid in db["admins"]:
            db["admins"].remove(uid)
            save_db(db)
        bot.send_message(message.chat.id, f"User {uid} removed from Admins.")
    except: bot.send_message(message.chat.id, "Invalid ID.")

def process_reply_report(message):
    try:
        parts = message.text.split(maxsplit=1)
        rid = parts[0]
        reply_txt = parts[1]
        
        report_found = None
        for r in db["reports"]:
            if r["report_id"] == rid:
                report_found = r
                break
        
        if report_found:
            bot.send_message(report_found["user_id"], f"📩 <b>Reply to your Report ({rid}):</b>\n{reply_txt}", parse_mode="HTML")
            bot.send_message(message.chat.id, "✅ Reply sent.")
        else:
            bot.send_message(message.chat.id, "❌ Report ID not found.")
    except: bot.send_message(message.chat.id, "❌ Error. Format: ID Reply")

# --- Logic for Code Generation ---
@bot.callback_query_handler(func=lambda call: call.data.startswith("lang_"))
def handle_language_selection(call):
    selected_lang = call.data.split("_")[1]
    user_data[call.message.chat.id] = {"lang": selected_lang}
    bot.edit_message_text(
        chat_id=call.message.chat.id,
        message_id=call.message.message_id,
        text=f"✅ <b>Selected Language:</b> {selected_lang}\n\nSend instructions as Text or a File (.txt/.doc).\nأرسل التعليمات نصية أو كملف.",
        parse_mode="HTML"
    )

@bot.message_handler(func=lambda message: message.chat.id in user_data and "lang" in user_data[message.chat.id], content_types=['text', 'document'])
def handle_instructions(message):
    chat_id = message.chat.id
    uid_int = message.from_user.id
    uid = str(uid_int)

    if uid_int in db.get("banned", []):
        bot.send_message(chat_id, "❌ You are Banned / أنت محظور.")
        return

    if not check_subscription(uid_int):
        bot.send_message(chat_id, "⚠️ Join channel!", reply_markup=get_subscribe_keyboard())
        return

    can_gen, _ = check_usage_limit(uid_int)
    if not can_gen:
        bot.send_message(chat_id, "❌ Daily limit reached (5/12h).\nتم بلوغ الحد الأقصى اليومي. تواصل مع المطور لرفع الحد.")
        return

    lang = user_data[chat_id]["lang"]
    if message.content_type == 'document':
        try:
            file_info = bot.get_file(message.document.file_id)
            downloaded_file = bot.download_file(file_info.file_path)
            instructions = downloaded_file.decode('utf-8')
        except Exception as e: 
            bot.send_message(chat_id, "❌ Error reading file / خطأ في قراءة الملف.")
            return
    else: 
        instructions = message.text

    status_msg = bot.send_message(chat_id, "⏳ <b>Processing Request... | جاري معالجة طلبك...</b>", parse_mode="HTML")
    bot.send_chat_action(chat_id, 'upload_document')
    
    # Update stats
    db["stats"]["total_generations"] += 1
    if uid in db["users"]:
        db["users"][uid]["gen_count"] += 1
        db["users"][uid]["daily_count"] = db["users"][uid].get("daily_count", 0) + 1
    save_db(db)

    # API Request Preparation
    url = "https://app.codeconvert.ai/api/convert-code"
    payload = {
       "inputLang": "طلب المستخدم.",
       "outputLang": lang,
       "inputCode": instructions,
       "customInstructions": "\n بدون تعليقات وأسطر فارغة، والبرمجة احترافية باختصار كلشيء لتسهيل العمل. أختصار أل input مثلا open(n هذا خطا، سيتم اضافة input مكان n, وحذف with open وجعلها open فقط. البرمجيات كلها بدون مشاكل واخطاء ابداً، تحليل الكود قبل ارساله بشكل شامل. التأكد من كل شيء قبل الارسال. البرمجيات تخص الاصدار 3.11 من بايثون. \n الشرح بسيط جداً ومختصر ولايتجاوز ال 30 اسطر. بدون لخطاء ومشاكل مثل: ValueError: Unexpected node inside JoinedStr, <ast.Call object at 0x7c5dfec160> وغيره... مو بس ast.",
       "isReferenceFilesEnabled": True
    }
    headers = {
       'User-Agent': "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Mobile Safari/537.36",
       'Content-Type': "application/json",
       'sec-ch-ua-platform': "\"Android\"",
       'sec-ch-ua': "\"Not:A-Brand\";v=\"99\", \"Google Chrome\";v=\"145\", \"Chromium\";v=\"145\"",
       'sec-ch-ua-mobile': "?1",
       'origin': "https://app.codeconvert.ai",
       'sec-fetch-site': "same-origin",
       'sec-fetch-mode': "cors",
       'sec-fetch-dest': "empty",
       'referer': "https://app.codeconvert.ai/code-converter?inputLang=Text?outputLang=Python",
       'accept-language': "ar-IQ,ar;q=0.9,en-US;q=0.8,en;q=0.7",
       'priority': "u=1, i",
       'Cookie': "crisp-client%2Fsession%2F7c2a4825-ee68-4c3e-8ef2-00d93b8d163c=session_fb829b33-3847-4efe-a5ff-779ccc283957; datafast_visitor_id=1688d3bc-e0b6-412f-bf1e-802da205fdb4; _gcl_au=1.1.1671111161.1755899658; sb-onhboonczrurnqkehxvq-auth-token-code-verifier=base64-IjA0Y2Y0ZWNjYTlkZjc0MmM0NmM3MDdiYmI4NzQ1YjQzNWI5MDZiMGU4ZjIwYzEzZjJjN2ExNWNiZmU3Mjk2MjBmMzdiMzBhZmZhOWYzNWMzNzA1ODdlZTMyZmM1NzM4Y2RhYmRhZDVlMWU3ZjFmM2Mi; datafast_session_id=sd726bff6-005c-43bf-af5e-c0e0ed13367f; sb-onhboonczrurnqkehxvq-auth-token.0=base64-eyJhY2Nlc3NfdG9rZW4iOiJleUpoYkdjaU9pSklVekkxTmlJc0ltdHBaQ0k2SWtkaFoyVkhOR1pzVTNWTFpFVm1LelFpTENKMGVYQWlPaUpLVjFRaWZRLmV5SnBjM01pT2lKb2RIUndjem92TDI5dWFHSnZiMjVqZW5KMWNtNXhhMlZvZUhaeExuTjFjR0ZpWVhObExtTnZMMkYxZEdndmRqRWlMQ0p6ZFdJaU9pSmhNemd5TWpBek5TMDVOR0l3TFRSak1XTXRPRGMzTVMxaE56UXpNbVZpWlRZNU5qUWlMQ0poZFdRaU9pSmhkWFJvWlc1MGFXTmhkR1ZrSWl3aVpYaHdJam94TnpVMk1EY3pNekU0TENKcFlYUWlPakUzTlRZd05qazNNVGdzSW1WdFlXbHNJam9pY0c5emFISmhNekV6UUdkdFlXbHNMbU52YlNJc0luQm9iMjVsSWpvaUlpd2lZWEJ3WDIxbGRHRmtZWFJoSWpwN0luQnliM1pwWkdWeUlqb2laMjl2WjJ4bElpd2ljSEp2ZG1sa1pYSnpJanBiSW1kdmIyZHNaU0pkZlN3aWRYTmxjbDl0WlhSaFpHRjBZU0k2ZXlKaGRtRjBZWEpmZFhKc0lqb2lhSFIwY0hNNkx5OXNhRE11WjI5dloyeGxkWE5sY21OdmJuUmxiblF1WTI5dEwyRXZRVU5uT0c5alNrbFJXblU0YVhwRWJuRTRhRlZNWm5FelMwaHpUWFZYVFc5T2VtUkJOQzB4ZWpFMGFqSmlhbWRIVWs4MlNGZDNQWE01Tmkxaklpd2laVzFoYVd3aU9pSndiM05vY21Fek1UTkFaMjFoYVd3dVkyOXRJaXdpWlcxaGFXeGZkbVZ5YVdacFpXUWlPblJ5ZFdVc0ltWjFiR3hmYm1GdFpTSTZJdGlvMkxUWXNkbUpJTm1CMllyWXRkbUVJaXdpYVhOeklqb2lhSFIwY0hNNkx5OWhZMk52ZFc1MGN5NW5iMjluYkdVdVkyOXRJaXdpYm1GdFpTSTZJdGlvMkxUWXNkbUpJTm1CMllyWXRkbUVJaXdpY0dodmJtVmZkbVZ5YVdacFpXUWlPbVpoYkhObExDSndhV04wZFhKbElqb2lhSFIwY0hNNkx5OXNhRE11WjI5dloyeGxkWE5sY21OdmJuUmxiblF1WTI5dEwyRXZRVU5uT0c5alNrbFJXblU0YVhwRWJuRTRhRlZNWm5FelMwaHpUWFZYVFc5T2VtUkJOQzB4ZWpFMGFqSmlhbWRIVWs4MlNGZDNQWE01Tmkxaklpd2ljSEp2ZG1sa1pYSmZhV1FpT2lJeE1EQXhPRE01T1RFeE5UZzFNelkzTmpFM016Z2lMQ0p6ZFdJaU9pSXhNREF4T0RNNU9URXhOVGcxTXpZM05qRTNNemdpZlN3aWNtOXNaU0k2SW1GMWRHaGxiblJwWTJGMFpXUWlMQ0poWVd3aU9pSmhZV3d4SWl3aVlXMXlJanBiZXlKdFpYUm9iMlFpT2lKdmRIQWlMQ0owYVcxbGMzUmhiWEFpT2pFM05UVTRPVGszT0RKOVhTd2ljMlZ6YzJsdmJsOXBaQ0k2SW1Jd1pXWXdaR0pqTFRReE5tTXROR0prTWkwNU1UVmlMVFUzTTJSbVpUVTROMk5sT1NJc0ltbHpYMkZ1YjI1NWJXOTFjeUk2Wm1Gc2MyVjkuRHh6UGJGX3dzUnNCRlpmNGdjYWgxY1lEeXI3dnZmYnloUk83VlV2VUY5YyIsInRva2VuX3R5cGUiOiJiZWFyZXIiLCJleHBpcmVzX2luIjozNjAwLCJleHBpcmVzX2F0IjoxNzU5NzYwODM2LjMzMjA0MSwicmVmcmVzaF90b2tlbiI6InhndnRvZmw1YWVzeCIsInVzZXIiOnsiaWQiOiJmM2EzNDAxNS03NmVmLTQ2YWMtODliYy1hOGVhMjc5NGU3NzMiLCJhdWQiOiJhdXRoZW50aWNhdGVkIiwicm9sZSI6ImF1dGhlbnRpY2F0ZWQiLCJlbWFpbCI6InBvc2hyYTMxM0BnbWFpbC5jb20iLCJlbWFpbF9jb25maXJtZWRfYXQiOiIyMDI0LTA1LTE3VDExOjU3OjI3LjM0OTU3NVoiLCJwaG9uZSI6IiIsImNvbmZpcm1lZF9hdCI6IjIwMjQtMDUtMTdUMTE6NTc6MjcuMzQ5NTc1WiIsInJlY292ZXJ5X3NlbnRfYXQiOiIyMDI1LTA4LTIyVDIxOjU0OjQyLjkyMTY3N1oiLCJsYXN0X3NpZ25faW5fYXQiOiIyMDI1LTA4LTIyVDIxOjU2OjIyLjE2OTE3OFoiLCJhcHBfbWV0YWRhdGEiOnsicHJvdmlkZXIiOiJnb29nbGUiLCJwcm92aWRlcnMiOlsiZ29vZ2xlIl19LCJ1c2VyX21ldGFkYXRhIjp7ImF2YXRhcl91cmwiOiJodHRwczovL2xoMy5nb29nbGV1c2VyY29udGVudC5jb20vYS9BQ2c4b2NKSVFadThpekRucThoVUxmcTNLSHNNdVdNb056ZEE0LTF6MTRqMmJqZ0dSTzZIV3c9czk2LWMiLCJlbWFpbCI6InBvc2hyYTMxM0BnbWFpbC5jb20iLCJlbWFpbF92ZXJpZmllZCI6dHJ1ZSwiZnVsbF9uYW1lIjoiw5jCqMOYwrTDmMKxw5nCiSDDmcKBw5nCisOYwrXDmcKEIiwiaXNzIjoiaHR0cHM6Ly9hY2NvdW50cy5nb29nbGUuY29tIiwibmFtZSI6IsOYwqjDmMK0w5jCscOZwokgw5nCgcOZworDmMK1w5nChCIsInBob25lX3ZlcmlmaWVkIjpmYWxzZSwicGljdHVyZSI6Imh0dHBzOi8vbGgzLmdvb2dsZXVzZXJjb250ZW50LmNvbS9hL0FDZzhvY0pJUVp1OGl6RG5xOGhVTGZxM0tIc011V01vTnpkQTQtMXoxNGoyYmpnR1JPNkhXdz1zOTYtYyIsInByb3ZpZGVyX2lkIjoiMTAwMTgzOTkxMTU4NTM2NzYxNzM4Iiwic3ViIjoiMTAwMTgzOTkxMTU4NTM2NzYxNzM4In0sImlkZW50aXRpZXMiOlt7ImlkZW50aXR5X2lkIjoiZDdkNmYxODctYmI4NC00ZDY0LWI5NzQtZWVmMjMwNGQzNzdhIiwiaWQiOiIxMDAxODM5OTExNTg1MzY3N; sb-onhboonczrurnqkehxvq-auth-token.1=jE3MzgiLCJ1c2VyX2lkIjoiYTM4MjIwMzUtOTRiMC00YzFjLTg3NzEtYTc0MzJlYmU2OTY0IiwiaWRlbnRpdHlfZGF0YSI6eyJhdmF0YXJfdXJsIjoiaHR0cHM6Ly9saDMuZ29vZ2xldXNlcmNvbnRlbnQuY29tL2EvQUNnOG9jSklRWnU4aXpEbnE4aFVMZnEzS0hzTXVXTW9OemRBNC0xejE0ajJiamdHUk82SFd3PXM5Ni1jIiwiZW1haWwiOiJwb3NocmEzMTNAZ21haWwuY29tIiwiZW1haWxfdmVyaWZpZWQiOnRydWUsImZ1bGxfbmFtZSI6Itio2LTYsdmJINmB2YrYtdmEIiwiaXNzIjoiaHR0cHM6Ly9hY2NvdW50cy5nb29nbGUuY29tIiwibmFtZSI6Itio2LTYsdmJINmB2YrYtdmEIiwicGhvbmVfdmVyaWZpZWQiOmZhbHNlLCJwaWN0dXJlIjoiaHR0cHM6Ly9saDMuZ29vZ2xldXNlcmNvbnRlbnQuY29tL2EvQUNnOG9jSklRWnU4aXpEbnE4aFVMZnEzS0hzTXVXTW9OemRBNC0xejE0ajJiamdHUk82SFd3PXM5Ni1jIiwicHJvdmlkZXJfaWQiOiIxMDAxODM5OTExNTg1MzY3NjE3MzgiLCJzdWIiOiIxMDAxODM5OTExNTg1MzY3NjE3MzgifSwicHJvdmlkZXIiOiJnb29nbGUiLCJsYXN0X3NpZ25faW5fYXQiOiIyMDI0LTA1LTE3VDExOjU3OjI3LjMzOTE3N1oiLCJjcmVhdGVkX2F0IjoiMjAyNC0wNS0xN1QxMTo1NzoyNy4zMzkyMjlaIiwidXBkYXRlZF9hdCI6IjIwMjQtMDUtMTdUMTE6NTc6MjcuMzM5MjI5WiIsImVtYWlsIjoicG9zaHJhMzEzQGdtYWlsLmNvbSJ9XSwiY3JlYXRlZF9hdCI6IjIwMjQtMDUtMTdUMTE6NTc6MjcuMzMwNDQyWiIsInVwZGF0ZWRfYXQiOiIyMDI1LTA4LTI0VDIxOjA4OjMzLjM2OTA2MVoiLCJpc19hbm9ueW1vdXMiOmZhbHNlfX0; ph_phc_I3jnsm8VMqLiD2xK2BtI1cOetdixz3GTG58IlHKCgg6_posthog=%7B%22distinct_id%22%3A%22a3822035-94b0-4c1c-8771-a7432ebe6964%22%2C%22%24sesid%22%3A%5B1756069757282%2C%220198dde9-6243-7308-9ccb-f7026bd0b6b0%22%2C1756069716547%5D%2C%r22%24epp%22%3Atrue%2C%22%24initial_person_info%22%3A%7B%22r%22%3A%22%24direct%22%2C%22u%22%3A%22https%3A%2F%2Fwww.codeconvert.ai%2F%22%7D%7D"
    }

    try:
        response = session.post(url, json=payload, headers=headers, timeout=120)
        res_data = response.text
        code_match = re.search(r'<converted_code>(.*?)</converted_code>', res_data, re.DOTALL)
        notes_match = re.search(r'<conversion_notes>(.*?)</conversion_notes>', res_data, re.DOTALL)

        if code_match:
            code = code_match.group(1).strip()
            notes = format_notes(notes_match.group(1).strip()) if notes_match else "No notes."
            ext = EXTENSIONS.get(lang, "txt")
            
            # Use BytesIO with explicit pointer reset and file naming for large files
            bio = io.BytesIO(code.encode('utf-8'))
            bio.name = f"result_{uuid.uuid4().hex[:5]}.{ext}"
            bio.seek(0)
            
            caption = f"✨ <b>Generation Complete!</b>\n\n📝 <b>Notes:</b>\n{notes}\n\n💻 <b>Lang:</b> {lang}\n👨‍💻 <b>Dev:</b> {DEV_RIGHTS}"
            
            bot.delete_message(chat_id, status_msg.message_id)
            bot.send_document(chat_id, bio, caption=caption, parse_mode="HTML", visible_file_name=bio.name)
            
            # Clean up user state
            if chat_id in user_data:
                del user_data[chat_id]
        else: 
            bot.edit_message_text("⚠️ <b>Empty Result.</b> Please try more specific instructions.", chat_id, status_msg.message_id)
    except Exception as e: 
        bot.edit_message_text(f"⚠️ <b>System Error:</b> Please try again later.", chat_id, status_msg.message_id)

# <--- التعديل: تشغيل البوت على Railway بدلاً من polling
if __name__ == "__main__":
    print("أشتغل البوت، روح جربه. | Bot Is Working Go To Test.")
    # حذف الويبhook القديم (إن وجد)
    bot.remove_webhook()
    time.sleep(1)
    
    # تعيين الويبhook الجديد
    RAILWAY_URL = os.environ.get('RAILWAY_PUBLIC_DOMAIN', None)
    if RAILWAY_URL:
        webhook_url = f"https://{RAILWAY_URL}/{BOT_TOKEN}"
    else:
        # للتشغيل المحلي - غير الرابط لرابط تطبيقك الفعلي
        webhook_url = f"https://your-app-name.up.railway.app/{BOT_TOKEN}"
    
    bot.set_webhook(url=webhook_url)
    print(f"Webhook set to: {webhook_url}")
    
    # تشغيل Flask بدلاً من polling
    app.run(host="0.0.0.0", port=int(os.environ.get('PORT', 5000)))
