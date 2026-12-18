# -*- coding: utf-8 -*-
import io, os, json, zipfile, shutil
from lxml import etree

SRC = "导出画像项目与组织(20261209).xlsx"
OUT = "导出画像项目与组织(20261209)_已检查.xlsx"
MOD = "导出画像项目与组织(20261209).xlsx"

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"

def col_letter_to_idx(ref):
    letters = "".join(c for c in ref if c.isalpha())
    idx = 0
    for ch in letters:
        idx = idx*26 + (ord(ch.upper())-64)
    return idx

def load_projects_list():
    m = {}
    for l in io.open("projects_list.txt", encoding="utf-8").read().splitlines():
        parts = l.split("\t")
        if len(parts) >= 3:
            m[parts[0]] = (parts[1], parts[2])  # row -> (owner, repo)
    return m

def load_proj_results():
    # row -> (url, remark)
    row_res = {}
    rowmap = load_projects_list()
    bykey = {}
    if os.path.exists("proj_checkpoints.jsonl"):
        for l in io.open("proj_checkpoints.jsonl", encoding="utf-8").read().splitlines():
            if l.strip():
                try:
                    j = json.loads(l)
                    bykey[(j["owner"], j["repo"])] = j
                except Exception:
                    pass
    for row, (owner, repo) in rowmap.items():
        if "#NUM!" in owner or "#NUM!" in repo:
            row_res[row] = ("https://www.gitlink.org.cn/%s/%s" % (owner, repo),
                            "源数据中仓库拥有者标识或仓库标识异常（#NUM!），无法构建有效访问地址/验证画像分析，请人工核对")
            continue
        j = bykey.get((owner, repo))
        if j:
            row_res[row] = (j.get("url", "https://www.gitlink.org.cn/%s/%s" % (owner, repo)), j.get("remark", ""))
    return row_res

def load_org_results():
    # excel_row -> dict
    res = {}
    if os.path.exists("org_results.jsonl"):
        for l in io.open("org_results.jsonl", encoding="utf-8").read().splitlines():
            if l.strip():
                j = json.loads(l)
                res[j["excel_row"]] = j
    return res

def set_cell(row_el, row, col_letter, value, is_string=True, style=None):
    tag = col_letter + str(row)
    # find existing cell
    cell = None
    for c in row_el.findall(NS+"c"):
        if c.get("r") == tag:
            cell = c
            break
    if cell is None:
        cell = etree.SubElement(row_el, NS+"c")
        cell.set("r", tag)
        cell.tail = ""
    else:
        # remove existing children
        for ch in list(cell):
            cell.remove(ch)
    if style is not None:
        cell.set("s", style)
    else:
        cell.attrib.pop("s", None)
    if is_string:
        cell.set("t", "inlineStr")
        cell.attrib.pop("v", None)
        isel = etree.SubElement(cell, NS+"is")
        t = etree.SubElement(isel, NS+"t")
        t.text = value if value is not None else ""
    else:
        cell.attrib.pop("t", None)
        v = etree.SubElement(cell, NS+"v")
        v.text = str(value)
    # re-sort children of row by column index
    children = list(row_el)
    def ckey(child):
        ref = child.get("r")
        return col_letter_to_idx(ref) if ref else 0
    children.sort(key=ckey)
    for ch in row_el:
        row_el.remove(ch)
    for ch in children:
        row_el.append(ch)

def process():
    # backup original
    if not os.path.exists(SRC + ".bak"):
        shutil.copy2(SRC, SRC + ".bak")

    zin = zipfile.ZipFile(SRC)
    all_entries = {i.filename: i for i in zin.infolist()}
    data = {}
    for name in all_entries:
        data[name] = zin.read(name)
    zin.close()

    # ---- Projects sheet1 ----
    proj_res = load_proj_results()
    print("project results loaded:", len(proj_res), "rows")
    s1 = etree.fromstring(data["xl/worksheets/sheet1.xml"])
    sdata = s1.find(NS+"sheetData")
    rows = sdata.findall(NS+"row")
    upd1 = 0
    for row_el in rows:
        r = int(row_el.get("r"))
        if r == 1:
            continue
        res = proj_res.get(str(r))
        if res is None:
            # no result row available
            continue
        url, remark = res
        set_cell(row_el, r, "E", url, is_string=True)
        set_cell(row_el, r, "F", remark, is_string=True)
        upd1 += 1
    data["xl/worksheets/sheet1.xml"] = etree.tostring(s1, xml_declaration=True, encoding="UTF-8", standalone=True)
    print("projects updated rows:", upd1)

    # ---- Orgs sheet2 ----
    org_res = load_org_results()
    print("org results loaded:", len(org_res), "rows")
    s2 = etree.fromstring(data["xl/worksheets/sheet2.xml"])
    sdata2 = s2.find(NS+"sheetData")
    rows2 = sdata2.findall(NS+"row")
    upd2 = 0
    for row_el in rows2:
        r = int(row_el.get("r"))
        if r == 1:
            continue
        res = org_res.get(str(r))
        if res is None:
            continue
        set_cell(row_el, r, "D", res.get("url", ""), is_string=True)
        if res.get("total") is not None:
            set_cell(row_el, r, "E", res["total"], is_string=False)
        if res.get("analyzed") is not None:
            set_cell(row_el, r, "F", res["analyzed"], is_string=False)
        set_cell(row_el, r, "G", res.get("remark", ""), is_string=True)
        upd2 += 1
    data["xl/worksheets/sheet2.xml"] = etree.tostring(s2, xml_declaration=True, encoding="UTF-8", standalone=True)
    print("orgs updated rows:", upd2)

    # write out
    zout = zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED)
    for name in data:
        zout.writestr(name, data[name])
    zout.close()
    print("WROTE:", OUT)

if __name__ == "__main__":
    process()
