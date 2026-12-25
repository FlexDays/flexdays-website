// Builds tutorials.html and ar/tutorials.html: every FlexDays YouTube tutorial, in playlist order.
// To add, remove or reorder a video, edit SECTIONS (English) and SECTIONS_AR (Arabic) and run:  node scripts/build-tutorials.mjs
// Each video needs a cover in img/tutorials/<slug>.webp (640x360) and <slug>-lg.webp (1280x720), and the Arabic ones in ar/img/tutorials/.
// The footer, language menu and shared styles are taken from security.html and ar/security.html, so they stay the same as the other pages.
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const BASE = 'https://www.flexdays.app';
const PLAYLIST = 'PLCVcYAekRTQE'; // the English videos
const PLAYLIST_AR = 'PLZalVDi8pmxI'; // the Arabic videos

// [slug, YouTube id, seconds, short title, one-line description, day it went public if not the page's `published` day]
const SECTIONS = [
  ['getting-started', 'Getting started', 'Set up your company and bring your team in.', [
    ['what-is-flexdays', '98IODz76cZc', 108, 'What is FlexDays?', 'Leave requests, approvals, a team calendar, time tracking and timesheets, on the web, iPhone and Android.'],
    ['set-up-your-company', 'XQQ06qThkkc', 135, 'Set up your company', 'Create your company and finish the setup checklist: public holidays, working days, leave types, departments and teams.'],
    ['add-your-employees', 'H5n2gwvlxbM', 123, 'Add your employees', 'Type people in one by one, or import everyone from an Excel file.'],
    ['join-your-company', 'seKoBYbTcd8', 105, 'Join your company', 'For employees: install the app, sign in with your work email and set your password.'],
  ]],
  ['leave', 'Leave', 'Request it, approve it, and set the rules behind it.', [
    ['request-leave', 'YlvtD39kG5I', 94, 'Request leave', 'Pick the type, choose your dates, take a half day or a few hours, and see who still has to approve it.'],
    ['change-or-cancel-leave', 'XHBE_PIYTh0', 91, 'Check your balance, change or cancel a request', 'See how many days you have left, change the dates of a request, or cancel one you don\'t need.'],
    ['approve-or-reject-leave', '1QC-ppRFMkU', 83, 'Approve or reject leave', 'For managers: check who else is off, then approve the request or reject it with a reason.'],
    ['set-up-leave-types', 'KoOMjF8dSe8', 117, 'Set up leave types and carry-over', 'Days per year, carry-over, reset dates, half days, notice and accrual. For admins and HR.'],
    ['build-your-approval-chain', 's6R8rSN9JOw', 99, 'Build your approval chain', 'Use the department manager, or build a template with one or more levels. For admins and HR.'],
    ['hr-manage-leave-requests', 'rH78YC9ViLI', 96, 'HR: create, change or reassign leave', 'Add leave for an employee, change a request, choose another approver, or restore a cancelled request.'],
    ['adjust-or-import-balances', 'YjSOqH6PP0s', 97, 'Adjust or import leave balances', 'Set the right balance for one person, or import balances for your whole team from an Excel file.'],
  ]],
  ['calendar', 'Calendar and news', 'Who is off, when you work, and what everyone should know.', [
    ['team-calendar', 'r9bGeSqCr5g', 96, 'See who is off on the team calendar', 'Filter the calendar, search for a colleague, and choose whose leave employees can see.'],
    ['holidays-and-working-days', 'AgHWSNENvSM', 103, 'Set holidays and working days', 'Import public holidays for each location, set your working hours, and give part-time employees their own schedule.'],
    ['announcements-and-events', 'JOAFzGywkkc', 96, 'Post announcements and events', 'Share company news with everyone, or only the people who need it, and put events on their calendar.'],
  ]],
  ['time-tracking', 'Time tracking and timesheets', 'From one tap on the timer to an approved timesheet.', [
    ['timer', '_7uoG8LcrEU', 88, 'Track time with the timer', 'Start a timer, pick the project and task, and stop it when you\'re done. In the app or the portal.'],
    ['clock-in-and-out', 'CmUJRet7nyY', 70, 'Clock in, clock out and take breaks', 'For teams that track hours, not projects: clock in, take a break, clock out, and see your day.'],
    ['projects-and-tasks', 'CaAcVh0FJGI', 87, 'Set up projects and tasks', 'Billable defaults, who can see each project, members, estimates, and archiving old projects.'],
    ['my-timesheet', 'qAIsywPGoNE', 92, 'Fill in and submit your timesheet', 'Time from the timer is already there. Type the rest, copy last period, then submit it for approval.'],
    ['approve-timesheets', 'cJnNlbfLlao', 82, 'Approve and export timesheets', 'Approve or reject your team\'s timesheets with a note, fix hours, and export them for payroll.'],
    ['team-time-and-reports', 'ceWc4q7OLE4', 79, 'Team time and time reports', 'See who is tracking time right now, and where the time goes: by project, person or day.'],
    ['time-settings', 'U3OTluefrV0', 96, 'Time tracking settings', 'Clock or project mode, what each entry needs, locking old days, rounding and timesheet periods.'],
  ]],
  ['company', 'Company and account', 'Your structure, your people and your plan.', [
    ['departments-teams-locations', 'PCnErwcxDgE', 100, 'Set up departments, teams and locations', 'Each location has its own holidays and hours, and each department a manager who approves leave.'],
    ['manage-employees', 'Yi7aoByk-Hs', 103, 'Manage employees and roles', 'What each role can do, how to edit details, and what happens when someone leaves or comes back.'],
    ['widget-timer-notifications', '5nSgwAsbKFY', 91, 'FlexDays on your phone\'s home screen', 'Add the widget, control a running timer from the notification, and get told when something needs you.'],
    ['plan-seats-billing', 'WTdRo2U9pz4', 92, 'Plan, seats and billing', 'What a seat is, how to estimate the cost for a bigger team, and how to set up billing or cancel.', '2026-12-25'],
  ]],
  ['attendance', 'Attendance', 'Who came in and when, without tracking anyone.', [
    ['set-up-attendance', 'D0OrnaiWeU4', 95, 'Set up attendance', 'Pin your offices on the map, set a radius and a grace period for late arrivals, and turn attendance on.'],
    ['arrive-and-leave', 'UOiNUGWAkHU', 85, 'Record your arrival and departure', 'One tap when you arrive, one tap when you leave, with your fingerprint or Face ID.'],
    ['attendance-reports', 'DNLJaQ14Rb4', 81, 'Read the attendance reports', 'See who is in today, who was late and who forgot to leave, and export it to Excel or CSV.'],
    ['review-records-and-phones', 'VFCrA73-5L4', 95, 'Review records and approve phones', 'See why a record isn\'t verified, confirm or void it, approve a new phone, and reset a lost one.'],
  ]],
];

