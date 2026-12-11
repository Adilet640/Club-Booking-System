#!/usr/bin/env python3
"""ALT үлгісі негізінде компьютерлік клубтың академиялық есебін құрастыру."""
from __future__ import annotations
from collections import Counter, defaultdict
from pathlib import Path
import importlib.util
import sys
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs'; FIG=DOCS/'case_diagrams'; SQL=ROOT/'sql'
TEMPLATE=ROOT/'OTCHET_STUDENT_DISCOUNT_MAP (1).docx'
OUTPUT=DOCS/'Otchet_Club_Booking_System.docx'
FILES=[SQL/'01_schema.sql',SQL/'02_seed_data.sql',SQL/'03_queries.sql',SQL/'04_views_and_logic.sql',ROOT/'scripts/make_zip.ps1',ROOT/'README.md']
for path in [TEMPLATE,*FILES,*[FIG/f'{i:02d}_{name}.png' for i,name in enumerate(['er_diagram','booking_states','overlap_and_payment_flow','analytics_overview'],1)]]:
    assert path.exists(),path
sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location('case_generator',ROOT/'scripts/generate_case.py')
case=importlib.util.module_from_spec(spec);spec.loader.exec_module(case)
seed=case.seed_data()

# Бесінші сурет: тек нақты SQL нысандары көрсетілген.
def architecture_diagram():
    dest=FIG/'05_architecture_and_views.png'
    font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    im=Image.new('RGB',(2400,1240),'white');d=ImageDraw.Draw(im)
    navy='#18344f'; teal='#178a82'; blue='#276d97'; gold='#d39b36'
    d.rectangle((0,0,2400,145),fill=navy)
    d.text((75,40),'Кестелер, көріністер және іздеу функциясы',font=ImageFont.truetype(bold,49),fill='white')
    def box(x,y,w,h,title,lines,color):
        d.rounded_rectangle((x,y,x+w,y+h),radius=20,outline=color,width=5,fill='white')
        d.rectangle((x,y,x+w,y+58),fill=color)
        d.text((x+19,y+13),title,font=ImageFont.truetype(bold,31),fill='white')
        for j,line in enumerate(lines):d.text((x+20,y+78+j*41),line,font=ImageFont.truetype(font,27),fill=navy)
    def arrow(a,b,color):
        d.line((a,b),fill=color,width=6)
        x1,y1=a;x2,y2=b
        if x2>x1:d.polygon([(x2,y2),(x2-22,y2-11),(x2-22,y2+11)],fill=color)
        else:d.polygon([(x2,y2),(x2+22,y2-11),(x2+22,y2+11)],fill=color)
    box(70,260,660,310,'pcs · zones · bookings',['Компьютердің техникалық күйі','Брондаудың уақыт аралығы'],blue)
    box(70,710,660,330,'clients · payments',['Клиент және теңгерім','Толықтыру операциялары'],teal)
    box(870,710,660,330,'bookings · bar_orders',['Брондау ақысы','Орындалған бар тапсырысы'],gold)
    box(1680,245,650,240,'v_available_pcs',['Осы сәттегі бос компьютерлер'],teal)
    box(1680,545,650,240,'find_available_pcs()',['Берілген аралық пен аймақ'],blue)
    box(1680,900,650,245,'v_client_finances',['Есептік және сақталған теңгерім'],gold)
    arrow((730,360),(1680,360),teal)
    arrow((730,455),(1680,665),blue)
    d.line([(730,880),(785,880),(785,1090),(1650,1090),(1650,1010),(1680,1010)],fill=gold,width=6)
    d.polygon([(1680,1010),(1658,999),(1658,1021)],fill=gold)
    arrow((1530,880),(1680,1010),gold)
    d.text((80,1150),'Көріністер мен функция кестелердегі деректерді есептейді; бастапқы жазбаларды өзгертпейді.',font=ImageFont.truetype(font,27),fill=navy)
    im.save(dest,dpi=(220,220))
    return dest
architecture_diagram()

