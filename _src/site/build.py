#!/usr/bin/env python3
"""Builds the Labina gallery site.
usage (from the repo root):  python3 _src/site/build.py        → writes the site into _site/ (what GitHub Pages deploys)
                              python3 _src/site/build.py OUT    → writes it elsewhere (preview)
Only the built site is published: _src, tools and CLAUDE.md never reach labina.app."""
import os, re, shutil, sys, json
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))            # the repo root
SRC = os.path.join(ROOT, '_src', 'content')              # the apps' original pages (privacy/support text source)
ASSETS = os.path.join(ROOT, '_src', 'assets')            # resized icons + screenshots (webp)
MEDIA = os.path.join(ROOT, '_src', 'media')              # promo films (9:16, with voice) and their covers
BRAND = os.path.join(ROOT, '_src', 'brand')              # logo generator, svg, share images
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, '_site')
PRESS = os.path.join(ROOT, '_src', 'press-files')       # full-res press files + zips, copied to /press/files/
DOMAIN = 'https://labina.app'
EMAIL = 'support@labina.app'
YEAR = '٢٠٢٦'
import hashlib
sys.path.insert(0, HERE)
from extra import *
import gallery as G
VER = hashlib.md5(open(os.path.join(HERE,'style.css'),'rb').read()).hexdigest()[:8]
COUNTER = 'https://count.labina.app'
GMAIL = r'[\w.+-]+@gmail\.com'  # the original app pages carry an old personal address; the site shows support@ instead
EULA = 'https://www.apple.com/legal/internet-services/itunes/dev/stdeula/'

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Noto+Kufi+Arabic:wght@500;600;700'
         '&family=Noto+Naskh+Arabic:wght@400;600;700&display=swap" rel="stylesheet">'
         # the owner's signature R◆ALJ◉HANI is set in Montserrat Medium (the owner's identity rule); only its letters load
         '<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@500&text=RALJOHNI&display=swap" rel="stylesheet">')

# the Labina identity: square-kufic wordmark + mark (see _src/brand)
sys.path.insert(0, BRAND)
import logo as _logo
from kufic import word as _word
def _cells(cells, gold, cls_ink='ink', cls_lamp='lamp'):
    U, G, R = _logo.U, _logo.G, _logo.R
    return ''.join(f'<rect class="{cls_lamp if p in gold else cls_ink}" x="{p[0]*U+G/2:.1f}" y="{p[1]*U+G/2:.1f}" width="{U-G:.1f}" height="{U-G:.1f}" rx="{R}"/>' for p in sorted(cells | gold))
MARK = (f'<svg class="mk" viewBox="0 0 30 30" aria-hidden="true">{_cells(_logo.MARK_C, _logo.MARK_G)}</svg>')
_wc, _wd = _word(); _wc = {(x, y-1) for x, y in _wc}; _wd = {(x, y-1) for x, y in _wd}
WORDMARK = f'<svg class="wm" viewBox="{_logo.VB}" role="img" aria-label="لَبِنَة">{_cells(_wc, _wd)}{_logo.harakat(cls="hk")}</svg>'
# «الدار والصانع» (owner's choice, 1 Dec 2026): Labina's wordmark, a gold hairline, then «بواسطة» and the owner's
# R signature R◆ALJ◉HANI — the mini seal of the owner's personal identity stands for the O. Colours are the owner's: gold #C2A878, green #29504D.
_MINI_SEAL = ('<svg class="rj-o" viewBox="0 0 400 400" aria-hidden="true"><circle cx="200" cy="200" r="196" fill="#29504D"/>'
              '<circle cx="200" cy="200" r="170" fill="none" stroke="#C2A878" stroke-width="12"/>'
              '<polygon points="340,200 200,340 60,200 200,60" fill="none" stroke="#C2A878" stroke-width="14"/>'
              '<polygon points="299,101 299,299 101,299 101,101" fill="none" stroke="#C2A878" stroke-width="14"/>'
              '<circle cx="200" cy="200" r="34" fill="#C2A878"/></svg>')
def maker_sig(by):
    return (f'<span class="maker"><span class="maker-rule" aria-hidden="true"></span><span class="maker-by">{by}</span>'
            f'<span class="rj" dir="ltr" lang="en" role="img" aria-label="R. Aljohani"><span class="rj-r">R</span>'
            f'<span class="rj-d"></span>ALJ{_MINI_SEAL}HANI</span></span>')
FAVICON = _logo.mark('#ECEDEA', '#EDB230', '#0E1110', pad=7)

APPS = {
 'mizan': dict(
   no='١', name='ميزان', latin='Mizan', year='٢٠٢٦',
   tag='الصق رسالة البنك، واعرف كم تقدر تصرف اليوم.',
   meta='تطبيق لآيفون وآيباد، وقريبًا على Google Play', play=None,
   store='https://apps.apple.com/app/id6808957329',
   about=['تطبيق ميزانية عربي. تلصق رسالة البنك فيسجّل المصروف بنفسه، ويقول لك كم تقدر تصرف اليوم.',],
   features=['يقرأ رسائل البنك وكشوف الحساب (PDF وCSV) وصور الفواتير على جهازك.',
             'تصحيحك لتصنيف تاجر يصير قاعدة، تراها وتعدّلها متى شئت.',
             'يتابع ميزانياتك وأهدافك والتزاماتك من أقساط وقروض وجمعيات، وزكاتك.',
             'اسأل دفترك كما تفكّر: «مطاعم هذا الشهر»، وصدّر ما تراه ملف إكسل.',
             'بياناتك المالية لا تغادر جهازك، ومزامنة iCloud اختيارية تذهب إلى حسابك أنت.'],
   shots=[('mizan-02-today','كم تقدر تصرف اليوم'),('mizan-01-sms','من رسالة البنك إلى مصروف'),
          ('mizan-04-budgets','سقوف الميزانية'),('mizan-07-zakat','الزكاة بالنصاب والحول'),('mizan-09-widgets','الودجتات')],
   phone=False, docs=['support','privacy','terms'], subs=True),
 'sana': dict(
   no='٢', name='سنا', latin='Sana', year='٢٠٢٦',
   tag='أسماء الله الحسنى: معناها وشواهدها ونصيبك منها.',
   meta='تطبيق لآيفون وآيباد وساعة Apple وأندرويد', play='https://play.google.com/store/apps/details?id=com.rayanaljohani.sana',
   store='https://apps.apple.com/app/id6812705355',
   about=['تطبيق لأسماء الله الحسنى يعرّفك بربك من خلال أسمائه: معنى كل اسم، وشواهده، ونصيبك منه عملًا في يومك.'],
   features=['سماء من الأسماء تتنقل فيها، وتتحول إلى قائمة مرتبة متى احتجت.',
             'سبحة تظهر في الجزيرة الديناميكية وشاشة القفل ومركز التحكّم، وتطبيق للساعة.',
             'تسع وتسعون لوحة بخط الثلث، وكل سطر منقول تحته عزوه، والآيات برسم مصحف المدينة.',
             'تذكير باسم اليوم، وأدوات للشاشة الرئيسية وشاشة القفل.',
             'يعمل كاملًا دون إنترنت، ولا يجمع عنك أي بيانات.'],
   shots=[('sana-01-sky','سماء الأسماء'),('sana-03-name','الاسم يُكتب أمامك'),('sana-05-amal','نصيبك من الاسم عملًا'),
          ('sana-06-mihrab','بطاقة المحراب'),('sana-08-island','السبحة في الجزيرة الديناميكية')],
   phone=False, docs=['support','privacy','terms','accessibility'], subs=False),
 'midmak': dict(
   no='٣', name='مدماك', latin='Midmak', year='٢٠٢٦',
   tag='دفتر بناء بيتك، من الحفر إلى المفتاح.',
   meta='تطبيق لآيفون وآيباد', play=False,
   store='https://apps.apple.com/app/id6820624449',
   about=['تطبيق آيفون وآيباد للمالك الذي يبني بيته بنفسه: كل ريال مسجّل، وكل اتفاق محفوظ، وحقك واضح، من الحفر إلى المفتاح.'],
   features=['المصروفات والمقاولون والعمالة اليومية في دفتر واحد.',
             'صور الموقع والفواتير والمستندات في مكان واحد.',
             'تسجيل المصروف بصوتك، وتذكير بالمواعيد والدفعات.',
             'بياناتك على جهازك وفي حسابك الخاص على iCloud.'],
   shots=[('midmak-01-home','كل ريال مسجّل'),('midmak-02-pay','قبل ما تدفع'),('midmak-03-contractor','حساب المقاول'),
          ('midmak-04-wall','جدار البيت'),('midmak-05-scan','قراءة الفاتورة')],
   phone=False, docs=['support','privacy','terms'], subs=True),
 'sakan': dict(
   no='٤', name='سَكَن', latin='Sakan', year='٢٠٢٦',
   tag='شاشة البيت حين لا يشاهد أحد شيئًا.',
   meta='لتلفزيونات أندرويد وويندوز', play=False,
   store=None, apk=SAKAN_APK,
   about=['شاشة توقف لتلفزيونات أندرويد تعرف يومك: تتبدّل مشاهدها مع أوقات الصلاة في مدينتك، وتعرض التقويم الهجري والميلادي والطقس والمباريات وصور العائلة، وتنبّهك فوق القنوات حين يقترب الأذان. وله نسخة شاشة توقف لويندوز.'],
   features=['مشاهد ليومك: لوحة المدينة وأوقات الصلاة، وقرص اليوم، والتقويم الهجري والميلادي، والطقس، ورمضان، وسكون الليل.',
             'آية اليوم في صفحة مصحف، وتحتها تفسير السعدي بنصّه ورقم صفحته؛ ومشاهد «الأسماء الحسنى» بخط الثلث، و«حديث اليوم» من الصحيحين، و«الأذكار» صباحًا ومساءً.',
             'حلقة الأربع والعشرين ساعة: لكل جزء من اليوم مشاهده، وحدود الأجزاء تتحرك مع أوقات الصلاة دون أن تضبطها.',
             'مشاهد جديدة: «سماء الليلة» بنجومها وكواكبها، و«ظل العصر»، و«السوق» بالأسهم التي تختارها، و«تتبع الرحلات» حتى تهبط الطائرة؛ و«الحاشية» تشرح الكلمة الغريبة في المشهد بجانبها كحواشي الكتب.',
             'الملعب: مباريات فريقك وجدول الترتيب، و«على الهواء» حين تتزامن المباريات، ومنصة الهدّافين وحصاد الجولة.',
             'ألبوم البيت والملصقات والمواعيد تكتبها من جوالك عبر رابط على شبكة البيت، بلا تطبيق ولا حساب.',
             'تنبيه هادئ فوق القنوات قبل الأذان بشكل تختاره من ستة، والأذان بالصوت عند دخول الوقت، وتذكير الجمعة، وتنبيه بخطر الطقس القريب، ومؤقت مشاهدة برقم سري؛ وكلها متوقفة حتى تفعّلها.',
             'أوقات الصلاة بتقويم أم القرى تُحسب في الجهاز نفسه، بلا إعلانات ولا حسابات ولا تتبّع.'],
   shots=[('sakan-01-city','لوحة المدينة'),('sakan-02-dial','قرص اليوم'),('sakan-03-calendar','التقويم'),
          ('sakan-04-weather','الطقس'),('sakan-05-ramadan','رمضان'),('sakan-06-ayah','آية اليوم')],
   tv=True, phone=False, docs=['support','privacy','terms'], subs=False),
 'mihrab': dict(
   no='٥', name='مِحراب', latin='Mihrab', year='٢٠٢٦',
   tag='مواقيت الصلاة والإقامة على شاشة المسجد، تُقرأ من آخر الصف.',
   meta='لتلفزيونات أندرويد وفاير تي في وويندوز، ويُطلب بالبريد', play=False,
   store=None, request=True,
   about=['تطبيق تلفاز يعرض مواقيت الصلاة والأذان والإقامة في المساجد والمنازل والجهات. يُقرأ من آخر المسجد في ثانية، ويعمل دون إنترنت بعد إعداده، ويُدار من الجوال.'],
   features=['مواقيت أم القرى، ولكل صلاة قاعدة إقامتها: بعد الأذان بدقائق، أو في وقت ثابت.',
             'حالات اليوم كلها على الشاشة: اقتراب الأذان، والأذان، والعدّ للإقامة، والصلاة، والجمعة بأذانيها وخطبتها.',
             'المواسم: رمضان بالإفطار والإمساك والتراويح، والعيدان، ويوم عرفة، وعاشوراء.',
             'إعلانات المسجد، والجنائز باسم المتوفى، وصلاة الكسوف والاستسقاء بموعدها.',
             'ثيمات بطابع المساجد: مدني، ونجدي، وأندلسي، وعثماني، وحديث، أو ثيم من لون جهتك.',
             'يُعدّ من الجوال، أو بالريموت من التلفاز نفسه، أو بفلاش USB لمسجد بلا شبكة.'],
   shots=[('mihrab-01-preadhan','اقترب الأذان'),('mihrab-02-adhan','الأذان'),('mihrab-03-iqama','العدّ للإقامة'),
          ('mihrab-04-announce','إعلانات المسجد'),('mihrab-05-ramadan','رمضان'),('mihrab-06-eid','العيد')],
   tv=True, phone=False, docs=['support','privacy','terms'], subs=False),
 'hamish': dict(
   no='٦', name='هامِش', latin='Hamish', year='٢٠٢٦',
   tag='اقرأ كتبك ومستنداتك، وظلّل وعلّق واستمع وابحث فيها، على جهازك.',
   meta='تطبيق لآيفون وآيباد، وقريبًا على Google Play', play=None,
   store='https://apps.apple.com/app/id6839603975',
   about=['قارئ للكتب والمستندات، صُمّم للعربية أولًا وللإنجليزية معها. يقرأ كل صيغة تقريبًا، ويدعك تعلّق في الهامش كما على الورق، ويعمل كله على جهازك: لا حساب ولا إعلانات ولا تتبّع.'],
   features=['يقرأ EPUB وPDF وTXT وMarkdown وHTML وWord وFB2 والقصص المصوّرة والصور.',
             'ظلّل بستة ألوان، واكتب ملاحظة أو وسمًا، واكتب بالقلم على صفحات PDF، وسجّل ملاحظة صوتية تتحول إلى نص.',
             'صوّر صفحات الكتاب فيستخرج نصها بالعربية والإنجليزية، فتبحث فيه وتنسخه.',
             'بحث يفهم العربية، فلا يضرّه التشكيل ولا الهمزات، في الكتاب الواحد وفي مكتبتك كلها.',
             'يقرأ لك الكتاب بصوت الجهاز ويظلّل الجملة المقروءة، ويستمر والشاشة مطفأة.',
             'أدوات للمستندات: دمج ملفات PDF وتقسيمها وتدوير صفحاتها، وتعبئة النماذج والتوقيع.'],
   shots=[('hamish-01-listen','الاستماع إلى الكتاب'),('hamish-02-search','بحث يفهم العربية'),('hamish-03-echoes','ملاحظاتك في كتب أخرى'),
          ('hamish-04-thread','خيط القراءة'),('hamish-05-quote','بطاقة اقتباس'),('hamish-06-bookcard','بطاقة الكتاب')],
   tv=False, phone=True, docs=['support','privacy','terms'], subs=False),
 'satr': dict(
   no='٧', name='سطر', latin='Satr', year='٢٠٢٦',
   tag='دفتر حقيقي في جهازك: اطوِه فترى غلافه، وافتحه فتكتب على ورقه.',
   meta='قريبًا لأندرويد والأجهزة القابلة للطي، والآيفون قيد البناء', play=False,
   store=None, soon=('قريبًا', 'Coming soon'),
   about=['دفتر كتابة بخط اليد صُنع للأجهزة القابلة للطي. حين يكون الجهاز مطويًّا ترى على الشاشة الخارجية غلاف دفترك بجلده وشريطه المطاطي، وحين تفتحه ينفتح الدفتر معه. كل ما تكتبه يبقى على جهازك، بلا حساب ولا إعلانات.'],
   features=['أقلام حقيقية الطابع: رصاص بحبيبات تتبع ألياف الورق، وقلم حبر رفيع، وريشة خطّ عربي، وقلم تظليل.',
             'يتغير عرض الخط مع ضغط القلم، والحبر الطازج يلمع ثم يجف، وممحاة تقصّ ما تمرّ عليه فقط.',
             'ورق مسطّر ومربعات ونقاط، وورق كورنيل، وورق للخط العربي.',
             'الورقة تلتف حول نفسها وتتبع إصبعك، وشريط العلامة يرفرف بالأوراق إلى صفحتك.',
             'صمّم الغلاف من جلد وقماش وكرتون، وألصق الصور وختم التاريخ بالميلادي والهجري.',
             'فهرس يبحث فيما كتبت، وتصدير الصفحة أو الدفتر كله PDF، وقفل بالبصمة.'],
   shots=[('satr-01-cover','الغلاف على المكتب'),('satr-02-open','الدفتر مفتوح'),('satr-03-flip','تقليب الصفحة'),('satr-04-contents','الفهرس')],
   tv=True, shape=(1280, 960), phone=False, docs=['support','privacy','terms'], subs=False),
 'safoof': dict(
   no='٨', name='سفوف', latin='Safoof', year='٢٠٢٦',
   tag='دواؤك في وقته، لك ولمن ترعاه.',
   meta='تطبيق لآيفون وآيباد، وقريبًا على Google Play', play=None,
   store='https://apps.apple.com/app/id6840886751',
   about=['تطبيق لتذكير الدواء وإدارته، بالعربية أولًا. يذكّرك بدوائك في وقته، ويسهل على كبار السن، ويجمع أدويتك وأدوية من ترعاه في مكان واحد. وهو أداة تذكير وتنظيم، وليس جهازًا طبيًّا: لا يشخّص ولا يحدد جرعة، ولا يغني عن الطبيب أو الصيدلي.'],
   features=['إشعار في الموعد، ثم إنذار يرنّ إن لم تُسجَّل الجرعة. وأنت من يحدد أهمية موعد كل دواء.',
             '«جاهزية التذكير»: فحص يخبرك إن كان في هاتفك ما قد يوقف التذكير، كتوفير البطارية أو صوت مكتوم، ومع كل مشكلة زر يصلحها.',
             'واجهة مبسّطة لكبار السن: خط كبير، وشاشة واحدة، وزر واحد: «أخذت الدواء».',
             'مواعيد بساعة محددة أو مع يومك: بعد الفطور، قبل النوم. وتنبيه قبل أن تنفد العلبة.',
             'تدير من هاتفك أدوية طفلك أو أحد والديك، في ملف مستقل لكل واحد.',
             'بلا حساب ولا إعلانات ولا تتبّع، وبياناتك مشفّرة على هاتفك.'],
   shots=[('safoof-01-today','شاشة اليوم'),('safoof-05-senior-mode','وضع كبار السن'),('safoof-02-medicines','قائمة الأدوية'),
          ('safoof-06-family','العائلة'),('safoof-08-doctor-report','تقرير للطبيب')],
   phone=True, docs=['support','privacy','terms','delete'], subs=False),
 'rpmo': dict(
   no='٩', name='R.PMO', latin='R.PMO', year='٢٠٢٦',
   tag='خطّط، تابِع، اجتمِع، أنجِز.',
   meta='تطبيق لآيفون وآيباد وماك، ولويندوز بطلب بالبريد', play=False,
   store='https://apps.apple.com/app/id6768778318', win_mail=True,
   about=['برنامج لإدارة المشاريع والمهام على آيفون وآيباد وماك. يجمع مشاريعك في مخطط زمني ولوحة بطاقات، ومتابعاتك واجتماعاتك في مركز واحد، ويريك حِمل كل شخص، ويُخرج لك ملخصًا تنفيذيًا وتقارير جاهزة. ويعمل كله على جهازك، بلا حساب ولا خادم ولا تحليلات.'],
   features=['مخطط زمني (Gantt) ولوحة بطاقات لمشاريعك ومهامها.',
             'مركز متابعة يجمع المتابعات والاجتماعات في مكان واحد.',
             'لوحة الأشخاص تريك حِمل العمل على كل واحد.',
             'ملخص تنفيذي، وتقارير PDF وExcel.',
             'يعمل على جهازك دون إنترنت، بلا حساب ولا خادم ولا تحليلات، ويُقفل ببصمة الوجه (Face ID).',
             'مجاني، ومزاياه المدفوعة باشتراك شهري أو سنوي، أو بشراء لمرة واحدة، عبر Apple.'],
   shots=[('rpmo-01-overview','النظرة العامة'),('rpmo-02-gantt','المخطط الزمني'),('rpmo-03-kanban','لوحة البطاقات'),
          ('rpmo-04-hub','مركز المتابعة'),('rpmo-05-summary','الملخص التنفيذي')],
   phone=True, docs=['support','privacy','terms'], subs=True),
}
DOCNAMES ={'support': ('الدعم', 'تواصل معنا وأسئلة شائعة'),
            'privacy': ('سياسة الخصوصية', 'ما يجمعه التطبيق، ولا يجمعه'),
            'terms': ('شروط الاستخدام', 'اتفاقية الاستخدام والاشتراكات'),
            'accessibility': ('إمكانية الوصول', 'ما يدعمه التطبيق اليوم'),
            'delete': ('حذف الحساب', 'حذف بياناتك وحسابك')}
