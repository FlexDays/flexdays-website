#!/usr/bin/env python3
"""Builds the Attendance module pages:

  attendance-tracking-software.html     (EN: "attendance tracking software", "employee attendance app")
  ar/attendance-tracking-software.html  (AR: "نظام حضور وانصراف", "تطبيق حضور وانصراف")

The shell (head, CSS, nav, pricing, modules, get started, footer, scripts) comes from time-tracking-software.html and
ar/time-tracking-software.html, and the attendance visual from the homepage (its CSS lives in css/animations.css).
Product facts were checked against flexdays-service and flexdays-web on 19 December 2026.
Rules: no em dashes, professional tone, no founder story.
Run: python3 scripts/build-attendance-pages.py (then commit; the pre-commit hook updates sitemap.xml and llms-full.txt).
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.flexdays.app"
SLUG = "attendance-tracking-software"
TODAY = "2026-12-19"

# ────────────────────────────────────────────────────────────── content
EN = {
    "lang": "en", "tpl": "time-tracking-software.html", "home": "index.html", "prefix": "",
    "title": "Attendance Tracking Software with Phone Proof | FlexDays",
    "name": "Attendance Tracking Software with Phone Proof",
    "desc": "Employee attendance tracking app: staff tap Arrive on their phone, matched to your office and signed with Face ID or fingerprint. First 10 employees free.",
    "crumb": "Attendance tracking software",
    "tag": "Attendance tracking software", "live": "Live now",
    "h1": "Attendance, proven by", "h1_accent": "their own phone.",
    "lede": "Staff tap Arrive and Leave. FlexDays checks the office <br />and signs it with Face ID or fingerprint.",
    "cta": "Get started free", "cta2": "See how it works",
    "proof": ["Phone and biometric proof", "Office location matching", "Fake GPS flagged", "No hardware to buy"],
    "strip": "FlexDays modules",
    "intro_tag": "Employee attendance tracking",
    "intro_h2": "Know who is in, without a fingerprint machine",
    "intro": [
        "Most companies track attendance with a paper sign-in sheet, a fingerprint machine on the wall, or a clock-in app anyone can tap for a colleague. Paper gets filled in at the end of the week, machines have to be bought, wired and repaired at every branch, and simple apps can't tell you whether the person who tapped is the person on the record.",
        "FlexDays Attendance uses the phone your staff already carry. Each arrival is matched to your office locations and signed with the employee's own registered phone after a Face ID or fingerprint check. HR gets one daily view of who came, when and where, next to approved leave, public holidays and each person's work schedule.",
        "It works for a team of 5 or 500, in any country, on iOS, Android and the web, and it is included in every plan. Your first 10 employees are free, then a flat <strong>$2 per employee / month</strong> for each one after.",
    ],
    "att_badge_live": "Now live", "att_badge_new": "Included in every plan",
    "att_h2": "One tap to arrive.", "att_h2_hl": "The proof is built in.",
    "att_lede": "Employees tap Arrive and Leave in the app. FlexDays matches each one to your office pins and signs it with their registered phone and Face ID or fingerprint. Buddy punching stops, and nobody is ever locked out.",
    "att_feats": [
        ("i-fingerprint", "Phone + biometric proof", "One registered phone per employee. A new phone waits for HR approval."),
        ("i-pin", "Office pins with a radius", "Each arrival matches any of your locations, or shows as Outside."),
        ("i-shield", "Fake GPS gets flagged", "Spoofed locations and unproven records land in HR's review list."),
        ("i-clock", "Late, early and missing", "One daily view of who came, when and where, with late arrivals and early leavers."),
        ("i-lock", "Exact position never saved", "Only the matched location is stored. Off until Admin or HR turns it on."),
        ("i-chart", "Reports, ready to export", "Daily, summary, location headcount and verification audit, in Excel or CSV."),
    ],
    "att_btn": "Start free today", "att_note": "Included in every plan, the free plan too.",
    "feat_tag": "What's inside", "feat_h2": "Attendance HR can rely on,<br />with no hardware.",
    "feat_sub": "Strict about proof, relaxed about phone trouble: every record is saved, and anything unproven is flagged instead of blocked.",
    "flagship": [
        ("i-smartphone", "bg-blue", "A phone that proves it", "Each employee's first phone is registered on their first arrival. After that, every record is signed by a key inside that phone, unlocked only by their Face ID or fingerprint. A new phone, a reinstall or a new fingerprint waits for HR to approve it, and HR can exempt anyone whose phone has no biometrics."),
        ("i-pin", "bg-green", "Every office on the map", "Drop a pin with a radius for each company location. An arrival matches any of your locations, shows as at another location, or as outside, so head office, branches and field teams all live in one daily view."),
    ],
    "feats": [
        ("i-shield", "bg-red", "Fake GPS flagged", "Spoofed locations are caught and sent to HR's review list."),
        ("i-alert", "bg-amber", "Nothing is blocked", "Unproven records are still saved and flagged, so no one loses a day to a phone problem."),
        ("i-clock", "bg-teal", "Late, early, missing", "Late arrivals, early leavers and missing departures, checked against each work schedule."),
        ("i-timer", "bg-purple", "Grace period", "Choose how many minutes after the start time still count as on time, from 0 to 120."),
        ("i-calendar", "bg-blue", "Leave and holidays aware", "Approved leave, public holidays and days off show as such, never as absent."),
        ("i-edit", "bg-pink", "HR corrections", "Add a forgotten arrival, fix a record, or void one with a reason. HR changes are flagged."),
        ("i-lock", "bg-green", "Private by design", "Only the matched location is stored. Face and fingerprint data never leave the phone."),
        ("i-chart", "bg-amber", "Reports and export", "Daily, summary, location headcount and verification audit, in Excel or CSV."),
    ],
    "fit_tag": "Where it fits", "fit_h2": "Built for how your teams<br />actually work.",
    "fit_sub": "One attendance setup for every branch and every country you hire in.",
    "fits": [
        ("i-fingerprint", "bg-blue", "Replacing a fingerprint machine", "No device to buy, wire or repair at each branch. Staff use the phone they already carry, and HR sees every branch in one place."),
        ("i-clock", "bg-teal", "Hourly and shift teams", "Stop buddy punching, see who is late without walking the floor, and send hours straight to timesheets for payroll."),
        ("i-shield", "bg-purple", "Daily working time records", "A dated record of every arrival and departure for each employee, ready to export whenever you are asked for it."),
        ("i-globe", "bg-green", "Many branches, many countries", "Pins for every location, public holidays by country, and the whole app in English or Arabic."),
    ],
    "fit_links_label": "Guides by market:",
    "fit_links": [("/hr-software-uae", "UAE"), ("/attendance-system-egypt", "Egypt"), ("/leave-management-software-saudi-arabia", "Saudi Arabia"), ("/hr-software-europe", "Europe"), ("/germany-working-time-recording", "Germany"), ("/spain-working-time-register", "Spain")],
    "cmp_tag": "Before and after", "cmp_h2": "Paper sheets and fingerprint machines vs. FlexDays",
    "cmp_intro": "Sign-in sheets, wall-mounted machines and basic clock-in apps each leave a gap someone has to close by hand. Here's what changes.",
    "cmp_cols": ["Paper or a machine", "FlexDays"],
    "cmp_rows": [
        ("Proof the right person arrived", "A signature, or a machine at one door", "Their own phone plus Face ID or fingerprint"),
        ("Buddy punching", "Easy on paper, possible on simple apps", "Flagged when another phone is used"),
        ("Hardware", "A machine per entrance, plus repairs", "None, the phone they already carry"),
        ("Several branches", "One machine and one export per branch", "Every location in one daily view"),
        ("Field and remote staff", "Can't reach the machine", "Matched to any pin, or shown as outside"),
        ("Leave and holidays", "Checked by hand", "Shown automatically"),
        ("Reports", "Exports merged in Excel", "Filtered views, exported in one click"),
    ],
    "faq_tag": "FAQ", "faq_h2": "Questions, answered.",
    "faq": [
        ("What is attendance tracking software?", "Attendance tracking software records when each employee arrives and leaves, and where. FlexDays does it from the employee's phone: each arrival is matched to your office locations and signed with their registered phone after a Face ID or fingerprint check, and HR sees late arrivals, early leavers and missing records in one daily view."),
        ("How does FlexDays stop buddy punching?", "Every record is signed by a key inside the employee's own registered phone, which only their Face ID or fingerprint can unlock. A record made from someone else's phone, from outside every office or with fake GPS is still saved but flagged for HR to review, so nobody can quietly clock in for a colleague."),
        ("Does FlexDays store employees' location or fingerprints?", "No. Only the matched location is stored, such as Head office or Outside, never the exact position. Face and fingerprint checks happen on the phone itself; FlexDays never receives, stores or sees biometric data, only the signature the phone makes. Attendance stays off until an Admin or HR turns it on."),
        ("Do we need to buy a fingerprint machine or tablet?", "No. Employees use the FlexDays app on the phone they already have, on iOS or Android. There is nothing to install at the door, and adding a branch is as simple as dropping a pin on the map."),
        ("What if an employee's phone has no Face ID or fingerprint?", "HR can exempt that employee from the phone check on their employee page. Their arrivals are still matched to your locations and appear in the daily view."),
        ("Can staff record attendance away from the office?", "Yes. Nothing is ever blocked. An arrival is matched to any of your locations, shown as at another location, or shown as outside, so HR can see field visits and remote days without anyone being locked out."),
        ("Does attendance work with timesheets and the time clock?", "Yes. When a team uses clock in and out in the <a href=\"/time-tracking-software\">time tracker</a>, each clock-in also records an arrival, and worked hours flow into the <a href=\"/timesheet-software\">timesheet</a> next to approved leave and public holidays."),
        ("Is attendance included in the free plan?", "Yes. Attendance is included in every plan, the free plan too. FlexDays is free for your first 10 employees with no time limit, then $2 per employee per month only for employees beyond 10."),
    ],
    "mod": {"leave": ("/leave-management-software", "Leave"), "ts": ("/timesheet-software", "Timesheets"), "tt": ("/time-tracking-software", "Time tracker"), "ann": ("/announcements-and-events", "Announcements &amp; events"), "att": ("/attendance-tracking-software", "Attendance")},
    "mod_card": ("Attendance", "Phone and Face ID or fingerprint proof, matched to your office locations.", "Explore attendance", "→"),
    "here": "You are here",
    "wl": [("Start your first timer today.", "Know who's in, starting today."),
           ("Create your company, choose how your team tracks time, and invite everyone.", "Create your company, drop a pin on each office, turn on attendance and invite everyone.")],
}

AR = {
    "lang": "ar", "tpl": "ar/time-tracking-software.html", "home": "ar/index.html", "prefix": "/ar",
    "title": "نظام حضور وانصراف للموظفين بإثبات من الهاتف | FlexDays",
    "name": "نظام حضور وانصراف للموظفين بإثبات من الهاتف",
    "desc": "تطبيق حضور وانصراف للموظفين: يضغط الموظف «وصول» من هاتفه، فيُطابَق مع موقع المكتب ويُوقَّع ببصمة الوجه أو الإصبع. أول 10 موظفين مجانًا.",
    "crumb": "نظام الحضور والانصراف",
    "tag": "نظام الحضور والانصراف", "live": "متاح الآن",
    "h1": "حضور وانصراف، مُثبَت", "h1_accent": "بهاتف الموظف نفسه.",
    "lede": "يضغط الموظف «وصول» و«مغادرة». يتحقق FlexDays من موقع المكتب <br />ويوقّع التسجيل ببصمة الوجه أو الإصبع.",
    "cta": "ابدأ مجانًا", "cta2": "شاهد طريقة العمل",
    "proof": ["إثبات بالهاتف والبصمة", "مطابقة موقع المكتب", "كشف المواقع المزيفة", "بلا أجهزة بصمة"],
    "strip": "وحدات FlexDays",
    "intro_tag": "تتبّع حضور الموظفين",
    "intro_h2": "اعرف من حضر، دون جهاز بصمة على الحائط",
    "intro": [
        "تسجّل أغلب الشركات الحضور بكشف توقيع ورقي، أو بجهاز بصمة على الحائط، أو بتطبيق يستطيع أي موظف أن يسجّل منه نيابةً عن زميله. الورق يُملأ في آخر الأسبوع، وأجهزة البصمة تحتاج إلى شراء وتركيب وصيانة في كل فرع، والتطبيقات البسيطة لا تخبرك إن كان من ضغط هو صاحب السجل فعلًا.",
        "يعتمد الحضور في FlexDays على الهاتف الذي يحمله موظفوك أصلًا. يُطابَق كل وصول مع مواقع مكاتبك، ويُوقَّع بهاتف الموظف المسجّل بعد التحقق ببصمة الوجه أو الإصبع. ويحصل فريق الموارد البشرية على عرض يومي واحد لمن حضر ومتى وأين، بجانب الإجازات المعتمدة والعطلات الرسمية وجدول عمل كل موظف.",
        "يناسب الفرق من 5 أشخاص إلى 500، في أي دولة، على iOS وAndroid والويب، ومتاح في كل الباقات. أول 10 موظفين مجانًا، ثم <strong>$2 لكل موظف شهريًا</strong> لكل موظف بعدهم.",
    ],
    "att_badge_live": "متاحة الآن", "att_badge_new": "في كل الباقات",
    "att_h2": "لمسة واحدة للوصول.", "att_h2_hl": "والإثبات مدمج فيها.",
    "att_lede": "يضغط الموظفون «وصول» و«مغادرة» في التطبيق. يطابق FlexDays كل تسجيل مع مواقع مكاتبك على الخريطة، ويوقّعه بهاتف الموظف المسجّل وبصمة الوجه أو الإصبع. ينتهي التسجيل نيابةً عن الزملاء، ولا يُمنع أحد من التسجيل أبدًا.",
    "att_feats": [
        ("i-fingerprint", "إثبات بالهاتف والبصمة", "هاتف مسجّل واحد لكل موظف، وأي هاتف جديد ينتظر موافقة الموارد البشرية."),
        ("i-pin", "مواقع المكاتب بنطاق محدد", "يُطابَق كل وصول مع أي موقع من مواقعك، أو يظهر كخارج النطاق."),
        ("i-shield", "كشف المواقع المزيفة", "المواقع المزيفة والسجلات غير المثبتة تذهب مباشرة إلى قائمة مراجعة الموارد البشرية."),
        ("i-clock", "التأخير والانصراف المبكر", "عرض يومي واحد لمن حضر ومتى وأين، مع المتأخرين والمنصرفين مبكرًا."),
        ("i-lock", "لا نحفظ الموقع الدقيق أبدًا", "نحفظ الموقع المطابق فقط، والميزة متوقفة حتى يفعّلها المدير أو الموارد البشرية."),
        ("i-chart", "تقارير جاهزة للتصدير", "تقارير يومية وملخص والعدد في كل فرع ومراجعة الإثبات، بصيغة Excel أو CSV."),
    ],
    "att_btn": "ابدأ مجانًا اليوم", "att_note": "متاحة في كل الباقات، بما فيها الباقة المجانية.",
    "feat_tag": "ماذا تتضمن", "feat_h2": "حضور تعتمد عليه الموارد البشرية،<br />بلا أي أجهزة.",
    "feat_sub": "صارم في الإثبات، ومرن مع مشكلات الهاتف: كل سجل يُحفظ، وما لم يُثبَت يُعلَّم للمراجعة بدل أن يُمنع.",
    "flagship": [
        ("i-smartphone", "bg-blue", "هاتف يثبت الحضور", "يُسجَّل أول هاتف للموظف تلقائيًا عند أول وصول له. بعد ذلك يُوقَّع كل سجل بمفتاح داخل ذلك الهاتف لا يفتحه إلا وجه الموظف أو بصمته. الهاتف الجديد أو إعادة تثبيت التطبيق أو إضافة بصمة جديدة ينتظر موافقة الموارد البشرية، ويمكن إعفاء من لا يدعم هاتفه البصمة."),
        ("i-pin", "bg-green", "كل مكاتبك على الخريطة", "ضع نقطة بنطاق محدد لكل موقع من مواقع الشركة. يُطابَق الوصول مع أي موقع من مواقعك، أو يظهر في موقع آخر، أو خارج النطاق، فيجتمع المقر الرئيسي والفروع والفرق الميدانية في عرض يومي واحد."),
    ],
    "feats": [
        ("i-shield", "bg-red", "كشف المواقع المزيفة", "تُكشف المواقع المزيفة وتُرسَل إلى قائمة مراجعة الموارد البشرية."),
        ("i-alert", "bg-amber", "لا يُمنع أحد", "السجلات غير المثبتة تُحفظ وتُعلَّم، فلا يخسر أحد يومه بسبب مشكلة في الهاتف."),
        ("i-clock", "bg-teal", "التأخير والانصراف والغياب", "المتأخرون والمنصرفون مبكرًا ومن لم يسجّل المغادرة، حسب جدول عمل كل موظف."),
        ("i-timer", "bg-purple", "فترة سماح", "حدّد عدد الدقائق بعد بداية الدوام التي لا تُحسب تأخيرًا، من 0 إلى 120."),
        ("i-calendar", "bg-blue", "يعرف الإجازات والعطلات", "الإجازات المعتمدة والعطلات الرسمية وأيام الراحة تظهر كما هي، لا كغياب."),
        ("i-edit", "bg-pink", "تصحيحات الموارد البشرية", "أضف وصولًا منسيًا، أو صحّح سجلًا، أو ألغِه مع ذكر السبب. وكل تعديل من الموارد البشرية يظهر معلَّمًا."),
        ("i-lock", "bg-green", "الخصوصية أولًا", "نحفظ الموقع المطابق فقط، وبيانات الوجه والبصمة لا تغادر الهاتف."),
        ("i-chart", "bg-amber", "تقارير وتصدير", "تقارير يومية وملخص والعدد في كل فرع ومراجعة الإثبات، بصيغة Excel أو CSV."),
    ],
    "fit_tag": "لمن يناسب", "fit_h2": "مصمَّم لطريقة عمل<br />فرقك الحقيقية.",
    "fit_sub": "إعداد حضور واحد لكل فرع ولكل دولة توظّف فيها.",
    "fits": [
        ("i-fingerprint", "bg-blue", "بديل جهاز البصمة", "لا جهاز تشتريه أو تركّبه أو تصلحه في كل فرع. يستخدم الموظفون هواتفهم، وترى الموارد البشرية كل الفروع في مكان واحد."),
        ("i-clock", "bg-teal", "فرق الورديات والعمالة بالساعة", "أوقف التسجيل نيابةً عن الزملاء، واعرف المتأخرين دون جولة في الموقع، وأرسل الساعات إلى الجداول الزمنية لكشوف الرواتب."),
        ("i-shield", "bg-purple", "سجلات يومية لساعات العمل", "سجل مؤرَّخ لكل وصول ومغادرة لكل موظف، جاهز للتصدير متى طُلب منك."),
        ("i-globe", "bg-green", "فروع كثيرة ودول متعددة", "نقطة لكل موقع، وعطلات رسمية حسب الدولة، والتطبيق كاملًا بالعربية أو الإنجليزية."),
    ],
    "fit_links_label": "أدلة حسب السوق:",
    "fit_links": [("/ar/hr-software-uae", "الإمارات"), ("/ar/attendance-system-egypt", "مصر"), ("/ar/leave-management-software-saudi-arabia", "السعودية"), ("/ar/hr-software-mena", "الشرق الأوسط")],
    "cmp_tag": "قبل وبعد", "cmp_h2": "كشوف الورق وأجهزة البصمة مقابل FlexDays",
    "cmp_intro": "كشوف التوقيع والأجهزة المثبتة على الحائط وتطبيقات التسجيل البسيطة تترك كلها فجوة يسدّها أحدهم يدويًا. إليك ما يتغير.",
    "cmp_cols": ["ورق أو جهاز بصمة", "FlexDays"],
    "cmp_rows": [
        ("إثبات أن الموظف نفسه حضر", "توقيع، أو جهاز عند باب واحد", "هاتفه الخاص مع بصمة الوجه أو الإصبع"),
        ("التسجيل نيابةً عن الزملاء", "سهل على الورق، وممكن في التطبيقات البسيطة", "يُعلَّم عند استخدام هاتف آخر"),
        ("الأجهزة", "جهاز لكل مدخل، مع الصيانة", "لا شيء، الهاتف الذي يحمله الموظف"),
        ("فروع متعددة", "جهاز وملف تصدير لكل فرع", "كل المواقع في عرض يومي واحد"),
        ("الموظفون الميدانيون وعن بُعد", "لا يصلون إلى الجهاز", "يُطابَقون مع أي موقع، أو يظهرون خارج النطاق"),
        ("الإجازات والعطلات", "تُراجَع يدويًا", "تظهر تلقائيًا"),
        ("التقارير", "ملفات تُدمج في Excel", "عروض مصفّاة وتصدير بنقرة واحدة"),
    ],
    "faq_tag": "الأسئلة الشائعة", "faq_h2": "أسئلة وأجوبة.",
    "faq": [
        ("ما هو نظام الحضور والانصراف؟", "نظام الحضور والانصراف يسجّل متى يصل كل موظف ومتى يغادر، وأين. يقوم FlexDays بذلك من هاتف الموظف: يُطابَق كل وصول مع مواقع مكاتبك، ويُوقَّع بهاتفه المسجّل بعد التحقق ببصمة الوجه أو الإصبع، وترى الموارد البشرية المتأخرين والمنصرفين مبكرًا والسجلات الناقصة في عرض يومي واحد."),
        ("كيف يمنع FlexDays التسجيل نيابةً عن الزملاء؟", "يُوقَّع كل سجل بمفتاح داخل الهاتف المسجّل للموظف نفسه، ولا يفتحه إلا وجهه أو بصمته. السجل الذي يأتي من هاتف شخص آخر، أو من خارج كل المكاتب، أو بموقع مزيف، يُحفظ لكنه يُعلَّم لمراجعة الموارد البشرية، فلا يستطيع أحد أن يسجّل لزميله دون أن يظهر ذلك."),
        ("هل يحفظ FlexDays موقع الموظف أو بصمته؟", "لا. نحفظ الموقع المطابق فقط، مثل المقر الرئيسي أو خارج النطاق، ولا نحفظ الموقع الدقيق أبدًا. التحقق بالوجه أو البصمة يتم على الهاتف نفسه، ولا يستلم FlexDays أي بيانات بيومترية ولا يحفظها ولا يراها، بل التوقيع الذي يصنعه الهاتف فقط. وتبقى الميزة متوقفة حتى يفعّلها المدير أو الموارد البشرية."),
        ("هل نحتاج إلى شراء جهاز بصمة أو جهاز لوحي؟", "لا. يستخدم الموظفون تطبيق FlexDays على هواتفهم الحالية، على iOS أو Android. لا شيء يُركَّب عند الباب، وإضافة فرع جديد لا تتطلب أكثر من وضع نقطة على الخريطة."),
        ("ماذا لو كان هاتف الموظف لا يدعم بصمة الوجه أو الإصبع؟", "يمكن للموارد البشرية إعفاء ذلك الموظف من التحقق بالهاتف من صفحته. ويظل وصوله مطابَقًا مع مواقعك ويظهر في العرض اليومي."),
        ("هل يمكن تسجيل الحضور خارج المكتب؟", "نعم، ولا يُمنع أحد أبدًا. يُطابَق الوصول مع أي موقع من مواقعك، أو يظهر في موقع آخر، أو خارج النطاق، فترى الموارد البشرية الزيارات الميدانية وأيام العمل عن بُعد دون أن يُمنع أحد من التسجيل."),
        ("هل يعمل الحضور مع الجداول الزمنية وتسجيل الدوام؟", "نعم. عندما يستخدم فريق وضع تسجيل الحضور والانصراف في <a href=\"/ar/time-tracking-software\">متتبّع الوقت</a>، يُسجَّل كل دخول كوصول أيضًا، وتنتقل ساعات العمل إلى <a href=\"/ar/timesheet-software\">الجدول الزمني</a> بجانب الإجازات المعتمدة والعطلات الرسمية."),
        ("هل الحضور متاح في الباقة المجانية؟", "نعم. الحضور متاح في كل الباقات، بما فيها المجانية. FlexDays مجاني لأول 10 موظفين دون حد زمني، ثم $2 لكل موظف شهريًا للموظفين بعد العشرة الأوائل فقط."),
    ],
    "mod": {"leave": ("/ar/#features", "الإجازات"), "ts": ("/ar/timesheet-software", "الجداول الزمنية"), "tt": ("/ar/time-tracking-software", "متتبّع الوقت"), "ann": ("/ar/announcements-and-events", "الإعلانات والفعاليات"), "att": ("/ar/attendance-tracking-software", "الحضور")},
    "mod_card": ("الحضور والانصراف", "إثبات بالهاتف وبصمة الوجه أو الإصبع، مطابَق مع مواقع مكاتبك.", "استكشف الحضور", "←"),
    "here": "أنت هنا",
    "wl": [("شغّل أول مؤقت لك اليوم.", "اعرف من حضر، بدءًا من اليوم."),
           ("أنشئ شركتك، واختر كيف يتتبّع فريقك وقته، وادعُ الجميع.", "أنشئ شركتك، وضع نقطة على كل مكتب، وفعّل الحضور، وادعُ الجميع.")],
}

MOD_ICONS = {"leave": "i-calendar", "ts": "i-clock", "tt": "i-timer", "ann": "i-megaphone", "att": "i-fingerprint"}


# ────────────────────────────────────────────────────────────── shared pieces (also used to patch the other module pages)
def mod_strip(c, current):
    links = []
    for key in ("leave", "ts", "tt", "att", "ann"):
        href, label = c["mod"][key]
        cur = ' aria-current="page"' if key == current else ""
        links.append(f'      <a href="{href}"{cur}><svg class="icon" aria-hidden="true"><use href="#{MOD_ICONS[key]}"/></svg>{label}</a>')
    return ('<div class="mod-strip">\n  <div class="container">\n'
            f'    <div class="mod-nav" role="navigation" aria-label="{c["strip"]}">\n' + "\n".join(links) + "\n    </div>\n  </div>\n</div>\n")


def mod_card(c, current):
    h3, p, go, arrow = c["mod_card"]
    href = c["mod"]["att"][0]
    here = f' aria-current="page"><span class="mod-here">{c["here"]}</span>' if current else ">"
    return (f'      <a class="mod-card mod-violet" href="{href}"{here}\n'
            '        <div class="mod-ic" aria-hidden="true"><svg class="icon"><use href="#i-fingerprint"/></svg></div>\n'
            f'        <h3>{h3}</h3>\n        <p>{p}</p>\n'
            f'        <span class="mod-go">{go} <span aria-hidden="true">{arrow}</span></span>\n      </a>\n')


MOD_CSS_OLD = ".mod-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; margin-top: 52px; }"
MOD_CSS_NEW = (".mod-grid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 18px; margin-top: 52px; }\n"
               "    @media (max-width: 1100px) { .mod-grid { grid-template-columns: repeat(3, 1fr); } }")
VIOLET_OLD = ".mod-amber { --c: #f59e0b; }"
VIOLET_NEW = ".mod-amber { --c: #f59e0b; }\n.mod-violet { --c: #8b5cf6; }"


def symbols_from_home(home_html, ids):
    out = []
    for i in ids:
        m = re.search(rf'\s*<symbol id="{i}".*?</symbol>', home_html, re.S)
        assert m, i
        out.append(m.group(0))
    return "".join(out)


def ensure_symbols(page, home_html):
    need = [i for i in ("i-fingerprint", "i-arrow", "i-pin", "i-shield", "i-lock", "i-chart", "i-smartphone", "i-alert", "i-edit", "i-globe")
            if f'<symbol id="{i}"' not in page]
    if not need:
        return page
    extra = symbols_from_home(home_html, need)
    # insert after the sprite's last symbol, which comes before the nav
    last = page.rindex("</symbol>", 0, page.index("<!-- ── Nav ── -->")) + len("</symbol>")
    return page[:last] + extra + page[last:]


# ────────────────────────────────────────────────────────────── page body
def hero(c):
    proof = "\n".join(f'      <div class="proof-item"><span class="proof-icon" aria-hidden="true"><svg class="icon"><use href="#i-check"/></svg></span> {p}</div>' for p in c["proof"])
    return f'''<!-- ── Hero ── -->
<section class="hero hero-v2 hero--tt hero--att">
  <div class="blob blob-1"></div>
  <div class="blob blob-2"></div>
  <div class="container hero-center">
    <div class="hero-eyebrow">
      <span class="tag tag-teal">{c["tag"]}</span>
        <span class="tag tag-live"><span class="live-dot" aria-hidden="true"></span> {c["live"]}</span>
    </div>
    <h1>{c["h1"]} <span class="hero-accent"><span class="one-app">{c["h1_accent"]}<svg class="oa-swoosh" viewBox="0 0 300 20" preserveAspectRatio="none" aria-hidden="true"><defs><linearGradient id="oa-grad" x1="0" x2="1"><stop offset="0" stop-color="#1679d7"/><stop offset=".55" stop-color="#09bccc"/><stop offset="1" stop-color="#06bbae"/></linearGradient></defs><path d="M6 14 C 70 4, 170 2, 294 11"/></svg><i class="oa-spark" aria-hidden="true"></i><i class="oa-spark" aria-hidden="true"></i><i class="oa-spark" aria-hidden="true"></i><i class="oa-spark" aria-hidden="true"></i><i class="oa-spark" aria-hidden="true"></i><i class="oa-spark" aria-hidden="true"></i></span></span></h1>
    <p class="hero-lede">{c["lede"]}</p>
    <div class="hero-actions">
      <a href="https://portal.flexdays.app/register" class="btn btn-primary">{c["cta"]}</a>
        <a href="#how" class="btn btn-outline">{c["cta2"]}</a>
    </div>
    {{STORE}}
    <div class="hero-social-proof">
{proof}
    </div>
  </div>
</section>

'''


def intro(c):
    ps = "\n".join(f"    <p>{p}</p>" for p in c["intro"])
    return f'''<!-- ── Intro ── -->
<section class="lp-intro">
  <div class="container reveal">
    <span class="tag tag-blue tag--lead">{c["intro_tag"]}</span>
    <h2 class="section-title">{c["intro_h2"]}</h2>
{ps}
  </div>
</section>

'''


def att_block(c, home_html):
    """The homepage attendance section with this page's copy; the visual is reused as is."""
    s = home_html[home_html.index("<!-- ── Attendance ── -->"):home_html.index("<!-- ── Timesheet Deep Dive ── -->")]
    visual = s[s.index("    <!-- llms:skip -->"):s.index("    <!-- /llms:skip -->") + len("    <!-- /llms:skip -->")]
    feats = "\n".join(
        f'        <li class="f{n}"><span class="att-fi" aria-hidden="true"><svg class="icon"><use href="#{ic}"/></svg></span><div><h3>{h}</h3><span class="att-ft">{t}</span></div></li>'
        for n, (ic, h, t) in enumerate(c["att_feats"], 1))
    return f'''<!-- ── Attendance ── -->
<section class="att" id="how" aria-labelledby="att-title">
  <div class="att-bg" aria-hidden="true"><i class="att-blob a"></i><i class="att-blob b"></i><i class="att-blob c"></i></div>
  <div class="container att-inner">
    <div class="att-copy reveal">
      <div class="att-badges">
        <span class="att-live"><span class="att-dot" aria-hidden="true"></span>{c["att_badge_live"]}</span>
        <span class="att-new">{c["att_badge_new"]}</span>
      </div>
      <h2 id="att-title">{c["att_h2"]} <span class="att-hl">{c["att_h2_hl"]}</span></h2>
      <p class="att-lede">{c["att_lede"]}</p>
      <ul class="att-feats" data-reveal="stagger">
{feats}
      </ul>
      <div class="att-cta">
        <a href="https://portal.flexdays.app/register" class="btn att-btn">{c["att_btn"]} <svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg></a>
        <p class="att-note">{c["att_note"]}</p>
      </div>
    </div>
{visual}
  </div>
</section>

'''