# Бірінші беттің абзацтары, логотипі, стильдері, өрістері мен колонтитулдары сақталады.
doc=Document(TEMPLATE)
assert doc.paragraphs[4].text=='Пән атауы: WEB бағдарламалау'
assert doc.paragraphs[6].text=='Алматыдағы студенттік жеңілдіктер картасы (Student Discount Map)'
doc.paragraphs[4].runs[1].text='SQL және деректер қорын басқару'
doc.paragraphs[6].runs[0].text='Компьютерлік клубта орындарды брондау жүйесі (Computer Club Booking System)'
# Бұрын берілген орындаушылар мен оқытушы аттары сақталады.
doc.paragraphs[12].runs[1].text='Махашева Н.'
for run,value in zip(doc.paragraphs[13].runs[1:6],['Қылышбай Д.,','\n','Өмірсерікұлы Е.,','\n','Ералиева З.,\nТұрсынбай Д.']):run.text=value
doc.paragraphs[16].paragraph_format.space_before=Cm(2.7)
body=doc._element.body;last=doc.paragraphs[16]._element
for e in list(body)[list(body).index(last)+1:]:
    if e.tag!=qn('w:sectPr'):body.remove(e)
normal=doc.styles['Normal'];normal.font.name='Times New Roman';normal.font.size=Pt(14)
code_style=doc.styles.add_style('CodeListing',WD_STYLE_TYPE.PARAGRAPH)
code_style.font.name='Courier New';code_style.font.size=Pt(10)
code_style.paragraph_format.space_before=Pt(0);code_style.paragraph_format.space_after=Pt(0)
code_style.paragraph_format.line_spacing=1.0;code_style.paragraph_format.first_line_indent=Cm(0)


def fmt(p,kind='body',size=14):
    f=p.paragraph_format;f.space_before=Pt(0);f.space_after=Pt(0);f.line_spacing=1.0
    f.first_line_indent=Cm(1.25 if kind=='body' else 0)
    p.alignment={'body':WD_ALIGN_PARAGRAPH.JUSTIFY,'heading':WD_ALIGN_PARAGRAPH.LEFT,'caption':WD_ALIGN_PARAGRAPH.CENTER,'left':WD_ALIGN_PARAGRAPH.LEFT,'code':WD_ALIGN_PARAGRAPH.LEFT}[kind]
    for r in p.runs:
        r.font.name='Courier New' if kind=='code' else 'Times New Roman'
        r.font.size=Pt(size);r.bold=kind=='heading'
        if kind=='code':
            scale=OxmlElement('w:w');scale.set(qn('w:val'),'65');r._element.get_or_add_rPr().append(scale)

    return p

def p(text='',kind='body',size=14):
    x=doc.add_paragraph();x.style=code_style if kind=='code' else normal;x.add_run(text);return fmt(x,kind,size)

def gap():p('',kind='left')

def head(title,major=False):
    x=p(title,'heading');x.paragraph_format.keep_with_next=True
    if major:x.paragraph_format.page_break_before=True
    gap()
    return x

def table(label,headers,rows,widths):
    gap();x=p(label,'heading');x.paragraph_format.keep_with_next=True
    t=doc.add_table(rows=1,cols=len(headers));t.style='TableNormal';t.autofit=False;t.alignment=WD_TABLE_ALIGNMENT.CENTER
    borders=OxmlElement('w:tblBorders')
    for edge in ('top','left','bottom','right','insideH','insideV'):
        e=OxmlElement('w:'+edge);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'B7C4CC');borders.append(e)
    t._tbl.tblPr.append(borders)
    for j,h in enumerate(headers):t.rows[0].cells[j].text=h
    for row in rows:
        cells=t.add_row().cells
        for j,v in enumerate(row):cells[j].text=str(v)
    for i,row in enumerate(t.rows):
        for j,c in enumerate(row.cells):
            c.width=Cm(widths[j])
            for q in c.paragraphs:
                fmt(q,'left',12)
                for r in q.runs:r.bold=i==0
    gap()
    return t

def figure(file,label,width=16.4):
    gap();x=doc.add_paragraph();fmt(x,'caption');x.add_run().add_picture(str(FIG/file),width=Cm(width))
    p(label,'caption');gap()

def listing(label,lines):
    p(label,'heading');gap()
    for line in lines:
        q=p(line,'code',10)
        q.paragraph_format.keep_together=False
        if not line: q.paragraph_format.line_spacing=Pt(2)

status=Counter(row[4] for row in seed['bookings'])
zone_by_pc={pc:zone for pc,zone,_,_ in seed['pcs']}
revenue=defaultdict(int);active=Counter()
for _,client,pc,tariff,state,amount in seed['bookings']:
    if state=='completed':revenue[zone_by_pc[pc]]+=amount
    if state=='active':active[zone_by_pc[pc]]+=1

