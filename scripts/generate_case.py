#!/usr/bin/env python3
"""SQL үлгісіне негізделген көрнекі оқу кейсін құрастыру."""
from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import shutil
import subprocess

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parents[1]
SQL = ROOT / 'sql'
OUT = ROOT / 'docs'
IMAGES = OUT / 'case_diagrams'
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
NAVY = '#17324d'
BLUE = '#246a96'
TEAL = '#168a82'
GOLD = '#d79b2d'
PALE = '#edf4f8'
INK = '#213446'


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, size)


def canvas(title, subtitle, width=2400, height=1350):
    im = Image.new('RGB', (width, height), 'white')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, width, 155), fill=NAVY)
    d.text((80, 40), title, font=font(54, True), fill='white')
    d.text((82, 180), subtitle, font=font(31), fill=INK)
    return im, d


def box(d, xy, title, lines, color=BLUE, title_size=34, body_size=28):
    x1, y1, x2, y2 = xy
    d.rounded_rectangle(xy, radius=22, fill='white', outline=color, width=5)
    d.rounded_rectangle((x1, y1, x2, y1 + 62), radius=20, fill=color)
    d.rectangle((x1, y1 + 40, x2, y1 + 64), fill=color)
    d.text((x1 + 24, y1 + 13), title, font=font(title_size, True), fill='white')
    for i, line in enumerate(lines):
        d.text((x1 + 24, y1 + 82 + i * 37), line, font=font(body_size), fill=INK)


def arrow(d, points, color=TEAL, width=6, label=None, label_xy=None):
    d.line(points, fill=color, width=width, joint='curve')
    x1, y1 = points[-2]
    x2, y2 = points[-1]
    import math
    a = math.atan2(y2-y1, x2-x1)
    length = 19
    for delta in (-0.55, 0.55):
        d.line(((x2, y2), (x2-length*math.cos(a+delta), y2-length*math.sin(a+delta))), fill=color, width=width)
    if label and label_xy:
        d.text(label_xy, label, font=font(25, True), fill=color)


def seed_data():
    source = (SQL / '02_seed_data.sql').read_text(encoding='utf-8')
    chunks = dict(re.findall(r'INSERT INTO (\w+) \(.*?\) VALUES\s*(.*?);', source, re.S))
    result = {}
    result['zones'] = [(int(a), b, int(c)) for a,b,c in re.findall(r"^\s*\((\d+), '([^']+)', '[^']+', (\d+)\)", chunks['zones'], re.M)]
    result['pcs'] = [(int(a), int(b), c, status) for a,b,c,status in re.findall(r"^\s*\((\d+), (\d+), '([^']+)', .*?, '(available|maintenance|retired)'\)", chunks['pcs'], re.M)]
    result['tariffs'] = [(int(a), int(b), c, int(price)) for a,b,c,price in re.findall(r"^\s*\((\d+), (\d+), '([^']+)', \d+, (\d+)\)", chunks['tariffs'], re.M)]
    result['clients'] = [(int(a), b) for a,b in re.findall(r"^\s*\((\d+), '([^']+)',", chunks['clients'], re.M)]
    result['bookings'] = [(int(a),int(b),int(c),int(t),status,int(amount)) for a,b,c,t,status,amount in re.findall(r"^\s*\((\d+), (\d+), (\d+), (\d+), .*?, '(booked|active|completed|cancelled)', (\d+)\)", chunks['bookings'], re.M)]
    result['bar_orders'] = [(int(a),int(b),int(q)*int(p),status) for a,b,q,p,status in re.findall(r"^\s*\((\d+), (\d+), '[^']+', (\d+), (\d+), '(fulfilled|cancelled)'", chunks['bar_orders'], re.M)]
    result['payments'] = [(int(a),int(b),int(amount)) for a,b,amount in re.findall(r"^\s*\((\d+), (\d+), (\d+),", chunks['payments'], re.M)]
    assert [len(result[k]) for k in ('zones','pcs','tariffs','clients','bookings','payments','bar_orders')] == [4,18,8,8,13,9,10]
    return result