DOCNAMES_SUB = {'sakan': {'terms': 'الترخيص والتحميل'}, 'hamish': {'terms': 'الترخيص والاستخدام'},
                'satr': {'terms': 'الترخيص والاستخدام'}, 'mihrab': {'terms': 'الترخيص والتحميل'},
                'safoof': {'terms': 'الترخيص والاستخدام'}, 'rpmo': {'terms': 'الترخيص والاشتراكات'}}
def docsub(k, d, en=False):
    return (DOCNAMES_EN_SUB if en else DOCNAMES_SUB).get(k, {}).get(d) or (DOCNAMES_EN if en else DOCNAMES)[d][1]

def notice(a, en=False):
    """the pill on a work: «soon» before launch"""
    if a.get('request'): return f' <em class="pill ready">{"Ready" if en else "جاهز"}</em>'
    if not a['store'] and not a.get('apk'): t = 'Soon' if en else 'قريبًا'
    else: return ''
    return f' <em class="pill">{t}</em>'

def shot_img(a, s, alt, rel):
    """a screen: phones are 660×1434, TV scenes 1280×720"""
    w, h = a.get('shape') or ((1280, 720) if a.get('tv') else (660, 1434))
    return f'<img src="{rel}assets/{s}.webp" alt="{alt}" loading="lazy" width="{w}" height="{h}">'

def get_btn(k, a, en, line=True):
    """the catalogue's second button: the store, or for Sakan its download and install notes"""
    cls = 'btn line' if line else 'btn'
    if a.get('apk'): return f'<a class="{cls}" href="{k}/#install">{"Download for TV" if en else "التحميل للتلفاز"}</a>'
    if a['store']: return f'<a class="{cls}" href="{a["store"]}">App Store</a>'
    if a.get('request'): return f'<a class="{cls}" href="{k}/#request">{"Request by email" if en else "اطلبه بالبريد"}</a>'
    soon = a.get('soon', ('قريبًا على App Store', 'Coming soon'))[1 if en else 0]
    return f'<span class="btn" aria-disabled="true">{soon}</span>'

REQUEST = {
 'ar': dict(kicker='إعلان من الشاشة', board='إعلان', head='مِحراب جاهز',
            line='لمسجدكم أو بيتكم أو جهتكم. اطلبوه بالبريد، ونردّ عليكم بما يلزم لتركيبه.',
            h='جاهز، ويُطلب بالبريد',
            intro='هذه الشاشة تعمل بساعة جهازك الآن، كما سيعمل مِحراب على شاشة مسجدكم. ولا متجر له بعد: من أراده كتب إلينا، فكان طلبه أول سطر في مسجد جديد.',
            ask='اذكروا في رسالتكم:', items=['الجهة: مسجد، أو بيت، أو جهة عمل.', 'المدينة، لتُضبط عليها المواقيت.', 'عدد الشاشات ونوعها: تلفاز أندرويد، أو فاير تي في، أو ويندوز.'],
            btn='اكتب طلب مِحراب', subj='طلب مِحراب',
            body='السلام عليكم،\n\nأرغب في مِحراب.\n\nالجهة (مسجد / بيت / جهة عمل): \nالمدينة: \nعدد الشاشات: \nنوع الجهاز (تلفاز أندرويد / فاير تي في / ويندوز): \n',
            note='يفتح الزر بريدك برسالة جاهزة الحقول، إلى', locale='ar-SA-u-ca-islamic-umalqura-nu-arab', clock='ar-SA-u-nu-arab', label='شاشة مِحراب: الساعة الآن والتاريخ الهجري، وإعلان بأن البرنامج جاهز'),
 'en': dict(kicker='An announcement from the screen', board='Announcement', head='Mihrab is ready',
            line='For your mosque, home or organisation. Request it by email, and we will reply with what you need to set it up.',
            h='Ready, and requested by email',
            intro='This screen is running on your device\'s clock right now, the way Mihrab will run on your mosque\'s screen. It has no store yet: whoever wants it writes to us, and their request becomes the first line in a new mosque.',
            ask='In your message, tell us:', items=['Where it goes: a mosque, a home or an organisation.', 'The city, so the times are set for it.', 'How many screens, and which: Android TV, Fire TV or Windows.'],
            btn='Write a Mihrab request', subj='Mihrab request',
            body='Hello,\n\nI would like Mihrab.\n\nFor (mosque / home / organisation): \nCity: \nNumber of screens: \nDevice (Android TV / Fire TV / Windows): \n',
            note='The button opens your email with the fields ready, to', locale='en-u-ca-islamic-umalqura', clock='en-GB', label='A Mihrab screen: the time now, the Hijri date, and an announcement that the app is ready'),
}

def request_block(lang, k):
    """for a work that is ready but has no store: a live mini screen in the work's own voice, and a pre-filled email request"""
    t = REQUEST[lang]
    href = f'mailto:{EMAIL}?subject={quote(t["subj"])}&body={quote(t["body"].replace(chr(92) + "n", chr(10)))}'
    return f'''<section class="request dark" id="request" aria-labelledby="rq-h"><div class="wrap rq-in">
  <figure class="rq-tv" role="img" aria-label="{t['label']}">
    <div class="rq-screen" data-locale="{t['locale']}" data-clock="{t['clock']}">
      <div class="rq-top"><span class="rq-date"></span><span class="rq-time" dir="ltr"></span></div>
      <div class="rq-arch"><span class="rq-board">{t['board']}</span><b>{t['head']}</b><span class="rq-line">{t['line']}</span></div>
      <div class="rq-ticker"><span>labina.app/mihrab</span><span dir="ltr">{EMAIL}</span></div>
    </div>
  </figure>
  <div class="rq-text"><p class="kicker">{t['kicker']}</p><h2 id="rq-h">{t['h']}</h2><p>{t['intro']}</p>
    <p class="rq-ask">{t['ask']}</p><ol class="steps">{''.join(f'<li>{i}</li>' for i in t['items'])}</ol>
    <p><a class="btn" href="{href}">{t['btn']}</a></p>
    <p class="rq-note">{t['note']} <a href="mailto:{EMAIL}" dir="ltr">{EMAIL}</a></p></div>
</div></section>
<script>(function(){{var s=document.querySelector('.rq-screen');if(!s||!window.Intl)return;
var d=new Intl.DateTimeFormat(s.dataset.locale,{{weekday:'long',day:'numeric',month:'long',year:'numeric'}}),
c=new Intl.DateTimeFormat(s.dataset.clock,{{hour:'2-digit',minute:'2-digit',hour12:false}}),
td=s.querySelector('.rq-date'),tt=s.querySelector('.rq-time');
function tick(){{var n=new Date();try{{td.textContent=d.format(n)}}catch(e){{}}tt.textContent=c.format(n)}}
tick();setInterval(tick,15000);}})();</script>'''

TICKET = {
 'ar': dict(kicker='تذكرة المعرض', h='الدخول مجاني، لكل القاعات.',
            sub='لا رسوم لتنزيل أي عمل من أعمال لبنة. ستة منها مجانية بكاملها، وثلاثة مجانية أيضًا، وفيها لمن شاء جناح خاص بمزايا إضافية.',
            stamp='تذكرة دخول', house='معرض لبنة', price='مجانًا', cur='٠ ريال', valid='صالحة لكل القاعات التسع، ولا تنتهي.',
            g1='مجانية بالكامل', g1s='كل ما فيها لك، بلا اشتراك.',
            g2='مجانية، ولها جناح خاص', g2s='الأساس مجاني. والمزايا الإضافية باشتراك أو شراء داخل التطبيق، لمن شاء.',
            label='تذكرة دخول المعرض: صفر ريال', free='الدخول مجاني', wing='وفيه جناح خاص باشتراك'),
 'en': dict(kicker='Gallery ticket', h='Entry is free, to every room.',
            sub='No Labina work costs anything to download. Six are free in full, and three are free too, with a private wing of extra features for whoever wants it.',
            stamp='Admission', house='Labina gallery', price='Free', cur='0 SAR', valid='Valid for all nine rooms, and it never expires.',
            g1='Free in full', g1s='Everything in it is yours, no subscription.',
            g2='Free, with a private wing', g2s='The core is free. Extra features come by subscription or in-app purchase, if you want them.',
            label='Gallery admission ticket: zero riyals', free='Free entry', wing='with a private wing by subscription'),
}