# Мазмұн.
head('МАЗМҰНЫ',True)
contents=['КІРІСПЕ','1-БӨЛІМ. ПӘНДІК АЙМАҚТЫ ТАЛДАУ ЖӘНЕ ДЕРЕКТЕР ҚОРЫН ЖОБАЛАУ','1.1 Компьютерлік клубтың жұмыс үдерістері','1.2 Талаптар және реляциялық модель','1.3 Қалыпқа келтіру және байланыстар','2-БӨЛІМ. POSTGRESQL ДЕРЕКТЕР ҚОРЫНЫҢ ФИЗИКАЛЫҚ ҚҰРЫЛЫМЫ','2.1 Кестелер, деректер типтері және шектеулер','2.2 Брондау күйлері, төлем және бар','2.3 Уақыт қиылысы және есептік көріністер','3-БӨЛІМ. SQL-СҰРАНЫСТАР, КӨРІНІСТЕР ЖӘНЕ ТЕСТІЛЕУ НӘТИЖЕЛЕРІ','3.1 Аналитикалық сұраныстар','3.2 Аймақ жүктемесі мен табыс','3.3 Көріністер және PostgreSQL тексеруі','ҚОРЫТЫНДЫ','ПАЙДАЛАНЫЛҒАН ӘДЕБИЕТТЕР ТІЗІМІ','ҚОСЫМША','Қосымша A–F. Бағдарламалық бөлімнің толық мәтіні']
for x in contents:p(x,'left')

# Кіріспе: негізгі ұғымдар мен жобаның тексерілетін шекарасы.
head('КІРІСПЕ',True)
for title,texts in [
('Жобаның өзектілігі',[
'Компьютерлік клубта бір орынға бірнеше клиент әртүрлі уақытта өтініш бере алады. Қызметкер бос компьютерді тек ағымдағы күйіне қарап таңдаса, алдын ала жасалған брондауды байқамай қалуы мүмкін. Сондықтан компьютердің техникалық күйін және брондау аралығын бірге қарастыру қажет.',
'Клубтағы Standard, VIP, Bootcamp және Duo аймақтарының жабдықтары мен бағасы бірдей емес. Аймақ пен тарифтің сәйкестігі сақталмаса, есепте клиентке басқа аймақтың тарифі қолданылуы мүмкін. Уақыт аралығының дұрыс енгізілуі де маңызды: сессияның аяқталуы басталуынан кейін болуы тиіс.',
'Төлем, брондау ақысы және бар тапсырысы жеке операциялар ретінде тіркеледі. Клиенттің сақталған теңгерімін түсіндіру үшін толықтыру мен шығынды бір формуламен салыстыру керек. Бұл оқу жобасы осы есепті v_client_finances көрінісінде көрсетеді; автоматты есептен шығару қарастырылмаған.']),
('Жобаның мақсаты',[
'Жобаның мақсаты — PostgreSQL жүйесінде компьютерлік клубтың негізгі деректерін реттелген реляциялық модельге орналастыру және орынға уақыт бойынша қолжетімділікті тексеру. Нәтиже SQL сценарийлері арқылы іске қосылады, ал талдамалық сұраныстар клуб жұмысының нақты көрсеткіштерін есептейді.',
'Деректер қорының жобасы клиент, аймақ, компьютер, тариф және операциялар арасындағы тәуелділіктерді айқын береді. Кестелерде Негізгі кілт PK, Сыртқы кілт FK, UNIQUE, NOT NULL және CHECK шектеулері қолданылады. Брондау уақытының қиылысын триггер тексереді.']),
('Жобаның міндеттері',[
'Бірінші міндет — пәндік аймақтың жеті кестесін 3НФ қағидасына сай анықтау. Екінші міндет — теріс сомаға, жарамсыз уақыт аралығына және қате мәртебеге жол бермейтін шектеулерді енгізу. Үшінші міндет — сынақ деректерін әртүрлі брондау күйімен толықтыру.',
'Төртінші міндет — аймақ табысын, тариф рейтингін, клиент шығынын және бос компьютерлерді SQL арқылы есептеу. Бесінші міндет — v_available_pcs, v_client_finances және find_available_pcs() нысандарын қолдану. Соңғы міндет — деректер қорын pgAdmin 4 пен psql арқылы қайталап іске қосуды көрсету.']),
('Зерттеу объектісі',[
'Зерттеу объектісі — компьютерлік клубта ойын орнын таңдау, брондау, ойын сессиясын жүргізу, теңгерімді толықтыру және бар тапсырысын тіркеу үдерістері. Олардың әрқайсысы бір немесе бірнеше кестедегі жазбалармен берілген.']),
('Зерттеу пәні',[
'Зерттеу пәні — аталған үдерістердің PostgreSQL деректер қорындағы құрылымы, тұтастық ережелері және есептік сұраныстары. Жобаға веб-қосымша мен сыртқы төлем қызметі кірмейді; есеп тек SQL құрамында орындалатын әрекеттерді сипаттайды.'])]:
    head(title)
    for x in texts:p(x)

