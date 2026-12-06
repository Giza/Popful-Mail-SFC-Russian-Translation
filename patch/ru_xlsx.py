"""Shared loader for script/translation_ru.xlsx (dialogue + menus_and_names)."""
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
XLSX_PATH = os.path.join(ROOT, 'script', 'translation_ru.xlsx')

_CACHE = None

def _load():
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    dlg = {}
    menus = {}
    if os.path.exists(XLSX_PATH):
        import openpyxl
        wb = openpyxl.load_workbook(XLSX_PATH, read_only=True, data_only=True)
        if 'translation' in wb.sheetnames:
            ws = wb['translation']
            rows = ws.iter_rows(values_only=True)
            hdr = [str(c).strip() if c is not None else '' for c in next(rows)]
            id_i = hdr.index('id')
            ru_i = hdr.index('ru')
            for r in rows:
                mid = r[id_i]
                ru = r[ru_i]
                if mid and ru is not None:
                    txt = str(ru).strip()
                    if txt:
                        dlg[str(mid).strip()] = txt.replace('\\n', '⏎').replace('\n', '⏎')
        if 'menus_and_names' in wb.sheetnames:
            ws = wb['menus_and_names']
            rows = ws.iter_rows(values_only=True)
            hdr = [str(c).strip() if c is not None else '' for c in next(rows)]
            cat_i = hdr.index('category')
            key_i = hdr.index('key')
            ru_i = hdr.index('ru')
            for r in rows:
                cat = r[cat_i]
                key = r[key_i]
                ru = r[ru_i]
                if cat is not None and key is not None and ru is not None:
                    txt = str(ru).strip()
                    if txt:
                        menus[(str(cat).strip(), str(key).strip())] = txt.replace('\\n', '⏎').replace('\n', '⏎')
        wb.close()
    _CACHE = (dlg, menus)
    return _CACHE

def load_dialogue_ru():
    return _load()[0]

def load_menus_ru():
    return _load()[1]