def ticket_block(lang, rel):
    """the gallery ticket: every work is free; those with subs=True also have a paid 'private wing'"""
    t = TICKET[lang]; en = lang == 'en'
    def chip(k):
        n = APPS_EN[k]['name'] if en else APPS[k]['name']
        return f'<a class="tk-chip" href="{rel}{"en/" if en else ""}{k}/" style="--app:var(--{k})"><img src="{rel}assets/{k}-icon.webp" alt="" width="28" height="28">{n}</a>'
    free = ''.join(chip(k) for k, a in APPS.items() if not a.get('subs'))
    wing = ''.join(chip(k) for k, a in APPS.items() if a.get('subs'))
    return f'''<section class="section ticket-sec" id="ticket" aria-labelledby="tk-h"><div class="wrap">
  <p class="tk-kicker">{t['kicker']}</p><h2 id="tk-h">{t['h']}</h2><p class="sub">{t['sub']}</p>
  <div class="ticket">
    <div class="tk-main" role="img" aria-label="{t['label']}">
      <span class="tk-stamp">{t['stamp']}</span><span class="tk-house">{t['house']}</span>
      <p class="tk-price"><b>{t['price']}</b><span>{t['cur']}</span></p>
      <p class="tk-valid">{t['valid']}</p>
    </div>
    <div class="tk-stub">
      <div class="tk-group"><h3>{t['g1']}</h3><p>{t['g1s']}</p><div class="tk-chips">{free}</div></div>
      <div class="tk-group wing"><h3>{t['g2']}</h3><p>{t['g2s']}</p><div class="tk-chips">{wing}</div></div>
    </div>
  </div>
</div></section>
'''

def entry_fee(lang, k, rel):
    """the room's small ticket under its label"""
    t = TICKET[lang]; a = APPS[k]
    txt = t['free'] + (f'<span>، {t["wing"]}</span>' if lang == 'ar' and a.get('subs') else f'<span>, {t["wing"]}</span>' if a.get('subs') else '')
    return f'<a class="entry-fee" href="{rel}{"en/" if lang == "en" else ""}#ticket">{txt}</a>'

def install_block(lang):
    t = INSTALL[lang]
    return (f'<h2 class="h2" id="install" style="margin-top:44px">{t["h"]}</h2><p>{t["intro"]}</p>'
            f'<ol class="steps">{"".join(f"<li>{s}</li>" for s in t["steps"])}</ol>'
            f'<p>{t["alt"]}</p>'
            f'<p>{t["win"]} <a href="{mailto(t["win_subj"])}" class="latin">{EMAIL}</a></p>')

def film_block(k, lang, src):
    """the screening room: the 9:16 promo under the work's lamp; plays with sound on demand"""
    f = FILMS[k][lang]; secs = FILMS[k]['secs']
    dur = f'٠:{str(secs).translate(str.maketrans("0123456789","٠١٢٣٤٥٦٧٨٩"))}' if lang == 'ar' else f'0:{secs}'
    play = 'شغّل العرض' if lang == 'ar' else 'Play the film'
    dur_line = f'بالصوت، ومدته <bdi dir="ltr">{dur}</bdi>' if lang == 'ar' else f'With sound, {dur}'
    return f'''<section class="film dark" id="film" aria-labelledby="film-h"><div class="wrap film-in">
  <div class="film-text"><p class="kicker">{f["kicker"]}</p><h2 id="film-h">{f["hook"]}</h2><p>{f["body"]}</p>
    <p class="film-dur">{dur_line}</p></div>
  <div class="film-stage"><i class="film-lamp" aria-hidden="true"></i>
    <div class="film-screen"><video src="{src}media/film.mp4" poster="{src}media/cover.jpg" controls playsinline preload="none" aria-label="{f["label"]}"></video>
      <button type="button" class="film-play" hidden><span>{play}</span></button></div></div>
</div></section>
<script>(function(){{var s=document.querySelector('.film-screen'),v=s.querySelector('video'),b=s.querySelector('.film-play');
v.removeAttribute('controls');b.hidden=false;
b.addEventListener('click',function(){{b.hidden=true;v.controls=true;v.play();}});
v.addEventListener('ended',function(){{v.controls=false;b.hidden=false;v.load();}});}})();</script>'''

def film_link(k, lang, rel):
    if k not in FILMS: return ''
    n = APPS[k]['name'] if lang == 'ar' else APPS_EN[k]['name']; s = FILMS[k]['secs']
    t = f'شاهد {n} في {str(s).translate(str.maketrans("0123456789","٠١٢٣٤٥٦٧٨٩"))} ثانية' if lang == 'ar' else f'Watch {n} in {s} seconds'
    return f'<a class="film-link" href="{rel}{k}/#film">{t}</a>'

def read(p): return open(os.path.join(SRC, p), encoding='utf-8').read()
def mailto(subject): return f'mailto:{EMAIL}?subject={quote(subject)}'

def dl_map():
    """every download/request link on the site, by its exact href → [work, kind], for the click tally"""
    m = {}
    for k, a in APPS.items():
        if a.get('store'): m[a['store']] = [k, 'appstore']
        if a.get('play'): m[a['play']] = [k, 'play']
        if a.get('apk'): m[a['apk']] = [k, 'apk']
        if a.get('win_mail'):
            m[mailto('طلب نسخة ويندوز من ' + a['name'])] = [k, 'windows']
            m[mailto('Windows version request: ' + APPS_EN[k]['name'])] = [k, 'windows']
        if a.get('request'):
            for lang in ('ar', 'en'):
                t = REQUEST[lang]
                m[f'mailto:{EMAIL}?subject={quote(t["subj"])}&body={quote(t["body"].replace(chr(92) + "n", chr(10)))}'] = [k, 'email']
    return m
def write(path, html):
    full = os.path.join(OUT, path); os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(html)

T = {
 'ar': dict(nav=('المعرض','الوثائق','تواصل'), skip='انتقل إلى المحتوى', brand='لبنة', navlabel='الموقع',
            foot='© ٢٠٢٦ لبنة. صُنعت هذه الأعمال بعناية، لبنةً لبنة.', quick='روابط سريعة', by='بواسطة', press='الملف الصحفي', switch='English', switch_lang='en'),
 'en': dict(nav=('Gallery','Documents','Contact'), skip='Skip to content', brand='Labina', navlabel='Site',
            foot='© 2026 Labina. Made with care, brick by brick.', quick='Quick links', by='by', press='Press kit', switch='العربية', switch_lang='ar'),
}
STORE_ID = {'mizan': '6808957329', 'sana': '6812705355', 'midmak': '6820624449', 'hamish': '6839603975', 'safoof': '6840886751', 'rpmo': '6768778318'}

def shell(rel, title, desc, body, here=None, app=None, dark_top=False, path='', lang='ar'):
    """rel: prefix back to the site root. path: this page's path from the root (en pages start with en/)."""
    t = T[lang]
    style = f' style="--app:var(--{app});--app-lit:var(--{app}-lit)"' if app else ''
    base = rel + ('en/' if lang == 'en' else '')
    hrefs = [base or './', base + 'docs/', None]
    navh = ''
    for (h, lbl, key) in zip(hrefs, t['nav'], ('', 'docs/', '#contact')):
        if key == '#contact': navh += f'<a href="#contact">{lbl}</a>'
        else: navh += f'<a href="{h}"' + (' aria-current="page"' if key == here else '') + f'>{lbl}</a>'
    ar_path = path[3:] if lang == 'en' else path
    en_path = 'en/' + ar_path
    other = en_path if lang == 'ar' else ar_path
    navh += f'<a class="lang" href="{rel}{other}" hreflang="{t["switch_lang"]}" lang="{t["switch_lang"]}">{t["switch"]}</a>'
    og = f'{DOMAIN}/assets/og-{app or "labina"}.png'
    banner = f'<meta name="apple-itunes-app" content="app-id={STORE_ID[app]}">\n' if app in STORE_ID else ''
    mail_subject = 'لبنة' if lang == 'ar' else 'Labina'
    return f"""<!doctype html>
<html lang="{lang}" dir="{'rtl' if lang == 'ar' else 'ltr'}" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{DOMAIN}/{path}">
<link rel="alternate" hreflang="ar" href="{DOMAIN}/{ar_path}">
<link rel="alternate" hreflang="en" href="{DOMAIN}/{en_path}">
{banner}<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{DOMAIN}/{path}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="{'#0E1110' if dark_top else '#E8EAE8'}" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="{'#0E1110' if dark_top else '#121514'}" media="(prefers-color-scheme: dark)">
<link rel="icon" href="{rel}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{rel}assets/labina-180.png">
{FONTS}
<link rel="stylesheet" href="{rel}style.css?v={VER}">
<script>document.documentElement.classList.remove('no-js')</script>
</head>
<body{style}>
<a class="skip" href="#main">{t['skip']}</a>
<header class="bar{' dark' if dark_top else ''}"><div class="wrap">
  <a class="brand" href="{base or './'}">{MARK}{t['brand']}</a>
  <nav aria-label="{t['navlabel']}">{navh}</nav>
</div></header>
{body}
<footer class="site" id="contact"><div class="wrap">
  <div class="sig">{WORDMARK}{maker_sig(t['by'])}</div>
  <span>{t['foot']}</span>
  <nav aria-label="{t['quick']}"><a href="{base}docs/">{t['nav'][1]}</a><a href="{base}press/">{t['press']}</a><a href="{mailto(mail_subject)}" class="latin">{EMAIL}</a></nav>
</div></footer>
<script>
(function(){{
var M={json.dumps(dl_map(), ensure_ascii=False)};
document.addEventListener('click',function(e){{
  var a=e.target.closest&&e.target.closest('a[href]');if(!a||!window.fetch)return;
  var h=a.getAttribute('href'),m=M[h];
  if(!m){{var x=/^(?:https:\/\/labina\.app\/|(?:\.\.\/)*)?([a-z]+)\/apk\/$/.exec(h);if(x)m=[x[1],'apk']}}
  if(!m)return;
  try{{fetch('{COUNTER}/click/'+m[0]+'/'+m[1],{{method:'POST',keepalive:true,cache:'no-store'}})}}catch(err){{}}
}},true);
}})();
</script>
</body>
</html>
"""

def soon_block(lang, k, wall_cls='wall'):
    s = SOON[lang]
    nm = APPS[k]['name'] if lang == 'ar' else APPS_EN[k]['name']
    subj = f'أخبرني عند إطلاق {nm}' if lang == 'ar' else f'Tell me when {nm} launches'
    return (f'<div class="soon"><div class="soon-wall">{wall_svg(wall_cls)}</div>'
            f'<div class="soon-text"><span class="soon-badge">{s["badge"]}</span><p class="soon-kicker">{s["kicker"]}</p>'
            f'<p class="soon-title">{s["title"]}</p><p class="soon-body">{s["body"].format(n=nm)}</p>'
            f'<a class="btn line" href="{mailto(subj)}">{s["notify"]}</a></div></div>')

def frame(k, rel, alt=True):
    a = APPS[k]
    return f'<div class="frame"><img src="{rel}assets/{k}-icon.webp" width="512" height="512" alt="{"أيقونة " + a["name"] if alt else ""}"></div>'



# ================= visitors' wall =================
ROOM_VW = {
 'ar': lambda n: dict(kicker=f'جدار قاعة {n}', you='أنت اللبنة رقم', back=f'زار قاعة {n}', back2='زائرًا، ولبنتك في جدارها من قبل.',
            body='كل من يدخل هذه القاعة يضع لبنة في جدارها. لا نعرف من أنت؛ نحسب اللبنات، ونعدّ دول الزوار ومدنهم أرقامًا لا تُنشر.', locale='ar-SA', label=f'عدد زوار قاعة {n}'),
 'en': lambda n: dict(kicker=f'The {n} room wall', you='You are brick number', back=f'The {n} room has had', back2='visitors, and your brick is already in its wall.',
            body='Everyone who enters this room lays a brick in its wall. We do not know who you are; we count the bricks, and tally visitors’ countries and cities as numbers we do not publish.', locale='en-US', label=f'{n} room visitors'),
}
VW = {
 'ar': dict(kicker='جدار الزوار', you='أنت اللبنة رقم', back='زار المعرض', back2='زائرًا، ولبنتك في الجدار من قبل.',
            body='كل زائر يضع لبنة في جدار المعرض. لا نعرف من أنت؛ نحسب اللبنات، ونعدّ دول الزوار ومدنهم أرقامًا لا تُنشر.', locale='ar-SA', label='عدد زوار المعرض'),
 'en': dict(kicker="Visitors' wall", you='You are brick number', back='The gallery has had', back2='visitors, and your brick is already in the wall.',
            body='Every visitor lays a brick in the gallery wall. We do not know who you are; we count the bricks, and tally visitors’ countries and cities as numbers we do not publish.', locale='en-US', label='Gallery visitors'),
}
def visitors_wall(lang, room=None):
    """the visitors' wall: the gallery's (room=None) or one work's room, whose last brick takes the room's lamp"""
    v = VW[lang] if room is None else ROOM_VW[lang](APPS[room]['name'] if lang == 'ar' else APPS_EN[room]['name'])
    hit, get, key = ('hit', '', 'labina-brick') if room is None else (f'hit/{room}', f'room/{room}', f'labina-brick-{room}')
    return f"""
<section class="section vwall{' room' if room else ''}" id="visitors" hidden aria-labelledby="vw-h" data-locale="{v['locale']}"><div class="wrap">
  <div class="vw-grid">
    <div class="vw-bricks" role="img" aria-label="{v['label']}"></div>
    <div class="vw-text">
      <p class="vw-kicker">{v['kicker']}</p>
      <h2 id="vw-h" class="vw-title"><span class="vw-lead"></span> <span class="vw-num"></span></h2>
      <p class="vw-tail"></p>
      <p class="vw-body">{v['body']}</p>
    </div>
  </div>
</div></section>
<script>
(function(){{
var sec=document.getElementById('visitors');if(!sec||!window.fetch)return;
var L={{you:{json.dumps(v['you'])},back:{json.dumps(v['back'])},back2:{json.dumps(v['back2'])}}};
var room='{room or ''}',key='{key}',today=new Date().toISOString().slice(0,10),mine=null;
try{{mine=JSON.parse(localStorage.getItem(key)||'null')}}catch(e){{}}
var fresh=!(mine&&mine.d===today);
var src={{}};try{{var u=new URL(location.href),c=u.searchParams.get('c')||u.searchParams.get('utm_campaign')||u.searchParams.get('utm_source');if(c)sessionStorage.setItem('labina-c',c);src.c=c||sessionStorage.getItem('labina-c')||'';src.r=document.referrer?new URL(document.referrer).hostname:''}}catch(e){{}}
fetch('{COUNTER}/'+(fresh?'{hit}':'{get}'),fresh?{{method:'POST',cache:'no-store',body:JSON.stringify(src)}}:{{cache:'no-store'}}).then(function(r){{if(!r.ok)throw 0;return r.json()}}).then(function(j){{
  var n=j&&j.visits;if(typeof n!=='number'||n<1||(room&&j.room!==room))return;
  if(fresh){{mine={{d:today,n:n}};try{{localStorage.setItem(key,JSON.stringify(mine))}}catch(e){{}}}}
  var fmt=new Intl.NumberFormat(sec.getAttribute('data-locale'),{{useGrouping:false}});
  var digits=fmt.format(n).split('');
  var box=sec.querySelector('.vw-bricks');box.innerHTML='';
  digits.forEach(function(d,i){{var b=document.createElement('span');b.className='vw-b'+(i===digits.length-1?' lit':'');b.textContent=d;b.style.setProperty('--i',i);box.appendChild(b)}});
  var g=new Intl.NumberFormat(sec.getAttribute('data-locale')).format(n);
  if(fresh){{sec.querySelector('.vw-lead').textContent=L.you;sec.querySelector('.vw-num').textContent=g;sec.querySelector('.vw-tail').textContent=''}}
  else{{sec.querySelector('.vw-lead').textContent=L.back;sec.querySelector('.vw-num').textContent=g;sec.querySelector('.vw-tail').textContent=L.back2}}
  sec.hidden=false;
  if(fresh&&!matchMedia('(prefers-reduced-motion: reduce)').matches)sec.classList.add('laying');
}}).catch(function(){{}});
}})();
</script>"""

