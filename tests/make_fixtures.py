"""Generate minimal developer-side OOXML fixtures without external dependencies."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

BASE = Path(__file__).resolve().parent.parent / 'fixtures'
CT = 'http://schemas.openxmlformats.org/package/2006/content-types'
REL = 'http://schemas.openxmlformats.org/package/2006/relationships'
OFF = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
S = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'

def write_package(path, parts, overrides, main):
    types = f'<Types xmlns="{CT}"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>' + ''.join(f'<Override PartName="/{p}" ContentType="application/vnd.openxmlformats-officedocument.{t}+xml"/>' for p,t in overrides.items()) + '</Types>'
    rels = f'<Relationships xmlns="{REL}"><Relationship Id="rId1" Type="{OFF}/officeDocument" Target="{main}"/></Relationships>'
    with ZipFile(path,'w',ZIP_DEFLATED) as z:
        for name, content in {'[Content_Types].xml':types,'_rels/.rels':rels,**parts}.items():
            z.writestr(name,'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'+content)

def p(t,bold=False):
    return '<w:p><w:r>'+('<w:rPr><w:b/></w:rPr>' if bold else '')+f'<w:t>{t}</w:t></w:r></w:p>'

def writer(path, edited=False):
    rows = ''.join('<w:tr>'+''.join('<w:tc><w:tcPr><w:tcW w:w="2400" w:type="dxa"/></w:tcPr>'+p(t)+'</w:tc>' for t in row)+'</w:tr>' for row in [('项目','金额'),('办公用品','30')])
    table = '<w:tbl><w:tblPr><w:tblW w:w="4800" w:type="dxa"/><w:tblBorders>'+''.join(f'<w:{edge} w:val="single" w:sz="4"/>' for edge in ('top','left','bottom','right','insideH','insideV'))+'</w:tblBorders></w:tblPr><w:tblGrid><w:gridCol w:w="2400"/><w:gridCol w:w="2400"/></w:tblGrid>'+rows+'</w:tbl>'
    body = p('离线办公验收',True)+p('中文文档兼容测试')+table+p('')+(p('离线编辑已保存') if edited else '')+'<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="720" w:footer="720" w:gutter="0"/></w:sectPr>'
    write_package(path,{'word/document.xml':f'<w:document xmlns:w="{W}"><w:body>{body}</w:body></w:document>'},{'word/document.xml':'wordprocessingml.document.main'},'word/document.xml')

def spreadsheet(path, edited=False, wrong=False):
    b2 = 12 if edited else 10
    total = b2+20+(1 if wrong else 0)
    def label(ref,t): return f'<c r="{ref}" t="inlineStr"><is><t>{t}</t></is></c>'
    def number(ref,n): return f'<c r="{ref}"><v>{n}</v></c>'
    rows = '<row r="1">'+label('A1','项目')+label('B1','金额')+'</row><row r="2">'+label('A2','办公用品')+number('B2',b2)+'</row><row r="3">'+label('A3','其他')+number('B3',20)+'</row><row r="4">'+label('A4','合计')+f'<c r="B4"><f>SUM(B2:B3)</f><v>{total}</v></c></row>'
    write_package(path,{'xl/workbook.xml':f'<workbook xmlns="{S}" xmlns:r="{OFF}"><sheets><sheet name="预算" sheetId="1" r:id="rId1"/></sheets><calcPr fullCalcOnLoad="1"/></workbook>','xl/_rels/workbook.xml.rels':f'<Relationships xmlns="{REL}"><Relationship Id="rId1" Type="{OFF}/worksheet" Target="worksheets/sheet1.xml"/></Relationships>','xl/worksheets/sheet1.xml':f'<worksheet xmlns="{S}"><cols><col min="1" max="1" width="20" customWidth="1"/></cols><sheetData>{rows}</sheetData></worksheet>'},{'xl/workbook.xml':'spreadsheetml.sheet.main','xl/worksheets/sheet1.xml':'spreadsheetml.worksheet'},'xl/workbook.xml')

if __name__ == '__main__':
    BASE.mkdir(exist_ok=True)
    writer(BASE/'writer.docx')
    spreadsheet(BASE/'spreadsheet.xlsx')