def card(ic, bg, h, p, span=False):
    cls = "feat-card span2 flagship" if span else "feat-card"
    return (f'      <div class="{cls}">\n        <div class="feat-icon {bg}" aria-hidden="true"><svg class="icon"><use href="#{ic}"/></svg></div>\n'
            f'        <h3>{h}</h3>\n        <p>{p}</p>\n      </div>')


def features(c):
    cards = [card(*f, span=True) for f in c["flagship"]] + [card(*f) for f in c["feats"]]
    return f'''<!-- ── Features ── -->
<section class="features" id="features">
  <div class="container">
    <div class="text-center reveal">
      <span class="tag tag-blue">{c["feat_tag"]}</span>
      <h2 class="section-title mt-sm">{c["feat_h2"]}</h2>
      <p class="section-sub mt-sm">{c["feat_sub"]}</p>
    </div>
    <div class="features-grid" data-stagger>
{chr(10).join(cards)}
    </div>
  </div>
</section>

'''


def fit(c):
    cards = "\n".join(card(*f) for f in c["fits"])
    links = " · ".join(f'<a href="{h}">{t}</a>' for h, t in c["fit_links"])
    return f'''<!-- ── Where it fits ── -->
<section class="features" style="background:var(--bg)">
  <div class="container">
    <div class="text-center reveal">
      <span class="tag tag-teal">{c["fit_tag"]}</span>
      <h2 class="section-title mt-sm">{c["fit_h2"]}</h2>
      <p class="section-sub mt-sm">{c["fit_sub"]}</p>
    </div>
    <div class="features-grid" data-stagger>
{cards}
    </div>
    <p class="section-sub text-center reveal" style="margin-top:30px"><strong>{c["fit_links_label"]}</strong> {links}</p>
  </div>
</section>

'''


