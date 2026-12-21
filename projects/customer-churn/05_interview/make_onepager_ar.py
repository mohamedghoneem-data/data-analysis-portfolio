"""make_onepager_ar.py - builds the one-page Egyptian Arabic interview sheet.

Writes PROJECT_ONEPAGER_AR.docx then converts it to PDF with LibreOffice.
  python3 make_onepager_ar.py

Target: exactly one A4 page. If you add text, check the page count after
converting (pdfinfo PROJECT_ONEPAGER_AR.pdf | grep Pages).
"""
import os
import subprocess

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
DOCX = os.path.join(HERE, "PROJECT_ONEPAGER_AR.docx")
PDF = os.path.join(HERE, "PROJECT_ONEPAGER_AR.pdf")

NAVY = RGBColor(0x12, 0x32, 0x4F)
GREY = RGBColor(0x5B, 0x6B, 0x7A)
FONT = "Noto Sans Arabic"
BODY = 8.8


def rtl_paragraph(doc, space_before=0, space_after=1.5, size=BODY, color=None,
                  bold=False, align=WD_ALIGN_PARAGRAPH.RIGHT, line=1.0):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = align
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line
    pPr = p._p.get_or_add_pPr()
    bidi = OxmlElement("w:bidi")
    bidi.set(qn("w:val"), "1")
    pPr.append(bidi)
    p._default_size = size
    p._default_color = color
    p._default_bold = bold
    return p


def add_run(p, text, size=None, color=None, bold=None):
    r = p.add_run(text)
    size = size if size is not None else p._default_size
    color = color if color is not None else p._default_color
    bold = bold if bold is not None else p._default_bold
    r.font.size = Pt(size)
    r.font.name = FONT
    r.font.bold = bold
    if color is not None:
        r.font.color.rgb = color
    rPr = r._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), FONT)
    rFonts.set(qn("w:hAnsi"), FONT)
    rFonts.set(qn("w:cs"), FONT)
    rtl = OxmlElement("w:rtl")
    rtl.set(qn("w:val"), "1")
    rPr.append(rtl)
    szcs = OxmlElement("w:szCs")
    szcs.set(qn("w:val"), str(int(size * 2)))
    rPr.append(szcs)
    return r


def para(doc, text, size=BODY, bold=False, color=None, before=0, after=1.5,
         align=WD_ALIGN_PARAGRAPH.RIGHT, line=1.0):
    p = rtl_paragraph(doc, space_before=before, space_after=after, size=size,
                      color=color, bold=bold, align=align, line=line)
    add_run(p, text)
    return p


def section(doc, text, before=6):
    p = rtl_paragraph(doc, space_before=before, space_after=1.5, size=10, color=NAVY, bold=True)
    add_run(p, text)
    pPr = p._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "C8D4E0")
    borders.append(bottom)
    pPr.append(borders)
    return p


def bullet(doc, text, bold_lead=None, size=BODY, after=1.5):
    p = rtl_paragraph(doc, space_before=0, space_after=after, size=size)
    add_run(p, "•  ")
    if bold_lead:
        add_run(p, bold_lead, bold=True, color=NAVY)
    add_run(p, text)
    return p


doc = Document()
sec = doc.sections[0]
sec.page_height = Cm(29.7)
sec.page_width = Cm(21.0)
sec.top_margin = Cm(1.0)
sec.bottom_margin = Cm(0.8)
sec.left_margin = Cm(1.3)
sec.right_margin = Cm(1.3)

para(doc, "مشروع تسريب العملاء (Customer Churn)", size=15.5, bold=True, color=NAVY, after=0.5)
para(doc, "ورقة تحضير للانترفيو  ·  داتا حقيقية  ·  SQL + Python + Power BI",
     size=8.8, color=GREY, after=3)

section(doc, "المشروع في سطر واحد", before=2)
para(doc, "شركة اتصالات عندها 7,043 عميل، 1,869 منهم سابوها الشهر اللي فات. "
          "بنيت نظام كامل يشرح مين بيسيب وليه وقد إيه الفلوس اللي بتضيع، "
          "وموديل بيتوقع مين هيسب قبل ما يسيب.")

section(doc, "الخطوات الأربعة (احكيها بالترتيب ده)")
bullet(doc, "IBM Telco Customer Churn — 7,043 صف و21 عمود. نضفتها من غير ما أمسح ولا صف. "
            "عمود TotalCharges فيه 11 صف فاضي، وكلهم عملاء جداد (tenure = 0)، فحطيت صفر "
            "وعملت لهم flag عشان القرار يبان مش يتخبى.", bold_lead="الداتا: ")
