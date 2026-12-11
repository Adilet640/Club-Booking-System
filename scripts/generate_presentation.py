#!/usr/bin/env python3
"""SQL жобасының 14 слайдтық қорғау материалын құрастыру."""
from __future__ import annotations
from collections import Counter, defaultdict
from pathlib import Path
import importlib.util
import subprocess
import sys

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'presentation'
DIAGRAMS = ROOT / 'docs' / 'case_diagrams'
FONT = 'DejaVu Sans'
NAVY = RGBColor(24, 49, 73)
BLUE = RGBColor(38, 106, 150)
TEAL = RGBColor(22, 138, 130)
GOLD = RGBColor(211, 151, 42)
INK = RGBColor(37, 55, 73)
MUTED = RGBColor(92, 111, 127)
PALE = RGBColor(238, 244, 248)
WHITE = RGBColor(255, 255, 255)
BG = RGBColor(250, 252, 253)
W, H = 13.333, 7.5

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('case_generator', ROOT / 'scripts' / 'generate_case.py')
case = importlib.util.module_from_spec(spec)
spec.loader.exec_module(case)
seed = case.seed_data()


def rect(slide,x,y,w,h,fill=WHITE,line=None,radius=False):
    shape=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE, Inches(x),Inches(y),Inches(w),Inches(h))
    shape.fill.solid(); shape.fill.fore_color.rgb=fill
    shape.line.fill.background() if line is None else None
    if line is not None: shape.line.color.rgb=line
    return shape


def text(slide,value,x,y,w,h,size=20,color=INK,bold=False,align=PP_ALIGN.LEFT,margin=0.02):
    shape=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
    tf=shape.text_frame; tf.clear(); tf.word_wrap=True
    tf.margin_left=tf.margin_right=Inches(margin); tf.margin_top=tf.margin_bottom=Inches(margin)
    for i,line in enumerate(value.split('\n')):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        p.text=line; p.alignment=align; p.space_after=Pt(0)
        p.font.name=FONT; p.font.size=Pt(size); p.font.bold=bold; p.font.color.rgb=color
    return shape


def base(title,number,kicker=None):
    s=prs.slides.add_slide(prs.slide_layouts[6]); s.background.fill.solid(); s.background.fill.fore_color.rgb=BG
    rect(s,0,0,0.17,H,TEAL)
    text(s,title,0.6,0.35,11.9,0.62,28,NAVY,True)
    rect(s,0.6,1.08,1.15,0.06,TEAL)
    if kicker: text(s,kicker,0.6,1.25,11.9,0.4,13,MUTED)
    text(s,f'{number:02d} / 14',11.9,7.1,0.85,0.22,10,MUTED,align=PP_ALIGN.RIGHT)
    return s


def card(slide,x,y,w,h,title,lines,color=BLUE,body=18):
    rect(slide,x,y,w,h,WHITE,PALE,True)
    rect(slide,x,y,0.09,h,color)
    text(slide,title,x+0.25,y+0.19,w-0.45,0.42,20,color,True)
    if isinstance(lines,str): lines=[lines]
    for i,line in enumerate(lines): text(slide,line,x+0.25,y+0.76+i*0.48,w-0.48,0.42,body,INK)


def pill(slide,value,x,y,w,color=TEAL):
    rect(slide,x,y,w,0.5,color,radius=True)
    text(slide,value,x+0.05,y+0.09,w-0.1,0.3,15,WHITE,True,PP_ALIGN.CENTER)


def image(slide,name,x,y,w,h):
    from PIL import Image
    p=DIAGRAMS/name
    with Image.open(p) as im: iw,ih=im.size
    scale=min(w/iw,h/ih); pw=iw*scale; ph=ih*scale
    slide.shapes.add_picture(str(p),Inches(x+(w-pw)/2),Inches(y+(h-ph)/2),width=Inches(pw),height=Inches(ph))


