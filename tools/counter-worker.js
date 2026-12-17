// عدّاد زوار لبنة — Cloudflare Worker
// يحفظ أرقامًا فقط: عدد زيارات الموقع (جدار الزوار)، وعدد زيارات قاعة كل تطبيق.
// لا يحفظ عنوان IP ولا أي معلومة تدل على زائر بعينه، وأعداد الدول والمدن مجمّعة للمالك وحده.
//
// الربط المطلوب (Bindings):
//   KV namespace باسم المتغير COUNTER
//
// المسارات:
//   GET  /             → {"visits": 1234}                     قراءة عدد زيارات الموقع
//   POST /hit          → {"visits": 1235}                     لبنة في جدار الزوار (الصفحة الرئيسية)
//   GET  /room/<app>   → {"visits": 42, "room": "<app>"}                     قراءة عدد زوار قاعة تطبيق: mizan | sana | midmak | sakan | mihrab
//   POST /hit/<app>    → {"visits": 43, "room": "<app>"}                     لبنة في جدار قاعة التطبيق
//   GET  /stats        → {"visits": …, "pages": {…}, "since": "…"}   كل الأرقام
//
// الدول والمدن (للمالك وحده): عند أول لبنة يضعها الجهاز في اليوم، في أي جدار من جدران الموقع،
// يُضاف واحد إلى عدد دولته وعدد مدينته كما يقدّرهما Cloudflare من الطلب (request.cf).
// تُحفظ الأعداد وحدها في مفتاح KV واحد اسمه `geo`، بلا عنوان ولا بصمة ولا وقت للزيارة.
// ومعها `rooms`: كم جهازًا من كل دولة زار كل قاعة («SA|sakan»)، و«SA|home» للصفحة الرئيسية.
// و`days`: لكل يوم عدد الأجهزة وزيارات الرئيسية وكل قاعة ({"2026-12-18":{"devices":n,"home":n,"rooms":{"sakan":n}}}).
// و`real`: مجموع الزوار الحقيقيين منذ بدء استبعاد الزواحف ({"devices":n,"home":n,"rooms":{…}}).
// ولا يعيدها أي مسار في هذا العامل: تُقرأ من لوحة Cloudflare فقط (KV ← labina-visits ← geo).
//
// حدّ العدّ: كل جهاز يُعدّ مرة واحدة في اليوم لكل عدّاد، ومهما أرسل من طلبات بعدها
// يبقى الرقم كما هو. يُعرف الجهاز ببصمة SHA-256 من عنوانه مع ملح عشوائي يتجدّد كل يوم
// (يُحفظ في KV ويُحذف بعد يومين)، فلا يُحفظ العنوان نفسه، ولا يمكن استرجاعه من البصمة.
// وتُحفظ البصمة في الذاكرة المؤقتة لـ Cloudflare (Cache API) حتى نهاية اليوم فقط، لا في KV.
//
// الزواحف والبرامج الآلية لا تُعدّ في أي عدّاد: يُعرف الطلب الآلي من وصف متصفحه (User-Agent)،
// أو من أنه آتٍ من شبكة مراكز بيانات معروفة (رقم ASN) لا من شبكة اتصالات منزلية أو جوال.
// ويُضاف واحد إلى `bots` في مفتاح `geo` مرة في اليوم لكل جهاز آلي، ليعرف المالك كم استُبعد.

const ALLOWED = ['https://labina.app', 'https://www.labina.app'];
const PAGES = ['mizan', 'sana', 'midmak', 'sakan', 'mihrab', 'hamish', 'satr', 'safoof', 'rpmo'];

const json = (body, headers, status = 200) => new Response(JSON.stringify(body), { status, headers });
const today = () => new Date().toISOString().slice(0, 10);
const num = async (env, key) => parseInt((await env.COUNTER.get(key)) || '0', 10) || 0;

async function dailySalt(env, day) {
  const key = 'salt:' + day;
  let salt = await env.COUNTER.get(key);
  if (!salt) {
    const b = new Uint8Array(16); crypto.getRandomValues(b);
    salt = [...b].map((x) => x.toString(16).padStart(2, '0')).join('');
    await env.COUNTER.put(key, salt, { expirationTtl: 172800 });
  }
  return salt;
}

// true أول مرة يُعدّ فيها هذا الجهاز لهذا العدّاد اليوم، وfalse بعدها
async function firstToday(request, env, counter) {
  const ip = request.headers.get('CF-Connecting-IP') || '';
  if (!ip) return false;
  const day = today();
  const salt = await dailySalt(env, day);
  const data = new TextEncoder().encode(`${salt}|${ip}|${counter}`);
  const hash = [...new Uint8Array(await crypto.subtle.digest('SHA-256', data))]
    .map((x) => x.toString(16).padStart(2, '0')).join('');
  const cache = caches.default;
  const mark = new Request(`https://count.labina.app/__seen/${day}/${hash}`);
  if (await cache.match(mark)) return false;
  const left = Math.max(60, Math.floor((Date.parse(day + 'T24:00:00Z') - Date.now()) / 1000));
  await cache.put(mark, new Response('1', { headers: { 'Cache-Control': `max-age=${left}` } }));
  return true;
}

