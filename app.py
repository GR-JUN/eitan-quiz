import sqlite3
import random
import json
import os
from datetime import datetime
from flask import Flask, g, jsonify, request, render_template, send_file
from words_data import WORDS
from word_details import DETAILS
from items_data import ITEMS, ITEMS_BY_ID, RARITY_COLOR, SLOT_LABEL
import io

app = Flask(__name__)
DB_PATH = "/data/quiz.db"
VERSION = "2026.07.01b"

POOL_INITIAL   = 40
POOL_PER_XP    = 3
LEVEL_PER      = 20
SESSION_SIZE   = 20


def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DB_PATH)
        db.row_factory = sqlite3.Row
    return db


@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()


def init_db():
    os.makedirs("/data", exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.execute("""
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            gender TEXT DEFAULT 'male',
            password TEXT DEFAULT '',
            total_answers INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now','localtime'))
        )
    """)
    for col, dflt in [("gender","'male'"),("password","''"),("total_answers","0"),("is_master","0")]:
        try:
            db.execute(f"ALTER TABLE players ADD COLUMN {col} TEXT DEFAULT {dflt}")
            db.commit()
        except Exception:
            pass

    db.execute("""
        CREATE TABLE IF NOT EXISTS progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER NOT NULL,
            word_id INTEGER NOT NULL,
            correct_count INTEGER DEFAULT 0,
            last_seen TEXT,
            UNIQUE(player_id, word_id)
        )
    """)
    # migration: word_type カラムが残っている古いDBを新スキーマに移行
    cols = [row[1] for row in db.execute("PRAGMA table_info(progress)").fetchall()]
    if "word_type" in cols:
        db.execute("""
            CREATE TABLE IF NOT EXISTS progress_new (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_id INTEGER NOT NULL,
                word_id INTEGER NOT NULL,
                correct_count INTEGER DEFAULT 0,
                last_seen TEXT,
                UNIQUE(player_id, word_id)
            )
        """)
        db.execute("""
            INSERT OR IGNORE INTO progress_new (id, player_id, word_id, correct_count, last_seen)
            SELECT id, player_id, word_id, COALESCE(correct_count, 0), last_seen FROM progress
        """)
        db.execute("DROP TABLE progress")
        db.execute("ALTER TABLE progress_new RENAME TO progress")
    try:
        db.execute("ALTER TABLE progress ADD COLUMN correct_count INTEGER DEFAULT 0")
        db.commit()
    except Exception:
        pass

    db.execute("""
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            equipped INTEGER DEFAULT 1,
            obtained_at TEXT DEFAULT (datetime('now','localtime')),
            UNIQUE(player_id, item_id)
        )
    """)
    db.commit()
    db.close()


# ----- 統合ソート済みプール -----
_SORTED_POOL = None

def get_sorted_pool():
    global _SORTED_POOL
    if _SORTED_POOL is None:
        _SORTED_POOL = sorted(WORDS, key=lambda w: (w["grade"], w["order"]))
    return _SORTED_POOL


def get_player_progress(db, player_id):
    rows = db.execute(
        "SELECT word_id, correct_count FROM progress WHERE player_id=?",
        (player_id,)
    ).fetchall()
    return {r["word_id"]: r["correct_count"] for r in rows}


def calc_xp(db, player_id):
    row = db.execute(
        "SELECT COALESCE(SUM(correct_count),0) AS xp FROM progress WHERE player_id=?",
        (player_id,)
    ).fetchone()
    return int(row["xp"])


def get_unlock_count(xp):
    return min(len(get_sorted_pool()), POOL_INITIAL + xp * POOL_PER_XP)


def pick_session_words(pool, progress, unlock_count, size):
    active = pool[:unlock_count]
    unseen = [w for w in active if progress.get(w["id"], 0) == 0]
    few    = [w for w in active if 1 <= progress.get(w["id"], 0) <= 2]
    many   = [w for w in active if progress.get(w["id"], 0) >= 3]
    random.shuffle(unseen)
    random.shuffle(few)
    random.shuffle(many)
    return (unseen + few + many)[:size]


def make_choices(word, all_words):
    wrong_pool = [w for w in all_words if w["id"] != word["id"]]
    wrong = random.sample(wrong_pool, min(3, len(wrong_pool)))
    choices = [word["japanese"]] + [w["japanese"] for w in wrong]
    random.shuffle(choices)
    return choices


# 品詞ラベル定義（label, emoji, color）
POS_INFO = {
    "verb":   {"label": "動詞",   "emoji": "🏃", "color": "#22c55e"},
    "noun":   {"label": "名詞",   "emoji": "📦", "color": "#3b82f6"},
    "adj":    {"label": "形容詞", "emoji": "🎨", "color": "#f59e0b"},
    "adv":    {"label": "副詞",   "emoji": "💨", "color": "#06b6d4"},
    "prep":   {"label": "前置詞", "emoji": "🧭", "color": "#8b5cf6"},
    "pron":   {"label": "代名詞", "emoji": "👤", "color": "#ec4899"},
    "conj":   {"label": "接続詞", "emoji": "🔗", "color": "#a3a3a3"},
    "phrase": {"label": "熟語",   "emoji": "✨", "color": "#c084fc"},
}

def infer_pos(japanese, wtype):
    """日本語訳から品詞を推定"""
    if wtype == "phrase":
        return "phrase"
    j = japanese
    # 動詞: 「〜する」「〜る」「〜く」など動詞語尾
    if j.endswith("する") or j.endswith("せる") or j.endswith("れる"):
        return "verb"
    if any(j.endswith(e) for e in ("う", "く", "ぐ", "す", "つ", "ぬ", "ぶ", "む", "る")):
        # 「〜い」形容詞と被らないよう先にチェック済
        return "verb"
    # 形容詞: 「〜い」「〜な」
    if j.endswith("い") or j.endswith("な"):
        return "adj"
    # 副詞: 「〜に」「〜と」
    if j.endswith("に") or j.endswith("と"):
        return "adv"
    # デフォルトは名詞
    return "noun"


def enrich_word(w, correct_count):
    detail = DETAILS.get(w["id"], {})
    pos_key = detail.get("pos") or infer_pos(w["japanese"], w["type"])
    pos = POS_INFO.get(pos_key, POS_INFO["noun"])
    return {
        "id": w["id"],
        "english": w["english"],
        "japanese": w["japanese"],
        "grade": w["grade"],
        "type": w["type"],
        "phonetic": detail.get("phonetic", ""),
        "pos": pos,
        "other_meanings": detail.get("other", []),
        "similar": detail.get("similar", []),
        "phrases": detail.get("phrases", []),
        "correct_count": correct_count,
    }


def build_stats(db, player_id):
    pool = get_sorted_pool()
    progress = get_player_progress(db, player_id)
    xp = calc_xp(db, player_id)
    level = xp // LEVEL_PER
    xp_in_level = xp % LEVEL_PER
    unlock_count = get_unlock_count(xp)
    total = len(pool)
    answered = sum(1 for w in pool if progress.get(w["id"], 0) > 0)
    return {
        "xp": xp,
        "level": level,
        "xp_in_level": xp_in_level,
        "xp_to_next": LEVEL_PER - xp_in_level,
        "unlock_count": unlock_count,
        "total": total,
        "answered": answered,
        "pct": round(answered / total * 100) if total else 0,
    }


def get_equipped(db, player_id):
    rows = db.execute(
        "SELECT item_id FROM inventory WHERE player_id=? AND equipped=1",
        (player_id,)
    ).fetchall()
    equipped_ids = {r["item_id"] for r in rows}
    result = {}
    for item in ITEMS:
        if item["id"] in equipped_ids:
            result[item["slot"]] = {**item, "rarity_color": RARITY_COLOR[item["rarity"]]}
    return result


def enrich_item(item):
    return {**item, "rarity_color": RARITY_COLOR[item["rarity"]], "slot_label": SLOT_LABEL[item["slot"]]}


# ===== API =====

@app.route("/")
def index():
    return render_template("index.html", version=VERSION)

@app.route("/api/version")
def version():
    return jsonify({"version": VERSION})


@app.route("/api/players", methods=["GET"])
def list_players():
    db = get_db()
    rows = db.execute("SELECT id, name, gender, total_answers, is_master FROM players").fetchall()
    result = []
    for r in rows:
        is_master = int(r["is_master"] or 0)
        xp = calc_xp(db, r["id"])
        level = xp // LEVEL_PER
        total_ans = int(r["total_answers"] or 0)
        correct_rate = round(xp / total_ans * 100) if total_ans > 0 else None
        result.append({
            "id": r["id"], "name": r["name"], "gender": r["gender"],
            "level": level, "xp": xp, "correct_rate": correct_rate,
            "is_master": is_master,
        })
    result.sort(key=lambda x: (-x["is_master"], -x["level"]))
    return jsonify(result)


@app.route("/api/players", methods=["POST"])
def create_player():
    data = request.json
    name = data.get("name", "").strip()
    gender = data.get("gender", "male")
    password = data.get("password", "").strip()
    if not name:
        return jsonify({"error": "名前を入力してください"}), 400
    if not password or not password.isdigit() or len(password) != 4:
        return jsonify({"error": "パスワードは数字4桁で入力してください"}), 400
    db = get_db()
    try:
        db.execute("INSERT INTO players (name, gender, password) VALUES (?, ?, ?)", (name, gender, password))
        db.commit()
        row = db.execute("SELECT id, name, gender FROM players WHERE name=?", (name,)).fetchone()
        return jsonify(dict(row))
    except sqlite3.IntegrityError:
        return jsonify({"error": "その名前はすでに使われています"}), 409


@app.route("/api/login", methods=["POST"])
def login():
    data = request.json
    name = data.get("name", "").strip()
    password = data.get("password", "").strip()
    db = get_db()
    row = db.execute("SELECT id, name, gender, password, is_master FROM players WHERE name=?", (name,)).fetchone()
    if not row:
        return jsonify({"error": "プレーヤーが見つかりません"}), 404
    stored_pw = row["password"] or ""
    if stored_pw and stored_pw != password:
        return jsonify({"error": "パスワードが違います"}), 401
    return jsonify({
        "id": row["id"], "name": row["name"], "gender": row["gender"],
        "is_master": int(row["is_master"] or 0),
    })


@app.route("/api/master/create", methods=["POST"])
def create_master():
    data = request.json
    password = data.get("password", "").strip()
    if not password or len(password) != 6:
        return jsonify({"error": "パスワードは6文字で入力してください"}), 400
    db = get_db()
    existing = db.execute("SELECT id FROM players WHERE is_master=1").fetchone()
    if existing:
        return jsonify({"error": "ギルドマスターはすでに存在します"}), 409
    db.execute(
        "INSERT INTO players (name, gender, password, is_master) VALUES (?,?,?,1)",
        ("ギルドマスター", "male", password)
    )
    db.commit()
    return jsonify({"ok": True})


@app.route("/api/master/all")
def master_all():
    db = get_db()
    players = db.execute(
        "SELECT id, name, gender, total_answers FROM players WHERE is_master=0 ORDER BY name"
    ).fetchall()
    result = []
    for p in players:
        xp = calc_xp(db, p["id"])
        level = xp // LEVEL_PER
        total_ans = int(p["total_answers"] or 0)
        correct_rate = round(xp / total_ans * 100) if total_ans > 0 else None
        progress = db.execute(
            "SELECT word_id, correct_count FROM progress WHERE player_id=?", (p["id"],)
        ).fetchall()
        inv = db.execute(
            "SELECT item_id, equipped FROM inventory WHERE player_id=?", (p["id"],)
        ).fetchall()
        result.append({
            "name": p["name"], "gender": p["gender"],
            "level": level, "xp": xp, "correct_rate": correct_rate,
            "progress": [dict(r) for r in progress],
            "inventory": [dict(r) for r in inv],
        })
    return jsonify(result)


@app.route("/api/players/<int:player_id>/password", methods=["PUT"])
def change_password(player_id):
    data = request.json
    password = data.get("password", "").strip()
    if not password or not password.isdigit() or len(password) != 4:
        return jsonify({"error": "パスワードは数字4桁で入力してください"}), 400
    db = get_db()
    db.execute("UPDATE players SET password=? WHERE id=?", (password, player_id))
    db.commit()
    return jsonify({"ok": True})


@app.route("/api/stats/<int:player_id>")
def player_stats(player_id):
    db = get_db()
    stats = build_stats(db, player_id)
    stats["equipped"] = get_equipped(db, player_id)
    return jsonify(stats)


@app.route("/api/character/<int:player_id>")
def get_character(player_id):
    db = get_db()
    equipped = get_equipped(db, player_id)
    all_rows = db.execute(
        "SELECT item_id, equipped FROM inventory WHERE player_id=? ORDER BY obtained_at",
        (player_id,)
    ).fetchall()
    inventory = []
    for r in all_rows:
        item = ITEMS_BY_ID.get(r["item_id"])
        if item:
            inventory.append({**enrich_item(item), "equipped": r["equipped"]})
    return jsonify({"equipped": equipped, "inventory": inventory})


@app.route("/api/equip", methods=["POST"])
def equip_item():
    data = request.json
    player_id = data.get("player_id")
    item_id = data.get("item_id")
    db = get_db()
    item = ITEMS_BY_ID.get(item_id)
    if not item:
        return jsonify({"error": "item not found"}), 404
    same_slot_ids = [i["id"] for i in ITEMS if i["slot"] == item["slot"]]
    placeholders = ",".join("?" * len(same_slot_ids))
    db.execute(
        f"UPDATE inventory SET equipped=0 WHERE player_id=? AND item_id IN ({placeholders})",
        [player_id] + same_slot_ids
    )
    db.execute(
        "INSERT OR IGNORE INTO inventory (player_id, item_id, equipped) VALUES (?,?,1)",
        (player_id, item_id)
    )
    db.execute(
        "UPDATE inventory SET equipped=1 WHERE player_id=? AND item_id=?",
        (player_id, item_id)
    )
    db.commit()
    equipped = get_equipped(db, player_id)
    return jsonify({"ok": True, "equipped": equipped})


@app.route("/api/session/start", methods=["POST"])
def start_session():
    data = request.json
    player_id = data.get("player_id")
    db = get_db()
    pool = get_sorted_pool()
    progress = get_player_progress(db, player_id)
    xp = calc_xp(db, player_id)
    unlock_count = get_unlock_count(xp)

    words = pick_session_words(pool, progress, unlock_count, SESSION_SIZE)
    if not words:
        return jsonify({"error": "出題できる単語がありません"}), 400

    questions = []
    for w in words:
        choices = make_choices(w, pool)
        q = enrich_word(w, progress.get(w["id"], 0))
        q["choices"] = choices
        questions.append(q)

    stats = build_stats(db, player_id)
    stats["equipped"] = get_equipped(db, player_id)
    return jsonify({"questions": questions, "stats": stats})


@app.route("/api/answer", methods=["POST"])
def submit_answer():
    data = request.json
    player_id = data.get("player_id")
    word_id   = data.get("word_id")
    is_correct = data.get("correct", False)
    db = get_db()

    xp_before = calc_xp(db, player_id)
    level_before = xp_before // LEVEL_PER

    db.execute("UPDATE players SET total_answers = total_answers + 1 WHERE id=?", (player_id,))

    if is_correct:
        existing = db.execute(
            "SELECT correct_count FROM progress WHERE player_id=? AND word_id=?",
            (player_id, word_id)
        ).fetchone()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if existing:
            db.execute(
                "UPDATE progress SET correct_count=correct_count+1, last_seen=? WHERE player_id=? AND word_id=?",
                (now, player_id, word_id)
            )
        else:
            db.execute(
                "INSERT INTO progress (player_id, word_id, correct_count, last_seen) VALUES (?,?,1,?)",
                (player_id, word_id, now)
            )
        db.commit()

    stats = build_stats(db, player_id)
    new_level = stats["level"]
    level_up = new_level > level_before

    result = {
        "correct": is_correct,
        "xp": stats["xp"],
        "level": new_level,
        "xp_in_level": stats["xp_in_level"],
        "xp_to_next": stats["xp_to_next"],
        "unlock_count": stats["unlock_count"],
        "level_up": level_up,
    }

    if level_up:
        # このレベルに対応するアイテム選択肢を返す
        choices = [enrich_item(i) for i in ITEMS if i["unlock_level"] == new_level]
        # すでに持っているアイテムは除外
        owned_ids = {r["item_id"] for r in db.execute(
            "SELECT item_id FROM inventory WHERE player_id=?", (player_id,)
        ).fetchall()}
        choices = [c for c in choices if c["id"] not in owned_ids]
        result["level_up_items"] = choices

    return jsonify(result)


@app.route("/api/backup/<int:player_id>")
def backup(player_id):
    db = get_db()
    player = db.execute("SELECT * FROM players WHERE id=?", (player_id,)).fetchone()
    if not player:
        return jsonify({"error": "player not found"}), 404
    progress_rows = db.execute("SELECT * FROM progress WHERE player_id=?", (player_id,)).fetchall()
    inv_rows = db.execute("SELECT * FROM inventory WHERE player_id=?", (player_id,)).fetchall()
    data = {
        "player": dict(player),
        "progress": [dict(r) for r in progress_rows],
        "inventory": [dict(r) for r in inv_rows],
        "exported_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    buf = io.BytesIO(json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8"))
    fname = f"backup_{player['name']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    return send_file(buf, as_attachment=True, download_name=fname, mimetype="application/json")


@app.route("/api/restore", methods=["POST"])
def restore():
    file = request.files.get("file")
    if not file:
        return jsonify({"error": "ファイルがありません"}), 400
    data = json.load(file)
    db = get_db()
    pname  = data["player"]["name"]
    pgender = data["player"].get("gender", "male")
    db.execute("INSERT OR IGNORE INTO players (name, gender) VALUES (?, ?)", (pname, pgender))
    db.commit()
    row = db.execute("SELECT id FROM players WHERE name=?", (pname,)).fetchone()
    pid = row["id"]
    for p in data.get("progress", []):
        db.execute("""
            INSERT OR REPLACE INTO progress (player_id, word_id, correct_count, last_seen)
            VALUES (?,?,?,?)
        """, (pid, p["word_id"], p.get("correct_count", 0), p.get("last_seen")))
    for inv in data.get("inventory", []):
        db.execute("""
            INSERT OR IGNORE INTO inventory (player_id, item_id, equipped)
            VALUES (?,?,?)
        """, (pid, inv["item_id"], inv.get("equipped", 1)))
    db.commit()
    return jsonify({"message": f"{pname} のデータを復元しました", "player_id": pid})


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8300, debug=False)