def er_diagram(data):
    im,d = canvas('Деректер қорының ER-схемасы', 'Жеті кесте · Негізгі кілт PK · Сыртқы кілт FK', height=1550)
    specs = [
        ('zones', (70,280,650,550), ['zone_id  PK', 'zone_name · capacity']),
        ('pcs', (910,280,1490,550), ['pc_id  PK · zone_id  FK', 'pc_code · status · ram_gb']),
        ('tariffs', (1730,280,2310,550), ['tariff_id  PK · zone_id  FK', 'duration_minutes · price']),
        ('clients', (70,890,650,1210), ['client_id  PK', 'full_name · phone · balance']),
        ('bookings', (910,870,1490,1240), ['booking_id  PK', 'client_id · pc_id · tariff_id  FK', 'start_time · end_time', 'status · total_amount']),
        ('payments', (1730,700,2310,990), ['payment_id  PK', 'client_id  FK · amount', 'payment_method · paid_at']),
        ('bar_orders', (1730,1100,2310,1390), ['bar_order_id  PK', 'client_id  FK · quantity', 'unit_price · status']),
    ]
    for name,xy,lines in specs: box(d,xy,name,lines)
    arrow(d,[(650,415),(910,415)],label='1 : N',label_xy=(733,370))
    arrow(d,[(350,280),(350,245),(2020,245),(2020,280)],label='1 : N',label_xy=(1520,215))
    arrow(d,[(1730,415),(1610,415),(1610,975),(1490,975)],label='1 : N',label_xy=(1510,730))
    arrow(d,[(1200,550),(1200,870)],label='1 : N',label_xy=(1224,690))
    arrow(d,[(650,1040),(795,1040),(795,1320),(1660,1320),(1660,845),(1730,845)],label='1 : N',label_xy=(1560,1270))
    arrow(d,[(650,1130),(750,1130),(750,1450),(1660,1450),(1660,1250),(1730,1250)],label='1 : N',label_xy=(1520,1400))
    d.text((70,1480),'Байланыстар Сыртқы кілт FK арқылы жүзеге асырылады',font=font(26),fill=INK)
    im.save(IMAGES/'01_er_diagram.png',dpi=(300,300))


def states_diagram():
    im,d = canvas('Брондау және сессия күйлері','SQL-де сақталатын мәндер және қолданбалық өту жолдары')
    box(d,(90,350,570,650),'booked',['Алдын ала брондау'],TEAL)
    box(d,(970,350,1450,650),'active',['Ойын сессиясы жүріп жатыр'],BLUE)
    box(d,(1840,350,2310,650),'completed',['Сессия аяқталды'],TEAL)
    box(d,(970,870,1450,1160),'cancelled',['Брондау тоқтатылды','total_amount = 0'],GOLD)
    arrow(d,[(570,500),(970,500)],label='басталу',label_xy=(680,447))
    arrow(d,[(1450,500),(1840,500)],label='аяқталу',label_xy=(1545,447))
    arrow(d,[(340,650),(340,1015),(970,1015)],color=GOLD,label='бас тарту',label_xy=(565,960))
    arrow(d,[(1210,650),(1210,870)],color=GOLD,label='бас тарту',label_xy=(1245,738))
    d.text((90,1260),'Ескерту: өту ретін бақылайтын жеке триггер SQL-де анықталмаған.',font=font(28),fill=INK)
    im.save(IMAGES/'02_booking_states.png',dpi=(300,300))


def flow_diagram():
    im,d = canvas('Уақыт, төлем және бар логикасы','Деректер қорында нақты іске асырылған тексерулер мен есептеу')
    box(d,(75,285,710,545),'bookings',['start_time < end_time','pc_id · tariff_id · status'],BLUE)
    box(d,(900,285,1590,545),'validate_booking()',['аймақ пен ұзақтық','компьютердің қолжетімділігі'],TEAL)
    box(d,(1770,285,2320,545),'Уақыт қиылысы',['b.start_time < NEW.end_time','b.end_time > NEW.start_time'],BLUE)
    arrow(d,[(710,415),(900,415)])
    arrow(d,[(1590,415),(1770,415)])
    d.text((83,605),'Триггер: bookings_validate_trigger · қиылыс болса, енгізу не өзгерту қабылданбайды',font=font(30,True),fill=INK)
    box(d,(75,750,700,1060),'payments',['amount > 0','Теңгерімді толықтыру'],TEAL)
    box(d,(890,750,1515,1060),'bookings',['status ≠ cancelled','total_amount · шығын'],BLUE)
    box(d,(1705,750,2320,1060),'bar_orders',['status = fulfilled','quantity × unit_price'],GOLD)
    arrow(d,[(700,905),(805,905),(805,1175),(1190,1175)],color=TEAL)
    arrow(d,[(1200,1060),(1200,1175)],color=BLUE)
    arrow(d,[(1705,905),(1600,905),(1600,1175),(1210,1175)],color=GOLD)
    d.rounded_rectangle((500,1160,1900,1290),radius=20,fill=PALE,outline=BLUE,width=4)
    d.text((555,1197),'v_client_finances: толықтыру − брондау − бар = есептік теңгерім',font=font(31,True),fill=INK)
    d.text((83,1320),'clients.balance сақталған мәнмен салыстырылады; автоматты есептен шығару триггері жоқ.',font=font(27),fill=INK)
    im.save(IMAGES/'03_overlap_and_payment_flow.png',dpi=(300,300))