def metric(slide,value,label,x,y,w=2.8,color=BLUE):
    rect(slide,x,y,w,1.25,WHITE,PALE,True)
    text(slide,value,x+0.18,y+0.14,w-0.3,0.56,30,color,True)
    text(slide,label,x+0.18,y+0.76,w-0.3,0.29,13,MUTED)


def row(slide,items,x,y,widths,height=0.55,head=False):
    pos=x
    for item,width in zip(items,widths):
        rect(slide,pos,y,width,height,NAVY if head else WHITE,PALE)
        text(slide,str(item),pos+0.13,y+0.1,width-0.23,height-0.13,15,WHITE if head else INK,head)
        pos+=width


def bar(slide,label,val,maxval,x,y,w=4.1,color=BLUE,suffix=''):
    text(slide,label,x,y,w,0.34,16,INK)
    rect(slide,x,y+0.39,w,0.17,PALE,radius=True)
    if val: rect(slide,x,y+0.39,max(0.08,w*val/maxval),0.17,color,radius=True)
    text(slide,f'{val:,}{suffix}'.replace(',',' '),x+w+0.15,y+0.28,1.2,0.34,17,color,True)


def add_notes(slide,lines):
    pass


prs=Presentation(); prs.slide_width=Inches(W); prs.slide_height=Inches(H)

# 1. Мұқаба.
s=prs.slides.add_slide(prs.slide_layouts[6]); s.background.fill.solid(); s.background.fill.fore_color.rgb=NAVY
rect(s,0.55,0.6,0.1,5.95,TEAL)
text(s,'КОМПЬЮТЕРЛІК КЛУБТА\nОРЫНДАРДЫ БРОНДАУ ЖҮЙЕСІ',0.9,0.95,11.6,1.35,33,WHITE,True)
text(s,'Computer Club Booking System',0.92,2.47,10.3,0.48,20,RGBColor(175,219,222))
text(s,'Пән: SQL және деректер қорын басқару',0.92,3.28,8.7,0.5,20,WHITE)
pill(s,'PostgreSQL',0.92,3.95,2.55)
text(s,'Студенттің аты-жөні: ____________________\nТобы: ____________________\nҚабылдаған оқытушы: ____________________',0.92,5.05,8.5,1.25,17,WHITE)
text(s,'Алматы · 2026',10.4,6.8,2.2,0.36,15,WHITE,align=PP_ALIGN.RIGHT)

# 2. Түйткілдер.
s=base('Клубтағы негізгі түйткілдер',2)
card(s,0.65,1.5,5.7,2.0,'Орын іздеу',['Бос компьютерді қолмен анықтау','Аймақ күйінің бөлек сақталуы'],TEAL)
card(s,6.65,1.5,5.95,2.0,'Уақыт қиылысы',['Бір компьютерге қатар брондау','Басталу мен аяқталудың шатасуы'],GOLD)
card(s,0.65,3.85,5.7,2.0,'Тариф есебі',['Аймаққа сай бағаны табу','Сессия құнын есептеу'],BLUE)
card(s,6.65,3.85,5.95,2.0,'Төлем және бар',['Толықтыру мен тапсырыс бөлек','Теңгерімді салыстыру'],TEAL)