# 1-бөлім.
head(contents[1],True)
head(contents[2])
p('Клиент аймақ пен компьютерді таңдап, тарифтің ұзақтығына сай уақыт аралығын белгілейді. Бір компьютердің бір уақытта екі белсенді брондауға берілуі қате болар еді. Брондау тоқтатылса, оның total_amount мәні нөлге тең. Аяқталған сессия клубтың брондау табысын есептеуге кіреді.')
p('pcs.status өрісі available, maintenance және retired мәндерін қабылдайды. Бұл компьютердің техникалық күйі; bookings.status өрісіндегі booked, active, completed және cancelled мәндерімен шатастыруға болмайды. Уақыт бойынша бос орын іздеу екі кестедегі деректерді салыстырады.')
p('Оқу деректерінде 4 ойын аймағы, 18 компьютер, 8 тариф және 8 клиент бар. Барлық клиенттің телефоны бірегей. Тариф бағаcы numeric(12, 2) түрінде сақталады, ал ұзақтығы минутпен беріледі. Әр брондау клиентке, компьютерге және тарифке байланысады.')
head(contents[3])
p('Басты кестелер — zones, pcs, tariffs, clients, bookings, payments және bar_orders. zones кестесінің zone_id кілті pcs пен tariffs ішінде Сыртқы кілт FK ретінде пайдаланылады. bookings жазбасы clients, pcs және tariffs кестелеріне сілтейді. payments пен bar_orders клиентке тиесілі.')
table('Кесте 1.1 – Жеті кестенің құрылымы мен негізгі байланыстары',['Кесте','Негізгі бағандар','Байланыс'],[
('zones','zone_id, zone_name, capacity','Аймақ → компьютер, тариф'),
('pcs','pc_id, zone_id, pc_code, status','zone_id → zones'),
('tariffs','tariff_id, zone_id, duration_minutes, price','zone_id → zones'),
('clients','client_id, full_name, phone, balance','Клиент → операциялар'),
('bookings','booking_id, client_id, pc_id, tariff_id, start_time, end_time','Клиент, компьютер, тариф'),
('payments','payment_id, client_id, amount, payment_method','client_id → clients'),
('bar_orders','bar_order_id, client_id, quantity, unit_price','client_id → clients')],[2.5,8,5.9])
p('Кестедегі байланыстар бір атауды бірнеше операцияға көшірмеуге мүмкіндік береді. Мысалы, аймақ атауы брондау ішінде жазылмайды; ол компьютер арқылы табылады. Осы себеппен аймақ атауы өзгерсе, оны бір ғана zones жазбасында түзету жеткілікті.')
figure('01_er_diagram.png','Сурет 1.1 – Деректер қорының ER-схемасы')
p('ER-схемада 1:N қатынастары көрсетілген. Бір клиенттің бірнеше брондауы, толықтыруы және бар тапсырысы болуы мүмкін. Бір тариф бірнеше брондауда қолданылуы мүмкін, бірақ әр брондау бір ғана тарифке сілтейді.')
head(contents[4])
p('1НФ үшін бағандағы мән бөлінбейтін бірлік ретінде сақталады: компьютер коды, процессор моделі және жедел жад бөлек өрістерге жазылады. Бір клиенттің бірнеше бар тапсырысы бір ұяшыққа тізімделмейді; әр тапсырыс bar_orders ішінде жеке жол алады.')
p('2НФ бойынша барлық кестенің Негізгі кілт PK өрісі бір бағаннан тұрады. Сондықтан құрамдас кілттің тек бір бөлігіне тәуелді өріс жоқ. Мысалы, tariffs кестесіндегі price пен duration_minutes нақты tariff_id мәніне тәуелді.')
p('3НФ үшін аймақ атауы pcs немесе bookings ішінде қайталанбайды, ал клиент телефоны bookings ішінде сақталмайды. Дегенмен clients.balance операциялардан есептелетін сақталған көшірме болып табылады. Оны v_client_finances көрінісіндегі calculated_balance және balance_difference өрістерімен салыстыру қажет.')