def bar(d,x,y,label,value,max_value,width=470,color=BLUE):
    d.text((x,y),label,font=font(27),fill=INK)
    d.rounded_rectangle((x,y+40,x+width,y+68),radius=9,fill=PALE)
    if value:
        d.rounded_rectangle((x,y+40,x+max(12,int(width*value/max_value)),y+68),radius=9,fill=color)
    d.text((x+width+18,y+36),str(value),font=font(29,True),fill=INK)


def analytics(data):
    im,d = canvas('Оқу деректерінің негізгі көрсеткіштері','Табыс: аяқталған брондаулар · жүктеме: енгізу сәтіндегі белсенді сессиялар',height=1620)
    zmap={zid:name for zid,name,_ in data['zones']}
    pc_z={pid:zid for pid,zid,_,_ in data['pcs']}
    tmap={tid:name for tid,_,name,_ in data['tariffs']}
    revenue=defaultdict(int); active=Counter(); tariffs=defaultdict(int); clients=Counter()
    for _,cid,pid,tid,status,amount in data['bookings']:
        if status=='completed': revenue[pc_z[pid]]+=amount; tariffs[tid]+=amount
        if status=='active': active[pc_z[pid]]+=1
        if status!='cancelled': clients[cid]+=1
    box(d,(65,265,1160,770),'Аймақтар бойынша аяқталған табыс',['Теңге · брондау сомасы'],BLUE)
    maxrev=max(revenue.values())
    for i,(zid,name,capacity) in enumerate(data['zones']):
        bar(d,105,395+i*88,name,revenue[zid],maxrev,690,BLUE)
    box(d,(1230,265,2335,770),'Енгізу сәтіндегі жүктеме',['Белсенді компьютер / жалпы компьютер'],TEAL)
    for i,(zid,name,capacity) in enumerate(data['zones']):
        bar(d,1270,395+i*88,f'{name}  ({active[zid]}/{capacity})',active[zid],capacity,650,TEAL)
    box(d,(65,845,1160,1445),'Тарифтер рейтингі',['Аяқталған сессиялардан түскен табыс'],BLUE)
    top=sorted(tariffs.items(),key=lambda x:(-x[1],x[0]))[:4]
    for i,(tid,value) in enumerate(top):
        bar(d,105,990+i*95,tmap[tid],value,top[0][1],660,BLUE)
    box(d,(1230,845,2335,1445),'Клиенттер белсенділігі',['Төленген брондаулар саны'],GOLD)
    cmap=dict(data['clients'])
    top_clients=sorted(clients.items(),key=lambda x:(-x[1],x[0]))[:5]
    for i,(cid,value) in enumerate(top_clients):
        bar(d,1270,990+i*78,cmap[cid],value,max(clients.values()),600,GOLD)
    status=Counter(b[4] for b in data['bookings'])
    d.text((75,1520),f"Барлығы: {len(data['pcs'])} компьютер · {len(data['bookings'])} брондау · {status['completed']} аяқталған · {status['active']} белсенді",font=font(31,True),fill=INK)
    im.save(IMAGES/'04_analytics_overview.png',dpi=(300,300))


def shade(cell,color):
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    tcPr=cell._tc.get_or_add_tcPr(); shd=OxmlElement('w:shd'); shd.set(qn('w:fill'),color); tcPr.append(shd)