# ---------------- home ----------------
def home():
    works = ''.join(f'''
    <a class="work" href="{k}/" style="--app-lit:var(--{k}-lit)">
      <i class="cone" aria-hidden="true"><i class="beam"></i></i><i class="lamp" aria-hidden="true"></i>
      {frame(k, '', alt=False)}
      <span class="plaque"><span class="no">العمل {a["no"]}، {a["year"]}{notice(a)}</span><b>{a["name"]}</b><span>{a["tag"]}</span></span>
    </a>''' for k, a in APPS.items())
    entries = ''
    for k, a in APPS.items():
        imgs = ''.join(shot_img(a, s, '', '') for s, _ in a['shots'][:3])
        fan = (f'<div class="fan{" tv" if a.get("tv") else ""}" aria-hidden="true">{imgs}</div>' if a['shots']
               else f'<div class="fan wallfan">{wall_svg("wall mini")}</div>')
        store = get_btn(k, a, False)
        entries += f'''
      <article class="entry" style="--app:var(--{k});--app-lit:var(--{k}-lit)">
        {fan}
        <div>
          <div class="label"><div class="no">العمل {a["no"]}، {a["year"]}{notice(a)}</div><h3>{a["name"]}</h3><p class="meta">{a["meta"]}</p></div>
          <p>{a["about"][0]}</p>
          <div class="actions"><a class="btn" href="{k}/">ادخل قاعة {a["name"]}</a>{store}</div>{film_link(k, 'ar', '')}
        </div>
      </article>'''
    body = f'''<main id="main">
<section class="gallery dark" aria-labelledby="hall-h">
  <div class="wrap">
    <h1 id="hall-h">كل تطبيق قطعة، وهذا معرضها.</h1>
    <p class="lede">لبنة استوديو صغير يصنع تطبيقات عربية لآيفون وأندرويد والتلفاز. تسعة أعمال معروضة اليوم، والجدار يتّسع لما بعدها.</p>
    <div class="hall">{works}
    </div>
    <div class="bricks" aria-label="التنقل بين الأعمال">{''.join(f'<button type="button" data-i="{i}" aria-label="العمل {a["no"]}: {a["name"]}"></button>' for i, a in enumerate(APPS.values()))}<span class="ghost-brick" aria-hidden="true"></span></div>
  </div>
</section>

{ticket_block('ar', '')}
<section class="section" aria-labelledby="cat-h"><div class="wrap">
  <h2 id="cat-h">دليل المعرض</h2>
  <p class="sub">لكل عمل قاعته: لقطاته، وقصته، ووثائقه.</p>
  <div class="catalogue">{entries}
  </div>
</div></section>

<section class="section" aria-labelledby="ways-h"><div class="wrap">
  <h2 id="ways-h">ما يجمع هذه الأعمال</h2>
  <p class="sub">تسعة تطبيقات مختلفة، وطريقة صنع واحدة.</p>
  <ul class="principles">
    <li><b>بياناتك على جهازك</b><span>ما تسجّله يُحفظ ويُعالج على جهازك، وما نملك خادمًا يستقبله.</span></li>
    <li><b>بلا حسابات ولا إعلانات</b><span>تفتح التطبيق وتبدأ، ولا نبيع انتباهك لأحد.</span></li>
    <li><b>عربية من أول سطر</b><span>الكلمات والأرقام والاتجاه مصممة للعربية، لا مترجمة إليها.</span></li>
  </ul>
</div></section>

<section class="section"><div class="wrap">
  <div class="teaser">
    <div><h2>الوثائق</h2><p>روابط الدعم وسياسات الخصوصية وشروط الاستخدام لكل الأعمال، في صفحة واحدة.</p></div>
    <a class="btn line" href="docs/">افتح الوثائق</a>
  </div>
</div></section>

{visitors_wall('ar')}
<section class="section" aria-labelledby="contact-h"><div class="wrap">
  <h2 id="contact-h">تواصل</h2>
  <p class="sub">سؤال، أو خطأ وجدته، أو فكرة لعمل قادم؟ نرد عادة خلال يومي عمل.</p>
  <a class="mail" href="{mailto('لبنة')}">{EMAIL}</a>
</div></section>
</main>
<script>
(function(){{var h=document.querySelector('.gallery');if(!h)return;
var rm=matchMedia('(prefers-reduced-motion: reduce)').matches;
if(rm){{h.classList.add('lit')}}else{{var o=new IntersectionObserver(function(e){{if(e[0].isIntersecting){{h.classList.add('lit');o.disconnect()}}}},{{threshold:.3}});o.observe(h)}}
/* corridor (phones): light follows the work in front of you */
var hall=h.querySelector('.hall'),works=[].slice.call(hall.querySelectorAll('.work')),dots=[].slice.call(h.querySelectorAll('.bricks button'));
function set(i){{works.forEach(function(w,j){{w.classList.toggle('on',j===i)}});dots.forEach(function(d,j){{d.classList.toggle('on',j===i);d.setAttribute('aria-current',j===i?'true':'false')}})}}
set(0);
var io=new IntersectionObserver(function(es){{es.forEach(function(e){{if(e.isIntersecting)set(works.indexOf(e.target))}})}},{{root:hall,threshold:.6}});
works.forEach(function(w){{io.observe(w)}});
dots.forEach(function(d,i){{d.addEventListener('click',function(){{works[i].scrollIntoView({{behavior:rm?'auto':'smooth',inline:'center',block:'nearest'}})}})}});
}})();
</script>'''
    write('index.html', shell('', 'لبنة | معرض تطبيقات عربية', 'معرض أعمال لبنة: ميزان وسنا ومدماك وسَكَن ومِحراب وهامِش وسطر وسفوف وR.PMO، تطبيقات عربية لآيفون وأندرويد والتلفاز، مع صفحات الدعم والخصوصية وشروط الاستخدام.', body, here='', dark_top=True))

def fold_block(k, lang, rel, plats=None):
    """a room's foldables section: what the work does on a folding phone, and its screens there"""
    if k not in FOLD: return ''
    f = FOLD[k]; t = f[lang]; ar = lang == 'ar'
    name = APPS[k]['name'] if ar else APPS_EN[k]['name']
    figs = ''.join(f'<figure><img src="{rel}assets/{s}.webp" alt="{c}" loading="lazy" width="{w}" height="{h}"><figcaption>{c}</figcaption></figure>'
                   for s, c, (w, h) in zip(f['shots'], t['caps'], f['size']))
    head = 'على الأجهزة القابلة للطي' if ar else 'On foldables'
    fg = [g for g in G.groups_of(plats or {}) if g[0] in ('android-fold', 'iphone-duo')]
    jump = ''.join(f'<button type="button" class="btn line" data-show-os="{g[0]}">' + (f'شاهده على {g[2]}' if ar else f'See it on {g[3]}') + '</button>'
                   for g in fg) if len(G.groups_of(plats or {})) > 1 else ''
    jump = f'<div class="actions fold-jump">{jump}</div>' if jump else '<div class="fold-jump"></div>'
    kicker = ('يدعم ' if ar else 'Supports ') + t['devices']
    return f'''<section class="fold dark" aria-labelledby="fold-h"><div class="wrap">
  <p class="fold-kicker">{kicker}</p>
  <h2 class="h2" id="fold-h">{head}</h2>
  <p class="fold-lead">{t["lead"]}</p>
  <ul class="fold-list">{''.join(f'<li>{x}</li>' for x in t["features"])}</ul>
  {jump if fg else f'<div class="strip fold-strip" tabindex="0" aria-label="{(name + " على الأجهزة القابلة للطي") if ar else (name + " on foldables")}">{figs}</div>'}
</div></section>'''

# ---------------- exhibit ----------------
def exhibit(k):
    a = APPS[k]; rel = '../'
    figs = ''.join(
        (f'<figure><div class="phone"><img src="{rel}assets/{s}.webp" alt="{c}" loading="lazy" width="416" height="900"></div><figcaption>{c}</figcaption></figure>' if a['phone'] else
         f'<figure>{shot_img(a, s, c, rel)}<figcaption>{c}</figcaption></figure>')
        for s, c in a['shots'])
    if a.get('apk'):
        store = f'<a class="btn" href="{a["apk"]}">حمّل APK للتلفاز</a><a class="btn line" href="#install">طريقة التثبيت</a>'
    else:
        store = (f'<a class="btn" href="{a["store"]}">حمّل من App Store</a>' if a['store']
                 else '<a class="btn" href="#request">اطلبه بالبريد</a>' if a.get('request')
                 else f'<span class="btn line" aria-disabled="true">{a.get("soon", ("قريبًا على App Store",))[0]}</span>')
    if a.get('win_mail'): store += f'<a class="btn line" href="{mailto("طلب نسخة ويندوز من " + a["name"])}">اطلب نسخة ويندوز</a>'
    if a.get('play'): store += f'<a class="btn line" href="{a["play"]}">احصل عليه من Google Play</a>'
    elif a.get('play') is None: store += '<span class="btn line" aria-disabled="true">قريبًا على Google Play</span>'
    docs = ''.join(f'<a class="doc" href="{d}/"><b>{DOCNAMES[d][0]}</b><span>{docsub(k, d)}</span></a>' for d in a['docs'])
    papers = (privacy_card('ar', k, 'privacy/' if 'privacy' in a['docs'] else None) + f'<h2 class="h2" style="margin-top:44px">وثائق {a["name"]}</h2><div class="docs-grid">{docs}</div>'
              if a['docs'] else f'<p class="docs-later">وثائق {a["name"]} (الدعم والخصوصية والشروط) تُنشر يوم إطلاقه.</p>')
    film = film_block(k, 'ar', '') if k in FILMS else ''
    plats = G.load(k, a, APPS_EN[k].get('caps', []), FOLD.get(k))
    body = f'''<main id="main">
<section class="exhibit dark" aria-labelledby="ex-h">
  <div class="wrap">
    <p class="crumbs"><a href="{rel}">المعرض</a> ← قاعة {a["name"]}</p>
    <div class="exhibit-head">
      {frame(k, rel)}
      <div class="label"><div class="no">العمل {a["no"]}، {a["year"]}</div><h1 id="ex-h">{a["name"]}</h1>
        <p class="tag">{a["tag"]}</p><p class="meta">{a["meta"]}</p>{entry_fee('ar', k, rel)}
        <div class="actions">{store}</div></div>
    </div>
    {G.render(k, 'ar', rel, plats, a['name']) if plats else soon_block('ar', k)}
  </div>
</section>
{request_block('ar', k) if a.get('request') else ''}
{fold_block(k, 'ar', rel, plats)}
{film}
<section class="reading"><div class="wrap narrow">
  <h2 class="h2">عن العمل</h2>
  {''.join(f'<p>{p}</p>' for p in a['about'])}
  <ul>{''.join(f'<li>{f}</li>' for f in a['features'])}</ul>
  {install_block('ar') if a.get('apk') else ''}
  {papers}
</div></section>
{visitors_wall('ar', k)}
{G.SCRIPT}
</main>'''
    write(f'{k}/index.html', shell(rel, f'{a["name"]} | معرض لبنة', a['tag'], body, app=k, dark_top=True, path=f'{k}/'))
    if a.get('apk'):  # a short address to type on a phone or computer: labina.app/<k>/apk → the current APK
        write(f'{k}/apk/index.html', f'''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={a["apk"]}"><title>تحميل {a["name"]}</title></head>
<body><p>يبدأ تحميل {a["name"]}… وإن لم يبدأ: <a href="{a["apk"]}">حمّل الملف</a>.</p></body></html>
''')

# ---------------- documents ----------------
def docpage(k, d, inner, desc):
    a = APPS[k]; rel = '../../'
    tabs = f'<a href="../">القاعة</a>' + ''.join(
        f'<a href="../{t}/"' + (' aria-current="page"' if t == d else '') + f'>{DOCNAMES[t][0]}</a>' for t in a['docs'])
    body = f'''<main id="main"><div class="wrap narrow">
<div class="dochead">
  <p class="crumbs"><a href="{rel}">المعرض</a> ← <a href="../">{a["name"]}</a> ← {DOCNAMES[d][0]}</p>
  <div class="who"><img src="{rel}assets/{k}-icon.webp" alt="" width="52" height="52"><div><b>{a["name"]}</b><span>{a["tag"]}</span></div></div>
  <nav class="tabs" aria-label="صفحات {a["name"]}">{tabs}</nav>
</div>
<article class="prose">
{re.sub(GMAIL, EMAIL, inner).strip()}
</article>
</div></main>'''
    write(f'{k}/{d}/index.html', shell(rel, f'{DOCNAMES[d][0]} | {a["name"]}', desc, body, app=k, path=f'{k}/{d}/'))

