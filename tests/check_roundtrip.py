"""Narrow OOXML semantic smoke check; not full compatibility or offline test."""
import argparse
import posixpath
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
S = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
P = '{http://schemas.openxmlformats.org/package/2006/relationships}'

def require(condition, message):
    if not condition:
        raise ValueError(message)

def xml(z, name):
    return ET.fromstring(z.read(name))

def check_writer(path, edited):
    with zipfile.ZipFile(path) as z:
        root = xml(z, 'word/document.xml')
        body = root.find(W + 'body')
        require(body is not None, 'missing document body')
        paragraphs = [''.join(t.text or '' for t in p.iter(W+'t')) for p in body.iter(W+'p')]
        require('离线办公验收' in paragraphs, 'original title lost')
        require('中文文档兼容测试' in paragraphs, 'original paragraph lost')
        require(any('离线编辑已保存' in p for p in paragraphs) == edited, 'edit marker mismatch')
        cells = [''.join(t.text or '' for t in c.iter(W+'t')) for c in body.iter(W+'tc')]
        require(cells == ['项目', '金额', '办公用品', '30'], 'table contents changed')
        require(any(r.find(W+'rPr/'+W+'b') is not None and r.find(W+'rPr/'+W+'b').get(W+'val','1') not in ('0','false','off') and '离线办公验收' in ''.join(t.text or '' for t in r.iter(W+'t')) for r in body.iter(W+'r')), 'explicit bold title lost; style-based equivalents require manual review')

def check_sheet(path, edited):
    with zipfile.ZipFile(path) as z:
        book = xml(z, 'xl/workbook.xml')
        sheet = next((s for s in book.iter(S+'sheet') if s.get('name') == '预算'), None)
        require(sheet is not None, 'sheet name lost')
        rels = xml(z, 'xl/_rels/workbook.xml.rels')
        rel = next((r for r in rels.iter(P+'Relationship') if r.get('Id') == sheet.get(R+'id')), None)
        require(rel is not None, 'sheet relationship missing')
        target = rel.get('Target')
        root = xml(z, target.lstrip('/') if target.startswith('/') else posixpath.normpath(posixpath.join('xl',target)))
        cells = {c.get('r'): c for c in root.iter(S+'c')}
        strings = []
        if 'xl/sharedStrings.xml' in z.namelist():
            strings = [''.join(t.text or '' for t in si.iter(S+'t')) for si in xml(z,'xl/sharedStrings.xml').iter(S+'si')]
        def cell_text(cell):
            if cell.get('t') == 's':
                return strings[int(cell.findtext(S+'v'))]
            if cell.get('t') == 'inlineStr':
                return ''.join(t.text or '' for t in cell.iter(S+'t'))
            return cell.findtext(S+'v')
        for ref, expected in [('A1','项目'),('B1','金额'),('A2','办公用品'),('A3','其他'),('A4','合计')]:
            require(ref in cells and cell_text(cells[ref]) == expected, f'{ref} original text lost')
        for ref, expected in [('B2', 12 if edited else 10), ('B3', 20), ('B4', 32 if edited else 30)]:
            require(ref in cells, f'{ref} missing')
            val = cells[ref].findtext(S+'v')
            require(val is not None and float(val) == expected, f'{ref} expected numeric cached value {expected}, got {val!r}')
        f = cells['B4'].findtext(S+'f') or ''
        require(f.upper().replace(' ','').replace('$','') == 'SUM(B2:B3)', 'formula lost or changed')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('writer', type=Path)
    parser.add_argument('spreadsheet', type=Path)
    parser.add_argument('--edited', action='store_true')
    args = parser.parse_args()
    failures = 0
    for label, check, path in [('Writer',check_writer,args.writer),('Spreadsheet',check_sheet,args.spreadsheet)]:
        try:
            check(path,args.edited)
            print(f'PASS {label}: {path.name}')
        except (OSError,zipfile.BadZipFile,KeyError,ValueError,ET.ParseError) as exc:
            failures += 1
            print(f'FAIL {label}: {exc}',file=sys.stderr)
    return int(bool(failures))

if __name__ == '__main__':
    sys.exit(main())