// The Arabic videos: same sections, slugs and order as SECTIONS
const SECTIONS_AR = [
  ['getting-started', 'البداية', 'جهّز شركتك وأضف فريقك.', [
    ['what-is-flexdays', 'nC2MpXTmCHE', 112, 'ما هو FlexDays؟', 'طلبات الإجازة والموافقات وتقويم الفريق وتتبّع الوقت والجداول الزمنية، على الويب وiPhone وAndroid.'],
    ['set-up-your-company', 'TXIc-QLGQ7o', 128, 'إعداد شركتك', 'أنشئ شركتك وأكمل قائمة الإعداد: العطلات الرسمية، وأيام العمل، وأنواع الإجازات، والأقسام والفرق.'],
    ['add-your-employees', 'UwCz3A8LBvo', 117, 'إضافة موظفيك', 'أضفهم واحدًا تلو الآخر، أو استوردهم جميعًا من ملف Excel.'],
    ['join-your-company', '2H9sb3xVLDU', 96, 'الانضمام إلى شركتك', 'للموظفين: ثبّت التطبيق، وسجّل الدخول ببريد العمل، واختر كلمة المرور.'],
  ]],
  ['leave', 'الإجازات', 'اطلبها، ووافق عليها، واضبط قواعدها.', [
    ['request-leave', 'k6iSu0Q0oyQ', 86, 'طلب إجازة', 'اختر النوع والأيام، أو جزءًا من اليوم، وتابع من وافق على طلبك ومن لم يوافق بعد.'],
    ['change-or-cancel-leave', '6XJmNaBsrXc', 90, 'معرفة رصيدك وتعديل طلب أو إلغاؤه', 'اعرف كم يومًا بقي لك، وغيّر تواريخ طلبك، أو ألغِ طلبًا لم تعد تحتاجه.'],
    ['approve-or-reject-leave', 'sm3wqAHGy08', 77, 'الموافقة على الإجازات أو رفضها', 'للمديرين: اعرف من أيضًا في إجازة، ثم وافق على الطلب أو ارفضه مع ذكر السبب.'],
    ['set-up-leave-types', 'uDlFQ6iPpbM', 113, 'إعداد أنواع الإجازات والترحيل', 'عدد الأيام في السنة، والترحيل، وموعد التجديد، وقواعد الطلب، والاستحقاق التدريجي. للمسؤولين والموارد البشرية.'],
    ['build-your-approval-chain', 'SUdR7I9jgl8', 102, 'بناء سلسلة الموافقات', 'أنشئ مسار موافقات بمستوى واحد أو أكثر، وحدّد هل تكفي موافقة شخص واحد أم يلزم الجميع. للمسؤولين والموارد البشرية.'],
    ['hr-manage-leave-requests', '9bPXXR_-R2E', 92, 'للموارد البشرية: إنشاء إجازة أو تعديلها أو تحويلها', 'سجّل إجازة لموظف، أو عدّل طلبًا، أو حوّل الموافقة إلى شخص آخر، أو استعد طلبًا رُفض أو أُلغي بالخطأ.'],
    ['adjust-or-import-balances', 'gt2_Kjmnn9o', 95, 'تعديل أرصدة الإجازات أو استيرادها', 'اضبط رصيد موظف واحد، أو استورد أرصدة فريقك كله من ملف Excel.'],
  ]],
  ['calendar', 'التقويم والأخبار', 'من في إجازة، ومتى تعملون، وما يجب أن يعرفه الجميع.', [
    ['team-calendar', 'XSRz6s9RDxI', 88, 'تقويم الفريق: من في إجازة؟', 'اعرف من في إجازة ومتى، وصفِّ التقويم كما تريد، وحدّد إجازات مَن تظهر للموظفين.'],
    ['holidays-and-working-days', 'k_OCqi0OSf0', 92, 'إعداد العطلات وأيام العمل', 'استورد العطلات الرسمية لكل موقع، وحدّد أيام العمل وساعاته، وخصّص جدولًا لموظفي الدوام الجزئي.'],
    ['announcements-and-events', 'jiB3vEdfb3o', 93, 'نشر الإعلانات والفعاليات', 'اكتب إعلانًا أو فعالية، وحدّد من تصل إليه، وشاهد كيف تظهر على هاتف الموظف وفي التقويم.'],
  ]],
  ['time-tracking', 'تتبّع الوقت والجداول الزمنية', 'من ضغطة واحدة على المؤقّت إلى جدول زمني معتمد.', [
    ['timer', '3UTTiIqQkaY', 85, 'تتبّع وقتك بالمؤقّت', 'شغّل المؤقّت من الهاتف أو بوابة الويب، واختر المشروع والمهمة، وأوقفه عندما تنتهي.'],
    ['clock-in-and-out', 'EiLaDcYOTC8', 77, 'تسجيل الحضور والانصراف والاستراحات', 'للفرق التي تتتبّع الساعات لا المشاريع: سجّل بداية يومك واستراحاتك ونهايته، وأضف أي وقت نسيته.'],
    ['projects-and-tasks', 'IQPA1lWbcBw', 83, 'إعداد المشاريع والمهام', 'أنشئ مشروعًا، وأضف الأعضاء والمهام، وحدّد الساعات المقدّرة، وأرشف المشاريع القديمة.'],
    ['my-timesheet', 'i1ted4SVWQw', 92, 'تعبئة جدولك الزمني وتقديمه', 'وقت المؤقّت مسجّل بالفعل. أضف الساعات الناقصة، أو انسخ الفترة السابقة، ثم قدّم الجدول للموافقة.'],
    ['approve-timesheets', 'E9QcR3WgFps', 85, 'اعتماد الجداول الزمنية وتصديرها', 'وافق على جداول فريقك أو ارفضها مع ملاحظة، وعدّل الساعات، وصدّرها للرواتب.'],
    ['team-time-and-reports', '11-t9HJqDlE', 85, 'وقت الفريق وتقارير الوقت', 'اعرف من يعمل على ماذا الآن، وأين يذهب الوقت: حسب المشروع أو الشخص.'],
    ['time-settings', 'XkjFSziPiJo', 101, 'إعدادات تتبّع الوقت', 'طريقة التسجيل، والحقول المطلوبة، وقفل الأيام القديمة، والتقريب، وفترات الجداول الزمنية.'],
  ]],
  ['company', 'الشركة والحساب', 'هيكل شركتك وموظفوك واشتراكك.', [
    ['departments-teams-locations', '6cW-te7a-W0', 95, 'إعداد المواقع والأقسام والفرق', 'لكل موقع عطلاته وساعات عمله، ولكل قسم مدير، ويمكن للفريق أن يجمع موظفين من أقسام مختلفة.'],
    ['manage-employees', 'x07iN9Smsco', 107, 'إدارة الموظفين والصلاحيات', 'ما الذي تتيحه كل صلاحية، وكيف تعدّل بيانات الموظف، وماذا يحدث عندما يغادر الشركة أو يعود إليها.'],
    ['widget-timer-notifications', 'PASR-c-ERYs', 92, 'FlexDays على شاشة هاتفك', 'أضف الويدجت إلى الشاشة الرئيسية، وأوقف المؤقّت من الإشعار، واعرف أي إشعارات ستصلك ومتى.'],
    ['plan-seats-billing', 'GU3iuyXJJh4', 91, 'الاشتراك والمقاعد والفوترة', 'ما هو المقعد، وكم ستدفع إذا كبر فريقك، وكيف تُعدّ الفوترة أو تلغي الاشتراك.'],
  ]],
  ['attendance', 'الحضور', 'من حضر ومتى، من دون تتبّع أحد.', [
    ['set-up-attendance', 'xtaxZT1n7hs', 92, 'إعداد الحضور', 'حدّد مواقع مكاتبك على الخريطة، واضبط النطاق وفترة السماح للتأخير، ثم فعّل تسجيل الحضور.'],
    ['arrive-and-leave', 'vGkCAxUI_jM', 88, 'تسجيل وصولك ومغادرتك', 'ضغطة عند الوصول وضغطة عند المغادرة، ببصمة إصبعك أو Face ID.'],
    ['attendance-reports', 'jra8bD5j-a8', 89, 'قراءة تقارير الحضور', 'اعرف من حضر اليوم، ومن تأخر، ومن نسي تسجيل المغادرة، وصدّر التقرير إلى Excel أو CSV.'],
    ['review-records-and-phones', 'o9BI9ErK4oE', 102, 'مراجعة السجلات والموافقة على الهواتف', 'اعرف لماذا لم يُوثَّق سجل ما، وأكّده أو ألغِه، ووافق على هاتف جديد، وأعد ضبط هاتف مفقود.'],
  ]],
];

