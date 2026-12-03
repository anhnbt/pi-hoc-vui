"""Nhật ký SQLite của Mắt Nhà (đếm người, sự kiện, nhịp chơi)."""
import datetime, os, sqlite3

DB = os.path.expanduser("~/hoc/mat_nha.db")
_DANG = "%Y-%m-%dT%H:%M:%S"


def _t(moc):
    return moc.strftime(_DANG)


def _doc_t(chuoi):
    return datetime.datetime.strptime(chuoi, _DANG)


def mo(duong=DB):
    thu_muc = os.path.dirname(duong)
    if thu_muc:
        os.makedirs(thu_muc, exist_ok=True)
    cn = sqlite3.connect(duong, timeout=10)
    cn.execute("PRAGMA journal_mode=WAL")
    cn.execute("CREATE TABLE IF NOT EXISTS dem(t TEXT, bo INT, con INT, tong INT)")
    cn.execute("CREATE TABLE IF NOT EXISTS su_kien(t TEXT, loai TEXT, chi_tiet TEXT)")
    cn.execute("CREATE TABLE IF NOT EXISTS nhip_choi(t TEXT, tro TEXT, giay REAL)")
    cn.commit()
    return cn


def ghi_dem(cn, t, bo, con, tong):
    cn.execute("INSERT INTO dem VALUES (?,?,?,?)", (_t(t), bo, con, tong))
    cn.commit()


def ghi_su_kien(cn, t, loai, chi_tiet=""):
    cn.execute("INSERT INTO su_kien VALUES (?,?,?)", (_t(t), loai, chi_tiet))
    cn.commit()


def ghi_nhip_choi(cn, t, tro, giay):
    cn.execute("INSERT INTO nhip_choi VALUES (?,?,?)", (_t(t), tro, giay))
    cn.commit()


def doc_dem(cn, tu, den):
    """Các dòng có tu <= t < den, theo thời gian."""
    cur = cn.execute("SELECT t, bo, con, tong FROM dem WHERE t >= ? AND t < ? ORDER BY t",
                     (_t(tu), _t(den)))
    return [(_doc_t(t), bo, con, tong) for t, bo, con, tong in cur]


def doc_su_kien(cn, tu, den, loai=None):
    sql = "SELECT t, loai, chi_tiet FROM su_kien WHERE t >= ? AND t < ?"
    tham_so = [_t(tu), _t(den)]
    if loai is not None:
        sql += " AND loai = ?"
        tham_so.append(loai)
    cur = cn.execute(sql + " ORDER BY t", tham_so)
    return [(_doc_t(t), l, c) for t, l, c in cur]


def doc_nhip_choi(cn, tu, den):
    cur = cn.execute("SELECT t, tro, giay FROM nhip_choi WHERE t >= ? AND t < ? ORDER BY t",
                     (_t(tu), _t(den)))
    return [(_doc_t(t), tro, giay) for t, tro, giay in cur]


def don_cu(cn, truoc):
    moc = _t(truoc)
    for bang in ("dem", "su_kien", "nhip_choi"):
        cn.execute("DELETE FROM %s WHERE t < ?" % bang, (moc,))
    cn.commit()