# 2-бөлім.
head(contents[5],True)
head(contents[6])
p('01_schema.sql барлық жеті кестені транзакция ішінде құрады. Идентификаторлар GENERATED BY DEFAULT AS IDENTITY түрінде беріледі. Брондау мен төлем уақыттары timestamptz, ақшалай сомалар numeric(12, 2) типімен сақталады. Жол мәтіндерінің ұзындығы varchar арқылы шектелген.')
p('zones кестесінің zone_name бағаны бірегей, capacity мәні нөлден үлкен. pcs кестесінде pc_code бірегей; cpu_model, gpu_model және ram_gb жабдықты сипаттайды. Техникалық status тек available, maintenance немесе retired бола алады.')
p('tariffs кестесінде аймақ, атау, duration_minutes, price және is_active берілген. Бір аймақта бірдей атау не бірдей ұзақтық екі рет жазылмайды. clients кестесінде phone бірегей, balance теріс емес. bookings кестесі start_time мен end_time арасындағы тәртіпті және cancelled күйіне нөлдік төлемді талап етеді.')
table('Кесте 2.1 – Деректер тұтастығы шектеулері мен индекстер жиынтығы',['Тетік','Қолданылатын өрістер','Нәтиже'],[
('PK','Жеті кестенің *_id өрісі','Жазбаны бірмәнді анықтау'),
('FK','zone_id, client_id, pc_id, tariff_id','Жоқ нысанға сілтемені тоқтату'),
('UNIQUE','zone_name, pc_code, phone, reference_code','Қайталанатын мәнді тоқтату'),
('CHECK','end_time, amount, price, balance, status','Уақыт, сома, күй шарттары'),
('Индекс','bookings_pc_interval_idx','Компьютер мен уақытты іздеу'),
('Индекстер','bookings_client_idx, payments_client_idx, bar_orders_client_idx','Клиент операцияларын іздеу')],[2.6,7.2,6.6])
p('bar_orders.total_amount — quantity * unit_price өрнегінен жасалатын GENERATED ALWAYS AS ... STORED бағаны. Орындалмаған cancelled тапсырыс клиенттің бар шығынына қосылмайды. payments кестесінде тек теңгерімді толықтыру операциялары берілген; payment_method мәндері cash, card және qr.')
listing('Листинг 2.1 – Брондау уақытына арналған CHECK шарты',['CHECK (end_time > start_time),','CHECK (status <> \'cancelled\' OR total_amount = 0)'])
p('Бұл екі шарт сессияның дұрыс аралығын және тоқтатылған брондауда ақының болмауын қамтамасыз етеді. Оған қосымша брондау мен төлем сомалары теріс болмауы тиіс. Компьютердің күйін өзгерту бар брондаудың мәртебесін автоматты өзгертпейді.')
head(contents[7])
p('02_seed_data.sql оқу деректерін бір транзакциямен енгізеді. Брондау уақыттары CURRENT_TIMESTAMP мәніне қатысты есептеледі. Сол сәтте 8 сессия аяқталған, 2 сессия белсенді, 2 брондау алдағы уақытқа қойылған және 1 брондау тоқтатылған. Бұл күйдің әрқайсысын жеке сұраумен көруге болады.')
figure('02_booking_states.png','Сурет 2.1 – Брондау және ойын сессиясының күйлері')
p('booked → active → completed өтуі қолданбалық үдерісті түсіндіреді. SQL-дегі CHECK рұқсат етілген мәндерді шектейді, бірақ күйдің ауысу ретін жеке тексермейді. Сондықтан completed жазбасын қайта booked күйіне ауыстыруға тыйым салатын ереже бұл нұсқада жоқ.')
p('Клиент теңгерімінің бастапқы мәндері тестілік деректерде толықтырулардан брондау және орындалған бар тапсырыстарының сомасын шегеру арқылы берілген. Операцияларды қосқаннан кейін clients.balance автоматты жаңартылмайды. Сәйкессіздікті v_client_finances көрінісі көрсетеді.')
figure('03_overlap_and_payment_flow.png','Сурет 2.2 – Уақыт қиылысы, толықтыру және бар шығыны')
p('Ойын сессиясы кезіндегі тауар тапсырысы bar_orders жолымен беріледі. quantity және unit_price әр тапсырыстың сомасын анықтайды. Орындалған fulfilled тапсырыс есептік шығынға қосылады, ал cancelled тапсырыс қосылмайды.')
head(contents[8])
p('04_views_and_logic.sql ішіндегі validate_booking() брондаудың тариф аймағы компьютер аймағына тең екенін, сессия ұзақтығы duration_minutes мәніне сай екенін және компьютердің available күйінде тұрғанын тексереді. Уақыт қиылысса, функция қате қайтарады.')
listing('Листинг 2.2 – Брондау аралықтарының қиылыс шарты',['b.start_time < NEW.end_time AND b.end_time > NEW.start_time'])
p('Бұл шарт [басы, соңы) аралықтарына сәйкес келеді: бір сессия аяқталған мезетте келесі сессия бастала алады. bookings_validate_trigger жаңа брондау енгізілгенде және pc_id, tariff_id, start_time, end_time немесе status өзгергенде іске қосылады.')
figure('05_architecture_and_views.png','Сурет 2.3 – Кестелер, көріністер және бос орынды іздеу функциясы')
p('v_available_pcs осы сәтте бос компьютерлерді көрсетеді. find_available_pcs() пайдаланушы берген уақыт аралығын және қажет болса аймақты қабылдайды. v_client_finances толықтыру мен шығынды біріктіріп, сақталған теңгерімнен есептік мәннің айырмасын шығарады.')