def contact_box(subject, line='راسلنا بالبريد، ونرد عادة خلال يومي عمل.'):
    return f'<div class="contact"><p>{line}</p><a class="mail" href="{mailto(subject)}">{EMAIL}</a></div>'

def terms(k):
    a = APPS[k]
    if k == 'sakan':  # not on the App Store: its own licence, no Apple EULA
        en = SAKAN_TERMS_EN.replace('{nature}', NATURE_EN[k])
        en = re.sub(r'<h1>.*?</h1>\s*<p class="date">.*?</p>', '', en, flags=re.S).replace('<h2>Contact</h2>', '')
        inner = (SAKAN_TERMS + contact_box('شروط ' + a['name'], 'لأي سؤال عن هذه الشروط')
                 + f'<section class="en" dir="ltr" lang="en"><h2>Terms of Use (English)</h2>{en}</section>')
        return docpage(k, 'terms', inner, f'شروط استخدام {a["name"]}.')
    subs = ''
    if a['subs']:
        product = 'ميزان برو' if k == 'mizan' else 'مدماك بلس'
        subs = f'''<h2>الاشتراكات والمشتريات</h2>
<ul>
<li>التطبيق مجاني للتنزيل، ويقدّم مزايا إضافية باسم «{product}» عبر اشتراك متجدد أو شراء داخل التطبيق.</li>
<li>يتم الدفع من حسابك في Apple عند تأكيد الشراء، وتُعرض لك المدة والسعر قبل التأكيد.</li>
<li>الاشتراك يتجدد تلقائيًا ما لم تُلغه قبل نهاية الفترة الحالية بأربع وعشرين ساعة على الأقل، ويُخصم التجديد خلال الأربع والعشرين ساعة السابقة لنهايتها.</li>
<li>تدير اشتراكك وتلغيه من إعدادات حسابك في App Store: إعدادات الآيفون ← اسمك ← الاشتراكات.</li>
<li>إذا وُجدت تجربة مجانية، فأي جزء غير مستخدم منها يسقط عند الاشتراك.</li>
<li>الاسترجاع تديره Apple وفق سياساتها، ويُطلب من <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>.</li>
</ul>'''
    nature = {
      'mizan': 'ميزان أداة لتنظيم مصاريفك وميزانيتك. الأرقام والتقديرات فيه، ومنها حساب الزكاة، تُبنى على ما تدخله أنت، وهي مساعدة على الفهم لا استشارة مالية أو فتوى. راجع أهل الاختصاص في القرارات المالية والشرعية المهمة.',
      'sana': 'سنا مرجع تعليمي لأسماء الله الحسنى. اجتهدنا في توثيق المعاني والشواهد، وإن وجدت خطأ فأبلغنا لنصحّحه.',
      'midmak': 'مدماك دفتر لتوثيق بناء بيتك وتنظيمه. ما يعرضه من أرقام وتنبيهات يُبنى على ما تدخله أنت، ولا يُغني عن المهندس المشرف أو المحامي أو العقود الموقّعة.',
    }[k]
    inner = f'''<h1>شروط الاستخدام</h1>
<p class="date">تاريخ السريان: ٩ أكتوبر ٢٠٢٦</p>
<p>باستخدامك تطبيق «{a["name"]}» توافق على هذه الشروط.</p>
<h2>اتفاقية الترخيص</h2>
<p>يخضع استخدام التطبيق لـ<a href="{EULA}">اتفاقية ترخيص المستخدم النهائي القياسية من Apple</a> (Standard EULA)، وتُكمّلها هذه الصفحة. وعند أي تعارض تُقدَّم اتفاقية Apple.</p>
{subs}
<h2>طبيعة التطبيق</h2>
<p>{nature}</p>
<h2>بياناتك</h2>
<p>بياناتك ملكك وتبقى على جهازك. التفاصيل في <a href="../privacy/">سياسة الخصوصية</a>.</p>
<h2>الاستخدام المقبول</h2>
<p>لا تستخدم التطبيق في ما يخالف الأنظمة، ولا تحاول تعطيله أو الالتفاف على مشترياته.</p>
<h2>التغييرات</h2>
<p>قد نحدّث هذه الشروط، ونغيّر تاريخ السريان أعلاه عند ذلك.</p>
<h2>التواصل</h2>
{contact_box('شروط ' + a["name"], 'لأي سؤال عن هذه الشروط')}
<section class="en" dir="ltr" lang="en">
<h2>Terms of Use (English)</h2>
<p>Use of {a["latin"]} is governed by Apple's <a href="{EULA}">Standard End User License Agreement</a>, supplemented by this page; Apple's EULA prevails in case of conflict.{' Optional subscriptions renew automatically unless cancelled at least 24 hours before the end of the current period, are charged to your Apple Account, and can be managed or cancelled in your App Store account settings. Any unused portion of a free trial is forfeited when you subscribe.' if a['subs'] else ''} Your data stays on your device; see the Privacy Policy. Contact: {EMAIL}.</p>
</section>'''
    docpage(k, 'terms', inner, f'شروط استخدام تطبيق {a["name"]}.')

# ---------------- markdown → html (for policies kept verbatim as .md) ----------------
_PLACEHOLDER = re.compile(r'\[[^\]]*(?:بريد|email)[^\]]*\]')
def _inline(t):
    t = t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    t = _PLACEHOLDER.sub(f'<a href="mailto:{EMAIL}">{EMAIL}</a>', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
    return re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)', r'<a href="\2">\1</a>', t)

def md(text, title):
    """the subset the policies use: # / ## / ###, nested - and 1. lists, | tables |, **bold**, paragraphs."""
    out, stack, table = [], [], []          # stack: list tags currently open, by indent level
    def close_lists(level=0):
        while len(stack) > level:
            out.append('</li></%s>' % stack.pop())
    def flush_table():
        if not table: return
        rows = [[c.strip() for c in r.strip().strip('|').split('|')] for r in table if not re.match(r'^\|[\s:|-]+\|$', r.strip())]
        out.append('<table><tr>' + ''.join(f'<th>{_inline(c)}</th>' for c in rows[0]) + '</tr>'
                   + ''.join('<tr>' + ''.join(f'<td>{_inline(c)}</td>' for c in r) + '</tr>' for r in rows[1:]) + '</table>')
        table.clear()
    for line in text.strip().splitlines():
        if line.strip().startswith('|'):
            close_lists(); table.append(line); continue
        flush_table()
        m = re.match(r'^( *)(-|\d+\.) (.*)$', line)
        if m:
            level = len(m.group(1)) // 2 + 1; tag = 'ul' if m.group(2) == '-' else 'ol'
            if len(stack) < level: out.append(f'<{tag}><li>'); stack.append(tag)
            else:
                close_lists(level)
                if stack[-1] != tag: out.append(f'</li></{stack.pop()}><{tag}><li>'); stack.append(tag)
                else: out.append('</li><li>')
            out.append(_inline(m.group(3))); continue
        if not line.strip():
            continue
        close_lists()
        h = re.match(r'^(#{1,3}) (.*)$', line)
        if h:
            n = len(h.group(1))
            out.append(f'<h1>{title}</h1>' if n == 1 else f'<h{n}>{_inline(h.group(2))}</h{n}>')
        elif re.match(r'^(آخر تحديث|Last updated):', line):
            out.append(f'<p class="date">{_inline(line)}</p>')
        else:
            out.append(f'<p>{_inline(line)}</p>')
    flush_table(); close_lists()
    return '\n'.join(out)

def md_policy(k, lang):
    ar, en = re.split(r'\n---\n', read(f'{k}-privacy.md'), maxsplit=1)
    return md(ar, 'سياسة الخصوصية') if lang == 'ar' else md(en, 'Privacy Policy')

def new_terms(k, lang):
    """terms for hamish, satr, mihrab, safoof and rpmo: none has a store EULA of its own yet, so each gets these.
    rpmo is Apple-only and sells subscriptions, so it gets Apple's licence alone and a subscriptions section."""
    a = APPS[k]; ar = lang == 'ar'
    name = a['name'] if ar else APPS_EN[k]['name']
    if k == 'mihrab':
        lic = ('<p>مِحراب يُرخَّص لك لتشغيله على شاشات مسجدك أو بيتك أو جهتك، ويُقدَّم كما هو دون ضمان. لا تبعه، ولا تُعِد توزيعه معدّلًا. ونزّله من labina.app أو من رابطه الرسمي في قاعته فقط.</p>'
               if ar else '<p>Mihrab is licensed to you to run on the screens of your mosque, home or organisation, and is provided as is, without warranty. Do not sell it or redistribute modified copies. Download it only from labina.app or the official link in its room.</p>')
    elif k == 'rpmo':
        lic = (f'<p>يخضع استخدام التطبيق لـ<a href="{EULA}">اتفاقية ترخيص المستخدم النهائي القياسية من Apple</a> (Standard EULA)، وتُكمّلها هذه الصفحة. وعند أي تعارض تُقدَّم اتفاقية Apple.</p>'
               if ar else f'<p>Use of the app is governed by Apple\'s <a href="{EULA}">Standard End User License Agreement</a> (EULA), supplemented by this page. If they conflict, Apple\'s agreement prevails.</p>')
    else:
        lic = ('<p>إن نزّلت التطبيق من App Store فاستخدامه يخضع أيضًا لـ<a href="' + EULA + '">اتفاقية ترخيص المستخدم النهائي القياسية من Apple</a>، وإن نزّلته من Google Play فيخضع أيضًا لشروط Google Play. وهذه الصفحة تُكمّلهما، وعند التعارض تُقدَّم اتفاقية المتجر.</p>'
               if ar else '<p>If you downloaded the app from the App Store, its use is also governed by Apple\'s <a href="' + EULA + '">Standard End User License Agreement</a>; if from Google Play, by the Google Play Terms of Service. This page supplements them, and the store\'s agreement prevails if they conflict.</p>')
    has_pol = 'privacy' in a['docs']
    date = {'safoof': ('٢٩ نوفمبر ٢٠٢٦', '29 November 2026'), 'rpmo': ('١٢ ديسمبر ٢٠٢٦', '12 December 2026')}.get(k, NEW_DOCS_DATE)
    subs_ar = subs_en = ''
    if a['subs']:
        subs_ar = f'''<h2>الاشتراكات والمشتريات</h2>
<ul>
<li>التطبيق مجاني للتنزيل، ومزاياه المدفوعة متاحة باشتراك شهري أو سنوي متجدد، أو بشراء لمرة واحدة، داخل التطبيق.</li>
<li>يتم الدفع من حسابك في Apple عند تأكيد الشراء، وتُعرض لك المدة والسعر قبل التأكيد.</li>
<li>الاشتراك يتجدد تلقائيًا ما لم تُلغه قبل نهاية الفترة الحالية بأربع وعشرين ساعة على الأقل، ويُخصم التجديد خلال الأربع والعشرين ساعة السابقة لنهايتها.</li>
<li>تدير اشتراكك وتلغيه من إعدادات حسابك في App Store: إعدادات الآيفون ← اسمك ← الاشتراكات.</li>
<li>إذا وُجدت تجربة مجانية، فأي جزء غير مستخدم منها يسقط عند الاشتراك.</li>
<li>الاسترجاع تديره Apple وفق سياساتها، ويُطلب من <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>.</li>
</ul>'''
        subs_en = """<h2>Subscriptions and purchases</h2><ul>
<li>The app is free to download, and its paid features are available through a monthly or yearly auto-renewable subscription, or a one-time in-app purchase.</li>
<li>Payment is charged to your Apple Account when you confirm the purchase; the period and price are shown before you confirm.</li>
<li>A subscription renews automatically unless cancelled at least 24 hours before the end of the current period, and the renewal is charged within the 24 hours before it ends.</li>
<li>Manage or cancel it in your App Store account settings: iPhone Settings → your name → Subscriptions.</li>
<li>If a free trial is offered, any unused portion is forfeited when you subscribe.</li>
<li>Refunds are handled by Apple under its policies, at <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>.</li></ul>"""
    use_ar = 'لا تستخدم التطبيق في ما يخالف الأنظمة، ولا تحاول تعطيله' + (' أو الالتفاف على مشترياته.' if a['subs'] else '.')
    use_en = 'Do not use the app against the law, or try to disrupt it' + (' or get around its purchases.' if a['subs'] else '.')
    data_ar = ('<p>بياناتك ملكك. التفاصيل في <a href="../privacy/">سياسة الخصوصية</a>.</p>' if has_pol else
               '<p>بياناتك ملكك، ومحفوظة على هاتفك. وسياسة الخصوصية الكاملة تُنشر قبل الإطلاق، وطريقة حذف بياناتك وحسابك في <a href="../delete/">صفحة الحذف</a>.</p>')
    data_en = ('<p>Your data is yours. See the <a href="../privacy/">Privacy Policy</a>.</p>' if has_pol else
               '<p>Your data is yours and stays on your phone. The full privacy policy is published before launch; how to delete your data and account is on the <a href="../delete/">deletion page</a>.</p>')
    if ar:
        return f"""<h1>شروط الاستخدام</h1>
<p class="date">تاريخ السريان: {date[0]}</p>
<p>باستخدامك «{name}» توافق على هذه الشروط.</p>
<h2>الترخيص</h2>
{lic}
{subs_ar}<h2>طبيعة التطبيق</h2>
<p>{NATURE_AR[k]}</p>
<h2>بياناتك</h2>
{data_ar}
<h2>الاستخدام المقبول</h2>
<p>{use_ar}</p>
<h2>التغييرات</h2>
<p>قد نحدّث هذه الشروط، ونغيّر تاريخ السريان أعلاه عند ذلك.</p>
<h2>التواصل</h2>
{contact_box('شروط ' + name, 'لأي سؤال عن هذه الشروط')}"""
    return f"""<h1>Terms of Use</h1>
<p class="date">Effective: {date[1]}</p>
<p>By using {name} you agree to these terms.</p>
<h2>License</h2>{lic}
{subs_en}<h2>What the app is</h2><p>{NATURE_EN[k]}</p>
<h2>Your data</h2>{data_en}
<h2>Acceptable use</h2><p>{use_en}</p>
<h2>Changes</h2><p>We may update these terms, and will change the effective date above when we do.</p>
<h2>Contact</h2>{en_contact(name + ' terms', 'Questions about these terms')}"""