def text_style(run,size=12,bold=False):
    run.font.name='Times New Roman'; run.font.size=Pt(size); run.bold=bold


def paragraph(doc,text='',align=None,size=12,bold=False):
    p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(0)
    if align is not None: p.alignment=align
    text_style(p.add_run(text),size,bold)
    return p


def table(doc,caption,headers,rows,widths=None,new_page=False):
    paragraph(doc)
    label=paragraph(doc,caption,WD_ALIGN_PARAGRAPH.LEFT,12,True)
    if new_page: label.paragraph_format.page_break_before=True
    label.paragraph_format.keep_with_next=True
    t=doc.add_table(rows=1, cols=len(headers)); t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
    t.autofit=False
    for j,h in enumerate(headers):
        c=t.rows[0].cells[j]; c.text=h; shade(c,'DCEAF2'); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for row in rows:
        cells=t.add_row().cells
        for j,value in enumerate(row): cells[j].text=str(value); cells[j].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
    if widths:
        for row in t.rows:
            for c,w in zip(row.cells,widths): c.width=Cm(w)
    for i,row in enumerate(t.rows):
        for c in row.cells:
            for p in c.paragraphs:
                p.paragraph_format.space_before=Pt(2); p.paragraph_format.space_after=Pt(2)
                for r in p.runs: text_style(r,12,i==0)
    paragraph(doc)
    return t


def figure(doc,file,caption):
    paragraph(doc)
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next=True
    p.paragraph_format.keep_together=True
    p.add_run().add_picture(str(IMAGES/file),width=Cm(24.5))
    paragraph(doc,caption,WD_ALIGN_PARAGRAPH.CENTER,12,True)
    paragraph(doc)