# 3-бөлім.
head(contents[9],True)
head(contents[10])
p('03_queries.sql файлында алты сұраныс бар. Біріншісі 30 күнге қатысты өткен уақыт бөлігін аймақ сыйымдылығына бөліп жүктеме пайызын есептейді және completed сессиялардан түскен табысты қосады. Екіншісі тарифтерді аяқталған брондаулар саны мен табыс бойынша реттейді.')
p('Үшінші сұраныс bookings және bar_orders сомаларын алдымен клиент бойынша жеке топтайды. Бұл екі кестені бірден біріктіргенде пайда болатын жол көбейтілуін болдырмайды. Төртінші сұраныс NOT EXISTS арқылы таңдалған бір сағатқа қиылысатын брондауы жоқ компьютерлерді табады.')
p('Бесінші сұраныс болашақ booked брондауы бар және теңгерімі 12 000 теңгеден төмен клиенттерді сүзеді. Алтыншы сұраныс DUO-04 компьютерін maintenance күйіне уақытша ауыстырады да, ROLLBACK арқылы бастапқы available күйін сақтайды. Файлда HAVING пен CASE қолданылмаған.')
table('Кесте 3.1 – SQL-сұраныстардың міндеттері мен қолданылатын кестелер',['№','Кестелер','Есеп'],[
('1','zones, pcs, bookings','Аймақ жүктемесі мен табысы'),('2','tariffs, zones, bookings','Тарифтер рейтингі'),('3','clients, bookings, bar_orders','Клиенттің жалпы шығыны'),('4','pcs, zones, bookings','Бос компьютерлер'),('5','bookings, clients, pcs','Теңгерімі аз клиенттер'),('6','pcs','Күйді өзгерту және ROLLBACK')],[1,7.5,7.9])
listing('Листинг 3.1 – Қиылысты жоққа шығарып бос орынды табу',["WHERE p.status = 'available'",'  AND NOT EXISTS (',"      SELECT 1 FROM bookings b WHERE b.pc_id = p.pc_id", "        AND b.status <> 'cancelled'",'        AND b.start_time < r.end_time AND b.end_time > r.start_time', '  )'])
p('Аралықты іздеу бір компьютерге арналған барлық аяқталған, белсенді және алдағы брондауды ескереді. Тоқтатылған брондау бос орынды бөгемейді. Компьютер maintenance немесе retired күйінде болса, оның аралығы бос болған күннің өзінде тізімге кірмейді.')
head(contents[11])
p('Тестілік деректерде аяқталған брондаулардың жалпы табысы аймақтар бойынша бөлінеді. VIP аймағы 6 800 теңге, Standard 4 700 теңге, Bootcamp 2 800 теңге және Duo 2 200 теңге береді. Бұл мәндер тек completed күйіндегі total_amount сомасынан алынды.')
figure('04_analytics_overview.png','Сурет 3.1 – Оқу деректеріндегі аймақ, тариф және клиент көрсеткіштері')
table('Кесте 3.2 – Аймақтар бойынша аяқталған сессия табысы мен жүктеме',['Аймақ','Табыс, теңге','Белсенді орын / сыйымдылық'],[(name,revenue[z],f'{active[z]}/{cap}') for z,name,cap in seed['zones']],[5.2,4,7.2])
p('Белсенді орын көрсеткіші 02_seed_data.sql орындалған сәтке қатысты: Standard аймағында 1/6, Bootcamp аймағында 1/4. VIP пен Duo аймақтарында сол мезетте белсенді сессия жоқ. Тарифтер ішіндегі ең жоғары жеке түсім VIP 3 сағат тарифіне тиесілі — 5 000 теңге.')
head(contents[12])
p('v_available_pcs көрінісі pcs.status = available компьютерлердің ағымдағы уақытта қиылысатын брондауы жоқтарын қайтарады. find_available_pcs() уақыт аралығын параметр ретінде қабылдайды; соңғы мезет бастапқы мезеттен кейін болмаған жағдайда қате береді. Бұл функция аймақ бойынша қосымша сүзуді де қолдайды.')
p('v_client_finances көрінісі payments.amount толықтыруларын, cancelled емес bookings.total_amount шығынын және fulfilled bar_orders.total_amount шығынын клиент бойынша жеке жинақтайды. calculated_balance мәні сақталған clients.balance мәнімен салыстырылады. balance_difference нөлден өзге болса, операциялар мен сақталған теңгерімді тексеру керек.')
p('PostgreSQL 16 ортасында SQL файлдары 01 → 04 ретімен қатесіз орындалды. Оқу деректерінен кейін v_client_finances көрінісінде balance_difference <> 0 шартын қанағаттандыратын жол саны нөл болды. Қиылысатын жаңа брондау әрекетін bookings_validate_trigger қабылдамады.')
table('Кесте 3.3 – PostgreSQL 16 ортасында бағдарламалық бөлімді тестілеу',['Сынақ','Күтілетін нәтиже','Бақыланған нәтиже'],[
('01 → 04 файлдары','Қатесіз іске қосу','Қатесіз орындалды'),('Теңгерім айырмасы','0 жазба','0 жазба'),('Қиылысатын брондау','Қате қайтару','Триггер қатесі'),('Брондау күйлері','8 / 2 / 2 / 1','8 / 2 / 2 / 1'),('DUO-04 күйі','ROLLBACK кейін available','available')],[5,5.5,5.9])
p('03_queries.sql ішіндегі жаңарту мысалы транзакция соңында ROLLBACK орындайды. Сондықтан тексеруден кейін DUO-04 компьютерінің available күйі сақталады. Теріс баға, жарамсыз уақыт және рұқсат етілмеген мәртебе 01_schema.sql шектеулеріне қайшы келеді.')