const PAGES = [
  {
    lang: 'en', file: 'tutorials.html', path: '/tutorials', base: 'security.html', covers: 'img/tutorials', sections: SECTIONS,
    published: '2026-12-22', // the day the videos went public on YouTube
    watch: (id, n) => `https://www.youtube.com/watch?v=${id}&amp;list=${PLAYLIST}&amp;index=${n}`,
    playerOptions: '',
    fonts: 'family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,600;9..40,700&family=Plus+Jakarta+Sans:wght@600;700;800&family=IBM+Plex+Sans+Arabic:wght@600',
    title: 'FlexDays Video Tutorials | Leave, Timesheets and Attendance',
    description: n => `${n} short videos that show how to use FlexDays: set up your company, request and approve leave, track time, submit timesheets and record attendance.`,
    listName: 'FlexDays video tutorials',
    videoName: name => `${name} (FlexDays tutorial)`,
    heading: 'FlexDays video tutorials',
    lead: n => `${n} short videos, one feature each. Watch them in order, or jump to the one you need. Also available in <a href="/ar/tutorials" hreflang="ar">Arabic</a>.`,
    play: 'Play', previous: 'Previous', next: 'Next video', topics: 'Topics',
    playlist: PLAYLIST, playlistTitle: 'Full playlist on YouTube', playlistText: n => `Watch all ${n} videos in order`,
    note: 'Videos play from YouTube, and nothing loads from YouTube until you press play.',
    ctaTitle: 'Try it with your own team', cta: 'Get started free',
  },
  {
    lang: 'ar', file: 'ar/tutorials.html', path: '/ar/tutorials', base: 'ar/security.html', covers: 'ar/img/tutorials', sections: SECTIONS_AR,
    published: '2026-12-25',
    watch: (id, n) => `https://www.youtube.com/watch?v=${id}&amp;list=${PLAYLIST_AR}&amp;index=${n}`,
    playerOptions: '&hl=ar',
    fonts: 'family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800',
    title: 'فيديوهات FlexDays التعليمية | الإجازات والجداول الزمنية والحضور',
    description: n => `${n} فيديو قصيرًا بالعربية تشرح استخدام FlexDays: إعداد شركتك، وطلب الإجازات والموافقة عليها، وتتبّع الوقت، وتقديم الجداول الزمنية، وتسجيل الحضور.`,
    listName: 'فيديوهات FlexDays التعليمية',
    videoName: name => `${name} (شرح FlexDays)`,
    heading: 'فيديوهات FlexDays التعليمية',
    lead: n => `${n} فيديو قصيرًا بالعربية، فيديو لكل ميزة. شاهدها بالترتيب، أو انتقل مباشرة إلى ما تحتاجه. ومتوفرة أيضًا <a href="/tutorials" hreflang="en">بالإنجليزية</a>.`,
    play: 'تشغيل', previous: 'السابق', next: 'الفيديو التالي', topics: 'المواضيع',
    playlist: PLAYLIST_AR, playlistTitle: 'قائمة التشغيل على يوتيوب', playlistText: n => `شاهد الفيديوهات الـ${n} كلها بالترتيب`,
    note: 'تُعرض الفيديوهات من يوتيوب، ولا يُحمَّل أي شيء من يوتيوب قبل أن تضغط زر التشغيل.',
    ctaTitle: 'جرّبه مع فريقك', cta: 'ابدأ مجانًا',
  },
];