# 3. Мақсат пен міндеттер.
s=base('Мақсат және орындалған міндеттер',3)
text(s,'Брондау деректерін бір реляциялық модельде сақтау.',0.7,1.45,11.7,0.52,22,NAVY,True)
for i,(num,title,desc,col) in enumerate([
 ('01','3НФ моделі','7 өзара байланысқан кесте',BLUE),('02','Тұтастық','PK, FK, UNIQUE, CHECK',TEAL),
 ('03','Уақытты қорғау','validate_booking() және триггер',GOLD),('04','Есеп беру','6 сұраныс, 2 көрініс, 1 іздеу функциясы',BLUE)]):
 x=0.7+(i%2)*6.15; y=2.35+(i//2)*2.05
 rect(s,x,y,5.7,1.65,WHITE,PALE,True); pill(s,num,x+0.2,y+0.26,0.8,col)
 text(s,title,x+1.2,y+0.19,4.2,0.45,20,col,True)
 text(s,desc,x+1.2,y+0.83,4.2,0.48,17,INK)

# 4. ER.
s=base('Негізгі нысандар мен байланыстар',4)
image(s,'01_er_diagram.png',0.55,1.3,9.25,5.7)
card(s,10.0,1.6,2.65,1.38,'Аймақ',['zones → pcs'],TEAL,15)
card(s,10.0,3.12,2.65,1.38,'Тариф',['zones → tariffs'],BLUE,15)
card(s,10.0,4.64,2.65,1.38,'Сессия',['clients → bookings'],GOLD,15)

# 5. Қалыпқа келтіру.
s=base('3НФ және деректер тұтастығы',5)
card(s,0.65,1.55,3.8,2.15,'Негізгі кілт PK',['Әр кестеде жеке PK','bookings.booking_id'],BLUE,17)
card(s,4.75,1.55,3.8,2.15,'Сыртқы кілт FK',['bookings.pc_id → pcs.pc_id','tariffs.zone_id → zones.zone_id'],TEAL,14)
card(s,8.85,1.55,3.8,2.15,'UNIQUE',['pcs.pc_code','clients.phone'],GOLD,17)
rect(s,0.65,4.05,12.0,2.25,WHITE,PALE,True)
text(s,'CHECK шектеулері',0.95,4.27,4.5,0.4,21,BLUE,True)
for i,line in enumerate(['end_time > start_time','price ≥ 0  ·  balance ≥ 0','status = cancelled → total_amount = 0']):
 text(s,line,0.95+i*4.0,5.12,3.75,0.58,17,INK)

# 6. Күйлер және қиылыс.
s=base('Брондау күйлері және уақыт қиылысы',6)
image(s,'02_booking_states.png',0.55,1.5,6.0,3.75)
image(s,'03_overlap_and_payment_flow.png',6.78,1.5,5.95,3.75)
rect(s,0.8,5.55,11.8,0.98,PALE,radius=True)
text(s,'booked → active → completed',1.1,5.83,5.4,0.4,20,TEAL,True)
text(s,'Қиылысса, bookings_validate_trigger жазбаны қабылдамайды.',6.6,5.81,5.5,0.52,16,NAVY)

# 7. Төлем және бар.
s=base('Клиент теңгерімі, төлем және бар',7)
card(s,0.75,1.65,3.55,2.2,'payments',['9 толықтыру','cash · card · qr'],TEAL)
card(s,5.0,1.65,3.55,2.2,'bookings',['13 брондау','Тоқтатылғанға ақы алынбайды'],BLUE,17)
card(s,9.25,1.65,3.3,2.2,'bar_orders',['10 тапсырыс','9 орындалған'],GOLD)
text(s,'Толықтыру',0.8,4.63,2.3,0.35,18,TEAL,True)
text(s,'−  брондау шығыны',3.22,4.63,3.3,0.35,18,BLUE,True)
text(s,'−  бар шығыны',7.05,4.63,2.8,0.35,18,GOLD,True)
text(s,'=  есептік теңгерім',9.9,4.63,2.5,0.35,18,NAVY,True)
rect(s,0.8,5.5,11.75,0.82,PALE,radius=True)
text(s,'v_client_finances есептік және сақталған мәндерді салыстырады.',1.1,5.75,11.1,0.35,18,INK)

# 8. Аймақ жүктемесі.
s=base('Аймақтар бойынша жүктеме және табыс',8)
image(s,'04_analytics_overview.png',0.55,1.35,8.35,5.6)
zone_rev=defaultdict(int); active=Counter(); pc_zone={a:b for a,b,_,_ in seed['pcs']}
for _,cid,pid,tid,status,amount in seed['bookings']:
 if status=='completed': zone_rev[pc_zone[pid]]+=amount
 if status=='active': active[pc_zone[pid]]+=1
row(s,['Аймақ','Табыс','Белсенді'],9.04,1.83,[1.25,1.35,1.58],head=True)
for i,(zid,name,capacity) in enumerate(seed['zones']):
 row(s,[name,str(zone_rev[zid]),f'{active[zid]}/{capacity}'],9.04,2.39+i*0.59,[1.25,1.35,1.58])
text(s,'Табыс: аяқталған сессиялар, теңге.',9.12,5.08,3.65,0.65,14,MUTED)

# 9. Тариф және клиент белсенділігі.
s=base('Тарифтер және клиенттер белсенділігі',9)
tariff_rev=defaultdict(int); activity=Counter()
for _,cid,pid,tid,status,amount in seed['bookings']:
 if status=='completed': tariff_rev[tid]+=amount
 if status!='cancelled': activity[cid]+=1
names={a:c for a,b,c,p in seed['tariffs']}; clients=dict(seed['clients'])
text(s,'Тариф түсімі · аяқталған брондаулар',0.7,1.52,5.65,0.38,18,BLUE,True)
for i,(tid,value) in enumerate(sorted(tariff_rev.items(),key=lambda x:-x[1])[:4]):
 bar(s,names[tid],value,max(tariff_rev.values()),0.72,2.03+i*0.95,4.45,BLUE)
text(s,'Клиенттің ақылы брондаулары',6.7,1.52,5.85,0.38,18,GOLD,True)
for i,(cid,value) in enumerate(sorted(activity.items(),key=lambda x:(-x[1],x[0]))[:5]):
 bar(s,clients[cid],value,max(activity.values()),6.72,2.03+i*0.78,4.1,GOLD)

# 10. Сұраныстар.
s=base('SQL-сұраныстар: 03_queries.sql',10)
card(s,0.65,1.55,5.75,1.55,'JOIN',['Аймақ, тариф, клиент, брондау байланысы'],BLUE,17)
card(s,6.75,1.55,5.85,1.55,'GROUP BY',['Аймақ табысы және тарифтер рейтингі'],TEAL,17)
card(s,0.65,3.38,5.75,1.55,'WHERE / NOT EXISTS',['Болашақ брондау; бос компьютерлер'],GOLD,17)
card(s,6.75,3.38,5.85,1.55,'WITH / FILTER',['Клиент шығыны; аяқталған сессия табысы'],BLUE,17)
rect(s,0.65,5.38,11.95,0.9,PALE,radius=True)
text(s,'HAVING және CASE бұл файлда әзірге қолданылмаған.',0.93,5.65,11.15,0.36,18,MUTED)

# 11. Көріністер.
s=base('Көріністер және дайын логика',11)
card(s,0.65,1.53,5.7,1.76,'v_available_pcs',['Осы сәтте бос компьютерлер','pcs · zones · bookings'],TEAL,17)
card(s,6.7,1.53,5.9,1.76,'v_client_finances',['Сақталған және есептік теңгерім','clients · payments · bookings · bar_orders'],BLUE,16)
card(s,0.65,3.62,5.7,1.76,'find_available_pcs()',['Берілген уақыт пен аймақта бос орындар'],GOLD,17)
card(s,6.7,3.62,5.9,1.76,'validate_booking()',['Аймақ, ұзақтық, қолжетімділік, қиылыс'],TEAL,17)
text(s,'Триггер: bookings_validate_trigger',0.8,6.1,10.5,0.38,19,NAVY,True)

# 12. Іске қосу.
s=base('Іске қосу және теріс жағдайларды тексеру',12)
for i,(f,label) in enumerate([('01','Құрылым'),('02','Оқу деректері'),('03','Сұраныстар'),('04','Көріністер мен логика')]):
 x=0.7+i*3.1
 rect(s,x,1.75,2.66,1.45,WHITE,PALE,True); pill(s,f,x+0.2,1.98,0.7,TEAL)
 text(s,label,x+0.2,2.61,2.28,0.42,15,INK,True)
 if i<3: text(s,'→',x+2.69,2.19,0.32,0.5,26,TEAL,True)
text(s,'pgAdmin 4 немесе psql · файлдарды ретімен орындау',0.78,3.61,11.9,0.43,20,NAVY,True)
for i,(label,result) in enumerate([('end_time ≤ start_time','CHECK қабылдамайды'),('Қиылысатын брондау','Триггер қабылдамайды'),('Теріс сома','CHECK қабылдамайды')]):
 y=4.4+i*0.64
 rect(s,0.75,y,11.85,0.55,WHITE,PALE,True)
 text(s,label,1.0,y+0.11,5.35,0.32,17,INK)
 text(s,result,7.2,y+0.11,4.8,0.32,17,TEAL,True)

# 13. Әрі қарай дамыту.
s=base('Әрі қарай дамыту',13)
for i,(n,title,detail,color) in enumerate([
 ('01','Kaspi QR','Төлемді растау және операция идентификаторы',TEAL),
 ('02','Бонустық есеп','Бонусты бөлек операциялармен жүргізу',BLUE),
 ('03','Мұрағат','Ескі брондауларды кезең бойынша бөлу',GOLD)]):
 x=0.75+i*4.2
 rect(s,x,1.9,3.75,3.65,WHITE,PALE,True); pill(s,n,x+0.27,2.23,0.85,color)
 text(s,title,x+0.27,3.14,3.12,0.48,22,color,True)
 text(s,detail,x+0.27,3.95,3.16,1.15,18,INK)

# 14. Қорытынды.
s=base('Қорытынды',14)
metric(s,'7','кесте',0.75,1.62,2.8,BLUE)
metric(s,'18','компьютер',3.75,1.62,2.8,TEAL)
metric(s,'13','брондау',6.75,1.62,2.8,GOLD)
metric(s,'6','SQL сұранысы',9.75,1.62,2.8,BLUE)
text(s,'Деректер қоры мыналарды қамтиды:',0.78,3.45,11.7,0.42,22,NAVY,True)
for i,line in enumerate(['Орынның бос уақытын анықтау','Қиылысатын брондауды тоқтату','Аймақ, тариф және клиент шығынын есептеу']):
 rect(s,0.8,4.18+i*0.63,0.12,0.35,TEAL)
 text(s,line,1.15,4.13+i*0.63,11.0,0.45,20,INK)

assert len(prs.slides)==14
OUT.mkdir(exist_ok=True)
pptx=OUT/'Presentation_Club_Booking_System.pptx'; prs.save(pptx)
print(pptx.relative_to(ROOT))

# LibreOffice орнатылған ортада PDF және слайд кескіндері де жасалады.
import shutil
lo=shutil.which('libreoffice') or shutil.which('soffice')
if lo:
    cmd=[lo,'-env:UserInstallation=file:///tmp/club_booking_lo_profile','--headless','--convert-to','pdf','--outdir',str(OUT),str(pptx)]
    completed=subprocess.run(cmd,capture_output=True,text=True)
    pdf=OUT/'Presentation_Club_Booking_System.pdf'
    if completed.returncode==0 and pdf.exists():
        print(pdf.relative_to(ROOT))
        try:
            import fitz
            preview=OUT/'previews'; preview.mkdir(exist_ok=True)
            doc=fitz.open(pdf)
            for i,page in enumerate(doc):
                page.get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False).save(preview/f'slide_{i+1:02d}.png')
            print(f'{len(doc)} слайд кескіні: {preview.relative_to(ROOT)}')
        except ImportError: pass
    else: print('PDF түрлендіру қатесі:',completed.stderr.strip(),file=sys.stderr)
