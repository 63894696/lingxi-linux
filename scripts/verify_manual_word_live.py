#!/usr/bin/env python3
"""端到端验证已安装的 libprisir_ime.so：手工造词反复上屏排序是否稳定。
用法: python3 verify_manual_word_live.py <so路径>
"""
import ctypes, json, os, sqlite3, sys, tempfile

so = sys.argv[1] if len(sys.argv) > 1 else "/usr/lib/fcitx5/prisir/libprisir_ime.so"
lib = ctypes.CDLL(so)
lib.prisir_ime_load.argtypes = [ctypes.c_char_p, ctypes.c_int]
lib.prisir_ime_load.restype = ctypes.c_void_p
lib.prisir_ime_query.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
lib.prisir_ime_query.restype = ctypes.c_void_p
lib.prisir_ime_learn.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_char_p]
lib.prisir_ime_user_add_pos.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_char_p, ctypes.c_int64]
lib.prisir_ime_user_add_pos.restype = ctypes.c_int
lib.prisir_ime_free_string.argtypes = [ctypes.c_void_p]
lib.prisir_ime_free.argtypes = [ctypes.c_void_p]

d = tempfile.mkdtemp(prefix="verify_manual_")
db = os.path.join(d, "ciku.db")
c = sqlite3.connect(db)
c.executescript(
    "CREATE TABLE phrase(jp TEXT,key TEXT,value TEXT,weight INTEGER);"
    "CREATE TABLE pinyin(jp TEXT,key TEXT,value TEXT,weight INTEGER);"
    "CREATE TABLE wubi86(key TEXT,value TEXT,weight INTEGER);"
    "INSERT INTO phrase(jp,key,value,weight) VALUES"
    "('xxx','xxx','xxxx',100),('xxx','xxx','xxx',50);"
)
c.commit(); c.close()

h = lib.prisir_ime_load(db.encode(), 0)
assert h, "load failed"
added = lib.prisir_ime_user_add_pos(h, b"xxx", "𝕏".encode(), 1)
print(f"[setup] user_add_pos returned {added}")

def rank_and_seq():
    p = lib.prisir_ime_query(h, b"xxx")
    cands = json.loads(ctypes.string_at(p).decode())
    lib.prisir_ime_free_string(p)
    rank = next((i + 1 for i, x in enumerate(cands) if x.get("word") == "𝕏"), 0)
    seq = -1
    userdb = os.path.join(d, "ciku.user.db")
    if os.path.exists(userdb):
        try:
            u = sqlite3.connect(userdb)
            seq = u.execute("SELECT seq FROM user_word WHERE key='xxx' AND value='𝕏'").fetchone()
            seq = seq[0] if seq else -1
            u.close()
        except Exception:
            pass
    return rank, seq, [x.get("word") for x in cands[:5]]

r, s, top = rank_and_seq()
print(f"造词后(上屏0次):  排名#{r} seq={s}  候选前5={top}")
all_ok = (r == 1 and s == 0)
for i in range(1, 13):
    lib.prisir_ime_learn(h, b"xxx", "𝕏".encode())
    r, s, top = rank_and_seq()
    flag = "" if (r == 1 and s == 0) else "  <-- 异常"
    print(f"第{i:>2}次上屏后:    排名#{r} seq={s}  候选前5={top}{flag}")
    if not (r == 1 and s == 0):
        all_ok = False

lib.prisir_ime_free(h)
print("RESULT:", "PASS 手工词排序稳定" if all_ok else "FAIL 手工词排序不稳定")
sys.exit(0 if all_ok else 1)