# Бір бетке жоспарланған қорытынды.
head('ҚОРЫТЫНДЫ',True)
for text in [
'Жоба аясында компьютерлік клубтың ойын аймақтары, компьютерлері, тарифтері, клиенттері және операциялары үшін жеті кестелі PostgreSQL деректер қоры жасалды. Әр кестеде Негізгі кілт PK берілген, ал тәуелді жазбалар Сыртқы кілт FK арқылы байланысқан. Бұл құрылым брондау жазбасында клиент пен аймақ сипаттамаларын қайталамай, оларды тиісті кестелерден табуға мүмкіндік береді. Аймақ, компьютер және тариф туралы мәліметтер тәуелсіз түзетіледі, сондықтан бір атауды бірнеше брондауда бірдей өзгерту қажет болмайды.',
'Құрылымдық шектеулер нақты қателерді тоқтатады: end_time мәні start_time мәнінен кейін болуы тиіс, сома теріс болмайды, телефон мен компьютер коды қайталанбайды. Брондау үшін төрт, компьютер үшін үш, бар тапсырысы үшін екі рұқсат етілген күй анықталған. Тоқтатылған брондау ақысы нөлге тең болуы міндетті. Бар тапсырысының жалпы сомасы quantity мен unit_price көбейтіндісінен автоматты есептеледі; орындалмаған тапсырыс шығынға қосылмайды.',
'Уақыт аралығын қорғау үшін validate_booking() функциясы және bookings_validate_trigger триггері енгізілді. Олар компьютер мен тариф аймағының сәйкестігін, тариф ұзақтығын, компьютердің техникалық күйін және басқа брондаулармен қиылысуды тексереді. Бір сессия аяқталған мезетте келесі сессия бастала алады; оның алдында басталатын аралық қате ретінде қабылданады. Триггер тексеру кезінде компьютер жолын бұғаттап, бір компьютерге қатар келетін жазу әрекеттерін реттейді.',
'Оқу деректері төрт аймақты, 18 компьютерді, сегіз тарифті, сегіз клиентті және 13 брондауды қамтиды. Аяқталған сессиялардан ең жоғары табыс VIP аймағында байқалды: 6 800 теңге. Сұраныстар аймақ жүктемесін, тариф рейтингін, клиенттің компьютер мен бар шығынын және алдағы уақыттағы бос орындарды есептейді. Оқу деректері болашақ, белсенді, аяқталған және тоқтатылған брондаулардың әрқайсысына сұрау жүргізуге мүмкіндік береді.',
'Екі көрініс күнделікті тексеруге арналған. v_available_pcs осы сәтте бос компьютерлерді береді. v_client_finances толықтырулар мен шығындардың есептік қалдығын clients.balance өрісіндегі сақталған мәнмен салыстырады. Оқу деректерінде бұл айырма нөлге тең, бірақ жаңа операциялардан кейін теңгерімді автоматты өзгертетін триггер әзірге жоқ. Бұл шектеу есептік көрініс пен сақталған мәннің айырмасын тұрақты бақылау қажеттігін көрсетеді.',
'Келесі жұмыс ретінде теңгерімді операциялармен транзакциялық түрде келісу, брондау күйлерінің өту тәртібін тексеру және сыртқы төлем растауын қосу орынды. Бұл өзгерістер қазіргі модельдің шегін нақты көрсетеді. Қолдағы нұсқа pgAdmin 4 пен psql ортасында бірізді іске қосылып, деректер тұтастығы мен негізгі есептік міндеттерді көрсетуге жеткілікті. Келесі нұсқаның дұрыстығын дәлелдеу үшін транзакциялық төлем сынақтары мен күйлер ауысуының теріс сценарийлерін қосу керек.',
]:p(text)