def compare(c):
    rows = "\n".join(f'          <tr><td>{a}</td><td class="cmp-bad">{b}</td><td class="cmp-good">{g}</td></tr>' for a, b, g in c["cmp_rows"])
    return f'''<!-- ── Before and after ── -->
<section class="lp-compare" id="compare" style="background:var(--white)">
  <div class="container">
    <div class="text-center reveal"><span class="tag tag-blue">{c["cmp_tag"]}</span><h2 class="section-title mt-sm">{c["cmp_h2"]}</h2>
    <p class="cmp-intro">{c["cmp_intro"]}</p></div>
    <div class="cmp-wrap reveal">
      <table class="cmp-table">
        <thead><tr><th></th><th>{c["cmp_cols"][0]}</th><th class="cmp-good">{c["cmp_cols"][1]}</th></tr></thead>
        <tbody>
{rows}
        </tbody>
      </table>
    </div>
  </div>
</section>

'''


def faq(c):
    items = "\n".join(f'      <details{" open" if i == 0 else ""}><summary>{q}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(c["faq"]))
    return f'''<!-- ── FAQ ── -->
<section class="lp-faq" style="background:var(--bg)">
  <div class="container">
    <div class="text-center reveal"><span class="tag tag-blue">{c["faq_tag"]}</span><h2 class="section-title mt-sm">{c["faq_h2"]}</h2></div>
    <div class="faqwrap" data-stagger>
{items}
    </div>
  </div>
</section>

'''


# ────────────────────────────────────────────────────────────── head
def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s)