def documents():
    # mizan
    docpage('mizan', 'support', f'''<h1>الدعم</h1>
<p>وجدت خللًا، أو رسالة بنك ما تعرّف عليها ميزان، أو عندك اقتراح؟ راسلنا. وإذا كانت المشكلة مع رسالة بنك، أرسل نصها بعد حذف أي رقم حساب أو بطاقة منه.</p>
{contact_box('دعم ميزان')}
<h2>أسئلة شائعة</h2>
<details><summary>هل يقرأ ميزان رسائلي؟</summary><p>على آيفون لا يقرأ التطبيق رسائلك. أنت تلصق رسالة البنك، أو تنشئ بنفسك أتمتة في تطبيق «الاختصارات» تمرّر نصها إلى ميزان (التسجيل التلقائي من مزايا ميزان برو). وتُعالج الرسالة على جهازك.</p></details>
<details><summary>كيف أنقل بياناتي إلى جهاز جديد؟</summary><p>على آيفون فعّل مزامنة iCloud من الإعدادات فتظهر بياناتك على أجهزتك. أو أنشئ نسخة احتياطية من الإعدادات واحفظ الملف، ثم افتحه على الجهاز الجديد.</p></details>
<details><summary>كيف ألغي اشتراك ميزان برو؟</summary><p>من إعدادات الآيفون ← اسمك ← الاشتراكات ← ميزان ← إلغاء الاشتراك.</p></details>
<details><summary>كيف أحذف بياناتي؟</summary><p>الإعدادات ← منطقة الخطر ← حذف جميع البيانات. وإن كانت مزامنة iCloud مفعّلة فاحذف بيانات التطبيق من إعدادات iCloud في جهازك كذلك.</p></details>
<details><summary>كيف أطلب استرجاع مبلغ؟</summary><p>الاسترجاع تديره Apple. اطلبه من <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a> بحسابك في Apple.</p></details>''',
            'الدعم والأسئلة الشائعة لتطبيق ميزان.')
    s = read('mizan-privacy/index.html')
    main = re.search(r'<main>(.*)</main>', s, re.S).group(1)
    main = re.sub(r'<h1>.*?</h1>', '<h1>سياسة الخصوصية</h1>', main, count=1, flags=re.S)
    main = main.replace('<p class="meta">', '<p class="date">', 1)
    main = re.sub(r'<section([^>]*)>\s*<h2>Privacy Policy', r'<section class="en" dir="ltr" lang="en"\1><h2>Privacy Policy', main)
    docpage('mizan', 'privacy', main, 'سياسة الخصوصية لتطبيق ميزان.')

    # sana
    def sana(f):
        m = re.search(r'<main>(.*)</main>', read(f), re.S).group(1)
        m = re.sub(r'<header>.*?</header>|<footer>.*?</footer>', '', m, flags=re.S)
        return re.sub(r'</?section[^>]*>', lambda x: x.group(0) if 'class="en"' in x.group(0) or x.group(0) == '</section>' and False else '', m)
    sup = sana('sana-support/index.html')
    sup = re.sub(r'<a class="btn" href="mailto:[^"]*">[^<]*</a>', contact_box('دعم سنا'), sup).replace('<h2>تواصل معنا</h2>', '<h1>الدعم</h1>', 1)
    docpage('sana', 'support', sup, 'الدعم والأسئلة الشائعة لتطبيق سنا.')
    raw = re.search(r'<main>(.*)</main>', read('sana-support/privacy.html'), re.S).group(1)
    raw = re.sub(r'<header>.*?</header>|<footer>.*?</footer>', '', raw, flags=re.S)
    en = re.search(r'<section class="en".*?</section>', raw, re.S).group(0)
    pri = re.sub(r'<section class="en".*?</section>', '', raw, flags=re.S)
    pri = re.sub(r'</?section[^>]*>', '', pri)
    pri = pri.replace('<h2>سياسة الخصوصية</h2>', '<h1>سياسة الخصوصية</h1>', 1).replace('<p class="sub" style="margin-bottom:12px">', '<p class="date">', 1)
    pri = re.sub(r'<a class="btn" href="mailto:[^"]*">([^<]*)</a>', lambda m: f'<p><a href="{mailto("خصوصية سنا")}">{m.group(1)}</a></p>', pri)
    docpage('sana', 'privacy', pri + en, 'سياسة الخصوصية لتطبيق سنا.')
    acc = sana('sana-support/accessibility.html').replace('<h2>إمكانية الوصول في سنا</h2>', '<h1>إمكانية الوصول</h1>', 1)
    acc = re.sub(r'<a class="btn" href="mailto:[^"]*">([^<]*)</a>', lambda m: f'<p><a href="{mailto("إمكانية الوصول في سنا")}">{m.group(1)}</a></p>', acc)
    docpage('sana', 'accessibility', acc, 'ما يدعمه تطبيق سنا من خيارات إمكانية الوصول.')

    # midmak
    def midmak(f):
        w = re.search(r'<div class="wrap">(.*)</div>\s*</body>', read(f), re.S).group(1)
        return re.sub(r'<header>.*?</header>|<nav>.*?</nav>|<footer>.*?</footer>', '', w, flags=re.S)
    sup = midmak('midmak/support/index.html')
    sup = re.sub(r'<div class="card">.*?</div>\s*<p[^>]*>.*?</p>\s*</div>', contact_box('دعم مدماك'), sup, count=1, flags=re.S)
    sup = sup.replace('reportaproblem.apple.com باستخدام', '<a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a> باستخدام')
    docpage('midmak', 'support', sup, 'الدعم والأسئلة الشائعة لتطبيق مدماك.')
    pri = midmak('midmak/privacy/index.html')
    pri = re.sub(r'<div class="card">.*?</div>\s*</div>', contact_box('خصوصية مدماك', 'لأي سؤال عن الخصوصية'), pri, count=1, flags=re.S)
    docpage('midmak', 'privacy', pri, 'سياسة الخصوصية لتطبيق مدماك.')

    # sakan: no original policy page exists; written from the app's behaviour (its «عن سَكَن» text, weather.js, Updater.java)
    docpage('sakan', 'support', SAKAN_SUPPORT.replace('{contact}', contact_box('دعم سكن')), 'الدعم والأسئلة الشائعة لسَكَن.')
    docpage('sakan', 'privacy', SAKAN_PRIVACY + contact_box('خصوصية سكن', 'لأي سؤال عن الخصوصية'), 'سياسة الخصوصية لسَكَن.')

    # hamish, satr: their own policies, verbatim; mihrab: written from its code. Support and terms written here.
    for k in ('hamish', 'satr', 'mihrab', 'safoof', 'rpmo'):
        intro, faq = SUPPORT_AR[k]
        docpage(k, 'support', f'<h1>الدعم</h1><p>{intro}</p>{contact_box("دعم " + APPS[k]["name"])}<h2>أسئلة شائعة</h2>'
                + ''.join(f'<details><summary>{q}</summary><p>{ans}</p></details>' for q, ans in faq), f'الدعم والأسئلة الشائعة لـ{APPS[k]["name"]}.')
        if 'privacy' not in APPS[k]['docs']: continue
        pri = (md_policy(k, 'ar') if k != 'mihrab'
               else MIHRAB_PRIVACY + contact_box('خصوصية مِحراب', 'لأي سؤال عن الخصوصية'))
        docpage(k, 'privacy', pri, f'سياسة الخصوصية لـ{APPS[k]["name"]}.')

    for k in APPS:
        if 'terms' not in APPS[k]['docs']: continue
        if k in ('hamish', 'satr', 'mihrab', 'safoof', 'rpmo'): docpage(k, 'terms', new_terms(k, 'ar'), f'شروط استخدام {APPS[k]["name"]}.')
        else: terms(k)

# ---------------- docs centre ----------------
def docs_centre():
    rel = '../'
    blocks = ''
    for k, a in APPS.items():
        rows = [('صفحة العمل', 'Marketing URL', f'{DOMAIN}/{k}/')]
        rows += [(DOCNAMES[d][0], {'support': 'Support URL', 'privacy': 'Privacy Policy URL',
                  'terms': 'Terms of Use (EULA)', 'accessibility': 'Accessibility', 'delete': 'Account deletion URL'}[d], f'{DOMAIN}/{k}/{d}/') for d in a['docs']]
        if a['store']: rows.append(('في App Store', 'App Store', a['store']))
        if a.get('play'): rows.append(('في Google Play', 'Google Play', a['play']))
        if a.get('apk'): rows += [('التحميل', 'APK', f'{DOMAIN}/{k}/apk/'), ('صفحة الإصدارات', 'Releases', SAKAN_REL)]
        rh = ''.join(f'<div class="row"><div class="k">{t}<small>{e}</small></div>'
                     f'<a class="v" href="{u}">{u}</a><button class="copy" type="button" data-copy="{u}">نسخ</button></div>' for t, e, u in rows)
        blocks += f'''<section class="ref" style="--app:var(--{k})" aria-labelledby="r-{k}">
  <div class="ref-head"><img src="{rel}assets/{k}-icon.webp" alt="" width="44" height="44"><div><h2 id="r-{k}">{a["name"]}</h2><span>العمل {a["no"]}</span></div></div>
  <div class="rows">{rh}</div>
</section>'''
    body = f'''<main id="main"><div class="wrap narrow">
<div class="dochead"><p class="crumbs"><a href="{rel}">المعرض</a> ← الوثائق</p></div>
<div class="prose" style="padding-bottom:8px">
<h1>الوثائق</h1>
<p>روابط الدعم وسياسات الخصوصية وشروط الاستخدام لكل أعمال لبنة. وهي الروابط المعتمدة لصفحات التطبيقات في المتاجر.</p>
<p>تخضع تطبيقات App Store لـ<a href="{EULA}">اتفاقية ترخيص المستخدم النهائي القياسية من Apple</a>، وتكمّلها صفحة شروط الاستخدام لكل تطبيق. وسَكَن يُنزَّل من صفحة إصداراته، وترخيصه في صفحة شروطه.</p>
</div>
{blocks}
<section class="ref"><div class="rows">
  <div class="row"><div class="k">بريد الدعم<small>Support email</small></div><a class="v" href="mailto:{EMAIL}">{EMAIL}</a><button class="copy" type="button" data-copy="{EMAIL}">نسخ</button></div>
  <div class="row"><div class="k">اتفاقية Apple<small>Standard EULA</small></div><a class="v" href="{EULA}">{EULA}</a><button class="copy" type="button" data-copy="{EULA}">نسخ</button></div>
</div></section>
</div></main>
<script>
document.addEventListener('click',function(e){{var b=e.target.closest('.copy');if(!b)return;
var t=b.getAttribute('data-copy');var done=function(){{b.textContent='نُسخ';b.setAttribute('data-done','');setTimeout(function(){{b.textContent='نسخ';b.removeAttribute('data-done')}},1600)}};
if(navigator.clipboard){{navigator.clipboard.writeText(t).then(done,function(){{}})}}}});
</script>'''
    write('docs/index.html', shell(rel, 'الوثائق | لبنة', 'روابط الدعم وسياسات الخصوصية وشروط الاستخدام لتطبيقات لبنة: ميزان وسنا ومدماك وسَكَن ومِحراب وهامِش وسطر وسفوف وR.PMO.', body, here='docs/', path='docs/'))

def extras():
    write('favicon.svg', FAVICON)
    open(os.path.join(OUT, '.nojekyll'), 'w').close()
    open(os.path.join(OUT, 'CNAME'), 'w').write('labina.app\n')
    write('robots.txt', f'User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n')
    urls = [''] + ['docs/'] + [f'{k}/' for k in APPS] + [f'{k}/{d}/' for k, a in APPS.items() for d in a['docs']]
    urls += ['press/']
    urls += ['en/' + u for u in urls]
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + ''.join(f'<url><loc>{DOMAIN}/{u}</loc></url>\n' for u in urls) + '</urlset>\n')
    write('404.html', shell('/', 'الصفحة غير موجودة | لبنة', 'الصفحة غير موجودة.', '''<main id="main"><div class="wrap narrow prose" style="padding:80px 0">
<h1>هذه القاعة فارغة</h1><p>ما لقينا الصفحة اللي تبحث عنها، وربما تغيّر رابطها. ارجع إلى <a href="/">المعرض</a> أو افتح <a href="/docs/">الوثائق</a>.</p></div></main>'''))


# ================= English =================
def en_frame(k, rel): return f'<div class="frame"><img src="{rel}assets/{k}-icon.webp" width="512" height="512" alt="{APPS_EN[k]["name"]} icon"></div>'
def en_contact(subject, line='Email us. We usually reply within two working days.'):
    return f'<div class="contact"><p>{line}</p><a class="mail" href="{mailto(subject)}">{EMAIL}</a></div>'