def make_doc(data):
    doc=Document();sec=doc.sections[0];sec.orientation=WD_ORIENT.LANDSCAPE
    sec.page_width=Cm(29.7);sec.page_height=Cm(21)
    sec.left_margin=sec.right_margin=Cm(1.6);sec.top_margin=sec.bottom_margin=Cm(1.3)
    normal=doc.styles['Normal'];normal.font.name='Times New Roman';normal.font.size=Pt(12)
    paragraph(doc,'ALT UNIVERSITY',WD_ALIGN_PARAGRAPH.CENTER,13,True)
    paragraph(doc,'Компьютерлік клубта орындарды брондау жүйесі (Computer Club Booking System)',WD_ALIGN_PARAGRAPH.CENTER,18,True)
    paragraph(doc,'Пән: SQL және деректер қорын басқару · ДҚБЖ: PostgreSQL · 2026',WD_ALIGN_PARAGRAPH.CENTER,12)
    table(doc,'Кесте 1 – Пәндік аймақ нысандары мен бизнес-ережелері',
        ['Оқиға / бизнес-ереже','Тексерілетін шарт','ДҚ-дағы әрекет пен нәтиже'],[
        ('Орынды брондау','end_time > start_time','CHECK жарамсыз аралықты қабылдамайды'),
        ('Аймаққа сай тариф','pcs.zone_id = tariffs.zone_id','validate_booking() сәйкестікті тексереді'),
        ('Брондау ұзақтығы','duration_minutes сәйкес болуы керек','validate_booking() ұзақтықты тексереді'),
        ('Уақыт қиылысы','Бір pc_id үшін аралықтар қиылыспайды','bookings_validate_trigger қабылдамайды'),
        ('Брондаудан бас тарту','status = cancelled','total_amount = 0'),
        ('Теңгерімді толықтыру','payments.amount > 0','Толықтыру жазбасы сақталады'),
        ('Бар тапсырысы','status = fulfilled','Шығынға қосылады')],[6.4,8.3,11.5])
    figure(doc,'01_er_diagram.png','Сурет 1 – Деректер қорының концептуалды және логикалық ER-схемасы')
    table(doc,'Кесте 2 – Деректер қоры кестелерінің жиынтық сипаттамасы',
        ['Кесте','Қызметі','Негізгі кілт PK / Сыртқы кілт FK','UNIQUE / CHECK'],[
        ('zones','Ойын аймақтары','PK zone_id','zone_name UNIQUE; capacity > 0'),
        ('pcs','Компьютерлер','PK pc_id; FK zone_id → zones','pc_code UNIQUE; ram_gb > 0'),
        ('tariffs','Тарифтер','PK tariff_id; FK zone_id → zones','Атау, ұзақтық UNIQUE; price ≥ 0'),
        ('clients','Клиент пен теңгерім','PK client_id','phone UNIQUE; balance ≥ 0'),
        ('bookings','Брондау мен сессия','PK booking_id; FK client_id, pc_id, tariff_id','end_time > start_time; total_amount ≥ 0'),
        ('payments','Теңгерімді толықтыру','PK payment_id; FK client_id','reference_code UNIQUE; amount > 0'),
        ('bar_orders','Бар тапсырысы','PK bar_order_id; FK client_id','quantity > 0; unit_price ≥ 0')],[2.5,4.5,9.5,9.7])
    figure(doc,'02_booking_states.png','Сурет 2 – Брондау және ойын сессиясы күйлерінің диаграммасы')
    figure(doc,'03_overlap_and_payment_flow.png','Сурет 3 – Уақыт қиылысын тексеру (validate_booking) және қаржылық есеп логикасы')
    table(doc,'Кесте 3 – SQL-сұраныстар, көріністер (VIEW) және функциялар матрицасы',
        ['Нысан / сұраныс','Қолданылатын кестелер','Шығатын нәтиже'],[
        ('Сұраныс 1','zones, pcs, bookings','30 күндік жүктеме және табыс'),
        ('Сұраныс 2','tariffs, zones, bookings','Тарифтер рейтингі'),
        ('Сұраныс 3','clients, bookings, bar_orders','Клиент шығыны'),
        ('Сұраныс 4','pcs, zones, bookings','Бір сағаттағы бос компьютерлер'),
        ('Сұраныс 5','bookings, clients, pcs','Теңгерімі аз клиенттер'),
        ('Сұраныс 6','pcs','Күйді жаңарту; ROLLBACK'),
        ('v_available_pcs','pcs, zones, bookings','Қазір бос компьютерлер'),
        ('v_client_finances','clients, payments, bookings, bar_orders','Есептік және сақталған теңгерім айырмасы'),
        ('find_available_pcs()','pcs, zones, bookings','Берілген аралықтағы бос орындар'),
        ('validate_booking()','bookings, pcs, tariffs','Аймақ, ұзақтық, қиылысты тексеру')],[5.8,9.0,11.5],new_page=True)
    figure(doc,'04_analytics_overview.png','Сурет 4 – Тестілік деректер бойынша аймақтар жүктемесі мен табыс аналитикасы')
    table(doc,'Кесте 4 – PostgreSQL ортасында тестілеу және тұтастықты тексеру нәтижелері',
        ['Тексеру сценарийі','Күтілетін нәтиже','Нақты нәтиже'],[
        ('01 → 04 файлдары','Қатесіз іске қосу','PostgreSQL 16: қатесіз'),
        ('Теңгерім айырмасы','0 жазба','v_client_finances: 0 жазба'),
        ('Қиылысатын брондау','Триггер қатесі','bookings_validate_trigger қабылдамады'),
        ('Брондау күйлері','8 / 2 / 2 / 1','8 аяқталған; 2 белсенді; 2 алдағы; 1 тоқтатылған'),
        ('DUO-04 күйі','ROLLBACK кейін available','available')],[8,8,10.4])
    path=OUT/'Case_Club_Booking_System.docx';doc.save(path)
    assert len(doc.tables)==4 and len(doc.inline_shapes)==4
    return path


def main():
    global IMAGES
    OUT.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(prefix='club_case_') as temp:
        IMAGES=Path(temp)
        data=seed_data()
        er_diagram(data);states_diagram();flow_diagram();analytics(data)
        path=make_doc(data)
    print(path.relative_to(ROOT))
    lo=shutil.which('soffice') or shutil.which('libreoffice')
    if lo:
        result=subprocess.run([lo,'-env:UserInstallation=file:///tmp/club_case_lo','--headless','--convert-to','pdf','--outdir',str(OUT),str(path)],capture_output=True,text=True)
        if result.returncode!=0:raise RuntimeError(result.stderr)
        print((OUT/'Case_Club_Booking_System.pdf').relative_to(ROOT))

if __name__=='__main__':main()