def fix_head(head, c, old_slug):
    p = c["prefix"]
    url = f"{SITE}{p}/{SLUG}"
    old_url = f"{SITE}{p}/{old_slug}"
    head = re.sub(r"<title>.*?</title>", f"<title>{c['title']}</title>", head, count=1)
    for prop in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
        head = re.sub(rf'<meta {prop} content="[^"]*" />', f'<meta {prop} content="{c["desc"]}" />', head, count=1)
    for prop in ('property="og:title"', 'name="twitter:title"'):
        head = re.sub(rf'<meta {prop} content="[^"]*" />', f'<meta {prop} content="{c["title"]}" />', head, count=1)
    head = head.replace(f'href="{SITE}/{old_slug}"', f'href="{SITE}/{SLUG}"').replace(f'href="{SITE}/ar/{old_slug}"', f'href="{SITE}/ar/{SLUG}"')
    head = head.replace(f'content="{old_url}"', f'content="{url}"')
    head = head.replace('<link rel="preload" as="image" href="/portal-time-tracker.webp" />', "")

    def ld(m):
        d = json.loads(m.group(1))
        items = d.get("@graph", [d])
        for it in items:
            t = it.get("@type")
            if t == "WebPage":
                it.update({"@id": f"{url}#webpage", "url": url, "name": c["name"], "description": c["desc"], "dateModified": TODAY})
            elif t == "SoftwareApplication":
                it["description"] = c["desc"]
            elif t == "BreadcrumbList":
                it["itemListElement"][-1].update({"name": c["crumb"], "item": url})
            elif t == "FAQPage":
                it["mainEntity"] = [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}} for q, a in c["faq"]]
        return '<script type="application/ld+json">\n  ' + json.dumps(d, ensure_ascii=False, indent=2).replace("\n", "\n  ") + "\n  </script>"

    head = re.sub(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', ld, head, flags=re.S)
    return head


# ────────────────────────────────────────────────────────────── build
def build(c):
    tpl = (ROOT / c["tpl"]).read_text(encoding="utf-8")
    home = (ROOT / c["home"]).read_text(encoding="utf-8")
    old = "time-tracking-software"
    i_hero = tpl.index("<!-- ── Hero ── -->")
    i_pricing = tpl.index("<!-- ── Pricing ── -->")
    head, tail = tpl[:i_hero], tpl[i_pricing:]

    head = fix_head(head, c, old)
    # language menu and footer language link point at this page's twin
    head = head.replace(f'href="/{old}" lang="en"', f'href="/{SLUG}" lang="en"').replace(f'href="/ar/{old}" lang="ar"', f'href="/ar/{SLUG}" lang="ar"')
    tail = tail.replace(f'href="/ar/{old}" lang="ar"', f'href="/ar/{SLUG}" lang="ar"').replace(f'href="/{old}" lang="en"', f'href="/{SLUG}" lang="en"')
    head = ensure_symbols(head, home)
    head = head.replace(MOD_CSS_OLD, MOD_CSS_NEW)
    if ".mod-violet" not in head:
        head = head.replace(VIOLET_OLD, VIOLET_NEW, 1)

    store = re.search(r'<div class="hero-store">.*?</div></div>', tpl[i_hero:i_pricing], re.S).group(0)
    body = (hero(c).replace("{STORE}", store) + "<!-- ── Module switcher ── -->\n" + mod_strip(c, "att") + "\n" + intro(c) + att_block(c, home)
            + features(c) + fit(c) + compare(c) + faq(c))

    # modules grid: the time tracker card is no longer the current page; add the attendance card as current
    tt_href = c["mod"]["tt"][0]
    cur = f'href="{tt_href}" aria-current="page"><span class="mod-here">{c["here"]}</span>'
    assert cur in tail, "time tracker card not found"
    tail = tail.replace(cur, f'href="{tt_href}">')
    existing = mod_card(c, False).lstrip()
    if existing in tail:  # the template already links the attendance page: mark it as current
        tail = tail.replace(existing, mod_card(c, True).lstrip(), 1)
    else:
        ann = tail.index(f'<a class="mod-card mod-amber" href="{c["mod"]["ann"][0]}"')
        tail = tail[:ann] + mod_card(c, True).lstrip() + "      " + tail[ann:]

    for old_txt, new_txt in c["wl"]:
        assert old_txt in tail, old_txt
        tail = tail.replace(old_txt, new_txt, 1)
    out = head + body + tail
    main = out[out.index("<main>"):out.index("</main>")]
    assert "—" not in main, "em dash in page body"
    assert 'aria-current="page"><span class="mod-here">' in out
    dest = ROOT / (f"ar/{SLUG}.html" if c["lang"] == "ar" else f"{SLUG}.html")
    dest.write_text(out, encoding="utf-8")
    return dest


if __name__ == "__main__":
    for c in (EN, AR):
        print("wrote", build(c).relative_to(ROOT))