const BOT_UA = /bot|crawl|spider|slurp|scrap|fetch|preview|headless|lighthouse|pagespeed|gtmetrix|pingdom|uptime|monitor|python|curl|wget|httpclient|okhttp|axios|go-http|java\/|node|phantom|selenium|puppeteer|playwright|facebookexternalhit|embedly|validator|checker|scan/i;
// شبكات مراكز بيانات وسحابة (ليست شبكات منازل ولا جوال)
const DC_ASN = new Set([15169, 396982, 19527, 8075, 8068, 16509, 14618, 14061, 24940, 213230, 16276, 63949, 20473, 45102, 37963, 132203, 45090, 31898, 55990, 136907, 135377, 212238, 9009, 60781, 51167, 40021, 36352, 46606, 22612, 26496, 398101, 398324, 7941, 202425, 210644, 174, 62567, 54113, 30633, 4785, 21859, 197540, 200019]);

function isBot(request) {
  const ua = request.headers.get('User-Agent') || '';
  if (!ua || ua.length < 20 || BOT_UA.test(ua)) return true;
  const asn = (request.cf || {}).asn;
  return typeof asn === 'number' && DC_ASN.has(asn);
}

async function loadGeo(env) {
  let geo;
  try { geo = JSON.parse((await env.COUNTER.get('geo')) || 'null'); } catch (e) { geo = null; }
  if (geo && geo.v === 2) return geo;
  // الأعداد القديمة (قبل استبعاد الزواحف) تُحفظ كما هي في geo-v1، ويبدأ العدّ من جديد
  if (geo) await env.COUNTER.put('geo-v1', JSON.stringify(geo));
  return { v: 2, since: today(), countries: {}, cities: {}, rooms: {}, bots: 0 };
}

// يضيف زيارة إلى سجلّ (يوم أو مجموع): device للجهاز، وroom للرئيسية أو القاعة
function tally(rec, device, room) {
  if (device) rec.devices = (rec.devices || 0) + 1;
  if (room === 'home') rec.home = (rec.home || 0) + 1;
  else if (room) { rec.rooms = rec.rooms || {}; rec.rooms[room] = (rec.rooms[room] || 0) + 1; }
}

// device: أول لبنة للجهاز اليوم في أي جدار (تُعدّ الدولة والمدينة)، room: قاعة عُدّ فيها الآن أو home أو null
async function countGeo(request, env, device, room) {
  if (!device && !room) return;
  const cf = request.cf || {};
  const country = cf.country || 'XX';
  const city = cf.city || '?';
  const geo = await loadGeo(env);
  if (device) {
    geo.countries[country] = (geo.countries[country] || 0) + 1;
    const ck = country + '|' + city;
    geo.cities[ck] = (geo.cities[ck] || 0) + 1;
  }
  if (room) {
    const rk = country + '|' + room;
    geo.rooms[rk] = (geo.rooms[rk] || 0) + 1;
  }
  geo.days = geo.days || {};
  const d = today();
  geo.days[d] = geo.days[d] || {};
  tally(geo.days[d], device, room);
  geo.real = geo.real || {};
  tally(geo.real, device, room);
  await env.COUNTER.put('geo', JSON.stringify(geo));
}

async function countBot(env) {
  const geo = await loadGeo(env);
  geo.bots = (geo.bots || 0) + 1;
  await env.COUNTER.put('geo', JSON.stringify(geo));
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const origin = request.headers.get('Origin') || '';
    const headers = {
      'Access-Control-Allow-Origin': ALLOWED.includes(origin) ? origin : ALLOWED[0],
      'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
      'Cache-Control': 'no-store',
      'Content-Type': 'application/json; charset=utf-8',
      'Vary': 'Origin',
    };
    if (request.method === 'OPTIONS') return new Response(null, { headers });

    const path = url.pathname.replace(/\/+$/, '') || '/';

    if (request.method === 'GET' && path === '/') {
      return json({ visits: await num(env, 'visits') }, headers);
    }

    if (request.method === 'GET' && path.startsWith('/room/')) {
      const page = path.slice(6);
      if (!PAGES.includes(page)) return json({ error: 'unknown page' }, headers, 404);
      return json({ visits: await num(env, 'page:' + page), room: page }, headers);
    }

    if (request.method === 'GET' && path === '/stats') {
      const pages = {};
      for (const p of PAGES) pages[p] = await num(env, 'page:' + p);
      return json({ visits: await num(env, 'visits'), pages, since: (await env.COUNTER.get('pages-since')) || null }, headers);
    }

    if (request.method === 'POST' && (path === '/hit' || path.startsWith('/hit/'))) {
      const page = path === '/hit' ? null : path.slice(5);
      if (page !== null && !PAGES.includes(page)) return json({ error: 'unknown page' }, headers, 404);
      const key = page ? 'page:' + page : 'visits';
      // يُقبل العدّ فقط من صفحات الموقع نفسه
      if (!ALLOWED.includes(origin)) return json({ visits: await num(env, key) }, headers, 403);

      let n = await num(env, key);
      // الزواحف لا تُعدّ: يُعاد الرقم كما هو، ويُعدّ الجهاز الآلي مرة في اليوم في geo.bots
      if (isBot(request)) {
        if (await firstToday(request, env, 'bot')) await countBot(env);
        return json(page ? { visits: n, room: page } : { visits: n }, headers);
      }
      let counted = false;
      if (await firstToday(request, env, key)) {
        n += 1; counted = true;
        await env.COUNTER.put(key, String(n));
        if (page && !(await env.COUNTER.get('pages-since'))) await env.COUNTER.put('pages-since', today());
      }
      // الدولة والمدينة مرة واحدة في اليوم لكل جهاز، مهما زار من جدران؛ والقاعة كلما عُدّت
      const device = await firstToday(request, env, 'geo');
      await countGeo(request, env, device, counted ? (page || 'home') : null);
      return json(page ? { visits: n, room: page } : { visits: n }, headers);
    }

    return json({ error: 'not found' }, headers, 404);
  },
};