def en_home():
    rel = '../'
    works = ''.join(f"""
    <a class="work" href="{k}/" style="--app-lit:var(--{k}-lit)">
      <i class="cone" aria-hidden="true"><i class="beam"></i></i><i class="lamp" aria-hidden="true"></i>
      <div class="frame"><img src="{rel}assets/{k}-icon.webp" width="512" height="512" alt=""></div>
      <span class="plaque"><span class="no">Work {e['no']}, 2026{notice(APPS[k], en=True)}</span><b>{e['name']}</b><span>{e['tag']}</span></span>
    </a>""" for k, e in APPS_EN.items())
    entries = ''
    for k, e in APPS_EN.items():
        a = APPS[k]
        imgs = ''.join(shot_img(a, sh, '', rel) for sh, _ in a['shots'][:3])
        fan = (f'<div class="fan{" tv" if a.get("tv") else ""}" aria-hidden="true">{imgs}</div>' if a['shots']
               else f'<div class="fan wallfan">{wall_svg("wall mini")}</div>')
        store = get_btn(k, a, True)
        entries += f"""
      <article class="entry" style="--app:var(--{k});--app-lit:var(--{k}-lit)">
        {fan}
        <div>
          <div class="label"><div class="no">Work {e['no']}, 2026{notice(a, en=True)}</div><h3>{e['name']}</h3><p class="meta">{e['meta']}</p></div>
          <p>{e['about'][0]}</p>
          <div class="actions"><a class="btn" href="{k}/">Enter the {e['name']} room</a>{store}</div>{film_link(k, 'en', '')}
        </div>
      </article>"""
    body = f"""<main id="main">
<section class="gallery dark" aria-labelledby="hall-h"><div class="wrap">
  <h1 id="hall-h">Every app is a piece, and this is its gallery.</h1>
  <p class="lede">Labina is a small studio making Arabic apps for iPhone, Android and the TV. Nine works are on show today, and the wall has room for more.</p>
  <div class="hall">{works}
  </div>
  <div class="bricks" aria-label="Move between works">{''.join(f'<button type="button" data-i="{i}" aria-label="Work {e["no"]}: {e["name"]}"></button>' for i, e in enumerate(APPS_EN.values()))}<span class="ghost-brick" aria-hidden="true"></span></div>
</div></section>
{ticket_block('en', rel)}
<section class="section" aria-labelledby="cat-h"><div class="wrap">
  <h2 id="cat-h">Gallery guide</h2>
  <p class="sub">Each work has its own room: its screens, its story and its documents.</p>
  <div class="catalogue">{entries}
  </div>
</div></section>
<section class="section" aria-labelledby="ways-h"><div class="wrap">
  <h2 id="ways-h">What these works share</h2>
  <p class="sub">Nine different apps, one way of making them.</p>
  <ul class="principles">
    <li><b>Your data stays on your device</b><span>What you record is stored and processed on your device. We have no server to receive it.</span></li>
    <li><b>No accounts, no ads</b><span>Open the app and start. We do not sell your attention to anyone.</span></li>
    <li><b>Arabic from the first line</b><span>Words, numerals and direction are designed for Arabic, not translated into it.</span></li>
  </ul>
</div></section>
<section class="section"><div class="wrap"><div class="teaser">
  <div><h2>Documents</h2><p>Support, privacy policies and terms of use for every work, on one page.</p></div>
  <a class="btn line" href="docs/">Open documents</a>
</div></div></section>
{visitors_wall('en')}
<section class="section" aria-labelledby="contact-h"><div class="wrap">
  <h2 id="contact-h">Contact</h2>
  <p class="sub">A question, a mistake you spotted, or an idea for a future work? We usually reply within two working days.</p>
  <a class="mail" href="{mailto('Labina')}">{EMAIL}</a>
</div></section>
</main>
<script>
(function(){{var h=document.querySelector('.gallery');if(!h)return;
var rm=matchMedia('(prefers-reduced-motion: reduce)').matches;
if(rm){{h.classList.add('lit')}}else{{var o=new IntersectionObserver(function(e){{if(e[0].isIntersecting){{h.classList.add('lit');o.disconnect()}}}},{{threshold:.3}});o.observe(h)}}
/* corridor (phones): light follows the work in front of you */
var hall=h.querySelector('.hall'),works=[].slice.call(hall.querySelectorAll('.work')),dots=[].slice.call(h.querySelectorAll('.bricks button'));
function set(i){{works.forEach(function(w,j){{w.classList.toggle('on',j===i)}});dots.forEach(function(d,j){{d.classList.toggle('on',j===i);d.setAttribute('aria-current',j===i?'true':'false')}})}}
set(0);
var io=new IntersectionObserver(function(es){{es.forEach(function(e){{if(e.isIntersecting)set(works.indexOf(e.target))}})}},{{root:hall,threshold:.6}});
works.forEach(function(w){{io.observe(w)}});
dots.forEach(function(d,i){{d.addEventListener('click',function(){{works[i].scrollIntoView({{behavior:rm?'auto':'smooth',inline:'center',block:'nearest'}})}})}});
}})();
</script>"""
    write('en/index.html', shell(rel, 'Labina | A gallery of Arabic apps', 'The works of Labina: Mizan, Sana, Midmak, Sakan, Mihrab, Hamish, Satr, Safoof and R.PMO, Arabic apps for iPhone, Android and the TV, with support, privacy and terms pages.', body, here='', dark_top=True, path='en/', lang='en'))

def en_exhibit(k):
    a, e = APPS[k], APPS_EN[k]; rel = '../../'
    figs = ''.join(f'<figure>{shot_img(a, sh, c, rel)}<figcaption>{c}</figcaption></figure>'
                   for (sh, _), c in zip(a['shots'], e['caps']))
    if a.get('apk'):
        store = f'<a class="btn" href="{a["apk"]}">Download the APK for TV</a><a class="btn line" href="#install">How to install</a>'
    else:
        store = (f'<a class="btn" href="{a["store"]}">Download on the App Store</a>' if a['store']
                 else '<a class="btn" href="#request">Request by email</a>' if a.get('request') else f'<span class="btn line" aria-disabled="true">{a.get("soon", ("", "Coming soon to the App Store"))[1]}</span>')
    if a.get('win_mail'): store += f'<a class="btn line" href="{mailto("Windows version request: " + e["name"])}">Request the Windows version</a>'
    if a.get('play'): store += f'<a class="btn line" href="{a["play"]}">Get it on Google Play</a>'
    elif a.get('play') is None: store += '<span class="btn line" aria-disabled="true">Coming soon to Google Play</span>'
    docs = ''.join(f'<a class="doc" href="{d}/"><b>{DOCNAMES_EN[d][0]}</b><span>{docsub(k, d, True)}</span></a>' for d in a['docs'])
    papers = (privacy_card('en', k, 'privacy/' if 'privacy' in a['docs'] else None) + f'<h2 class="h2" style="margin-top:44px">{e["name"]} documents</h2><div class="docs-grid">{docs}</div>'
              if a['docs'] else f'<p class="docs-later">The documents for {e["name"]} (support, privacy and terms) are published on launch day.</p>')
    film = film_block(k, 'en', f'../../{k}/') if k in FILMS else ''
    plats = G.load(k, a, e.get('caps', []), FOLD.get(k))
    show = G.render(k, 'en', rel, plats, e['name']) if plats else soon_block('en', k)
    body = f"""<main id="main">
<section class="exhibit dark" aria-labelledby="ex-h"><div class="wrap">
  <p class="crumbs"><a href="../">Gallery</a> / {e['name']} room</p>
  <div class="exhibit-head">{en_frame(k, rel)}
    <div class="label"><div class="no">Work {e['no']}, 2026</div><h1 id="ex-h">{e['name']}</h1>
      <p class="tag">{e['tag']}</p><p class="meta">{e['meta']}</p>{entry_fee('en', k, '../../')}<div class="actions">{store}</div></div>
  </div>
  {show}
</div></section>
{request_block('en', k) if a.get('request') else ''}
{fold_block(k, 'en', rel, plats)}
{film}
<section class="reading"><div class="wrap narrow">
  <h2 class="h2">About the work</h2>
  {''.join(f'<p>{x}</p>' for x in e['about'])}
  <ul>{''.join(f'<li>{x}</li>' for x in e['features'])}</ul>
  {install_block('en') if a.get('apk') else ''}
  {papers}
</div></section>
{visitors_wall('en', k)}
{G.SCRIPT}
</main>"""
    write(f'en/{k}/index.html', shell(rel, f'{e["name"]} | Labina gallery', e['tag'], body, app=k, dark_top=True, path=f'en/{k}/', lang='en'))

def en_docpage(k, d, inner, desc):
    a, e = APPS[k], APPS_EN[k]; rel = '../../../'
    tabs = '<a href="../">Room</a>' + ''.join(f'<a href="../{t}/"' + (' aria-current="page"' if t == d else '') + f'>{DOCNAMES_EN[t][0]}</a>' for t in a['docs'])
    body = f"""<main id="main"><div class="wrap narrow">
<div class="dochead">
  <p class="crumbs"><a href="../../">Gallery</a> / <a href="../">{e['name']}</a> / {DOCNAMES_EN[d][0]}</p>
  <div class="who"><img src="{rel}assets/{k}-icon.webp" alt="" width="52" height="52"><div><b>{e['name']}</b><span>{e['tag']}</span></div></div>
  <nav class="tabs" aria-label="{e['name']} pages">{tabs}</nav>
</div>
<article class="prose">
{inner.strip()}
</article>
</div></main>"""
    write(f'en/{k}/{d}/index.html', shell(rel, f'{DOCNAMES_EN[d][0]} | {e["name"]}', desc, body, app=k, path=f'en/{k}/{d}/', lang='en'))

def en_terms(k):
    a, e = APPS[k], APPS_EN[k]
    if k == 'sakan':
        return en_docpage(k, 'terms', SAKAN_TERMS_EN.replace('{nature}', NATURE_EN[k]) + en_contact('Sakan terms', 'Questions about these terms'), 'Terms of use for Sakan.')
    subs = ''
    if a['subs']:
        product = 'Mizan Pro' if k == 'mizan' else 'Midmak Plus'
        subs = f"""<h2>Subscriptions and purchases</h2><ul>
<li>The app is free to download and offers extra features as "{product}" through an auto-renewable subscription or an in-app purchase.</li>
<li>Payment is charged to your Apple Account when you confirm the purchase; the period and price are shown before you confirm.</li>
<li>A subscription renews automatically unless cancelled at least 24 hours before the end of the current period, and the renewal is charged within the 24 hours before it ends.</li>
<li>Manage or cancel it in your App Store account settings: iPhone Settings → your name → Subscriptions.</li>
<li>If a free trial is offered, any unused portion is forfeited when you subscribe.</li>
<li>Refunds are handled by Apple under its policies, at <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>.</li></ul>"""
    inner = f"""<h1>Terms of Use</h1>
<p class="date">Effective: October 9, 2026</p>
<p>By using {e['name']} you agree to these terms.</p>
<h2>License agreement</h2>
<p>Use of the app is governed by Apple's <a href="{EULA}">Standard End User License Agreement</a> (EULA), supplemented by this page. If they conflict, Apple's agreement prevails.</p>
{subs}
<h2>What the app is</h2><p>{NATURE_EN[k]}</p>
<h2>Your data</h2><p>Your data is yours and stays on your device. See the <a href="../privacy/">Privacy Policy</a>.</p>
<h2>Acceptable use</h2><p>Do not use the app against the law, or try to disrupt it or get around its purchases.</p>
<h2>Changes</h2><p>We may update these terms, and will change the effective date above when we do.</p>
<h2>Contact</h2>{en_contact(e['name'] + ' terms', 'Questions about these terms')}"""
    en_docpage(k, 'terms', inner, f'Terms of use for {e["name"]}.')

def en_documents():
    for k in APPS:
        if not APPS[k]['docs']: continue
        intro, faq = SUPPORT_EN[k]
        en_docpage(k, 'support', f'<h1>Support</h1><p>{intro}</p>{en_contact(APPS_EN[k]["name"] + " support")}<h2>FAQ</h2>'
                   + ''.join(f'<details><summary>{q}</summary><p>{ans}</p></details>' for q, ans in faq), f'Support and FAQs for {APPS_EN[k]["name"]}.')
        if k in ('hamish', 'satr', 'mihrab', 'safoof', 'rpmo'):
            en_docpage(k, 'terms', new_terms(k, 'en'), f'Terms of use for {APPS_EN[k]["name"]}.')
            if 'privacy' not in APPS[k]['docs']: continue
            en_docpage(k, 'privacy', md_policy(k, 'en') if k != 'mihrab'
                       else MIHRAB_PRIVACY_EN + en_contact('Mihrab privacy', 'Questions about privacy'), f'Privacy policy for {APPS_EN[k]["name"]}.')
        else: en_terms(k)
    # mizan privacy: its English section
    m = re.search(r'<section[^>]*>\s*<h2>Privacy Policy[^<]*</h2>(.*?)</section>', read('mizan-privacy/index.html'), re.S).group(1)
    m = re.sub(GMAIL, EMAIL, re.sub(r'<p class="meta">', '<p class="date">', m, count=1))
    en_docpage('mizan', 'privacy', '<h1>Privacy Policy</h1>' + m, 'Privacy policy for Mizan.')
    sp = re.search(r'<section class="en"[^>]*>\s*<h2>[^<]*</h2>(.*?)</section>', read('sana-support/privacy.html'), re.S).group(1)
    en_docpage('sana', 'privacy', '<h1>Privacy Policy</h1><p class="date">Last updated: September 25, 2026</p>' + sp
               + f'<p><a href="{mailto("Sana privacy")}">A question about privacy? Email us</a></p>', 'Privacy policy for Sana.')
    en_docpage('midmak', 'privacy', MIDMAK_PRIVACY_EN + en_contact('Midmak privacy', 'Questions about privacy'), 'Privacy policy for Midmak.')
    en_docpage('sakan', 'privacy', SAKAN_PRIVACY_EN + en_contact('Sakan privacy', 'Questions about privacy'), 'Privacy policy for Sakan.')
    en_docpage('sana', 'accessibility', SANA_A11Y_EN + f'<p><a href="{mailto("Sana accessibility")}">Suggest an improvement or report a barrier</a></p>', 'Accessibility support in Sana.')

def en_docs_centre():
    rel = '../../'; blocks = ''
    lbl = {'support': 'Support URL', 'privacy': 'Privacy Policy URL', 'terms': 'Terms of Use (EULA)', 'accessibility': 'Accessibility', 'delete': 'Account deletion URL'}
    for k, a in APPS.items():
        e = APPS_EN[k]
        rows = [('Product page', 'Marketing URL', f'{DOMAIN}/en/{k}/')] + [(DOCNAMES_EN[d][0], lbl[d], f'{DOMAIN}/en/{k}/{d}/') for d in a['docs']]
        if a['store']: rows.append(('On the App Store', 'App Store', a['store']))
        if a.get('play'): rows.append(('On Google Play', 'Google Play', a['play']))
        if a.get('apk'): rows += [('Download', 'APK', f'{DOMAIN}/{k}/apk/'), ('Releases page', 'Releases', SAKAN_REL)]
        rh = ''.join(f'<div class="row"><div class="k">{t}<small>{x}</small></div><a class="v" href="{u}">{u}</a><button class="copy" type="button" data-copy="{u}">Copy</button></div>' for t, x, u in rows)
        blocks += f'<section class="ref" style="--app:var(--{k})"><div class="ref-head"><img src="{rel}assets/{k}-icon.webp" alt="" width="44" height="44"><div><h2>{e["name"]}</h2><span>Work {e["no"]}</span></div></div><div class="rows">{rh}</div></section>'
    body = f"""<main id="main"><div class="wrap narrow">
<div class="dochead"><p class="crumbs"><a href="../">Gallery</a> / Documents</p></div>
<div class="prose" style="padding-bottom:8px"><h1>Documents</h1>
<p>Support, privacy policies and terms of use for every Labina work. Arabic versions live at the same paths without <span class="latin">/en</span>.</p>
<p>App Store apps are governed by Apple's <a href="{EULA}">Standard End User License Agreement</a>, supplemented by each app's terms page. Sakan is downloaded from its releases page, and its licence is on its terms page.</p></div>
{blocks}
<section class="ref"><div class="rows">
<div class="row"><div class="k">Support email<small>Email</small></div><a class="v" href="mailto:{EMAIL}">{EMAIL}</a><button class="copy" type="button" data-copy="{EMAIL}">Copy</button></div>
<div class="row"><div class="k">Apple EULA<small>Standard EULA</small></div><a class="v" href="{EULA}">{EULA}</a><button class="copy" type="button" data-copy="{EULA}">Copy</button></div>
</div></section></div></main>
<script>
document.addEventListener('click',function(e){{var b=e.target.closest('.copy');if(!b)return;var t=b.getAttribute('data-copy');
var done=function(){{b.textContent='Copied';b.setAttribute('data-done','');setTimeout(function(){{b.textContent='Copy';b.removeAttribute('data-done')}},1600)}};
if(navigator.clipboard){{navigator.clipboard.writeText(t).then(done,function(){{}})}}}});
</script>"""
    write('en/docs/index.html', shell(rel, 'Documents | Labina', 'Support, privacy and terms pages for Labina apps: Mizan, Sana, Midmak, Sakan, Mihrab, Hamish, Satr, Safoof and R.PMO.', body, here='docs/', path='en/docs/', lang='en'))