const shape = sections => JSON.stringify(sections.map(([id, , , list]) => [id, list.map(([slug]) => slug)]));
if (shape(SECTIONS) !== shape(SECTIONS_AR)) throw new Error('SECTIONS and SECTIONS_AR must have the same sections and videos, in the same order');

const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const clock = s => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;

for (const page of PAGES) {
const rtl = page.lang === 'ar';
const videos = page.sections.flatMap(([, , , list]) => list);
for (const [slug, id] of videos) {
  if (!/^[\w-]{11}$/.test(id)) throw new Error(`bad YouTube id for ${slug}: ${id}`);
  for (const f of [`${slug}.webp`, `${slug}-lg.webp`]) {
    if (!existsSync(join(root, page.covers, f))) throw new Error(`missing cover ${page.covers}/${f}`);
  }
}
const count = videos.length;

const base = readFileSync(join(root, page.base), 'utf8').replace(/\r\n/g, '\n');
const between = (from, to) => {
  const a = base.indexOf(from), b = base.indexOf(to, a);
  if (a < 0 || b < 0) throw new Error(`${page.base} changed: can't find "${from}"`);
  return base.slice(a, b + to.length);
};
// shared pieces, without the styles only the security page needs
const styles = between('*, *::before', '</style>').replace('</style>', '')
  .replace(/\n    \.toc \{[\s\S]*?\.policy table\{ font-size:14px; \} \}/, '')
  .replace(/\n    \.toc \{[\s\S]*?\.scard p \{[^\n]*/, '')
  .replace(/\n    @media \(max-width:720px\)\{ \.toc[^\n]*/, '');
const nav = between('<nav>', '</nav>').replaceAll('href="/security"', 'href="/tutorials"').replaceAll('href="/ar/security"', 'href="/ar/tutorials"');
const footer = between('<footer>', '</footer>')
  .replace(/<a href="(?:\/ar)?\/security" lang="/, m => m.replace('/security', '/tutorials')) // the language link; "Security" itself stays
  .replace(`<a href="${page.path}">`, `<a href="${page.path}" aria-current="page">`);
if (!footer.includes(`href="${page.path}" aria-current="page"`)) throw new Error(`${page.base}: its footer has no link to ${page.path}`);

const { title } = page;
const description = page.description(count);

const jsonLd = {
  '@context': 'https://schema.org',
  '@type': 'ItemList',
  name: page.listName,
  numberOfItems: count,
  itemListElement: videos.map(([slug, id, seconds, name, text, published = page.published], i) => ({
    '@type': 'ListItem',
    position: i + 1,
    item: {
      '@type': 'VideoObject',
      name: page.videoName(name),
      description: text,
      url: `${BASE}${page.path}#${slug}`,
      thumbnailUrl: `${BASE}/${page.covers}/${slug}-lg.webp`,
      embedUrl: `https://www.youtube-nocookie.com/embed/${id}`,
      uploadDate: `${published}T00:00:00+00:00`,
      duration: `PT${Math.floor(seconds / 60)}M${seconds % 60}S`,
      inLanguage: page.lang,
    },
  })),
};

let n = 0;
const sections = page.sections.map(([id, name, intro, list]) => `
  <section class="group" id="${id}" aria-labelledby="${id}-title">
    <div class="group-head"><h2 id="${id}-title">${esc(name)}</h2><p>${esc(intro)}</p></div>
    <ol class="videos" start="${n + 1}">${list.map(([slug, vid, seconds, name, text]) => {
      n += 1;
      return `
      <li><a class="video" id="${slug}" href="${page.watch(vid, n)}" data-video="${vid}">
        <span class="cover"><img loading="lazy" src="/${page.covers}/${slug}.webp" alt="" width="640" height="360" /><span class="time">${clock(seconds)}</span></span>
        <strong><span class="num">${n}.</span> ${esc(name)}</strong>
        <span class="text">${esc(text)}</span>
      </a></li>`;
    }).join('')}
    </ol>
  </section>`).join('\n');

const [firstSlug, , , firstName, firstText] = videos[0];

const html = `<!DOCTYPE html>
<html lang="${page.lang}"${rtl ? ' dir="rtl"' : ''}>
<!-- Built by scripts/build-tutorials.mjs: edit the list there, not this file. -->
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>${title}</title>
  <meta name="description" content="${esc(description)}" />
  <link rel="canonical" href="${BASE}${page.path}" />
  <link rel="alternate" hreflang="en" href="${BASE}/tutorials" />
  <link rel="alternate" hreflang="ar" href="${BASE}/ar/tutorials" />
  <link rel="alternate" hreflang="x-default" href="${BASE}/tutorials" />
  <script type="application/ld+json">
  ${JSON.stringify(jsonLd)}
  </script>
  <link rel="icon" href="/favicon.ico?v=2" sizes="any" />
  <link rel="icon" type="image/png" sizes="192x192" href="/favicon-192.png?v=2" />
  <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png?v=2" />
  <meta name="theme-color" content="#1679d7" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="FlexDays" />${rtl ? '\n  <meta property="og:locale" content="ar_AR" />' : ''}
  <meta property="og:title" content="${title}" />
  <meta property="og:description" content="${esc(description)}" />
  <meta property="og:url" content="${BASE}${page.path}" />
  <meta property="og:image" content="${BASE}/og-card.png" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?${page.fonts}&display=swap" rel="stylesheet" />
  <style>
    ${styles.trim()}

    /* ── Tutorials ── */
    .container { max-width:1120px; }
    .nav-inner { padding:12px 24px; }
    .hero { padding:48px 0 56px; }
    .lead { max-width:640px; font-size:17px; color:#33333b; }
    .top { display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:20px 40px; }
    .top .lead { flex:1 1 380px; }
    .playlist { display:flex; align-items:center; gap:14px; padding-block:13px; padding-inline:16px 22px; border-radius:14px; background:#e00000; color:#fff; text-decoration:none; box-shadow:0 16px 30px -14px rgba(224,0,0,.7); transition:transform .2s ease, background .2s ease; }
    .playlist:hover { transform:translateY(-2px); background:#c40000; }
    .playlist svg { flex:none; }
    .playlist strong { display:block; font:700 17px/1.35 var(--font-display); }
    .playlist small { display:block; font-size:14px; }
    .player { display:grid; grid-template-columns:minmax(0,1fr) 320px; margin-top:28px; background:#fff; border:1px solid rgba(13,37,63,.08); border-radius:18px; overflow:hidden; box-shadow:0 34px 70px -34px rgba(22,121,215,.5), 0 12px 28px rgba(13,37,63,.08); scroll-margin-top:76px; }
    .stage { position:relative; aspect-ratio:16/9; background:#0d253f; }
    .stage img, .stage iframe { position:absolute; inset:0; display:block; width:100%; height:100%; border:0; object-fit:cover; }
    .play { position:absolute; inset:0; width:100%; border:0; padding:0; background:rgba(13,37,63,.12); cursor:pointer; display:grid; place-items:center; }
    .play span { width:88px; height:88px; border-radius:50%; display:grid; place-items:center; color:#fff; background:linear-gradient(135deg,#1679D7 0%,#09BCCC 100%); box-shadow:0 16px 36px -10px rgba(13,37,63,.7); transition:transform .2s ease; }
    .play:hover span, .play:focus-visible span { transform:scale(1.07); }
    .play:focus-visible { outline:3px solid #fff; outline-offset:-8px; }
    .bar { display:flex; flex-direction:column; justify-content:space-between; gap:20px; padding:26px 24px 24px; }
    .now { min-width:0; }
    .now h2 { font-size:22px; font-weight:800; }
    .now p { font-size:15px; color:#4a4a55; margin-top:10px; line-height:1.6; }
    .steps { display:flex; gap:10px; }
    .step { flex:1; white-space:nowrap; font:700 14px/1.2 var(--font-display); padding:11px 14px; border-radius:10px; cursor:pointer; background:#fff; color:var(--blue); border:2px solid var(--blue); }
    .step:hover { background:#eef5fd; }
    .step.next { background:var(--blue); color:#fff; }
    .step.next:hover { background:var(--blue-dk); }
    .step[disabled] { opacity:.4; cursor:default; }
    .step:focus-visible, .playlist:focus-visible, .video:focus-visible, .jump a:focus-visible { outline:3px solid var(--blue); outline-offset:3px; }
    .note { font-size:14px; color:var(--mid); margin-top:14px; }
    .jump { display:flex; flex-wrap:wrap; gap:8px 22px; padding:26px 0 0; font-weight:600; font-size:15px; }
    .jump a { text-decoration:none; }
    .jump a:hover { text-decoration:underline; }
    .group { padding:40px 0 8px; scroll-margin-top:60px; }
    .group:last-of-type { padding-bottom:72px; }
    .group-head { margin-bottom:20px; }
    .group-head h2 { font-size:26px; font-weight:800; }
    .group-head p { color:var(--mid); }
    .videos { list-style:none; display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:30px 22px; }
    .video { display:block; text-decoration:none; color:var(--dark); border-radius:12px; scroll-margin-top:80px; }
    .cover { position:relative; display:block; aspect-ratio:16/9; border-radius:12px; overflow:hidden; background:#0d253f; box-shadow:0 1px 2px rgba(13,37,63,.12); transition:box-shadow .2s ease; }
    .cover img { display:block; width:100%; height:100%; object-fit:cover; }
    .video:hover .cover { box-shadow:0 14px 30px -14px rgba(13,37,63,.55); }
    .video:hover strong { color:var(--blue); }
    .time { position:absolute; inset-inline-end:8px; bottom:8px; padding:2px 7px; border-radius:6px; background:rgba(13,20,33,.86); color:#fff; font-size:13px; font-weight:600; line-height:1.5; font-variant-numeric:tabular-nums; }
    .video strong { display:block; margin-top:12px; font:700 16px/1.35 var(--font-display); }
    .num { color:var(--mid); font-weight:600; }
    .text { display:block; margin-top:4px; font-size:14px; line-height:1.55; color:#4a4a55; }
    .video[aria-current] .cover { box-shadow:0 0 0 3px var(--blue); }
    .cta { background:var(--bg); border-top:1px solid var(--border); padding:48px 0; text-align:center; }
    .cta h2 { font-size:26px; font-weight:800; margin-bottom:16px; }
    @media (max-width:900px) { .videos { grid-template-columns:repeat(2,minmax(0,1fr)); } .player { grid-template-columns:minmax(0,1fr); } .bar { padding:18px 20px 20px; } .now p { margin-top:4px; } }
    @media (max-width:560px) {
      .hero { padding:32px 0 36px; }
      .top .lead { flex-basis:100%; }
      .playlist { width:100%; }
      .player { border-radius:14px; }
      .play span { width:64px; height:64px; }
      .videos { grid-template-columns:1fr; gap:26px; }
    }
    @media (prefers-reduced-motion:reduce) { .play span, .cover, .playlist { transition:none; } .playlist:hover { transform:none; } }${rtl ? `
    /* Arabic letters need a little more height */
    .now p, .text { line-height:1.75; }
    .video strong, .playlist strong { line-height:1.55; }
    .step { line-height:1.5; padding-block:9px; }` : ''}
  </style>
  <!-- Google Ads tag and Meta Pixel load from consent.js -->
  <script src="/consent.js" defer></script>
  <script src="/track.js" defer></script>
  <script src="/contact.js" defer></script>
  <script src="/setup-call.js" defer></script>
  <link rel="stylesheet" href="/lang-menu.css" />
  <link rel="stylesheet" href="/css/animations.css" />
</head>
<body>
${nav}

<main>
<header class="hero"><div class="container">
  <h1>${page.heading}</h1>
  <div class="top">
    <p class="lead">${page.lead(count)}</p>
    <a class="playlist" href="https://www.youtube.com/playlist?list=${page.playlist}" target="_blank" rel="noopener">
      <svg viewBox="0 0 28 20" width="42" height="30" aria-hidden="true"><rect width="28" height="20" rx="5" fill="#fff"/><path d="M11.2 5.7v8.6l7.4-4.3z" fill="#e00000"/></svg>
      <span><strong>${page.playlistTitle}</strong><small>${page.playlistText(count)}</small></span>
    </a>
  </div>
  <div class="player" id="player">
    <div class="stage" id="stage">
      <img src="/${page.covers}/${firstSlug}-lg.webp" alt="" width="1280" height="720" />
      <button class="play" type="button" aria-label="${page.play}: ${esc(firstName)}"><span><svg viewBox="0 0 24 24" width="30" height="30" aria-hidden="true"><path fill="currentColor" d="M8 5.6v12.8c0 .8.9 1.3 1.6.8l10-6.4c.6-.4.6-1.3 0-1.7l-10-6.3C8.9 4.3 8 4.8 8 5.6z"/></svg></span></button>
    </div>
    <div class="bar">
      <div class="now" aria-live="polite"><h2 id="now-title">1. ${esc(firstName)}</h2><p id="now-text">${esc(firstText)}</p></div>
      <div class="steps"><button class="step" id="prev" type="button" disabled>${page.previous}</button><button class="step next" id="next" type="button">${page.next}</button></div>
    </div>
  </div>
  <p class="note">${page.note}</p>
</div></header>

<div class="container">
  <div class="jump" role="navigation" aria-label="${page.topics}">${page.sections.map(([id, name]) => `<a href="#${id}">${esc(name)}</a>`).join('')}</div>
${sections}
</div>

<section class="cta"><div class="container">
  <h2>${page.ctaTitle}</h2>
  <a href="https://portal.flexdays.app/register" class="btn btn-primary">${page.cta}</a>
</div></section>
</main>

${footer}
<script>
  // Cards are plain YouTube links; with JavaScript they play in the player on this page instead.
  (() => {
    const cards = [...document.querySelectorAll('.video')];
    const player = document.getElementById('player');
    const stage = document.getElementById('stage');
    const title = document.getElementById('now-title');
    const text = document.getElementById('now-text');
    const prev = document.getElementById('prev');
    const next = document.getElementById('next');
    let current = 0;

    const nameOf = card => card.querySelector('strong').textContent.trim();

    const show = i => {
      current = i;
      const card = cards[i];
      title.textContent = nameOf(card);
      text.textContent = card.querySelector('.text').textContent;
      cards.forEach(c => c.removeAttribute('aria-current'));
      card.setAttribute('aria-current', 'true');
      prev.disabled = i === 0;
      next.disabled = i === cards.length - 1;
    };

    const play = i => {
      show(i);
      const frame = document.createElement('iframe');
      frame.src = 'https://www.youtube-nocookie.com/embed/' + cards[i].dataset.video + '?autoplay=1&rel=0&playsinline=1${page.playerOptions}';
      frame.title = nameOf(cards[i]);
      frame.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
      frame.referrerPolicy = 'strict-origin-when-cross-origin';
      frame.allowFullscreen = true;
      stage.replaceChildren(frame);
      history.replaceState(null, '', '#' + cards[i].id);
    };

    const toPlayer = () => {
      const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
      player.scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block: 'start' });
    };

    cards.forEach((card, i) => card.addEventListener('click', e => {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return; // let people open YouTube in a new tab
      e.preventDefault();
      play(i);
      toPlayer();
    }));
    stage.querySelector('.play').addEventListener('click', () => play(current));
    prev.addEventListener('click', () => play(current - 1));
    next.addEventListener('click', () => play(current + 1));

    // A link such as ${page.path}#request-leave opens with that video ready in the player.
    const linked = cards.findIndex(c => '#' + c.id === location.hash);
    if (linked > 0) {
      show(linked);
      stage.querySelector('img').src = '/${page.covers}/' + cards[linked].id + '-lg.webp';
      stage.querySelector('.play').setAttribute('aria-label', '${page.play}: ' + nameOf(cards[linked]));
      addEventListener('load', () => player.scrollIntoView({ block: 'start' }));
    } else {
      show(0);
    }
  })();
</script>
<script src="/lang-menu.js" defer></script>
<script src="/js/main.js" defer></script>
</body>
</html>
`;

writeFileSync(join(root, page.file), html);
console.log(`${page.file}: ${count} videos in ${page.sections.length} sections`);
}