# Дәл он электрондық дереккөз.
head('ПАЙДАЛАНЫЛҒАН ӘДЕБИЕТТЕР ТІЗІМІ',True)
references=[
('PostgreSQL 16 Documentation. SQL Language','https://www.postgresql.org/docs/16/sql.html'),
('PostgreSQL 16 Documentation. Data Definition','https://www.postgresql.org/docs/16/ddl.html'),
('PostgreSQL 16 Documentation. Constraints','https://www.postgresql.org/docs/16/ddl-constraints.html'),
('PostgreSQL 16 Documentation. Data Types','https://www.postgresql.org/docs/16/datatype.html'),
('PostgreSQL 16 Documentation. Indexes','https://www.postgresql.org/docs/16/indexes.html'),
('PostgreSQL 16 Documentation. CREATE VIEW','https://www.postgresql.org/docs/16/sql-createview.html'),
('PostgreSQL 16 Documentation. PL/pgSQL Trigger Functions','https://www.postgresql.org/docs/16/plpgsql-trigger.html'),
('PostgreSQL 16 Documentation. SELECT','https://www.postgresql.org/docs/16/sql-select.html'),
('PostgreSQL 16 Documentation. Date/Time Functions','https://www.postgresql.org/docs/16/functions-datetime.html'),
('PostgreSQL 16 Documentation. Numeric Types','https://www.postgresql.org/docs/16/datatype-numeric.html'),
]
assert len(references)==10
for i,(title,url) in enumerate(references,1):p(f'{i}. {title} [Электрондық ресурс]. – URL: {url}','left')

# Толық қосымшалар: жолдар өзгеріссіз алынады, ешқандай үзінді қалдырылмайды.
head('ҚОСЫМША',True)
p('Төменде бағдарламалық бөлімнің алты файлы толық берілген. Листинг жолдары репозиторийдегі UTF-8 мәтіндерімен бірдей ретте алынған. Қосымшалар деректер қорын тексеруге және қайта іске қосуға арналған.')
for letter,path in zip('ABCDEF',FILES):
    title=f'Қосымша {letter}. {path.relative_to(ROOT).as_posix()}'
    lines=path.read_text(encoding='utf-8').splitlines()
    listing(title,lines)

DOCS.mkdir(exist_ok=True)
doc.save(OUTPUT)
assert len(doc.tables)==5 and len(doc.inline_shapes)==6 # Титулдағы логотип + 5 сурет.
print('Есеп:',OUTPUT)
print('Кестелер:',len(doc.tables),'Суреттер:',len(doc.inline_shapes)-1,'Қосымша жолдары:',sum(len(x.read_text(encoding='utf-8').splitlines()) for x in FILES))