# ================= press kit =================
PRESS_TXT = {
 'ar': dict(title='الملف الصحفي', crumb='المعرض', lede='كل ما تحتاجه للكتابة عن لبنة وأعمالها أو الإعلان عنها: الشعار، والأيقونات، واللقطات بدقتها الكاملة، ووصف جاهز لكل تطبيق. استعملها بحرية في المقالات والمراجعات والإعلانات.',
            about_h='عن لبنة', about='لبنة استوديو سعودي صغير يصنع تطبيقات عربية لآيفون وأندرويد والتلفاز. تعمل تطبيقاته على جهاز المستخدم، بلا حسابات ولا إعلانات ولا تتبّع، وأعماله اليوم: ميزان لإدارة المصاريف من رسائل البنك، وسنا لأسماء الله الحسنى، ومدماك لتوثيق بناء البيت، وسَكَن شاشة توقف للتلفاز تعرف يومك، ومِحراب لمواقيت الصلاة على شاشة المسجد، وهامِش لقراءة الكتب والتعليق عليها، وسطر دفتر كتابة للأجهزة القابلة للطي، وسفوف لتذكير الدواء وإدارته، وR.PMO لإدارة المشاريع والمهام (مِحراب وسطر وR.PMO قريبًا).',
            logo_h='الشعار', logo_p='الشعار كلمة «لبنة» مبنية بالخط الكوفي المربّع، كل خلية فيها لبنة، ونقاطها بلون القنديل، وحركاتها لبنات مائلة لم تستقرّ بعد في الجدار. والعلامة المختصرة حرف اللام واللبنة الأولى.',
            on_light='على الفاتح', on_dark='على الداكن', icon='الأيقونة', mono='أحادي اللون',
            rules=['استعمل الملفات كما هي، ولا تكتب الاسم بخط آخر بدلها.', 'اترك حول الشعار مسافة خالية بعرض لبنة على الأقل.', 'لا تمدّ الشعار ولا تميّله ولا تغيّر ألوانه أو تضع عليه ظلًا.'],
            colors_h='الألوان', cn=('ليل', 'جصّ', 'قنديل'),
            all_logo='حمّل الشعار كاملًا', copy='نسخ', copied='نُسخ', shots='اللقطات', soon_shots='تُنشر لقطات {n} يوم الإطلاق، وأيقونته متاحة الآن.',
            dl_icon='الأيقونة PNG', dl_all='حمّل كل المواد', platforms='المنصات', year='السنة', store='المتجر', soon='قريبًا', short='الوصف القصير', long='الوصف',
            contact_h='للتواصل الإعلامي', contact_p='لطلب مقابلة أو نسخة تجريبية أو مواد إضافية، راسلنا ونرد خلال يومي عمل.', subject='طلب إعلامي'),
 'en': dict(title='Press kit', crumb='Gallery', lede='Everything you need to write about Labina and its works, or to feature them: the logo, icons, full-resolution screenshots, and a ready description of each app. Use them freely in articles, reviews and promotions.',
            about_h='About Labina', about='Labina is a small Saudi studio making Arabic apps for iPhone, Android and the TV. Its apps run on the user\'s device, with no accounts, ads or tracking. Its works today: Mizan, for managing spending from bank messages; Sana, on the Beautiful Names of Allah; Midmak, for documenting the building of a home; Sakan, a TV screen saver that knows your day; Mihrab, for prayer times on the mosque screen; Hamish, for reading and annotating books; Satr, a handwriting notebook for foldables; Safoof, a medicine reminder and organiser; and R.PMO, for managing projects and tasks (Mihrab, Satr and R.PMO coming soon).',
            logo_h='Logo', logo_p='The logo is the word لبنة (Labina, "a brick") built in square Kufic: every cell is a brick, the dots glow in lantern amber, and the vowel marks are slanted bricks still being laid. The mark is the letter lām with the first brick.',
            on_light='On light', on_dark='On dark', icon='Icon', mono='One colour',
            rules=['Use the files as they are; do not set the name in another typeface instead.', 'Leave clear space of at least one brick around the logo.', 'Do not stretch, tilt, recolour or add shadows to the logo.'],
            colors_h='Colours', cn=('Night', 'Gypsum', 'Lantern'),
            all_logo='Download the full logo set', copy='Copy', copied='Copied', shots='Screenshots', soon_shots='{n} screenshots will be published on launch day; its icon is available now.',
            dl_icon='Icon PNG', dl_all='Download all materials', platforms='Platforms', year='Year', store='Store', soon='Coming soon', short='Short description', long='Description',
            contact_h='Press contact', contact_p='For interviews, a review copy or more materials, email us. We reply within two working days.', subject='Press request'),
}
def _size(path):
    b = os.path.getsize(path); return f'{b/1048576:.1f} MB' if b > 1048576 else f'{b//1024} KB'

def press(lang):
    t = PRESS_TXT[lang]; en = lang == 'en'
    rel = '../../' if en else '../'
    F = rel + 'press/files/'
    def copyblock(text):
        return f'<div class="quote"><p>{text}</p><button class="copy" type="button" data-copy="{text}">{t["copy"]}</button></div>'
    logos = f"""<div class="kit-logos">
  <figure class="kit-tile light"><img src="{F}labina/wordmark.svg" alt="" width="260" height="220"><figcaption>{t['on_light']} <a href="{F}labina/wordmark.svg" download>SVG</a> <a href="{F}labina/wordmark-2000.png" download>PNG</a></figcaption></figure>
  <figure class="kit-tile dark"><img src="{F}labina/wordmark-light.svg" alt="" width="260" height="220"><figcaption>{t['on_dark']} <a href="{F}labina/wordmark-light.svg" download>SVG</a> <a href="{F}labina/wordmark-light-2000.png" download>PNG</a></figcaption></figure>
  <figure class="kit-tile light"><img src="{F}labina/mark-icon.svg" alt="" width="120" height="120" style="width:96px"><figcaption>{t['icon']} <a href="{F}labina/mark-icon.svg" download>SVG</a> <a href="{F}labina/labina-icon-1024.png" download>PNG</a></figcaption></figure>
  <figure class="kit-tile light"><img src="{F}labina/wordmark-mono.svg" alt="" width="260" height="220"><figcaption>{t['mono']} <a href="{F}labina/wordmark-mono.svg" download>SVG</a> <a href="{F}labina/mark-mono.svg" download>{'العلامة' if not en else 'Mark'}</a></figcaption></figure>
</div>
<ul class="kit-rules">{''.join(f'<li>{r}</li>' for r in t['rules'])}</ul>
<p><a class="btn line" href="{F}labina.zip" download>{t['all_logo']} (ZIP{'، ' if not en else ', '}{_size(os.path.join(PRESS, 'labina.zip'))})</a></p>"""
    colors = ''.join(f'<button class="swatch-chip copy" type="button" data-copy="{h}" style="--c:{h}"><i></i><b>{n}</b><span class="latin">{h}</span></button>'
                     for n, h in zip(t['cn'], ('#0E1110', '#ECEDEA', '#EDB230')))
    apps_html = ''
    for k, a in APPS.items():
        e = APPS_EN[k]
        name = e['name'] if en else a['name']
        tag = e['tag'] if en else a['tag']
        about = (e['about'] if en else a['about'])[0]
        meta = e['meta'] if en else a['meta']
        pdir = os.path.join(PRESS, k)
        files = os.listdir(pdir)  # pair each press file with its shot by name, not by sort order
        shots = [f for sh, _ in a['shots'] for f in files if os.path.splitext(f)[0] == sh]
        thumbs = ''
        if shots:
            caps = e['caps'] if en else [c for _, c in a['shots']]
            for f, (sh, _), c in zip(shots, a['shots'], caps):
                thumbs += f'<a class="kit-shot" href="{F}{k}/{f}" download title="{c}">{shot_img(a, sh, c, rel)}</a>'
            gallery = f'<div class="kit-shots{" tv" if a.get("tv") else ""}">{thumbs}</div>'
        else:
            gallery = f'<p class="kit-soon">{t["soon_shots"].format(n=name)}</p>'
        store = (f'<a href="{a["store"]}">App Store</a>' if a['store']
                 else f'<a href="{SAKAN_REL}">APK</a>' if a.get('apk')
                 else f'<a href="{rel}{"en/" if en else ""}{k}/#request">{"By email" if en else "بالبريد"}</a>' if a.get('request') else t['soon'])
        apps_html += f"""
<section class="kit-app" style="--app:var(--{k})" aria-labelledby="k-{k}">
  <div class="kit-app-head"><img src="{rel}assets/{k}-icon.webp" alt="" width="64" height="64">
    <div><h2 id="k-{k}">{name}</h2><span>{tag}</span></div></div>
  <dl class="kit-facts"><div><dt>{t['platforms']}</dt><dd>{meta}</dd></div><div><dt>{t['store']}</dt><dd>{store}</dd></div><div><dt>{t['year']}</dt><dd>{'2026' if en else '٢٠٢٦'}</dd></div></dl>
  <h3>{t['short']}</h3>{copyblock(tag)}
  <h3>{t['long']}</h3>{copyblock(about)}
  <h3>{t['shots']}</h3>{gallery}
  <div class="actions"><a class="btn" href="{F}{k}/{k}-icon-1024.png" download>{t['dl_icon']}</a>
    <a class="btn line" href="{F}{k}.zip" download>{t['dl_all']} (ZIP{'، ' if not en else ', '}{_size(os.path.join(PRESS, f'{k}.zip'))})</a></div>
</section>"""
    body = f"""<main id="main"><div class="wrap">
<div class="dochead"><p class="crumbs"><a href="{'../' if en else '../'}">{t['crumb']}</a> {'/' if en else '←'} {t['title']}</p></div>
<div class="prose narrowish"><h1>{t['title']}</h1><p class="lede-p">{t['lede']}</p></div>
<section class="kit-sec"><h2 class="h2">{t['about_h']}</h2>{copyblock(t['about'])}</section>
<section class="kit-sec"><h2 class="h2">{t['logo_h']}</h2><p class="sub" style="margin-bottom:20px">{t['logo_p']}</p>{logos}</section>
<section class="kit-sec"><h2 class="h2">{t['colors_h']}</h2><div class="swatches">{colors}</div></section>
{apps_html}
<section class="kit-sec"><h2 class="h2">{t['contact_h']}</h2><p class="sub">{t['contact_p']}</p><a class="mail" href="{mailto(t['subject'])}">{EMAIL}</a></section>
</div></main>
<script>
document.addEventListener('click',function(e){{var b=e.target.closest('.copy');if(!b)return;var t=b.getAttribute('data-copy');
var lbl=b.querySelector('b')?null:b.textContent;var done=function(){{b.setAttribute('data-done','');if(lbl)b.textContent='{t['copied']}';setTimeout(function(){{b.removeAttribute('data-done');if(lbl)b.textContent=lbl}},1600)}};
if(navigator.clipboard){{navigator.clipboard.writeText(t).then(done,function(){{}})}}}});
</script>"""
    path = 'en/press/' if en else 'press/'
    write(path + 'index.html', shell(rel, f'{t["title"]} | {"Labina" if en else "لبنة"}', t['lede'][:150], body, here='press/', path=path, lang=lang))

def safoof_pages():
    """/safoof/delete/: the account-deletion page Google Play asks for, as one of the room's documents."""
    docpage('safoof', 'delete', SAFOOF_DELETE.replace('{mail}', mailto('حذف حساب سفوف')), 'طريقة حذف حساب سفوف وبياناته.')
    en_docpage('safoof', 'delete', SAFOOF_DELETE_EN.replace('{mail}', mailto('Delete Safoof account')), 'How to delete your Safoof account and data.')

def build():
    # the output is a dedicated folder we own entirely; never the repo itself
    if os.path.realpath(OUT) == os.path.realpath(ROOT) or os.path.isdir(os.path.join(OUT, '.git')):
        sys.exit(f'refusing to build into {OUT}: it holds the source')
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copy(os.path.join(HERE, 'style.css'), os.path.join(OUT, 'style.css'))
    shutil.copytree(ASSETS, os.path.join(OUT, 'assets'))
    for f in os.listdir(os.path.join(BRAND, 'out')): shutil.copy(os.path.join(BRAND, 'out', f), os.path.join(OUT, 'assets', f))
    for k in FILMS:
        os.makedirs(os.path.join(OUT, k, 'media'), exist_ok=True)
        shutil.copy(os.path.join(MEDIA, f'{k}.mp4'), os.path.join(OUT, k, 'media', 'film.mp4'))
        shutil.copy(os.path.join(MEDIA, f'{k}-cover.jpg'), os.path.join(OUT, k, 'media', 'cover.jpg'))
    home(); [exhibit(k) for k in APPS]; documents(); docs_centre()
    en_home(); [en_exhibit(k) for k in APPS]; en_documents(); en_docs_centre()
    shutil.copytree(PRESS, os.path.join(OUT, 'press', 'files'))
    # public copies of the logo at /brand/
    os.makedirs(os.path.join(OUT, 'brand'))
    for f in os.listdir(os.path.join(BRAND, 'svg')): shutil.copy(os.path.join(BRAND, 'svg', f), os.path.join(OUT, 'brand', f))
    shutil.copy(os.path.join(BRAND, 'out', 'labina-512.png'), os.path.join(OUT, 'brand', 'labina-512.png'))
    press('ar'); press('en'); extras(); safoof_pages()

build(); print('built', OUT)
