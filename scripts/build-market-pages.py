#!/usr/bin/env python3
"""Builds the country pages for leave and attendance:

  hr-software-uae.html, ar/hr-software-uae.html                    (UAE: "hr software uae", "attendance system uae")
  attendance-system-egypt.html, ar/attendance-system-egypt.html    (Egypt: "نظام حضور وانصراف", "برنامج حضور وانصراف")
  attendance-system-saudi-arabia.html, ar/...                      (Saudi: "نظام الحضور والانصراف", "تطبيق حضور وانصراف")
  gratuity-calculator-uae.html, ar/...                             (UAE: "gratuity calculator uae", "حساب نهاية الخدمة الامارات")

The shell (head, CSS, nav, get started, footer, scripts) comes from leave-management-software-saudi-arabia.html and
its Arabic twin. Facts were checked on 19 December 2026:
  UAE: u.ae Types of leaves (updated 14 Oct 2026) and the MOHRE workers' rights page on working hours.
  Spain and Germany: the Workers' Statute, the BAG decision and law firm summaries (fines and draft status are flagged as such).
  Saudi Arabia (20 December 2026): working hours, Ramadan hours, breaks, Friday rest and overtime from the Saudi Labor Law
  (Articles 98, 101, 104, 107) as published by hrsd.gov.sa; the leave rules stay on the Saudi leave page.
  Egypt: EY's summary of Labour Law No. 14 of 2025 (the law text itself was not checked; hours and overtime are left out).
Rules: no em dashes, professional tone, guide not legal advice, sources linked, FlexDays prices only as $2 amounts
(the Worker shows EGP to visitors in Egypt; never write another country's price into a page).
Run: python3 scripts/build-market-pages.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.flexdays.app"
TODAY = "2026-12-19"
TPL_SLUG = "leave-management-software-saudi-arabia"


def ext(url, text):
    return f'<a href="{url}" rel="nofollow noopener" target="_blank">{text}</a>'


UAE_SRC = [("https://u.ae/en/information-and-services/jobs/Sector-of-employment/employment-in-the-private-sector/Types-of-leaves", "Types of leave in the private sector (u.ae)"),
           ("https://mohre.gov.ae/en/media-center/awareness-and-guidance/workers-rights.aspx", "Working hours and workers' rights (mohre.gov.ae)")]
UAE_SRC_AR = [(u, t) for u, t in [(UAE_SRC[0][0], "أنواع الإجازات في القطاع الخاص (u.ae)"), (UAE_SRC[1][0], "ساعات العمل وحقوق العمال (mohre.gov.ae)")]]
SA_SRC = [("https://www.hrsd.gov.sa/sites/default/files/2025-11/labor-law.pdf", "Saudi Labor Law (hrsd.gov.sa, PDF)")]
SA_SRC_AR = [(SA_SRC[0][0], "نظام العمل السعودي (hrsd.gov.sa، PDF)")]
EG_SRC = [("https://www.ey.com/en_gl/technical/tax-alerts/egypt-enacts-new-labor-law-with-changes-affecting-employers-beginning-1-september-2025", "Egypt enacts new labor law (EY)")]
EG_SRC_AR = [(EG_SRC[0][0], "مصر تصدر قانون عمل جديدًا (EY)")]

ES_SRC = [("https://www.boe.es/buscar/act.php?id=BOE-A-2015-11430", "Workers' Statute, Article 34.9 (boe.es)"),
          ("https://www.cuatrecasas.com/es/spain/laboral/art/registro-jornada-laboral-espana-rd", "The proposed Royal Decree on working time registration (Cuatrecasas)"),
          ("https://delaguialuzon.com/en/blog/working-time-register-spain/", "Working time register in Spain, status in November 2026 (De la Guía Luzón)"),
          ("https://curia.europa.eu/juris/liste.jsf?num=C-55/18", "Case C-55/18, CCOO v Deutsche Bank (curia.europa.eu)")]
DE_SRC = [("https://www.bundesarbeitsgericht.de/entscheidung/1-abr-22-21/", "BAG, 13 September 2022, 1 ABR 22/21 (bundesarbeitsgericht.de)"),
          ("https://www.gesetze-im-internet.de/arbzg/__16.html", "Working Time Act, section 16 (gesetze-im-internet.de)"),
          ("https://www.haufe.de/oeffentlicher-dienst/personal-tarifrecht/gesetz-zur-erfassung-der-arbeitszeit_144_592420.html", "Ministry draft on recording working time (Haufe)"),
          ("https://curia.europa.eu/juris/liste.jsf?num=C-55/18", "Case C-55/18, CCOO v Deutsche Bank (curia.europa.eu)")]

FD_RECORD = [
    "<strong>A daily record for every employee.</strong> Each arrival and departure is saved with the date, time and matched location, from the phone or from clock in and out with breaks.",
    "<strong>Proof of who recorded it.</strong> Records are signed by the employee's registered phone after a Face ID or fingerprint check. FlexDays never receives the biometric data itself.",
    "<strong>Employees see their own records.</strong> Each person sees their attendance days in the app, and worked hours on their own timesheet.",
    "<strong>Ready to hand over.</strong> Export daily, summary and audit reports to Excel or CSV whenever HR, a works council or an inspector asks.",
    "<strong>Private by design.</strong> Only the matched location is stored, never the exact position, and FlexDays is hosted in the European Union (the Netherlands).",
]
FD_WORTH = [
    "HR corrections are flagged on the record, and a voided record keeps who voided it and why. Earlier versions of an edited record are kept in FlexDays' audit log, but the portal does not show that history yet.",
    "FlexDays does not run payroll. Export hours and leave to Excel or CSV for your payroll provider.",
    "Whether a system meets your country's rules depends on how you set it up and on local agreements. Check with your adviser.",
]

PAGES = [
    # ───────────────────────────────────────────── UAE, English
    dict(lang="en", slug="hr-software-uae", tag="United Arab Emirates", date="2026-12-20", published="2026-12-19",
         title="HR Software for the UAE and Dubai: Leave &amp; Attendance",
         name="HR software for the UAE and Dubai: leave and attendance",
         desc="HR software for companies in Dubai and across the UAE: Labour Law leave types, phone-verified attendance for every branch, English and Arabic. 10 employees free.",
         crumb="HR software for the UAE",
         h1="HR software for the UAE and Dubai: leave and attendance",
         lede="The leave every UAE private-sector employee is entitled to, the working hours rules that matter for attendance, and how to run both in FlexDays in English or Arabic.",
         meta="Updated 19 December 2026. Rules checked against the UAE Government portal (u.ae) and the Ministry of Human Resources and Emiratisation (MOHRE). This page is a guide, not legal advice.",
         short="Under the UAE Labour Law (Federal Decree-Law No. 33 of 2021), private-sector employees get <strong>30 days of paid annual leave</strong> after a year of service, up to <strong>90 days of sick leave</strong> a year after probation, and work at most <strong>8 hours a day or 48 a week</strong>, with <strong>2 hours less a day in Ramadan</strong>. <strong>FlexDays</strong> runs each leave type with automatic balances and approvals, and tracks attendance on employees' own phones with Face ID or fingerprint proof at every branch. It is free for your first 10 employees, in English or Arabic.",
         law_tag="The law", law_h2="UAE Labour Law leave: annual, sick and maternity leave at a glance", law_cols=["Leave type", "What the law gives"],
         law=[("Annual leave", "30 days of fully paid leave a year after one year of service. Between 6 months and 1 year of service, 2 days for each month worked."),
              ("Sick leave", "Up to 90 days a year after probation: the first 15 days at full pay, the next 30 at half pay, the remaining 45 unpaid."),
              ("Maternity leave", "60 days: 45 at full pay and 15 at half pay, which can start up to 30 days before the expected delivery date."),
              ("Parental leave", "5 working days, paid, for the mother or the father, taken within 6 months of the birth."),
              ("Bereavement", "5 days for a spouse; 3 days for a parent, child, brother or sister, grandchild or grandparent."),
              ("Study leave", "10 working days a year to sit exams, after 2 years of service, for study at an institution accredited in the UAE."),
              ("Weekly rest", "At least one paid rest day a week.")],
         law_foot="Source: UAE Government portal, Types of leave in the private sector, under Federal Decree-Law No. 33 of 2021 on the regulation of labour relations.",
         rules_tag="Attendance rules", rules_h2="Working hours rules that shape attendance",
         rules=["<strong>8 hours a day, 48 a week.</strong> That is the normal maximum for private-sector employees, according to MOHRE.",
                "<strong>2 hours less a day in Ramadan.</strong> Normal working time is reduced by two hours during the holy month, so update work schedules before Ramadan starts.",
                "<strong>Overtime is capped.</strong> No more than 2 hours of overtime a day, and total working hours must not pass 144 every 3 weeks.",
                "<strong>Work on a rest day or leave day costs more.</strong> The employee gets another rest day, or pay plus at least 50% of the basic wage.",
                "<strong>Weekends differ by company.</strong> Many private companies follow Saturday and Sunday, others keep Friday. Set the work week per location so days off never show as absences."],
         att_tag="Attendance", att_h2="Attendance for UAE teams, without fingerprint machines",
         att_us_h="What you get",
         att_us=["<strong>Arrivals proven by the phone.</strong> Employees tap Arrive and Leave in the app. Each record is signed by their registered phone after a Face ID or fingerprint check, so no one can record attendance for a colleague without it showing.",
                 "<strong>Every emirate and site on the map.</strong> Give each office, branch, store or site a pin with a radius. Arrivals match any of your locations, or show as outside for field staff.",
                 "<strong>Late arrivals against the schedule.</strong> Late arrivals, early leavers and missing departures are measured against each employee's work schedule, after the grace period you choose.",
                 "<strong>Leave and holidays understood.</strong> Approved leave, UAE public holidays and weekly rest days show as such, never as absences.",
                 "<strong>One app for a mixed team.</strong> Every employee picks English or Arabic, on iOS, Android and the web."],
         att_other_h="Worth knowing",
         att_other=["It doesn't connect to wall-mounted fingerprint devices. Attendance runs on your employees' phones.",
                    "It doesn't run payroll or WPS. Export attendance, timesheets and leave to Excel or CSV for whoever runs payroll.",
                    "Arrivals are never blocked. A record from a new phone, from outside every location or with fake GPS is saved and flagged for HR to review.",
                    "Only the matched location is stored, never the exact position, and face or fingerprint data never leaves the phone."],
         att_link=("/attendance-tracking-software", "How FlexDays attendance works"),
         fd_tag="In FlexDays", fd_h2="How to set up UAE leave in FlexDays",
         fd=["<strong>One leave type per entitlement.</strong> Create Annual, Sick, Maternity, Parental, Bereavement and Study leave, each with its own balance and approval chain.",
             "<strong>Balances that stay right.</strong> Balances update the moment a request is approved, cancelled or changed, and carry-over moves unused days into the next year.",
             "<strong>UAE public holidays built in.</strong> Holidays are applied automatically by location, so they are never deducted from annual leave.",
             "<strong>Start mid-year.</strong> Import employees and their remaining balances from one Excel sheet on any day of the year."],
         price_tag="Pricing", price_h2="What it costs a UAE company",
         price_foot="Only employees beyond 10 are charged, at $2 each per month, charged in US dollars. Every company gets its first 30 days free at any size, with no setup fees and an optional free 15-minute setup call in English or Arabic.",
         price_rows=[("Up to 10 employees", "Free, no time limit"), ("25 employees", "$30"), ("50 employees", "$80"), ("100 employees", "$180")],
         price_cols=["Team size", "FlexDays per month"], start="Start free",
         sources=UAE_SRC,
         faq=[("How many days of annual leave do employees get in the UAE?", "Private-sector employees get 30 days of fully paid annual leave a year once they complete one year of service. Between 6 months and 1 year of service they get 2 days for each month worked."),
              ("How does sick leave work in the UAE?", "After probation, an employee can take up to 90 days of sick leave a year: the first 15 days at full pay, the next 30 at half pay and the remaining 45 unpaid."),
              ("What are working hours during Ramadan in the UAE?", "MOHRE says normal working time is reduced by two hours a day during Ramadan, against the usual maximum of 8 hours a day or 48 a week."),
              ("Can FlexDays replace a fingerprint attendance machine?", "Yes, for most offices, stores and sites. Employees record arrivals on their own phones with Face ID or fingerprint, matched to each location, so there is no device to buy or maintain. FlexDays does not connect to existing fingerprint machines."),
              ("Does FlexDays run payroll or WPS?", "No. FlexDays handles leave, attendance, timesheets and time tracking, and exports them to Excel or CSV for your payroll provider or WPS agent."),
              ("Is FlexDays free for UAE companies, and is it in Arabic?", "Yes. FlexDays is free for your first 10 employees with no time limit, then $2 per employee per month only for employees beyond 10. The whole app works in Arabic with a right-to-left layout, and in English.")],
         related=[("/gratuity-calculator-uae", "UAE gratuity calculator"), ("/attendance-tracking-software", "Attendance tracking software"), ("/blog/uae-public-holidays-2027", "UAE public holidays 2027"), ("/flexdays-vs-bayzat", "FlexDays vs Bayzat"), ("/bayzat-alternatives", "Bayzat alternatives"), ("/hr-software-mena", "HR software for the Middle East")]),
    # ───────────────────────────────────────────── UAE, Arabic
    dict(lang="ar", slug="hr-software-uae", tag="الإمارات العربية المتحدة", date="2026-12-20", published="2026-12-19",
         title="نظام موارد بشرية في الإمارات ودبي: الإجازات والحضور",
         name="برنامج موارد بشرية في الإمارات ودبي: الإجازات والحضور والانصراف",
         desc="نظام إجازات وحضور وانصراف للشركات في دبي وكل الإمارات: أنواع الإجازات حسب قانون العمل، وحضور مُثبَت بالهاتف لكل فرع، بالعربية والإنجليزية. أول 10 موظفين مجانًا.",
         crumb="برنامج موارد بشرية في الإمارات",
         h1="برنامج موارد بشرية في الإمارات ودبي: الإجازات والحضور والانصراف",
         lede="الإجازات التي يستحقها كل موظف في القطاع الخاص الإماراتي، وقواعد ساعات العمل المهمة للحضور، وكيف تديرها كلها في FlexDays بالعربية أو الإنجليزية.",
         meta="آخر تحديث 19 ديسمبر 2026. راجعنا القواعد على البوابة الرسمية لحكومة الإمارات (u.ae) ووزارة الموارد البشرية والتوطين. هذه الصفحة دليل، وليست استشارة قانونية.",
         short="وفق قانون العمل الإماراتي (المرسوم بقانون اتحادي رقم 33 لسنة 2021)، يحصل موظف القطاع الخاص على <strong>30 يومًا إجازة سنوية مدفوعة</strong> بعد سنة خدمة، وحتى <strong>90 يومًا إجازة مرضية</strong> في السنة بعد فترة التجربة، ويعمل بحد أقصى <strong>8 ساعات يوميًا أو 48 ساعة أسبوعيًا</strong>، مع <strong>ساعتين أقل يوميًا في رمضان</strong>. يدير <strong>FlexDays</strong> كل نوع إجازة بأرصدة وموافقات تلقائية، ويسجّل الحضور من هواتف الموظفين بإثبات بصمة الوجه أو الإصبع في كل فرع. مجاني لأول 10 موظفين، بالعربية أو الإنجليزية.",
         law_tag="القانون", law_h2="الإجازات في قانون العمل الإماراتي: السنوية والمرضية والوضع في لمحة", law_cols=["نوع الإجازة", "ما يمنحه القانون"],
         law=[("الإجازة السنوية", "30 يومًا مدفوعة بالكامل في السنة بعد سنة خدمة. وبين 6 أشهر وسنة خدمة، يومان عن كل شهر عمل."),
              ("الإجازة المرضية", "حتى 90 يومًا في السنة بعد فترة التجربة: أول 15 يومًا بأجر كامل، ثم 30 يومًا بنصف الأجر، والـ45 الباقية دون أجر."),
              ("إجازة الوضع", "60 يومًا: 45 بأجر كامل و15 بنصف الأجر، ويمكن أن تبدأ قبل الموعد المتوقع للولادة بـ30 يومًا."),
              ("إجازة الوالدين", "5 أيام عمل مدفوعة للأم أو الأب، تُؤخذ خلال 6 أشهر من الولادة."),
              ("إجازة الحداد", "5 أيام لوفاة الزوج أو الزوجة، و3 أيام لوفاة الأب أو الأم أو الابن أو الأخ أو الأخت أو الحفيد أو الجد."),
              ("إجازة الدراسة", "10 أيام عمل في السنة لأداء الامتحانات، بعد سنتين من الخدمة، للدراسة في مؤسسة معتمدة في الدولة."),
              ("الراحة الأسبوعية", "يوم راحة مدفوع واحد على الأقل في الأسبوع.")],
         law_foot="المصدر: البوابة الرسمية لحكومة الإمارات، أنواع الإجازات في القطاع الخاص، وفق المرسوم بقانون اتحادي رقم 33 لسنة 2021 بشأن تنظيم علاقات العمل.",
         rules_tag="قواعد الحضور", rules_h2="قواعد ساعات العمل التي تحدد الحضور",
         rules=["<strong>8 ساعات يوميًا، 48 أسبوعيًا.</strong> هذا هو الحد الأقصى المعتاد لموظفي القطاع الخاص بحسب وزارة الموارد البشرية والتوطين.",
                "<strong>ساعتان أقل يوميًا في رمضان.</strong> تُخفَّض ساعات العمل المعتادة ساعتين خلال الشهر الكريم، فحدّث جداول العمل قبل بداية رمضان.",
                "<strong>للعمل الإضافي حد أقصى.</strong> لا يزيد على ساعتين يوميًا، ولا يتجاوز مجموع ساعات العمل 144 ساعة كل 3 أسابيع.",
                "<strong>العمل في يوم الراحة أو الإجازة له مقابل.</strong> يحصل الموظف على يوم راحة بديل، أو على أجره مع 50% على الأقل من الأجر الأساسي.",
                "<strong>عطلة نهاية الأسبوع تختلف بين الشركات.</strong> كثير من الشركات الخاصة تعتمد السبت والأحد، وبعضها يبقي الجمعة. حدّد أسبوع العمل لكل موقع حتى لا تظهر أيام الراحة كغياب."],
         att_tag="الحضور", att_h2="الحضور والانصراف لفرق الإمارات، دون أجهزة بصمة",
         att_us_h="ما تحصل عليه",
         att_us=["<strong>وصول مُثبَت بالهاتف.</strong> يضغط الموظفون «وصول» و«مغادرة» في التطبيق، ويُوقَّع كل سجل بهاتف الموظف المسجّل بعد التحقق ببصمة الوجه أو الإصبع، فلا يستطيع أحد التسجيل نيابةً عن زميله دون أن يظهر ذلك.",
                 "<strong>كل إمارة وموقع على الخريطة.</strong> ضع نقطة بنطاق محدد لكل مكتب أو فرع أو متجر أو موقع عمل. يُطابَق الوصول مع أي موقع من مواقعك، أو يظهر خارج النطاق للموظفين الميدانيين.",
                 "<strong>التأخير حسب جدول العمل.</strong> يُقاس التأخير والانصراف المبكر وعدم تسجيل المغادرة حسب جدول عمل كل موظف، بعد فترة السماح التي تحددها.",
                 "<strong>يعرف الإجازات والعطلات.</strong> الإجازات المعتمدة والعطلات الرسمية في الإمارات وأيام الراحة الأسبوعية تظهر كما هي، لا كغياب.",
                 "<strong>تطبيق واحد لفريق متنوع.</strong> يختار كل موظف العربية أو الإنجليزية، على iOS وAndroid والويب."],
         att_other_h="من المفيد أن تعرف",
         att_other=["لا يتصل بأجهزة البصمة المثبتة على الحائط. الحضور يعمل من هواتف موظفيك.",
                    "لا يدير الرواتب ولا نظام حماية الأجور (WPS). صدّر الحضور والجداول الزمنية والإجازات إلى Excel أو CSV لمن يدير الرواتب.",
                    "لا يُمنع أي تسجيل. السجل من هاتف جديد، أو من خارج كل المواقع، أو بموقع مزيف، يُحفظ ويُعلَّم لمراجعة الموارد البشرية.",
                    "نحفظ الموقع المطابق فقط، لا الموقع الدقيق، وبيانات الوجه والبصمة لا تغادر الهاتف."],
         att_link=("/ar/attendance-tracking-software", "كيف يعمل الحضور في FlexDays"),
         fd_tag="في FlexDays", fd_h2="كيف تُعدّ إجازات الإمارات في FlexDays",
         fd=["<strong>نوع إجازة لكل استحقاق.</strong> أنشئ الإجازة السنوية والمرضية والوضع والوالدين والحداد والدراسة، ولكل منها رصيدها وسلسلة موافقاتها.",
             "<strong>أرصدة صحيحة دائمًا.</strong> تتحدث الأرصدة لحظة اعتماد الطلب أو إلغائه أو تعديله، وينقل الترحيل الأيام غير المستخدمة إلى السنة التالية.",
             "<strong>عطلات الإمارات الرسمية مدمجة.</strong> تُطبَّق العطلات تلقائيًا حسب الموقع، فلا تُخصم من الإجازة السنوية أبدًا.",
             "<strong>ابدأ في منتصف السنة.</strong> استورد الموظفين وأرصدتهم المتبقية من ملف Excel واحد في أي يوم من السنة."],
         price_tag="الأسعار", price_h2="التكلفة على شركة في الإمارات",
         price_foot="لا تدفع إلا عن الموظفين بعد العشرة الأوائل، بسعر $2 لكل موظف شهريًا، ويُحصَّل بالدولار الأمريكي. كل شركة تحصل على أول 30 يومًا مجانًا مهما كان حجمها، دون رسوم إعداد، مع مكالمة إعداد مجانية اختيارية مدتها 15 دقيقة بالعربية أو الإنجليزية.",
         price_rows=[("حتى 10 موظفين", "مجانًا، دون حد زمني"), ("25 موظفًا", "$30"), ("50 موظفًا", "$80"), ("100 موظف", "$180")],
         price_cols=["حجم الفريق", "FlexDays شهريًا"], start="ابدأ مجانًا",
         sources=UAE_SRC_AR,
         faq=[("كم يومًا إجازة سنوية يحصل عليها الموظف في الإمارات؟", "يحصل موظف القطاع الخاص على 30 يومًا إجازة سنوية مدفوعة بالكامل في السنة بعد إكمال سنة خدمة. وبين 6 أشهر وسنة خدمة يحصل على يومين عن كل شهر عمل."),
              ("كيف تعمل الإجازة المرضية في الإمارات؟", "بعد فترة التجربة يمكن للموظف أن يأخذ حتى 90 يومًا إجازة مرضية في السنة: أول 15 يومًا بأجر كامل، ثم 30 يومًا بنصف الأجر، والـ45 الباقية دون أجر."),
              ("كم ساعات العمل في رمضان في الإمارات؟", "بحسب وزارة الموارد البشرية والتوطين تُخفَّض ساعات العمل المعتادة ساعتين يوميًا خلال رمضان، مقابل الحد المعتاد البالغ 8 ساعات يوميًا أو 48 ساعة أسبوعيًا."),
              ("هل يمكن أن يحل FlexDays محل جهاز البصمة للحضور؟", "نعم، في أغلب المكاتب والمتاجر ومواقع العمل. يسجّل الموظفون وصولهم من هواتفهم ببصمة الوجه أو الإصبع، مطابَقًا مع كل موقع، فلا جهاز تشتريه أو تصونه. ولا يتصل FlexDays بأجهزة البصمة الموجودة لديك."),
              ("هل يدير FlexDays الرواتب أو نظام حماية الأجور؟", "لا. يدير FlexDays الإجازات والحضور والجداول الزمنية وتتبّع الوقت، ويصدّرها إلى Excel أو CSV لمزوّد الرواتب أو وكيل نظام حماية الأجور."),
              ("هل FlexDays مجاني للشركات في الإمارات، وهل هو بالعربية؟", "نعم. FlexDays مجاني لأول 10 موظفين دون حد زمني، ثم $2 لكل موظف شهريًا للموظفين بعد العشرة الأوائل فقط. والتطبيق كاملًا متاح بالعربية بواجهة من اليمين إلى اليسار، وبالإنجليزية.")],
         related=[("/ar/gratuity-calculator-uae", "حاسبة مكافأة نهاية الخدمة"), ("/ar/attendance-tracking-software", "نظام الحضور والانصراف"), ("/ar/flexdays-vs-bayzat", "FlexDays مقابل بيزات"), ("/ar/bayzat-alternatives", "بدائل بيزات"), ("/ar/hr-software-mena", "برامج الموارد البشرية للشرق الأوسط")]),
    # ───────────────────────────────────────────── Saudi Arabia attendance, Arabic (the main Saudi attendance page)
    dict(lang="ar", slug="attendance-system-saudi-arabia", tag="السعودية", date="2026-12-20",
         title="نظام حضور وانصراف للشركات في السعودية | FlexDays",
         name="نظام حضور وانصراف للشركات في السعودية",
         desc="نظام حضور وانصراف للشركات في السعودية من جوال الموظف بدل جهاز البصمة، مع ساعات العمل في نظام العمل السعودي وساعات رمضان والإجازات. أول 10 موظفين مجانًا.",
         crumb="نظام حضور وانصراف في السعودية",
         h1="نظام حضور وانصراف للشركات في السعودية، من جوال الموظف",
         lede="بديل جهاز البصمة لكل فروعك في الرياض وجدة والدمام وكل مدن المملكة، مع ساعات العمل وساعات رمضان كما ينظمها نظام العمل السعودي، في تطبيق واحد بالعربية.",
         meta="آخر تحديث 20 ديسمبر 2026. راجعنا أحكام ساعات العمل في نظام العمل السعودي كما تنشره وزارة الموارد البشرية والتنمية الاجتماعية. هذه الصفحة دليل، وليست استشارة قانونية.",
         short="أغلب الشركات في السعودية تسجّل الدوام بجهاز بصمة في كل فرع. في <strong>FlexDays</strong> يضغط الموظف «وصول» من جواله، فيُوقَّع السجل ببصمة الوجه أو الإصبع ويُطابَق مع موقع الفرع، <strong>دون أي جهاز تشتريه أو تصونه</strong>. ويُقاس التأخير حسب جدول عمل كل موظف، وفي رمضان حسب الدوام المختصر: <strong>6 ساعات يوميًا على الأكثر للموظفين المسلمين بدل 8</strong> (المادة 98). مجاني لأول 10 موظفين.",
         law_tag="النظام", law_h2="ساعات العمل في نظام العمل السعودي في لمحة", law_cols=["الحكم", "ما ينص عليه النظام"],
         law=[("ساعات العمل العادية", "لا تزيد على 8 ساعات يوميًا أو 48 ساعة أسبوعيًا (المادة 98)."),
              ("ساعات العمل في رمضان", "لا تزيد على 6 ساعات يوميًا أو 36 ساعة أسبوعيًا للموظفين المسلمين (المادة 98)."),
              ("فترات الراحة", "لا يعمل الموظف أكثر من 5 ساعات متتالية دون راحة للصلاة والطعام لا تقل عن نصف ساعة، ولا تُحسب من ساعات العمل، ولا يبقى في مكان العمل أكثر من 12 ساعة في اليوم (المادة 101)."),
              ("الراحة الأسبوعية", "يوم الجمعة بأجر كامل، 24 ساعة متصلة على الأقل. ويجوز تحديد يوم آخر لبعض العمال بعد إبلاغ مكتب العمل (المادة 104)."),
              ("العمل الإضافي", "تُدفع كل ساعة إضافية بأجر الساعة مضافًا إليه 50% من الأجر الأساسي (المادة 107).")],
         law_foot="المصدر: نظام العمل السعودي كما تنشره وزارة الموارد البشرية والتنمية الاجتماعية، بما فيه التعديلات بالمرسوم الملكي م/44. راجع نص النظام قبل اتخاذ قرار.",
         rules_tag="جهاز البصمة", rules_h2="لماذا تنتقل الشركات في السعودية من جهاز البصمة إلى الجوال",
         rules=["<strong>جهاز لكل فرع.</strong> كل فرع جديد يعني جهازًا جديدًا وتركيبًا وصيانة، وملف تصدير منفصلًا يُدمج يدويًا في Excel.",
                "<strong>الموظفون الميدانيون خارج الحساب.</strong> المندوبون وفرق الصيانة والمواقع لا يصلون إلى الجهاز، فيُسجَّل حضورهم على الورق أو عبر واتساب.",
                "<strong>الجهاز لا يعرف الإجازات.</strong> من كان في إجازة معتمدة أو إجازة عيد يظهر غائبًا حتى يراجعه أحد.",
                "<strong>الأعطال توقف التسجيل.</strong> إذا تعطّل الجهاز أو انقطعت الكهرباء ضاع يوم من السجلات.",
                "<strong>FlexDays لا يمنع أحدًا.</strong> كل سجل يُحفظ، وما لم يُثبَت يُعلَّم لمراجعة الموارد البشرية، فلا يخسر موظف يومه بسبب مشكلة في الجوال."],
         att_tag="الحضور", att_h2="كيف يعمل الحضور والانصراف في FlexDays",
         att_us_h="ما تحصل عليه",
         att_us=["<strong>وصول مُثبَت بالجوال.</strong> يُوقَّع كل سجل بجوال الموظف المسجّل بعد التحقق ببصمة الوجه أو الإصبع، فلا يستطيع أحد التسجيل نيابةً عن زميله دون أن يظهر ذلك.",
                 "<strong>كل فرع على الخريطة.</strong> ضع نقطة بنطاق محدد لكل مكتب أو فرع أو مستودع أو موقع عمل، في الرياض أو جدة أو الدمام أو أي مدينة. ويظهر الموظف الميداني خارج النطاق بدل أن يُمنع.",
                 "<strong>التأخير حسب جدول العمل.</strong> يُقاس التأخير والانصراف المبكر وعدم تسجيل المغادرة حسب جدول عمل كل موظف، بعد فترة السماح التي تحددها.",
                 "<strong>يعرف الإجازات والعطلات.</strong> الإجازات المعتمدة وإجازات العيد ويوم التأسيس واليوم الوطني ويوم الجمعة تظهر كما هي، لا كغياب.",
                 "<strong>تقارير جاهزة.</strong> تقارير يومية وملخص والعدد في كل فرع ومراجعة الإثبات، بصيغة Excel أو CSV."],
         att_other_h="من المفيد أن تعرف",
         att_other=["لا يتصل بأجهزة البصمة الجدارية. الحضور يعمل من جوالات موظفيك على iOS وAndroid.",
                    "لا يدير الرواتب أو التأمينات الاجتماعية أو مُدد. صدّر الحضور والإجازات إلى Excel أو CSV لمن يدير الرواتب.",
                    "نحفظ الموقع المطابق فقط، لا الموقع الدقيق، وبيانات الوجه والبصمة لا تغادر الجوال.",
                    "يمكن إعفاء الموظف الذي لا يدعم جواله البصمة من التحقق بالجوال، ويظل وصوله مطابَقًا مع المواقع."],
         att_link=("/ar/attendance-tracking-software", "كل تفاصيل نظام الحضور والانصراف"),
         fd_tag="في FlexDays", fd_h2="كيف تُعدّ الحضور حسب نظام العمل السعودي",
         fd=["<strong>جدول عمل لكل فريق.</strong> حدّد وقت البداية والنهاية لكل موظف، وفترة سماح من 0 إلى 120 دقيقة قبل أن يُحسب الوصول تأخيرًا.",
             "<strong>جدول أقصر في رمضان.</strong> قبل بداية رمضان انقل الموظفين المسلمين إلى جدول من 6 ساعات، فيُقاس التأخير والانصراف المبكر على الدوام المختصر، ثم أعِدهم بعد عيد الفطر.",
             "<strong>عطلات السعودية الرسمية مدمجة.</strong> عيد الفطر وعيد الأضحى ويوم التأسيس واليوم الوطني تُطبَّق تلقائيًا، فلا يظهر أحد غائبًا في يوم عطلة.",
             "<strong>العمل الإضافي في الرواتب.</strong> صدّر ساعات كل موظف إلى Excel أو CSV، وطبّق نسبة المادة 107 في الرواتب.",
             "<strong>الإجازات في التطبيق نفسه.</strong> السنوية والمرضية والوضع والحج وغيرها حسب نظام العمل السعودي، مع أرصدة تلقائية. راجع <a href=\"/ar/leave-management-software-saudi-arabia\">برنامج إدارة الإجازات في السعودية</a>."],
         price_tag="الأسعار", price_h2="التكلفة على شركة في السعودية",
         price_foot="يُحتسب السعر فقط للموظفين بعد أول 10، بواقع $2 لكل موظف شهريًا بالدولار الأمريكي. وتحصل كل شركة على أول 30 يومًا مجانًا بأي حجم، دون رسوم إعداد، مع مكالمة إعداد مجانية اختيارية مدتها 15 دقيقة بالعربية أو الإنجليزية.",
         price_rows=[("حتى 10 موظفين", "مجانًا، دون حد زمني"), ("25 موظفًا", "$30"), ("50 موظفًا", "$80"), ("100 موظف", "$180")],
         price_cols=["حجم الفريق", "FlexDays شهريًا"], start="ابدأ مجانًا",
         sources=SA_SRC_AR,
         faq=[("ما أفضل بديل لجهاز البصمة في السعودية؟", "تطبيق حضور وانصراف على جوال الموظف. في FlexDays يُوقَّع كل وصول بجوال الموظف المسجّل بعد التحقق ببصمة الوجه أو الإصبع، ويُطابَق مع موقع الفرع، فلا جهاز تشتريه أو تصونه، ويُغطّي الموظفين الميدانيين أيضًا."),
              ("كم ساعات العمل في نظام العمل السعودي؟", "لا تزيد على 8 ساعات يوميًا أو 48 ساعة أسبوعيًا. وفي رمضان لا تزيد على 6 ساعات يوميًا أو 36 ساعة أسبوعيًا للموظفين المسلمين (المادة 98). ولا يعمل الموظف أكثر من 5 ساعات متتالية دون راحة لا تقل عن نصف ساعة، ولا يبقى في مكان العمل أكثر من 12 ساعة في اليوم (المادة 101)."),
              ("كيف يُحسب العمل الإضافي في السعودية؟", "تُدفع كل ساعة إضافية بأجر الساعة مضافًا إليه 50% من الأجر الأساسي (المادة 107). يسجّل FlexDays الوصول والمغادرة ويصدّر الساعات إلى Excel أو CSV، ويطبّق مسؤول الرواتب نسبة الإضافي."),
              ("هل يحفظ التطبيق بصمة الموظف أو موقعه؟", "لا. التحقق بالوجه أو البصمة يتم على الجوال نفسه، ولا يستلم FlexDays أي بيانات بيومترية. ونحفظ الموقع المطابق فقط، مثل فرع الرياض أو خارج النطاق، لا الموقع الدقيق."),
              ("هل يرتبط FlexDays بمُدد أو قوى أو التأمينات الاجتماعية؟", "لا. يدير FlexDays الحضور والانصراف والإجازات والجداول الزمنية وتتبّع الوقت، ولا يدير الرواتب أو التأمينات الاجتماعية أو حماية الأجور أو مُدد، ولا يرتبط بمنصة قوى. صدّر الحضور والإجازات إلى Excel أو CSV لمن يدير الرواتب."),
              ("كم يكلف FlexDays لشركة في السعودية؟", "مجاني لأول 10 موظفين دون حد زمني، ثم $2 لكل موظف شهريًا فقط للموظفين بعد أول 10، ويُحصَّل بالدولار الأمريكي. والحضور والانصراف مشمول في كل الباقات، حتى المجانية.")],
         related=[("/ar/leave-management-software-saudi-arabia", "برنامج إدارة الإجازات في السعودية"), ("/ar/blog/saudi-arabia-public-holidays-2027", "إجازات السعودية 2027"), ("/ar/attendance-tracking-software", "نظام الحضور والانصراف"), ("/ar/hr-software-mena", "برامج الموارد البشرية للشرق الأوسط")]),
    # ───────────────────────────────────────────── Saudi Arabia attendance, English
    dict(lang="en", slug="attendance-system-saudi-arabia", tag="Saudi Arabia", date="2026-12-20",
         title="Attendance System for Companies in Saudi Arabia | FlexDays",
         name="Attendance system for companies in Saudi Arabia",
         desc="Attendance for Saudi companies from each employee's phone, not a fingerprint machine, with Saudi Labor Law working hours, Ramadan hours and leave. 10 employees free.",
         crumb="Attendance system in Saudi Arabia",
         h1="Attendance system for companies in Saudi Arabia, on each employee's phone",
         lede="A fingerprint machine alternative for every branch in Riyadh, Jeddah, Dammam and across the Kingdom, with working hours and Ramadan hours as the Saudi Labor Law sets them, in one app in Arabic or English.",
         meta="Updated 20 December 2026. Working hours rules checked against the Saudi Labor Law as published by the Ministry of Human Resources and Social Development. This page is a guide, not legal advice.",
         short="Most Saudi companies record attendance with a fingerprint machine in each branch. In <strong>FlexDays</strong> employees tap Arrive on their own phone, each record is signed with Face ID or fingerprint and matched to the branch location, <strong>with no device to buy or maintain</strong>. Late arrivals are measured against each employee's work schedule, and in Ramadan against the shorter day: <strong>at most 6 hours a day for Muslim employees instead of 8</strong> (Article 98). It is free for your first 10 employees.",
         law_tag="The law", law_h2="Working hours in the Saudi Labor Law at a glance", law_cols=["Rule", "What the law says"],
         law=[("Normal working hours", "At most 8 hours a day or 48 hours a week (Article 98)."),
              ("Ramadan hours", "At most 6 hours a day or 36 hours a week for Muslim employees (Article 98)."),
              ("Breaks", "No more than 5 hours in a row without a break of at least 30 minutes for prayer, rest and meals. Breaks don't count as working time, and no one stays at the workplace more than 12 hours a day (Article 101)."),
              ("Weekly rest day", "Friday, paid, at least 24 hours in a row. Some employees can have another day after notifying the labour office (Article 104)."),
              ("Overtime", "Each extra hour is paid at the hourly wage plus 50% of the basic wage (Article 107).")],
         law_foot="Source: the Saudi Labor Law as published by the Ministry of Human Resources and Social Development, including the amendments by Royal Decree M/44. Check the text of the law before relying on a rule.",
         rules_tag="Fingerprint machines", rules_h2="Why Saudi companies move from fingerprint machines to the phone",
         rules=["<strong>A device for every branch.</strong> Each new branch means a new machine, installation and maintenance, and another export file to merge by hand in Excel.",
                "<strong>Field staff are left out.</strong> Sales reps, maintenance crews and site teams can't reach the machine, so their attendance ends up on paper or in WhatsApp.",
                "<strong>The machine doesn't know about leave.</strong> Someone on approved leave or an Eid holiday shows as absent until someone checks.",
                "<strong>Breakdowns stop the records.</strong> If the device fails or the power goes, a day of records is lost.",
                "<strong>FlexDays blocks no one.</strong> Every record is saved, and anything unproven is flagged for HR to review, so no employee loses a day to a phone problem."],
         att_tag="Attendance", att_h2="How attendance works in FlexDays",
         att_us_h="What you get",
         att_us=["<strong>Arrivals proven by the phone.</strong> Each record is signed by the employee's registered phone after a Face ID or fingerprint check, so no one can record attendance for a colleague without it showing.",
                 "<strong>Every branch on the map.</strong> Give each office, branch, warehouse or site a pin with a radius, in Riyadh, Jeddah, Dammam or any city. Field staff outside every location are shown as outside, never blocked.",
                 "<strong>Late arrivals against the schedule.</strong> Late arrivals, early leavers and missing departures are measured against each employee's work schedule, after the grace period you choose.",
                 "<strong>Leave and holidays understood.</strong> Approved leave, the Eid holidays, Founding Day, National Day and the Friday rest day show as such, never as absences.",
                 "<strong>Reports ready to export.</strong> Daily, summary, headcount per branch and verification audit reports, in Excel or CSV."],
         att_other_h="Worth knowing",
         att_other=["It doesn't connect to wall-mounted fingerprint devices. Attendance runs on your employees' phones, on iOS and Android.",
                    "It doesn't run payroll, GOSI, WPS or Mudad. Export attendance and leave to Excel or CSV for whoever runs payroll.",
                    "Only the matched location is stored, never the exact position, and face or fingerprint data never leaves the phone.",
                    "HR can exempt an employee whose phone has no biometrics from the phone check; their arrivals are still matched to your locations."],
         att_link=("/attendance-tracking-software", "Everything about FlexDays attendance"),
         fd_tag="In FlexDays", fd_h2="How to set up attendance for Saudi rules",
         fd=["<strong>A work schedule for each team.</strong> Set start and end times for each employee, and a grace period from 0 to 120 minutes before an arrival counts as late.",
             "<strong>A shorter schedule for Ramadan.</strong> Before Ramadan starts, move Muslim employees to a 6-hour schedule, so late arrivals and early leavers are measured against the shorter day. Move them back after Eid al-Fitr.",
             "<strong>Saudi public holidays built in.</strong> Eid al-Fitr, Eid al-Adha, Founding Day and National Day are applied automatically, so no one shows as absent on a holiday.",
             "<strong>Overtime goes to payroll.</strong> Export each employee's hours to Excel or CSV, and apply the Article 107 rate in your payroll.",
             "<strong>Leave in the same app.</strong> Annual, sick, maternity, Hajj and other leave under the Saudi Labor Law, with automatic balances. See <a href=\"/leave-management-software-saudi-arabia\">leave management for Saudi Arabia</a>."],
         price_tag="Pricing", price_h2="What it costs a Saudi company",
         price_foot="Only employees beyond 10 are charged, at $2 each per month, charged in US dollars. Every company gets its first 30 days free at any size, with no setup fees and an optional free 15-minute setup call in Arabic or English.",
         price_rows=[("Up to 10 employees", "Free, no time limit"), ("25 employees", "$30"), ("50 employees", "$80"), ("100 employees", "$180")],
         price_cols=["Team size", "FlexDays per month"], start="Start free",
         sources=SA_SRC,
         faq=[("What is the best alternative to a fingerprint machine in Saudi Arabia?", "An attendance app on each employee's phone. In FlexDays every arrival is signed by the employee's registered phone after a Face ID or fingerprint check and matched to the branch location, so there is no device to buy or maintain, and field staff are covered too."),
              ("What are the working hours under the Saudi Labor Law?", "At most 8 hours a day or 48 hours a week. During Ramadan, Muslim employees work at most 6 hours a day or 36 hours a week (Article 98). No one should work more than 5 hours in a row without a break of at least 30 minutes, or stay at the workplace more than 12 hours a day (Article 101)."),
              ("How is overtime paid in Saudi Arabia?", "Each overtime hour is paid at the hourly wage plus 50% of the basic wage (Article 107). FlexDays records arrivals and departures and exports the hours to Excel or CSV, and your payroll applies the overtime rate."),
              ("Does the app store employees' fingerprints or location?", "No. The face or fingerprint check happens on the phone itself, and FlexDays never receives biometric data. Only the matched location is stored, such as Riyadh office or Outside, never the exact position."),
              ("Does FlexDays connect to Mudad, Qiwa or GOSI?", "No. FlexDays runs attendance, leave, timesheets and time tracking. It doesn't run payroll, GOSI, WPS or Mudad, and it doesn't connect to Qiwa. Export attendance and leave to Excel or CSV for whoever runs payroll."),
              ("What does FlexDays cost a Saudi company?", "It is free for your first 10 employees with no time limit, then $2 per employee per month only for employees beyond 10, charged in US dollars. Attendance is included in every plan, the free plan too.")],
         related=[("/leave-management-software-saudi-arabia", "Leave management for Saudi Arabia"), ("/blog/saudi-arabia-public-holidays-2027", "Saudi Arabia holidays 2027"), ("/attendance-tracking-software", "Attendance tracking software"), ("/hr-software-mena", "HR software for the Middle East")]),
    # ───────────────────────────────────────────── Egypt, Arabic (the main Egypt page)
    dict(lang="ar", slug="attendance-system-egypt", tag="مصر",
         title="نظام حضور وانصراف للشركات في مصر | FlexDays",
         name="نظام حضور وانصراف للشركات في مصر",
         desc="نظام حضور وانصراف للشركات في مصر من هاتف الموظف بدل جهاز البصمة، مع الإجازات حسب قانون العمل الجديد 14 لسنة 2025. أول 10 موظفين مجانًا.",
         crumb="نظام حضور وانصراف في مصر",
         h1="نظام حضور وانصراف للشركات في مصر، من هاتف الموظف",
         lede="بديل جهاز البصمة لكل فروعك، والإجازات كما ينظمها قانون العمل الجديد، في تطبيق واحد بالعربية.",
         meta="آخر تحديث 19 ديسمبر 2026. راجعنا ملخص EY لقانون العمل رقم 14 لسنة 2025. هذه الصفحة دليل، وليست استشارة قانونية.",
         short="أغلب الشركات في مصر تسجّل الحضور بجهاز بصمة لكل فرع. في <strong>FlexDays</strong> يضغط الموظف «وصول» من هاتفه، فيُوقَّع السجل ببصمة الوجه أو الإصبع ويُطابَق مع موقع الفرع، <strong>دون أي جهاز تشتريه أو تصونه</strong>. ومع قانون العمل الجديد <strong>(رقم 14 لسنة 2025، المطبَّق منذ 1 سبتمبر 2025)</strong> تبدأ الإجازة السنوية من <strong>15 يوم عمل</strong> في السنة الأولى، ويدير FlexDays أرصدتها وموافقاتها تلقائيًا. مجاني لأول 10 موظفين.",
         law_tag="القانون", law_h2="الإجازات في قانون العمل الجديد في لمحة", law_cols=["نوع الإجازة", "ما يمنحه القانون"],
         law=[("الإجازة السنوية", "15 يوم عمل في السنة الأولى، ثم 21 يومًا، و30 يومًا بعد 10 سنوات كاملة من الخدمة."),
              ("ذوو الإعاقة", "45 يومًا إجازة سنوية من بداية الخدمة."),
              ("إجازة الوضع", "4 أشهر مدفوعة، حتى 3 مرات طوال مدة الخدمة."),
              ("إجازة الأبوة", "يوم واحد عند ولادة الطفل، حتى 3 مرات، ولا يُخصم من الإجازة السنوية."),
              ("إجازة الامتحانات", "بأجر عن أيام الامتحان الفعلية، ولا تُخصم من الإجازة السنوية، مع إخطار صاحب العمل قبلها بـ10 أيام."),
              ("ملف الموظف", "يحتفظ صاحب العمل بملف كل موظف لمدة 5 سنوات بعد انتهاء خدمته.")],
         law_foot="المصدر: قانون العمل رقم 14 لسنة 2025، كما لخّصته EY. يحل محل القانون رقم 12 لسنة 2003. راجع نص القانون واللائحة التنفيذية قبل اتخاذ قرار.",
         rules_tag="جهاز البصمة", rules_h2="لماذا تنتقل الشركات من جهاز البصمة إلى الهاتف",
         rules=["<strong>جهاز لكل فرع.</strong> كل فرع جديد يعني جهازًا جديدًا وتركيبًا وصيانة، وملف تصدير منفصلًا يُدمج يدويًا في Excel.",
                "<strong>الموظفون الميدانيون خارج الحساب.</strong> المندوبون وفرق الصيانة والمواقع لا يصلون إلى الجهاز، فيُسجَّل حضورهم على الورق أو عبر واتساب.",
                "<strong>الجهاز لا يعرف الإجازات.</strong> من كان في إجازة معتمدة أو عطلة رسمية يظهر غائبًا حتى يراجعه أحد.",
                "<strong>الأعطال توقف التسجيل.</strong> إذا تعطّل الجهاز أو انقطعت الكهرباء ضاع يوم من السجلات.",
                "<strong>FlexDays لا يمنع أحدًا.</strong> كل سجل يُحفظ، وما لم يُثبَت يُعلَّم لمراجعة الموارد البشرية، فلا يخسر موظف يومه بسبب مشكلة في الهاتف."],
         att_tag="الحضور", att_h2="كيف يعمل الحضور والانصراف في FlexDays",
         att_us_h="ما تحصل عليه",
         att_us=["<strong>وصول مُثبَت بالهاتف.</strong> يُوقَّع كل سجل بهاتف الموظف المسجّل بعد التحقق ببصمة الوجه أو الإصبع، فلا يستطيع أحد التسجيل نيابةً عن زميله دون أن يظهر ذلك.",
                 "<strong>كل فرع على الخريطة.</strong> ضع نقطة بنطاق محدد لكل فرع أو مخزن أو موقع عمل، في القاهرة أو الإسكندرية أو أي محافظة. ويظهر الموظف الميداني خارج النطاق بدل أن يُمنع.",
                 "<strong>التأخير حسب جدول العمل.</strong> يُقاس التأخير والانصراف المبكر وعدم تسجيل المغادرة حسب جدول عمل كل موظف، بعد فترة السماح التي تحددها.",
                 "<strong>يعرف الإجازات والعطلات.</strong> الإجازات المعتمدة والعطلات الرسمية في مصر وأيام الراحة الأسبوعية تظهر كما هي، لا كغياب.",
                 "<strong>تقارير جاهزة.</strong> تقارير يومية وملخص والعدد في كل فرع ومراجعة الإثبات، بصيغة Excel أو CSV."],
         att_other_h="من المفيد أن تعرف",
         att_other=["لا يتصل بأجهزة البصمة الموجودة. الحضور يعمل من هواتف موظفيك على iOS وAndroid.",
                    "لا يدير الرواتب أو التأمينات. صدّر الحضور والإجازات إلى Excel أو CSV لمن يدير الرواتب.",
                    "نحفظ الموقع المطابق فقط، لا الموقع الدقيق، وبيانات الوجه والبصمة لا تغادر الهاتف.",
                    "يمكن إعفاء الموظف الذي لا يدعم هاتفه البصمة من التحقق بالهاتف، ويظل وصوله مطابَقًا مع المواقع."],
         att_link=("/ar/attendance-tracking-software", "كل تفاصيل نظام الحضور والانصراف"),
         fd_tag="في FlexDays", fd_h2="كيف تُعدّ الإجازات حسب القانون الجديد",
         fd=["<strong>نوع إجازة لكل استحقاق.</strong> أنشئ الإجازة السنوية والوضع والأبوة والامتحانات وغيرها، ولكل منها رصيدها وسلسلة موافقاتها.",
             "<strong>رفع الرصيد مع الأقدمية.</strong> عندما يكمل الموظف سنته الأولى أو 10 سنوات، حدّث رصيده من صفحته أو دفعة واحدة من ملف Excel.",
             "<strong>عطلات مصر الرسمية مدمجة.</strong> تُطبَّق تلقائيًا، فلا تُخصم من الإجازة السنوية أبدًا.",
             "<strong>ابدأ في أي يوم.</strong> استورد الموظفين وأرصدتهم المتبقية من ملف Excel واحد في أي يوم من السنة."],
         price_tag="الأسعار", price_h2="التكلفة على شركة في مصر",
         price_foot="لا تدفع إلا عن الموظفين بعد العشرة الأوائل، ويُحصَّل بالدولار الأمريكي. كل شركة تحصل على أول 30 يومًا مجانًا مهما كان حجمها، دون رسوم إعداد، مع مكالمة إعداد مجانية اختيارية مدتها 15 دقيقة بالعربية.",
         price_rows=[("حتى 10 موظفين", "مجانًا، دون حد زمني"), ("25 موظفًا", "$30"), ("50 موظفًا", "$80"), ("100 موظف", "$180")],
         price_cols=["حجم الفريق", "FlexDays شهريًا"], start="ابدأ مجانًا",
         sources=EG_SRC_AR,
         faq=[("ما أفضل بديل لجهاز البصمة في مصر؟", "تطبيق حضور وانصراف على هاتف الموظف. في FlexDays يُوقَّع كل وصول بهاتف الموظف المسجّل بعد التحقق ببصمة الوجه أو الإصبع، ويُطابَق مع موقع الفرع، فلا جهاز تشتريه أو تصونه، ويُغطّي الموظفين الميدانيين أيضًا."),
              ("هل يحفظ التطبيق بصمة الموظف أو موقعه؟", "لا. التحقق بالوجه أو البصمة يتم على الهاتف نفسه، ولا يستلم FlexDays أي بيانات بيومترية. ونحفظ الموقع المطابق فقط، مثل الفرع الرئيسي أو خارج النطاق، لا الموقع الدقيق."),
              ("كم يومًا إجازة سنوية في قانون العمل الجديد؟", "بحسب ملخص EY لقانون العمل رقم 14 لسنة 2025، يحصل الموظف على 15 يوم عمل في السنة الأولى، ثم 21 يومًا، و30 يومًا بعد 10 سنوات كاملة من الخدمة، و45 يومًا لذوي الإعاقة من بداية الخدمة."),
              ("متى بدأ تطبيق قانون العمل الجديد؟", "بدأ تطبيق قانون العمل رقم 14 لسنة 2025 في 1 سبتمبر 2025، وحل محل القانون رقم 12 لسنة 2003."),
              ("هل يعمل التطبيق مع الموظفين الميدانيين والمندوبين؟", "نعم. يُطابَق الوصول مع أي موقع من مواقعك، أو يظهر خارج النطاق، فترى الموارد البشرية الزيارات الميدانية دون أن يُمنع أحد من التسجيل."),
              ("كم يكلف FlexDays لشركة في مصر؟", "مجاني لأول 10 موظفين دون حد زمني، ولا تدفع إلا عن الموظفين بعد العشرة الأوائل. يعرض الموقع السعر بالجنيه المصري للزوار من مصر، ويُحصَّل بالدولار الأمريكي.")],
         related=[("/ar/attendance-tracking-software", "نظام الحضور والانصراف"), ("/ar/leave-management-software", "برنامج إدارة الإجازات"), ("/ar/hr-software-mena", "برامج الموارد البشرية للشرق الأوسط"), ("/ar/free-hr-software-for-small-teams", "برنامج موارد بشرية مجاني")]),
    # ───────────────────────────────────────────── Egypt, English
    dict(lang="en", slug="attendance-system-egypt", tag="Egypt",
         title="Attendance System for Companies in Egypt | FlexDays",
         name="Attendance system for companies in Egypt",
         desc="Attendance tracking for companies in Egypt from each employee's phone instead of a fingerprint machine, plus leave under the 2025 Labour Law. 10 employees free.",
         crumb="Attendance system in Egypt",
         h1="Attendance system for companies in Egypt, from the employee's phone",
         lede="A replacement for the fingerprint machine at every branch, and leave as the new Labour Law sets it out, in one app in Arabic or English.",
         meta="Updated 19 December 2026. Rules checked against EY's summary of Labour Law No. 14 of 2025. This page is a guide, not legal advice.",
         short="Most companies in Egypt record attendance with a fingerprint machine at each branch. In <strong>FlexDays</strong> employees tap Arrive on their own phone, each record is signed with Face ID or fingerprint and matched to the branch location, with <strong>no device to buy or maintain</strong>. Under the new Labour Law <strong>(No. 14 of 2025, in force since 1 September 2025)</strong>, annual leave starts at <strong>15 working days</strong> in the first year, and FlexDays runs the balances and approvals automatically. It is free for your first 10 employees.",
         law_tag="The law", law_h2="Leave under the new Labour Law at a glance", law_cols=["Leave type", "What the law gives"],
         law=[("Annual leave", "15 working days in the first year, then 21 days, and 30 days after 10 full years of service."),
              ("Employees with disabilities", "45 days of annual leave from the start of employment."),
              ("Maternity leave", "4 months, paid, up to 3 times during employment."),
              ("Paternity leave", "1 day on the birth of a child, up to 3 times, not taken from annual leave."),
              ("Exam leave", "Paid for the actual exam days, not taken from annual leave, with 10 days' notice to the employer."),
              ("Employee file", "Employers keep each employee's file for 5 years after the employment ends.")],
         law_foot="Source: Labour Law No. 14 of 2025, as summarised by EY. It replaces Law No. 12 of 2003. Check the law and its executive regulations before relying on a rule.",
         rules_tag="Fingerprint machines", rules_h2="Why companies move from the fingerprint machine to the phone",
         rules=["<strong>A machine per branch.</strong> Every new branch means a new device, installation and maintenance, and one more export to merge by hand in Excel.",
                "<strong>Field staff are left out.</strong> Sales reps, maintenance crews and site teams can't reach the machine, so their attendance ends up on paper or in a chat group.",
                "<strong>The machine doesn't know about leave.</strong> Someone on approved leave or a public holiday shows as absent until a person checks.",
                "<strong>Breakdowns stop the record.</strong> If the device fails or the power goes out, a day of records is lost.",
                "<strong>FlexDays never locks anyone out.</strong> Every record is saved, and anything unproven is flagged for HR, so no one loses a day to a phone problem."],
         att_tag="Attendance", att_h2="How attendance works in FlexDays",
         att_us_h="What you get",
         att_us=["<strong>Arrivals proven by the phone.</strong> Each record is signed by the employee's registered phone after a Face ID or fingerprint check, so no one can record attendance for a colleague without it showing.",
                 "<strong>Every branch on the map.</strong> Give each branch, warehouse or site a pin with a radius, in Cairo, Alexandria or any governorate. Field staff show as outside instead of being blocked.",
                 "<strong>Late arrivals against the schedule.</strong> Late arrivals, early leavers and missing departures are measured against each employee's work schedule, after the grace period you choose.",
                 "<strong>Leave and holidays understood.</strong> Approved leave, Egyptian public holidays and weekly rest days show as such, never as absences.",
                 "<strong>Reports ready to go.</strong> Daily, summary, location headcount and verification audit reports, in Excel or CSV."],
         att_other_h="Worth knowing",
         att_other=["It doesn't connect to existing fingerprint machines. Attendance runs on your employees' phones, on iOS and Android.",
                    "It doesn't run payroll or social insurance. Export attendance and leave to Excel or CSV for whoever runs payroll.",
                    "Only the matched location is stored, never the exact position, and face or fingerprint data never leaves the phone.",
                    "HR can exempt an employee whose phone has no biometrics from the phone check; their arrivals are still matched to your locations."],
         att_link=("/attendance-tracking-software", "Everything about FlexDays attendance"),
         fd_tag="In FlexDays", fd_h2="How to set up leave under the new law",
         fd=["<strong>One leave type per entitlement.</strong> Create Annual, Maternity, Paternity, Exam leave and more, each with its own balance and approval chain.",
             "<strong>Raise balances with seniority.</strong> When an employee completes their first year or 10 years, update their balance from their page, or for many people at once from Excel.",
             "<strong>Egyptian public holidays built in.</strong> They are applied automatically, so they are never deducted from annual leave.",
             "<strong>Start any day.</strong> Import employees and their remaining balances from one Excel sheet on any day of the year."],
         price_tag="Pricing", price_h2="What it costs a company in Egypt",
         price_foot="Only employees beyond 10 are charged, in US dollars. Every company gets its first 30 days free at any size, with no setup fees and an optional free 15-minute setup call in Arabic or English.",
         price_rows=[("Up to 10 employees", "Free, no time limit"), ("25 employees", "$30"), ("50 employees", "$80"), ("100 employees", "$180")],
         price_cols=["Team size", "FlexDays per month"], start="Start free",
         sources=EG_SRC,
         faq=[("What is the best alternative to a fingerprint machine in Egypt?", "An attendance app on the employee's own phone. In FlexDays each arrival is signed with the employee's registered phone after a Face ID or fingerprint check and matched to the branch location, so there is no device to buy or maintain, and field staff are covered too."),
              ("Does the app store employees' fingerprints or location?", "No. The face or fingerprint check happens on the phone itself, and FlexDays never receives biometric data. Only the matched location is stored, such as Main branch or Outside, never the exact position."),
              ("How many days of annual leave does the new Labour Law give?", "According to EY's summary of Labour Law No. 14 of 2025, employees get 15 working days in the first year, then 21 days, 30 days after 10 full years of service, and 45 days from the start for employees with disabilities."),
              ("When did Egypt's new Labour Law come into force?", "Labour Law No. 14 of 2025 came into force on 1 September 2025 and replaced Law No. 12 of 2003."),
              ("Does it work for field staff and sales reps?", "Yes. An arrival is matched to any of your locations, or shown as outside, so HR sees field visits without anyone being locked out."),
              ("What does FlexDays cost a company in Egypt?", "It is free for your first 10 employees with no time limit, and you only pay for employees beyond 10. Visitors in Egypt see the price in Egyptian pounds on this site, charged in US dollars.")],
         related=[("/attendance-tracking-software", "Attendance tracking software"), ("/blog/egypt-public-holidays-2027", "Egypt public holidays 2027"), ("/leave-management-software", "Leave management software"), ("/hr-software-mena", "HR software for the Middle East")]),
    dict(lang="en", has_ar=False, slug="spain-working-time-register", tag="Spain",
         order=["law", "rules", "att", "price"],
         title="Spain Working Time Register (Registro de Jornada) Guide | FlexDays",
         name="Spain's working time register: what employers must record",
         desc="Spain's registro de jornada explained: what Article 34.9 requires, the 4-year retention rule, fines and the pending digital decree, and how to keep records.",
         crumb="Spain working time register",
         h1="Spain's working time register: what employers must record",
         lede="What the registro de jornada asks of every employer in Spain today, what the pending digital decree would change, and how to keep the daily record without paper.",
         meta="Updated 19 December 2026. Written by the FlexDays team from the Workers' Statute and law firm summaries linked below. This page is a guide, not legal advice.",
         short="Since <strong>12 May 2019</strong>, every employer in Spain must keep a <strong>daily record of when each worker starts and finishes</strong> (Article 34.9 of the Workers' Statute), keep it for <strong>4 years</strong>, and make it available to workers, their representatives and the Labour Inspectorate. Missing or poor records are a serious infringement, with fines of <strong>€751 to €7,500</strong> cited by law firms. A draft decree from October 2025 would require the record to be <strong>digital</strong>; as of mid-November 2026 it had not been published, so it is not yet in force. <strong>FlexDays</strong> keeps the daily record on each employee's phone, signed with Face ID or fingerprint.",
         law_tag="The rules", law_h2="What Spanish law requires today", law_cols=["Rule", "What it says"],
         law=[("Daily record", "The employer must guarantee a daily record of each worker's working day, including the specific start and end time (Article 34.9 of the Workers' Statute, added by Royal Decree-Law 8/2019)."),
              ("Who it covers", "Every employer and every worker, whatever the company size, including part-time and remote workers."),
              ("How it is organised", "Through collective bargaining or a company agreement, or by the employer after consulting the workers' legal representatives."),
              ("How long to keep it", "4 years, available to the workers, their legal representatives and the Labour and Social Security Inspectorate."),
              ("Fines", "Failing to keep the record is a serious infringement under Article 7.5 of the LISOS. Law firms cite fines of €751 to €7,500."),
              ("Pending decree", "A draft Royal Decree published for comment in October 2025 would require a digital, objective, reliable and accessible record. It had not been published in the BOE as of mid-November 2026.")],
         law_foot="Sources are listed under Pricing below. The fine range and the decree's status come from law firm and press summaries, not the official text.",
         rules_tag="In practice", rules_h2="What this means for HR in Spain",
         rules=["<strong>Paper and spreadsheets still count today, but they are fragile.</strong> A sheet filled in at the end of the week rarely shows real start and end times, which is what inspectors look for.",
                "<strong>Plan for digital now.</strong> If the decree is published, it takes effect 20 days later according to commentators, which leaves little time to change systems.",
                "<strong>Remote and field staff need a record too.</strong> The duty covers everyone, so a machine at the office door is not enough on its own.",
                "<strong>Workers must be able to see it.</strong> Give each person access to their own records, not only HR.",
                "<strong>Agree the method with representatives.</strong> Document how time is recorded and consult worker representatives before you switch."],
         att_tag="In FlexDays", att_h2="How FlexDays keeps the daily record",
         att_us_h="What you get", att_us=FD_RECORD, att_other_h="Worth knowing", att_other=FD_WORTH,
         att_link=("/attendance-tracking-software", "How FlexDays attendance works"),
         price_tag="Pricing", price_h2="What it costs",
         price_foot="Only employees beyond 10 are charged, at $2 each per month. Every company gets its first 30 days free at any size, with no setup fees.",
         price_rows=[("Up to 10 employees", "Free, no time limit"), ("25 employees", "$30"), ("50 employees", "$80"), ("100 employees", "$180")],
         price_cols=["Team size", "FlexDays per month"], start="Start free", sources=ES_SRC,
         faq=[("Is time recording mandatory in Spain?", "Yes. Since 12 May 2019, Article 34.9 of the Workers' Statute requires every employer to keep a daily record of each worker's start and end time, whatever the size of the company."),
              ("How long must the working time register be kept in Spain?", "For 4 years, and it must be available to the workers, their legal representatives and the Labour and Social Security Inspectorate."),
              ("What is the fine for not keeping a working time register in Spain?", "Not keeping the record is a serious infringement under Article 7.5 of the LISOS. Law firms cite fines of €751 to €7,500. Check the current official text for the exact amounts."),
              ("Is the digital registro de jornada already in force?", "Not as of mid-November 2026. A draft Royal Decree from October 2025 would require a digital record, but it had not been published in the BOE, so the 2019 rules still apply."),
              ("Can employees record their hours from their phone?", "Yes. In FlexDays employees tap Arrive and Leave in the app, or clock in and out with breaks. Each record is signed with their registered phone and Face ID or fingerprint, and matched to your work locations.")],
         related=[("/germany-working-time-recording", "Germany working time recording"), ("/hr-software-europe", "HR software for Europe"), ("/attendance-tracking-software", "Attendance tracking software"), ("/time-tracking-software", "Time tracking software")]),
    dict(lang="en", has_ar=False, slug="germany-working-time-recording", tag="Germany",
         order=["law", "rules", "att", "price"],
         title="Working Time Recording in Germany (Arbeitszeiterfassung) | FlexDays",
         name="Working time recording in Germany: what employers must do",
         desc="Germany's working time recording duty explained: the 2022 Federal Labour Court ruling, the 2026 draft law for electronic records, and how to keep records.",
         crumb="Germany working time recording",
         h1="Working time recording in Germany: what employers must do",
         lede="Why German employers already have to record working time, what the 2026 draft law would add, and how to keep the record electronically.",
         meta="Updated 19 December 2026. Written by the FlexDays team from the court decision, the Working Time Act and the summaries linked below. This page is a guide, not legal advice.",
         short="Since the <strong>Federal Labour Court's ruling of 13 September 2022</strong> (1 ABR 22/21), employers in Germany must record their employees' working time, based on the Occupational Safety and Health Act. The law does not yet say how; paper is still accepted. A <strong>draft law from the Labour Ministry (June 2026)</strong> would require <strong>electronic records of start, end and duration on the same day</strong>, but it is not in force yet. <strong>FlexDays</strong> records each arrival and departure on the employee's phone, signed with Face ID or fingerprint, hosted in the EU.",
         law_tag="The rules", law_h2="What German law requires today", law_cols=["Rule", "What it says"],
         law=[("EU baseline", "In case C-55/18 (May 2019), the Court of Justice of the EU said member states must require employers to set up an objective, reliable and accessible system that measures each worker's daily working time."),
              ("Duty to record", "The Federal Labour Court ruled on 13 September 2022 (1 ABR 22/21) that employers must record their employees' working time, based on section 3(2) no. 1 of the Occupational Safety and Health Act."),
              ("Form", "No form is set yet. Commentators note paper records are accepted and the recording can be delegated to employees."),
              ("Overtime records", "Section 16(2) of the Working Time Act already requires employers to record hours worked beyond 8 a day and keep those records for at least 2 years."),
              ("Draft law", "A Labour Ministry draft from June 2026 would require electronic records of start, end and duration of daily working time on the day it is worked, with paper as an exception. It still has to pass cabinet and parliament.")],
         law_foot="Sources are listed under Pricing below. The draft law's status changes; check the Bundestag and BMAS websites for the latest stage.",
         rules_tag="In practice", rules_h2="What this means for HR in Germany",
         rules=["<strong>Recording is required now.</strong> The duty comes from the 2022 ruling, so waiting for the new law is not a safe plan.",
                "<strong>Trust-based working time still needs a record.</strong> Flexible hours are fine, but the hours themselves must be recorded.",
                "<strong>Involve the works council.</strong> If you have one, it usually has a say in how a recording system is set up and used.",
                "<strong>Electronic is likely coming.</strong> Choosing an electronic system now saves a second switch when the law passes.",
                "<strong>Mind data protection.</strong> Record what the law needs and no more. Location and biometric data deserve extra care under the GDPR."],
         att_tag="In FlexDays", att_h2="How FlexDays keeps the working time record",
         att_us_h="What you get", att_us=FD_RECORD, att_other_h="Worth knowing", att_other=FD_WORTH,
         att_link=("/attendance-tracking-software", "How FlexDays attendance works"),
         price_tag="Pricing", price_h2="What it costs",
         price_foot="Only employees beyond 10 are charged, at $2 each per month. Every company gets its first 30 days free at any size, with no setup fees.",
         price_rows=[("Up to 10 employees", "Free, no time limit"), ("25 employees", "$30"), ("50 employees", "$80"), ("100 employees", "$180")],
         price_cols=["Team size", "FlexDays per month"], start="Start free", sources=DE_SRC,
         faq=[("Is working time recording mandatory in Germany?", "Yes. The Federal Labour Court ruled on 13 September 2022 (1 ABR 22/21) that employers must record their employees' working time, based on the Occupational Safety and Health Act."),
              ("Does working time in Germany have to be recorded electronically?", "Not yet. Paper is still accepted. A Labour Ministry draft from June 2026 would require electronic records on the day the work is done, but it is not in force."),
              ("When will the new German working time recording law apply?", "There is no fixed date. The June 2026 draft still has to pass cabinet and parliament; commentators expect the end of 2026 at the earliest, and many say spring 2027."),
              ("How long must working time records be kept in Germany?", "Section 16(2) of the Working Time Act already requires records of hours beyond 8 a day to be kept for at least 2 years."),
              ("Does FlexDays store location or biometric data?", "Only the matched location is stored, such as Office or Outside, never the exact position. Face ID and fingerprint checks happen on the phone, and FlexDays never receives the biometric data. FlexDays is hosted in the European Union.")],
         related=[("/spain-working-time-register", "Spain working time register"), ("/hr-software-europe", "HR software for Europe"), ("/attendance-tracking-software", "Attendance tracking software"), ("/blog/germany-public-holidays-2027", "Germany public holidays 2027")])
]


# ───────────────────────────────────────────── UAE gratuity calculator (EN + AR)
# Rules: u.ae "End of service benefits for workers in the private sector" (updated 15 Oct 2026), Article 51 of
# Federal Decree-Law No. 33 of 2021 and Article 30 of Cabinet Resolution No. 1 of 2022. Daily wage = basic / 30,
# as in the Dubai Development Authority's official calculator (checked in its script on 20 December 2026).
GR_SRC = [("https://u.ae/en/information-and-services/jobs/Sector-of-employment/employment-in-the-private-sector/end-of-service-benefits-for-employees-in-the-private-sector", "End of service benefits for workers in the private sector (u.ae)"),
          ("https://dda.gov.ae/en/gratuity-calculator/gratuity-calculator", "Gratuity calculator (Dubai Development Authority)")]
GR_SRC_AR = [("https://u.ae/ar/information-and-services/jobs/Sector-of-employment/employment-in-the-private-sector/end-of-service-benefits-for-employees-in-the-private-sector", "مكافأة نهاية الخدمة للعاملين في القطاع الخاص (u.ae)"),
             ("https://dda.gov.ae/ar/gratuity-calculator/gratuity-calculator", "حاسبة مكافأة نهاية الخدمة (سلطة دبي للتطوير)")]


def gr_days(y):
    return min(21 * min(y, 5) + 30 * max(y - 5, 0), 720)


def gr_rows(lang):
    rows = []
    for y in (1, 2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 25.5):
        d = gr_days(y)
        if lang == "en":
            label = "25.5 or more (cap)" if y == 25.5 else f"{y} {'year' if y == 1 else 'years'}"
            rows.append((label, f"{d:g} days", f"{d / 30:g} months", f"AED {d * 10000 / 30:,.0f}"))
        else:
            label = "25.5 أو أكثر (الحد الأقصى)" if y == 25.5 else f"{y:g}"
            rows.append((label, f"{d:g} يومًا", f"{d / 30:g}", f"{d * 10000 / 30:,.0f} درهم"))
    return rows


GR_CSS = """<style id="calc-css">
  .calc { background: var(--white); border: 1px solid var(--border); border-radius: 18px; padding: 26px 28px; margin-top: 30px; display: grid; grid-template-columns: 1.1fr .9fr; gap: 28px; text-align: start; }
  .calc-fields { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; align-content: start; }
  .calc-fields .wide { grid-column: 1 / -1; }
  .calc label { display: flex; flex-direction: column; gap: 6px; font-size: 14px; font-weight: 600; color: var(--dark); }
  .calc input { font: inherit; font-size: 16px; padding: 10px 12px; border: 1px solid var(--border); border-radius: 10px; background: var(--white); color: var(--dark); width: 100%; min-width: 0; }
  .calc input:focus { outline: 2px solid rgba(22,121,215,.35); border-color: var(--blue); }
  .calc .hint { font-weight: 400; color: var(--mid); font-size: 12.5px; line-height: 1.5; }
  .calc-out { background: var(--bg); border-radius: 14px; padding: 20px 22px; display: grid; gap: 12px; align-content: start; }
  .calc-out .lbl { font-size: 13.5px; color: var(--mid); }
  .calc-out .big { font-family: var(--font-display); font-size: 34px; font-weight: 700; color: var(--blue); line-height: 1.1; }
  .calc-out .row { display: flex; justify-content: space-between; gap: 12px; font-size: 15px; color: #3a3a44; border-top: 1px solid var(--border); padding-top: 10px; }
  .calc-out .row b { color: var(--dark); white-space: nowrap; }
  .calc-out .note { font-size: 13px; color: var(--mid); line-height: 1.6; }
  @media (max-width: 760px) { .calc { grid-template-columns: 1fr; padding: 22px; } .calc-fields { grid-template-columns: 1fr; } }
</style>
"""

GR_JS = r"""(function(){
  var ar = document.documentElement.lang === 'ar', $ = function(i){ return document.getElementById(i); };
  var T = ar ? {cur: ' درهم', svc: function(y,m,d){ return y+' سنة، '+m+' شهر، '+d+' يوم'; },
      base: 'لموظفي القطاع الخاص بدوام كامل. يجوز لصاحب العمل خصم أي مبالغ مستحقة له على الموظف.',
      none: 'لا تُستحق مكافأة قبل إكمال سنة خدمة متصلة.', cap: 'وصلت المكافأة إلى الحد الأقصى: أجر سنتين (24 شهرًا من الراتب الأساسي).',
      bad: 'أدخل تاريخ أول يوم عمل قبل تاريخ آخر يوم عمل.'}
    : {cur: '', svc: function(y,m,d){ return y+(y==1?' year, ':' years, ')+m+(m==1?' month, ':' months, ')+d+(d==1?' day':' days'); },
      base: 'For full-time private-sector employees. The employer may deduct amounts the employee owes.',
      none: 'No gratuity is due before 1 year of continuous service.', cap: 'The gratuity has reached the cap of 2 years\u2019 wage (24 months of basic salary).',
      bad: 'Enter a first working day before the last working day.'};
  function money(n){ var s = (Math.round(n*100)/100).toLocaleString('en-US', {minimumFractionDigits: 2, maximumFractionDigits: 2}); return ar ? s + T.cur : 'AED ' + s; }
  function parse(v){ var p = (v||'').split('-'); return p.length === 3 ? new Date(Date.UTC(+p[0], +p[1]-1, +p[2])) : null; }
  function run(){
    var basic = Math.max(parseFloat($('g-basic').value) || 0, 0), unpaid = Math.max(parseFloat($('g-unpaid').value) || 0, 0);
    var a = parse($('g-start').value), b = parse($('g-end').value), note = $('o-note');
    var set = function(t, svc, yrs, daily, f, x, n){ $('o-total').textContent = t; $('o-service').textContent = svc; $('o-years').textContent = yrs; $('o-daily').textContent = daily; $('o-first').textContent = f; $('o-after').textContent = x; note.textContent = n; };
    if (!a || !b || b < a) { set(money(0), '-', '-', money(basic/30), money(0), money(0), T.bad); return; }
    var e = new Date(b.getTime() + 864e5);                       // the last working day counts
    var y = e.getUTCFullYear() - a.getUTCFullYear(), m = e.getUTCMonth() - a.getUTCMonth(), d = e.getUTCDate() - a.getUTCDate();
    if (d < 0) { m--; d += new Date(Date.UTC(e.getUTCFullYear(), e.getUTCMonth(), 0)).getUTCDate(); }
    if (m < 0) { y--; m += 12; }
    var yrs = Math.max(y + m/12 + d/365 - unpaid/365, 0), daily = basic/30;
    if (yrs < 1) { set(money(0), T.svc(y, m, d), yrs.toFixed(2), money(daily), money(0), money(0), T.none); return; }
    var first = Math.min(yrs, 5) * 21 * daily, after = Math.max(yrs - 5, 0) * 30 * daily, total = first + after, cap = 24 * basic, msg = T.base;
    if (total > cap) { total = cap; msg = T.cap + ' ' + T.base; }
    set(money(total), T.svc(y, m, d), yrs.toFixed(2), money(daily), money(first), money(after), msg);
  }
  ['g-basic','g-start','g-end','g-unpaid'].forEach(function(i){ var el = $(i); el.addEventListener('input', run); el.addEventListener('change', run); });
  run();
})();"""


def gr_calc(lang):
    en = lang == "en"
    L = (lambda e, a: e if en else a)
    return f"""    <div class="calc reveal" id="calc">
      <div class="calc-fields">
        <label class="wide">{L("Basic monthly salary (AED)", "الراتب الأساسي الشهري (درهم)")}<input id="g-basic" type="number" min="0" step="100" value="10000" inputmode="decimal" /><span class="hint">{L("Basic salary only, without housing, transport or other allowances", "الراتب الأساسي فقط، دون بدل السكن أو المواصلات أو أي بدلات أخرى")}</span></label>
        <label>{L("First working day", "أول يوم عمل")}<input id="g-start" type="date" value="2021-01-01" /></label>
        <label>{L("Last working day", "آخر يوم عمل")}<input id="g-end" type="date" value="2026-12-31" /></label>
        <label class="wide">{L("Days of unpaid absence", "أيام الغياب دون أجر")}<input id="g-unpaid" type="number" min="0" step="1" value="0" inputmode="numeric" /><span class="hint">{L("Unpaid leave and unpaid absence don't count as service", "الإجازات والغياب دون أجر لا تُحسب من مدة الخدمة")}</span></label>
      </div>
      <div class="calc-out" aria-live="polite">
        <span class="lbl">{L("Estimated gratuity", "مكافأة نهاية الخدمة التقديرية")}</span>
        <span class="big" id="o-total">{L("AED 45,000.00", "45,000.00 درهم")}</span>
        <div class="row"><span>{L("Service", "مدة الخدمة")}</span><b id="o-service">{L("6 years, 0 months, 0 days", "6 سنة، 0 شهر، 0 يوم")}</b></div>
        <div class="row"><span>{L("Years counted", "السنوات المحتسبة")}</span><b id="o-years">6.00</b></div>
        <div class="row"><span>{L("Daily basic wage (÷&nbsp;30)", "الأجر الأساسي اليومي (÷&nbsp;30)")}</span><b id="o-daily">{L("AED 333.33", "333.33 درهم")}</b></div>
        <div class="row"><span>{L("First 5 years (21 days a year)", "أول 5 سنوات (21 يومًا عن كل سنة)")}</span><b id="o-first">{L("AED 35,000.00", "35,000.00 درهم")}</b></div>
        <div class="row"><span>{L("After 5 years (30 days a year)", "بعد 5 سنوات (30 يومًا عن كل سنة)")}</span><b id="o-after">{L("AED 10,000.00", "10,000.00 درهم")}</b></div>
        <p class="note" id="o-note">{L("For full-time private-sector employees. The employer may deduct amounts the employee owes.", "لموظفي القطاع الخاص بدوام كامل. يجوز لصاحب العمل خصم أي مبالغ مستحقة له على الموظف.")}</p>
      </div>
    </div>"""


GR_PRICE = [("Up to 10 employees", "Free, no time limit"), ("25 employees", "$30"), ("50 employees", "$80"), ("100 employees", "$180")]
GR_PRICE_AR = [("حتى 10 موظفين", "مجانًا، دون حد زمني"), ("25 موظفًا", "$30"), ("50 موظفًا", "$80"), ("100 موظف", "$180")]

PAGES += [
    dict(lang="en", slug="gratuity-calculator-uae", tag="Free calculator (UAE)", date="2026-12-20",
         order=["ref", "law", "rules", "fd", "price"], css=GR_CSS, js=GR_JS, calc=gr_calc("en"),
         title="UAE Gratuity Calculator 2027: End of Service Benefits | FlexDays",
         name="UAE gratuity calculator: end of service benefits",
         desc="Free UAE gratuity calculator under Article 51 of the Labour Law: 21 days of basic salary a year for the first 5 years, then 30 days. For Dubai and every emirate.",
         crumb="UAE gratuity calculator",
         h1="UAE gratuity calculator: end of service benefits",
         lede="Estimate the end of service gratuity for a full-time private-sector employee in Dubai or any emirate, from the basic salary and the first and last working day.",
         meta="Updated 20 December 2026. Rules checked against the UAE Government portal (u.ae) and Article 51 of Federal Decree-Law No. 33 of 2021. The daily wage is the basic salary ÷ 30, as in the Dubai Development Authority's official calculator. This is an estimate, not legal advice.",
         short="Under Article 51 of the UAE Labour Law, a full-time private-sector employee with at least <strong>1 year of continuous service</strong> gets <strong>21 days of basic salary for each of the first 5 years</strong> and <strong>30 days for each year after that</strong>, with part years paid pro rata. The total is capped at <strong>2 years' wage</strong>, and allowances such as housing and transport are left out. Example: a basic salary of AED 10,000 is a daily wage of AED 333.33 (÷ 30), so 6 years of service gives (5 × 21 + 30) × 333.33 = <strong>AED 45,000</strong>.",
         ref_tag="Quick reference", ref_h2="Gratuity by years of service",
         ref_intro="Gratuity for full years of continuous service, in days and months of basic salary, and in dirhams for a basic salary of AED 10,000.",
         ref_cols=["Years of service", "Gratuity in days of basic salary", "In months of basic salary", "On AED 10,000 basic"], ref_rows=gr_rows("en"), ref_good=3,
         ref_foot="Days = 21 × years up to 5, plus 30 × each year after 5, capped at 720 days (24 months). Amount = days × basic salary ÷ 30.",
         law_tag="The law", law_h2="UAE gratuity rules at a glance", law_cols=["Rule", "What the law says"],
         law=[("Who qualifies", "Full-time workers with at least 1 year of continuous service. Under 1 year, no gratuity is due."),
              ("First 5 years", "21 days of basic salary for each year of service."),
              ("After 5 years", "30 days of basic salary for each year after the first 5."),
              ("Part of a year", "Paid in proportion to the time served, once 1 year of continuous service is completed."),
              ("Unpaid absence", "Days of absence without pay are not counted as service."),
              ("Salary used", "The last basic salary. Allowances such as housing, transport, utilities and furniture are not included."),
              ("Maximum", "The total gratuity can't exceed 2 years' wage."),
              ("Payment", "Within 14 days of the end of the contract, together with all outstanding wages and entitlements."),
              ("Deductions", "The employer may deduct amounts the worker owes from the gratuity.")],
         law_foot="Source: UAE Government portal, End of service benefits for workers in the private sector, under Article 51 of Federal Decree-Law No. 33 of 2021.",
         rules_tag="Who it covers", rules_h2="Who this calculator is for",
         rules=["<strong>Expatriate employees in the private sector.</strong> The calculator follows Article 51 for full-time contracts, in the mainland and in free zones that apply the federal Labour Law.",
                "<strong>Resignation or termination.</strong> The rules on the UAE Government portal apply the same formula whether the employee resigns or the employer ends the contract. The reductions for resignation came from the previous Labour Law of 1980.",
                "<strong>UAE nationals.</strong> End of service benefits for Emiratis in the private sector follow the pensions and social security legislation instead.",
                "<strong>Part-time and other work models.</strong> Article 30 of Cabinet Resolution No. 1 of 2022 scales the full-time gratuity by the contract's yearly working hours divided by full-time yearly hours. No gratuity is due for temporary work of less than 1 year.",
                "<strong>Employees in the Savings Scheme.</strong> Under the voluntary alternative system (Cabinet Resolution No. 96 of 2023), the employer pays 5.83% of the monthly basic salary into an approved fund in the first 5 years and 8.33% after, instead of the traditional gratuity. Gratuity earned before enrolment is still settled under the law.",
                "<strong>DIFC and ADGM.</strong> These financial free zones have their own employment laws and end of service rules, so this calculator doesn't cover them."],
         fd_tag="In FlexDays", fd_h2="Keep the records a gratuity depends on",
         fd=["<strong>Hire dates in one place.</strong> Each employee's hire date is kept on their profile, so the start of service is never a guess.",
             "<strong>Unpaid leave on record.</strong> Create an Unpaid leave type, so every unpaid day is requested, approved and recorded before you work out service.",
             "<strong>Annual leave balances at exit.</strong> Balances update with every approved request, so the remaining annual leave is ready when someone leaves.",
             "<strong>Attendance and timesheets.</strong> Arrivals are recorded on each employee's phone with Face ID or fingerprint, next to approved leave and UAE public holidays.",
             "<strong>Export for the final settlement.</strong> Export leave, attendance and timesheets to Excel or CSV. FlexDays doesn't calculate gratuity or run payroll or WPS."],
         price_tag="Pricing", price_h2="What FlexDays costs a UAE company",
         price_foot="Only employees beyond 10 are charged, at $2 each per month, charged in US dollars. Every company gets its first 30 days free at any size, with no setup fees and an optional free 15-minute setup call in English or Arabic.",
         price_rows=GR_PRICE, price_cols=["Team size", "FlexDays per month"], start="Start free", sources=GR_SRC,
         faq=[("How is gratuity calculated in the UAE?", "Divide the basic monthly salary by 30 to get the daily wage. Multiply it by 21 for each of the first 5 years of service and by 30 for each year after, with part years paid pro rata. The total can't exceed 2 years' wage. For a basic salary of AED 10,000 and 6 years of service, that is (105 + 30) × 333.33 = AED 45,000."),
              ("How much gratuity do I get for 4 years in the UAE?", "84 days of basic salary: 21 days for each of the 4 years. That is 2.8 months of basic salary, or AED 28,000 on a basic salary of AED 10,000. After 5 years it is 105 days, or 3.5 months of basic salary."),
              ("Do I get gratuity if I resign in the UAE?", "Yes, once you have completed 1 year of continuous service. The rules on the UAE Government portal apply the same formula whether the employee resigns or the employer ends the contract. The reductions for resignation were part of the old Labour Law of 1980."),
              ("Is gratuity calculated on basic or total salary?", "On the last basic salary. Allowances such as housing, transport, utilities and furniture are not included."),
              ("Do I get gratuity if I worked less than 1 year?", "No. Gratuity is due only after at least 1 year of continuous service. Once you pass 1 year, part years are paid in proportion to the time served."),
              ("Is there a maximum gratuity in the UAE?", "Yes. The total gratuity can't exceed 2 years' wage. At 21 days a year for the first 5 years and 30 days after, the cap of 24 months of basic salary is reached after about 25.5 years of service."),
              ("When must the employer pay gratuity?", "Within 14 days of the end of the contract, together with all outstanding wages and entitlements. The employer may deduct amounts the employee owes."),
              ("Do UAE nationals get gratuity?", "End of service benefits for Emiratis in the private sector follow the pensions and social security legislation, not the Labour Law gratuity formula."),
              ("Does FlexDays calculate gratuity?", "No. FlexDays runs leave, attendance, timesheets and time tracking, and keeps hire dates and unpaid leave on record, which a gratuity calculation depends on. Use this calculator for the estimate and export the records to Excel or CSV for the final settlement. FlexDays is free for your first 10 employees.")],
         related=[("/hr-software-uae", "HR software for the UAE"), ("/blog/uae-public-holidays-2027", "UAE public holidays 2027"), ("/leave-management-software", "Leave management software"), ("/attendance-tracking-software", "Attendance tracking software"), ("/hr-software-mena", "HR software for the Middle East")]),
    dict(lang="ar", slug="gratuity-calculator-uae", tag="حاسبة مجانية (الإمارات)", date="2026-12-20",
         order=["ref", "law", "rules", "fd", "price"], css=GR_CSS, js=GR_JS, calc=gr_calc("ar"),
         title="حاسبة مكافأة نهاية الخدمة في الإمارات 2027 | FlexDays",
         name="حاسبة مكافأة نهاية الخدمة في الإمارات",
         desc="حاسبة مجانية لمكافأة نهاية الخدمة في الإمارات حسب المادة 51 من قانون العمل: أجر 21 يومًا عن كل سنة من أول 5 سنوات، ثم 30 يومًا. لدبي وكل الإمارات.",
         crumb="حاسبة مكافأة نهاية الخدمة في الإمارات",
         h1="حاسبة مكافأة نهاية الخدمة في الإمارات",
         lede="احسب مكافأة نهاية الخدمة التقديرية لموظف بدوام كامل في القطاع الخاص في دبي أو أي إمارة، من الراتب الأساسي وتاريخ أول وآخر يوم عمل.",
         meta="آخر تحديث 20 ديسمبر 2026. راجعنا القواعد على البوابة الرسمية لحكومة الإمارات (u.ae) والمادة 51 من المرسوم بقانون اتحادي رقم 33 لسنة 2021. الأجر اليومي هو الراتب الأساسي ÷ 30، كما في الحاسبة الرسمية لسلطة دبي للتطوير. النتيجة تقديرية، وليست استشارة قانونية.",
         short="وفق المادة 51 من قانون العمل الإماراتي، يستحق موظف القطاع الخاص بدوام كامل الذي أكمل <strong>سنة خدمة متصلة على الأقل</strong> أجر <strong>21 يومًا من الراتب الأساسي عن كل سنة من أول 5 سنوات</strong>، وأجر <strong>30 يومًا عن كل سنة بعدها</strong>، ويُحسب جزء السنة بنسبة المدة. ولا تزيد المكافأة على <strong>أجر سنتين</strong>، ولا تدخل فيها البدلات مثل السكن والمواصلات. مثال: الراتب الأساسي 10,000 درهم يعني أجرًا يوميًا قدره 333.33 درهم (÷ 30)، فتكون مكافأة 6 سنوات خدمة <span dir='ltr'>(5 × 21 + 30) × 333.33</span> = <strong>45,000 درهم</strong>.",
         ref_tag="مرجع سريع", ref_h2="مكافأة نهاية الخدمة حسب سنوات الخدمة",
         ref_intro="المكافأة عن سنوات خدمة متصلة كاملة، بالأيام والأشهر من الراتب الأساسي، وبالدرهم لراتب أساسي قدره 10,000 درهم.",
         ref_cols=["سنوات الخدمة", "المكافأة بأيام الراتب الأساسي", "بأشهر الراتب الأساسي", "على راتب أساسي 10,000 درهم"], ref_rows=gr_rows("ar"), ref_good=3,
         ref_foot="الأيام = 21 × عدد السنوات حتى 5، مضافًا إليها 30 عن كل سنة بعد الخامسة، بحد أقصى 720 يومًا (24 شهرًا). المبلغ = الأيام × الراتب الأساسي ÷ 30.",
         law_tag="القانون", law_h2="قواعد مكافأة نهاية الخدمة في الإمارات في لمحة", law_cols=["الحكم", "ما ينص عليه القانون"],
         law=[("من يستحقها", "العامل بدوام كامل الذي أكمل سنة خدمة متصلة على الأقل. ولا تُستحق مكافأة قبل إكمال السنة."),
              ("أول 5 سنوات", "أجر 21 يومًا من الراتب الأساسي عن كل سنة خدمة."),
              ("بعد 5 سنوات", "أجر 30 يومًا من الراتب الأساسي عن كل سنة بعد السنوات الخمس الأولى."),
              ("جزء السنة", "يُستحق بنسبة المدة التي قضاها العامل، بشرط إكمال سنة خدمة متصلة."),
              ("الغياب دون أجر", "لا تُحسب أيام الغياب عن العمل دون أجر من مدة الخدمة."),
              ("الأجر المعتمد", "آخر راتب أساسي. ولا تدخل البدلات مثل السكن والمواصلات والمرافق والأثاث."),
              ("الحد الأقصى", "لا يزيد مجموع المكافأة على أجر سنتين."),
              ("موعد الدفع", "خلال 14 يومًا من انتهاء العقد، مع كل الأجور والمستحقات الأخرى."),
              ("الخصم", "يجوز لصاحب العمل أن يخصم من المكافأة أي مبالغ مستحقة له على العامل.")],
         law_foot="المصدر: البوابة الرسمية لحكومة الإمارات، مكافأة نهاية الخدمة للعاملين في القطاع الخاص، وفق المادة 51 من المرسوم بقانون اتحادي رقم 33 لسنة 2021.",
         rules_tag="لمن الحاسبة", rules_h2="لمن تصلح هذه الحاسبة",
         rules=["<strong>الموظفون الوافدون في القطاع الخاص.</strong> تتبع الحاسبة المادة 51 لعقود الدوام الكامل، في البر الرئيسي وفي المناطق الحرة التي تطبّق قانون العمل الاتحادي.",
                "<strong>الاستقالة أو إنهاء العقد.</strong> تطبّق القواعد المنشورة على البوابة الرسمية المعادلة نفسها سواء استقال الموظف أو أنهى صاحب العمل العقد. أما تخفيض المكافأة عند الاستقالة فكان في قانون العمل السابق لسنة 1980.",
                "<strong>المواطنون الإماراتيون.</strong> تخضع مستحقات نهاية الخدمة للمواطنين في القطاع الخاص لتشريعات المعاشات والتأمينات الاجتماعية.",
                "<strong>الدوام الجزئي وأنماط العمل الأخرى.</strong> تحسب المادة 30 من قرار مجلس الوزراء رقم 1 لسنة 2022 المكافأة بنسبة ساعات العمل السنوية في العقد إلى ساعات الدوام الكامل السنوية، مضروبة في مكافأة الدوام الكامل. ولا تُستحق مكافأة للعمل المؤقت إذا قلّت مدته عن سنة.",
                "<strong>المشتركون في نظام الادخار.</strong> في النظام البديل الاختياري (قرار مجلس الوزراء رقم 96 لسنة 2023) يدفع صاحب العمل 5.83% من الراتب الأساسي الشهري إلى صندوق معتمد في أول 5 سنوات، و8.33% بعدها، بدل المكافأة التقليدية. وتُسوّى المكافأة المستحقة قبل الاشتراك وفق القانون.",
                "<strong>مركز دبي المالي العالمي وسوق أبوظبي العالمي.</strong> لهاتين المنطقتين الحرتين الماليتين قوانين عمل وقواعد نهاية خدمة خاصة، فلا تغطيهما هذه الحاسبة."],
         fd_tag="في FlexDays", fd_h2="احفظ السجلات التي تعتمد عليها المكافأة",
         fd=["<strong>تواريخ التعيين في مكان واحد.</strong> يُحفظ تاريخ تعيين كل موظف في ملفه، فلا يكون بدء الخدمة تخمينًا.",
             "<strong>الإجازات دون أجر مسجّلة.</strong> أنشئ نوع إجازة «دون أجر»، فيُطلب كل يوم دون أجر ويُعتمد ويُسجَّل قبل أن تحسب مدة الخدمة.",
             "<strong>رصيد الإجازة السنوية عند المغادرة.</strong> تتحدث الأرصدة مع كل طلب معتمد، فيكون رصيد الإجازة المتبقي جاهزًا عند انتهاء الخدمة.",
             "<strong>الحضور والجداول الزمنية.</strong> يُسجَّل الوصول من هاتف كل موظف ببصمة الوجه أو الإصبع، إلى جانب الإجازات المعتمدة والعطلات الرسمية في الإمارات.",
             "<strong>تصدير للتسوية النهائية.</strong> صدّر الإجازات والحضور والجداول الزمنية إلى Excel أو CSV. ولا يحسب FlexDays مكافأة نهاية الخدمة ولا يدير الرواتب أو نظام حماية الأجور."],
         price_tag="الأسعار", price_h2="تكلفة FlexDays على شركة في الإمارات",
         price_foot="لا تدفع إلا عن الموظفين بعد العشرة الأوائل، بسعر $2 لكل موظف شهريًا، ويُحصَّل بالدولار الأمريكي. كل شركة تحصل على أول 30 يومًا مجانًا مهما كان حجمها، دون رسوم إعداد، مع مكالمة إعداد مجانية اختيارية مدتها 15 دقيقة بالعربية أو الإنجليزية.",
         price_rows=GR_PRICE_AR, price_cols=["حجم الفريق", "FlexDays شهريًا"], start="ابدأ مجانًا", sources=GR_SRC_AR,
         faq=[("كيف تُحسب مكافأة نهاية الخدمة في الإمارات؟", "اقسم الراتب الأساسي الشهري على 30 لتحصل على الأجر اليومي، ثم اضربه في 21 عن كل سنة من أول 5 سنوات، وفي 30 عن كل سنة بعدها، ويُحسب جزء السنة بنسبة المدة. ولا يزيد المجموع على أجر سنتين. لراتب أساسي 10,000 درهم و6 سنوات خدمة: <span dir='ltr'>(105 + 30) × 333.33</span> = 45,000 درهم."),
              ("كم مكافأة نهاية الخدمة عن 4 سنوات في الإمارات؟", "أجر 84 يومًا من الراتب الأساسي: 21 يومًا عن كل سنة من السنوات الأربع، أي 2.8 شهر من الراتب الأساسي، أو 28,000 درهم لراتب أساسي 10,000 درهم. وبعد 5 سنوات تصبح 105 أيام، أي 3.5 شهر من الراتب الأساسي."),
              ("هل أستحق مكافأة نهاية الخدمة إذا استقلت؟", "نعم، بعد إكمال سنة خدمة متصلة. تطبّق القواعد المنشورة على البوابة الرسمية لحكومة الإمارات المعادلة نفسها سواء استقال الموظف أو أنهى صاحب العمل العقد. أما تخفيض المكافأة عند الاستقالة فكان في قانون العمل القديم لسنة 1980."),
              ("هل تُحسب المكافأة على الراتب الأساسي أم الإجمالي؟", "على آخر راتب أساسي. ولا تدخل البدلات مثل السكن والمواصلات والمرافق والأثاث."),
              ("هل أستحق مكافأة إذا عملت أقل من سنة؟", "لا. تُستحق المكافأة بعد سنة خدمة متصلة على الأقل. وبعد إكمال السنة يُحسب جزء السنة بنسبة المدة التي قضيتها."),
              ("هل لمكافأة نهاية الخدمة حد أقصى في الإمارات؟", "نعم. لا يزيد مجموع المكافأة على أجر سنتين. وبمعدل 21 يومًا عن كل سنة من أول 5 سنوات و30 يومًا بعدها، يُبلغ الحد الأقصى (24 شهرًا من الراتب الأساسي) بعد نحو 25.5 سنة خدمة."),
              ("متى يجب أن يدفع صاحب العمل المكافأة؟", "خلال 14 يومًا من انتهاء العقد، مع كل الأجور والمستحقات الأخرى. ويجوز لصاحب العمل خصم أي مبالغ مستحقة له على الموظف."),
              ("هل يستحق المواطنون الإماراتيون مكافأة نهاية الخدمة؟", "تخضع مستحقات نهاية الخدمة للمواطنين في القطاع الخاص لتشريعات المعاشات والتأمينات الاجتماعية، لا لمعادلة المكافأة في قانون العمل."),
              ("هل يحسب FlexDays مكافأة نهاية الخدمة؟", "لا. يدير FlexDays الإجازات والحضور والجداول الزمنية وتتبّع الوقت، ويحفظ تواريخ التعيين والإجازات دون أجر، وهي ما يعتمد عليه حساب المكافأة. استخدم هذه الحاسبة للتقدير، وصدّر السجلات إلى Excel أو CSV للتسوية النهائية. FlexDays مجاني لأول 10 موظفين.")],
         related=[("/ar/hr-software-uae", "نظام موارد بشرية في الإمارات"), ("/ar/blog/uae-public-holidays-2027", "العطلات الرسمية في الإمارات 2027"), ("/ar/leave-management-software", "برنامج إدارة الإجازات"), ("/ar/attendance-tracking-software", "نظام الحضور والانصراف"), ("/ar/hr-software-mena", "برامج الموارد البشرية للشرق الأوسط")]),
]


def ul(items):
    return "<ul>\n" + "\n".join(f"        <li>{i}</li>" for i in items) + "</ul>"


def table_html(cols, rows, good_col=None):
    g = ' class="cmp-good"'
    th = "".join(f"<th{g if i == good_col else ''}>{c}</th>" for i, c in enumerate(cols))
    trs = "\n".join("          <tr>" + "".join(f"<td{g if i == good_col else ''}>{c}</td>" for i, c in enumerate(r)) + "</tr>" for r in rows)
    return f'''    <div class="cmp-wrap reveal">
      <table class="cmp-table">
        <thead><tr>{th}</tr></thead>
        <tbody>
{trs}
        </tbody>
      </table>
    </div>
'''


def body(p):
    """Hero (with an optional calculator), then the content sections in p["order"] (alternating backgrounds), then the FAQ."""
    en = p["lang"] == "en"
    sources = "".join(f"<li>{ext(u, t)}</li>" for u, t in p["sources"])
    faq = "\n".join(f'      <details{" open" if i == 0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(p["faq"]))
    related = "".join(f'<a href="{h}">{t}</a>' for h, t in p["related"])
    faq_label, faq_h2 = ("FAQ", "Questions, answered.") if en else ("الأسئلة الشائعة", "أسئلة وإجابات.")
    short_h = "Short answer" if en else "الإجابة المختصرة"
    head = lambda tag, h2: f'    <div class="reveal"><span class="tag tag-blue">{tag}</span><h2 class="section-title">{h2}</h2></div>\n'
    parts = {
        "att": lambda: head(p["att_tag"], p["att_h2"]) + f'''    <div class="cp-verdict">
      <div class="is-us reveal"><h3>{p["att_us_h"]}</h3>{ul(p["att_us"])}</div>
      <div class="reveal"><h3>{p["att_other_h"]}</h3>{ul(p["att_other"])}</div>
    </div>
    <p class="cp-foot"><a href="{p["att_link"][0]}">{p["att_link"][1]}</a></p>
''',
        "rules": lambda: head(p["rules_tag"], p["rules_h2"]) + f'''    <div class="cp-verdict">
      <div class="reveal" style="grid-column:1/-1">{ul(p["rules"])}</div>
    </div>
''',
        "ref": lambda: head(p["ref_tag"], p["ref_h2"]) + (f'    <p class="cp-intro reveal">{p["ref_intro"]}</p>\n' if p.get("ref_intro") else "")
                       + table_html(p["ref_cols"], p["ref_rows"], p.get("ref_good")) + f'    <p class="cp-foot">{p["ref_foot"]}</p>\n',
        "law": lambda: head(p["law_tag"], p["law_h2"]) + table_html(p["law_cols"], p["law"]) + f'    <p class="cp-foot">{p["law_foot"]}</p>\n',
        "fd": lambda: (head(p["fd_tag"], p["fd_h2"]) + f'''    <div class="cp-verdict">
      <div class="is-us reveal" style="grid-column:1/-1">{ul(p["fd"])}</div>
    </div>
''') if p.get("fd") else "",
        "price": lambda: head(p["price_tag"], p["price_h2"]) + table_html(p["price_cols"], p["price_rows"], 1) + f'''    <p class="cp-foot">{p["price_foot"]}</p>
    <p class="text-center" style="margin-top:24px"><a class="btn btn-primary" href="https://portal.flexdays.app/register">{p["start"]}</a></p>
    <ul class="cp-sources">{sources}</ul>
''',
    }
    built = [(k, parts[k]()) for k in p.get("order", ["att", "rules", "law", "fd", "price"])]
    built = [(k, v) for k, v in built if v]
    sections = "".join(f'<section class="cp-section{" alt" if i % 2 else ""}">\n  <div class="container">\n{v}  </div>\n</section>\n'
                       for i, (k, v) in enumerate(built))
    calc = f"{p['calc']}\n" if p.get("calc") else ""
    return f'''<!-- ── Hero ── -->
<section class="cp-hero">
  <div class="container">
    <span class="tag tag-blue">{p["tag"]}</span>
    <h1>{p["h1"]}</h1>
    <p class="cp-lede">{p["lede"]}</p>
    <p class="cp-meta">{p["meta"]}</p>
    <div class="cp-answer">
      <h2>{short_h}</h2>
      <p>{p["short"]}</p>
    </div>
{calc}  </div>
</section>
{sections}<!-- ── FAQ ── -->
<section class="lp-faq">
  <div class="container">
    <div class="text-center reveal"><span class="tag tag-blue">{faq_label}</span><h2 class="section-title mt-sm">{faq_h2}</h2></div>
    <div class="faqwrap" data-stagger>
{faq}
    </div>
    <div class="cp-related" style="justify-content:center">{related}</div>
  </div>
</section>

'''


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s).replace("&amp;", "&")


def build(p):
    ar = p["lang"] == "ar"
    tpl = (ROOT / ("ar/" if ar else "") / f"{TPL_SLUG}.html").read_text(encoding="utf-8")
    head = tpl[:tpl.index("<!-- ── Hero ── -->")]
    tail = tpl[tpl.index("<!-- ── Get started ── -->"):]
    keep = (f'href="{"/ar" if ar else ""}/{TPL_SLUG}">', "\x00SAUDI_LEAVE\x00")   # footer market link stays on the Saudi leave page
    tail = tail.replace(*keep)
    head, tail = head.replace(TPL_SLUG, p["slug"]), tail.replace(TPL_SLUG, p["slug"]).replace(keep[1], keep[0])
    url = f"{SITE}{'/ar' if ar else ''}/{p['slug']}"
    head = re.sub(r"<title>.*?</title>", f"<title>{p['title']}</title>", head, count=1)
    for prop in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
        head = re.sub(rf'<meta {prop} content="[^"]*" />', f'<meta {prop} content="{p["desc"]}" />', head, count=1)
    for prop in ('property="og:title"', 'name="twitter:title"'):
        head = re.sub(rf'<meta {prop} content="[^"]*" />', f'<meta {prop} content="{p["title"]}" />', head, count=1)
    day = p.get("date", TODAY)
    head = re.sub(r'<meta property="article:modified_time" content="[^"]*" />', f'<meta property="article:modified_time" content="{day}" />', head)

    def ld(m):
        d = json.loads(m.group(2))
        for it in d.get("@graph", [d]):
            t = it.get("@type")
            if t == "WebPage":
                it.update({"@id": f"{url}#webpage", "url": url, "name": strip_tags(p["name"]), "description": p["desc"], "datePublished": p.get("published", day), "dateModified": day})
            elif t == "BreadcrumbList":
                it["itemListElement"][-1].update({"name": p["crumb"], "item": url})
            elif t == "FAQPage":
                it["mainEntity"] = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}} for q, a in p["faq"]]
            if isinstance(it.get("breadcrumb"), dict):
                it["breadcrumb"]["itemListElement"][-1].update({"name": p["crumb"], "item": url})
        compact = "\n" not in m.group(2).strip()
        txt = json.dumps(d, ensure_ascii=False, separators=(",", ":")) if compact else json.dumps(d, ensure_ascii=False, indent=2)
        return m.group(1) + txt + m.group(3)

    head = re.sub(r'(<script type="application/ld\+json">\s*)(.*?)(\s*</script>)', ld, head, flags=re.S)
    if not p.get("has_ar", True):
        head = re.sub(rf'\n  <link rel="alternate" hreflang="ar" href="{SITE}/ar/{p["slug"]}" />', "", head)
        head, tail = head.replace(f'href="/ar/{p["slug"]}"', 'href="/ar/"'), tail.replace(f'href="/ar/{p["slug"]}"', 'href="/ar/"')
    if p.get("css"):
        assert head.count("</head>") == 1
        head = head.replace("</head>", p["css"] + "</head>", 1)
    if p.get("js"):
        tail = tail.replace("</body>", f"<script>\n{p['js']}\n</script>\n</body>", 1)
    out = head + body(p) + tail
    main = out[out.index("<main"):out.index("</main>")]
    assert "—" not in main, f"em dash in {p['slug']}"
    for m in re.finditer(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', out, re.S):
        json.loads(m.group(1))
    dest = ROOT / ("ar" if ar else "") / f"{p['slug']}.html"
    dest.write_text(out, encoding="utf-8")
    return dest


if __name__ == "__main__":
    for p in PAGES:
        print("wrote", build(p).relative_to(ROOT))