bullet(doc, "داتابيز SQLite بشكل star schema — جدول fact_customer فيه الأرقام، وحواليه "
            "6 جداول أبعاد (العميل، العقد، الدفع، الإنترنت، التليفون، شريحة المدة). "
            "كتبت 15 استعلام بيزنس.", bold_lead="SQL: ")
bullet(doc, "موديلين، Logistic Regression وRandom Forest. النتيجة: ROC AUC = 0.842، "
            "recall = 78%، precision = 51%، مع confusion matrix وROC curve. "
            "وطلعت أسباب التسريب من معاملات الموديل.", bold_lead="Python: ")
bullet(doc, "3 صفحات — نظرة عامة، مين بيسيب، والموديل والتوصيات — بعلاقات صح في الموديل "
            "(واحد لكثير).", bold_lead="Power BI: ")

section(doc, "الأرقام اللي لازم تحفظها")
bullet(doc, "1,869 من 7,043 سابوا = 26.5%، وبياخدوا معاهم 139,131 دولار كل شهر "
            "(30.5% من الإيراد الشهري).")
bullet(doc, "العقد: شهر بشهر 42.7%  ·  سنة 11.3%  ·  سنتين 2.8% — فرق 15 ضعف.")
bullet(doc, "أول 6 شهور هي منطقة الخطر: 52.9% بيسيبوا، و42% من كل اللي سابوا سابوا فيها.")
bullet(doc, "الشيك الإلكتروني 45.3% مقابل 15–17% للدفع التلقائي (كارت أو تحويل بنكي).")
bullet(doc, "الفايبر 41.9% مقابل DSL 19.0% مقابل من غير إنترنت 7.4%.")
bullet(doc, "تيك سبورت + أونلاين سيكيورتي مع بعض: 9.0% بس بيسيبوا. من غير ولا واحد فيهم: 49.0%.")
bullet(doc, "أسوأ شريحة: شهر بشهر + فايبر + شيك إلكتروني = 1,307 عميل، 60.4% منهم سابوا، "
            "68,281 دولار شهريًا.")
bullet(doc, "لو تسريب الشهر بشهر نزل لمستوى عقد السنتين: 1,545 عميل و112,834 دولار شهريًا "
            "كانوا اتوفروا.")

section(doc, "لما يقولك «احكيلي عن المشروع ده»")
para(doc, "المشكلة: الشركة بتفقد ربع عملائها ومش عارفة مين في خطر ولا ليه. "
          "اللي عملته: داتا ← تنظيف ← داتابيز نجوم ← 15 استعلام ← موديل ← داشبورد. "
          "اللي لقيته: العقد ومدة البقاء وطريقة الدفع بيحددوا كل حاجة. "
          "القرار: 3 خطوات تنفيذية، أهمها نقل عميل الشهر بشهر لعقد سنة عند الشهر الثالث.")

section(doc, "أسئلة متوقعة وإجاباتها")
bullet(doc, "لأن 73.5% من العملاء مش بيسيبوا، فموديل يقول «محدش هيسيب» دقيقته 73.5% "
            "ومفيدش صفر. عشان كده بصيت على recall (من اللي سابوا فعلاً قد إيه مسكتهم) "
            "وprecision (من اللي قلت عليهم هيسيبوا قد إيه طلع صح) وROC AUC.",
       bold_lead="ليه precision و recall مش accuracy؟ ")
bullet(doc, "7 آلاف صف و18 متغير. الموديل البسيط جاب نفس النتيجة (0.842 مقابل 0.843) "
            "وأنا أقدر أفسر كل معامل فيه وأقول للشركة السبب، مش التوقع بس.",
       bold_lead="ليه Logistic Regression مش موديل أعقد؟ ")
bullet(doc, "أيوه: 51% من اللي الموديل بيعلم عليهم بيسيبوا فعلاً — نص الاتصالات بتضيع، "
            "بس 4 من كل 5 عملاء بيسيبوا بيتمسكوا. والحد ده اخترته على التدريب مش على الاختبار.",
       bold_lead="الموديل بيغلط كتير؟ ")
bullet(doc, "لأنها تقريبًا = مدة الاشتراك × الفاتورة الشهرية، فبتخلي المعاملات تتخانق "
            "والمعنى يضيع. سيبتها في الداشبورد كمجموع بس.",
       bold_lead="ليه مش حاطط TotalCharges في الموديل؟ ")

para(doc, "المشروع كله على GitHub: داتا + كود SQL + سكريبت بايثون + خطوات Power BI — "
          "أي رقم فيه تقدر تعيده بنفسك.",
     size=8, color=GREY, before=5, after=0)

doc.save(DOCX)
subprocess.run(["libreoffice", "--headless", "--convert-to", "pdf", "--outdir", HERE, DOCX],
               check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
print("saved", PDF)
