"""Interactive tools at the top of feature articles. render(name, topic) returns HTML with its own script."""
import json, re, html

WCSS = """<style>
.wd{margin:30px 0 0;padding:18px 16px 16px;background:#141414;color:#F7F3EC}
.wd h4{margin:0;font:900 20px/1.4 "Noto Serif SC",serif;color:#FFE800}
.wd .ws{margin:4px 0 12px;font-size:13px;color:#cfc9bf;line-height:1.6}
.wd input[type=range]{width:100%;accent-color:#FF48B0}
.wd .big{font:900 34px/1.2 "Noto Serif SC",serif;color:#fff}.wd .big small{font-size:15px;color:#cfc9bf;font-weight:400;margin-left:6px}
.wd .row{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}
.wd .row button{padding:6px 12px;border:1.5px solid #F7F3EC;color:#F7F3EC;font:700 13.5px var(--sans)}
.wd .row button.on{background:#FF48B0;border-color:#FF48B0;color:#141414}
.wd ul{list-style:none;margin:10px 0 0;padding:0}.wd li{display:flex;justify-content:space-between;gap:10px;padding:7px 0;border-top:1px solid #3a3a3a;font-size:14.5px;line-height:1.5}
.wd li b{font-weight:700}.wd li em{font-style:normal;color:#cfc9bf;white-space:nowrap;font-size:13px}
.wd li.g em{color:#7ee2a8}.wd li.r em{color:#ff7aa8}.wd li.y em{color:#FFE800}
.wd .bar{display:grid;grid-template-columns:7.5em 1fr 3.6em;gap:8px;align-items:center;padding:5px 0;font-size:13.5px;cursor:pointer}
.wd .bar i{display:block;height:14px;background:#FF48B0;transition:opacity .2s,background .2s}.wd .bar.off i{background:#555}.wd .bar.off{opacity:.55}
.wd .bar span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.wd .bar em{font-style:normal;text-align:right;color:#FFE800}
.wd .cal{display:grid;grid-template-columns:repeat(7,1fr);gap:4px;margin-top:8px}
.wd .cal b{font:400 11px var(--sans);color:#8f8a82;text-align:center}
.wd .cal button{aspect-ratio:1;border:1px solid #3a3a3a;color:#F7F3EC;font:700 13px var(--sans);position:relative}
.wd .cal button.on{background:#FFE800;color:#141414}.wd .cal button i{position:absolute;left:50%;bottom:4px;transform:translateX(-50%);display:flex;gap:2px}
.wd .cal button i s{width:4px;height:4px;border-radius:50%;background:#FF48B0;text-decoration:none}
.wd .note{margin-top:10px;font-size:12px;color:#8f8a82;line-height:1.6}
.wd .tl{position:relative;margin-top:6px}.wd .tl button{display:block;width:100%;text-align:left;padding:8px 0 8px 66px;border-top:1px solid #3a3a3a;color:#F7F3EC;font:400 14px/1.6 "Noto Serif SC",serif;position:relative}
.wd .tl button b{position:absolute;left:0;top:8px;font:900 15px var(--sans);color:#FFE800}.wd .tl button.on{background:#262626}
</style>"""

JS_GO = "function go(n){var h=[].slice.call(document.querySelectorAll('.ve h3'));for(var i=0;i<h.length;i++){if(h[i].textContent.trim().indexOf(n)===0){h[i].closest('.ve').scrollIntoView({behavior:'smooth',block:'center'});return}}}"

def e(s):
    return html.escape(str(s), quote=True)

def items(t):
    for b in t['body']:
        for it in b.get('items', []):
            yield b.get('h', ''), it

def money(*xs):
    for x in xs:
        m = re.search(r'\$\s?(\d{2,4})', x or '')
        if m:
            return int(m.group(1))
    return None

def box(title, sub, inner, note=''):
    return WCSS + '<section class="wd"><h4>%s</h4>%s</section>' % (e(title), inner)

# ---------------------------------------------------------------- price chart
def price(t):
    rows = []
    for h, it in items(t):
        nm = re.split(r'[｜]', it['name'])[0]
        nm = re.sub(r'^[^：:]{1,8}[：:]', '', nm)
        nm = re.split(r'\s*\$|，|人均', nm)[0].strip()
        v = money(it.get('sub'), it['name'], it.get('price'), ' '.join(b for a, b in (it.get('info') or [])))
        if v and nm:
            rows.append([nm, v])
    seen, R = set(), []
    for r in sorted(rows, key=lambda r: r[1]):
        if r[0] not in seen:
            seen.add(r[0]); R.append(r)
    if len(R) < 3:
        return ''
    lo, hi = R[0][1], R[-1][1]
    inner = ('<div class="big" id="wb">$%d<small id="wn"></small></div><input type="range" id="wr" min="%d" max="%d" step="1" value="%d" aria-label="预算">'
             '<div id="wl"></div>') % (hi, lo, hi, hi)
    js = """<script>(function(){%s var R=%s,mx=%d,r=document.getElementById('wr'),l=document.getElementById('wl');
l.innerHTML=R.map(function(x,i){return '<div class="bar" data-i="'+i+'"><span>'+x[0]+'</span><i style="width:'+Math.max(6,x[1]/mx*100)+'%%"></i><em>$'+x[1]+'</em></div>'}).join('');
[].forEach.call(l.children,function(d){d.onclick=function(){go(R[+d.dataset.i][0])}});
function up(){var v=+r.value,n=0;[].forEach.call(l.children,function(d,i){var ok=R[i][1]<=v;n+=ok;d.classList.toggle('off',!ok)});document.getElementById('wb').firstChild.nodeValue='$'+v;document.getElementById('wn').textContent='以内，可以去 '+n+' 家'}
r.oninput=up;up()})()</script>""" % (JS_GO, json.dumps(R, ensure_ascii=False), hi)
    return box('拖一下：你的预算能去哪几家', '按文中的人均价格从低到高排，点一行跳到那家。', inner, '价格按文中的算法估算，以各家菜单为准。') + js

# ---------------------------------------------------------------- NYE
NYE = None
def nye(t):
    rows = []
    for h, it in items(t):
        info = ' '.join(b for a, b in (it.get('info') or []))
        m = re.search(r'(上午|中午|下午|晚上)?\s*(\d{1,2})(?::(\d\d))?\s*点开门', info)
        f = re.search(r'通常\s*(上午|中午|下午|晚上)?\s*(\d{1,2})(?::(\d\d))?\s*(?:点)?满', info)
        if not m:
            continue
        def tm(p, hh, mm):
            hh = int(hh); mm = int(mm or 0)
            if p in ('下午', '晚上') and hh < 12: hh += 12
            return hh * 60 + mm
        o = tm(m.group(1), m.group(2), m.group(3))
        fl = None
        if f:
            fl = tm(f.group(1) or ('上午' if int(f.group(2)) >= 8 and 'pm' not in info else ''), f.group(2), f.group(3))
            if fl < o: fl += 12 * 60
        rows.append([it['name'].split('｜')[0], o, fl])
    if not rows:
        return ''
    inner = ('<div class="big" id="nt">10:00<small>出发到达</small></div><input type="range" id="nr" min="480" max="1260" step="15" value="600" aria-label="到达时间">'
             '<div class="row" id="ns"></div><ul id="nl"></ul>')
    js = """<script>(function(){%s var R=%s,r=document.getElementById('nr');
function f(m){return Math.floor(m/60)+':'+('0'+m%%60).slice(-2)}
function up(){var v=+r.value,a=[],b=[],c=[];R.forEach(function(x){if(v<x[1])c.push(x);else if(x[2]&&v>=x[2])b.push(x);else a.push(x)});
document.getElementById('nt').firstChild.nodeValue=f(v);
document.getElementById('ns').innerHTML='<button class="on">还能进 '+a.length+'</button><button>通常已满 '+b.length+'</button><button>还没开门 '+c.length+'</button>';
document.getElementById('nl').innerHTML=a.map(function(x){return '<li class="g" data-n="'+x[0]+'"><b>'+x[0]+'</b><em>'+(x[2]?'通常 '+f(x[2])+' 满':'一般不会满')+'</em></li>'}).join('')+b.map(function(x){return '<li class="r" data-n="'+x[0]+'"><b>'+x[0]+'</b><em>通常 '+f(x[2])+' 已满</em></li>'}).join('');
[].forEach.call(document.querySelectorAll('#nl li'),function(li){li.onclick=function(){go(li.dataset.n)}})}
r.oninput=up;up()})()</script>""" % (JS_GO, json.dumps(rows, ensure_ascii=False))
    return box('你几点能到？', '拖动时间，看看到那个时候哪些免费看点还能进。', inner, '满场时间是往年的经验，当天可能更早。') + js

# ---------------------------------------------------------------- ham
def ham(t):
    inner = ('<div class="big" id="hk">2.4 公斤</div><p class="ws" id="hs"></p>'
             '<label class="ws">几个人吃：<b id="hpv">8</b></label><input type="range" id="hp" min="2" max="30" value="8" aria-label="人数">'
             '<div class="row" id="hb"><button class="on" data-v="1">带骨</button><button data-v="0">去骨</button></div>'
             '<div class="row" id="hm"><button class="on" data-v="1">火腿是主菜</button><button data-v="0">还有别的主菜</button></div><ul id="hl"></ul>')
    shops = [["Meaty's", 19.99], ["Whole Beast Butchery", 28.95], ["Emilio's Butcher", 38.95], ["LP's Quality Meats", 50]]
    js = """<script>(function(){%s var S=%s,p=document.getElementById('hp'),bone=1,main=1;
function sel(id,cb){[].forEach.call(document.querySelectorAll('#'+id+' button'),function(b){b.onclick=function(){[].forEach.call(b.parentNode.children,function(x){x.classList.toggle('on',x===b)});cb(+b.dataset.v);up()}})}
sel('hb',function(v){bone=v});sel('hm',function(v){main=v});
function up(){var n=+p.value,g=bone?(main?300:180):(main?200:120),kg=Math.round(n*g/100)/10;
document.getElementById('hpv').textContent=n;document.getElementById('hk').textContent=kg+' 公斤';
document.getElementById('hs').textContent=kg<=2?'一块小号火腿就够了':kg<=5?'买半只':'买一整只后腿';
document.getElementById('hl').innerHTML=S.map(function(s){return '<li data-n="'+s[0]+'"><b>'+s[0]+'</b><em>约 $'+Math.round(s[1]*Math.max(kg,1))+'</em></li>'}).join('');
[].forEach.call(document.querySelectorAll('#hl li'),function(li){li.onclick=function(){go(li.dataset.n)}})}
p.oninput=up;up()})()</script>""" % (JS_GO, json.dumps(shops, ensure_ascii=False))
    return box('火腿计算器：要买多大？', '选人数和吃法，算出大概要几公斤，再看几家按公斤卖的肉铺大概多少钱。', inner,
               '按常见估算：带骨火腿当主菜每人约 300 克，有别的主菜约 180 克；去骨分别约 200 克和 120 克。价格只算按公斤卖的四家，实际按称重。') + js

# ---------------------------------------------------------------- late night
def late(t):
    rows = []
    for h, it in items(t):
        s = (it.get('sub') or '') + ' ' + it['name']
        m = re.search(r'凌晨\s*(\d)\s*点', s) or re.search(r'午夜', s)
        if not m:
            continue
        c = 24 + int(m.group(1)) if m.re.pattern.startswith('凌晨') else 24
        rows.append([it['name'].split('｜')[0], c])
    if not rows:
        return ''
    inner = '<div class="big" id="lt">23:00</div><input type="range" id="lr" min="22" max="27.5" step="0.5" value="23" aria-label="时间"><p class="ws" id="lc"></p><ul id="ll"></ul>'
    js = """<script>(function(){%s var R=%s,r=document.getElementById('lr');var d=new Date(),h=d.getHours()+d.getMinutes()/60;if(h<6)h+=24;if(h>=22&&h<=27.5)r.value=Math.round(h*2)/2;
function f(v){var hh=Math.floor(v)%%24;return (hh<10?'0':'')+hh+':'+(v%%1?'30':'00')}
function up(){var v=+r.value,a=R.filter(function(x){return x[1]>v}).sort(function(a,b){return b[1]-a[1]});document.getElementById('lt').textContent=f(v);
document.getElementById('lc').textContent='这个时间还开着 '+a.length+' 家';
document.getElementById('ll').innerHTML=a.map(function(x){return '<li class="g" data-n="'+x[0]+'"><b>'+x[0]+'</b><em>最晚到 '+f(x[1])+'</em></li>'}).join('');
[].forEach.call(document.querySelectorAll('#ll li'),function(li){li.onclick=function(){go(li.dataset.n)}})}
r.oninput=up;up()})()</script>""" % (JS_GO, json.dumps(rows, ensure_ascii=False))
    return box('现在几点？还有哪家开着', '默认是你手机上的时间。拖动看看，越晚剩下的越少。', inner, '按每家最晚的营业时间算，很多店只有周五周六开到最晚，去之前查一下当天时间。') + js

# ---------------------------------------------------------------- december calendar
DEC = [  # name, first day, last day (December 2026), days-of-week filter or None
 ['Martin Place 圣诞市集', 1, 24, None], ['Jolly 圣诞夜市', 10, 20, None], ['The Rocks 圣诞季', 1, 25, None], ['唐人街夜市', 1, 31, [5]],
 ['Green Square 夜市', 3, 3, None], ['Eat Drink Nights', 4, 31, None], ['村上隆回顾展', 5, 31, None], ['David Hockney: Bigger & Closer', 1, 31, None],
 ['Philippe Parreno: 5 Moons', 1, 31, None], ['On The Steps', 1, 12, None], ['FORMA', 3, 6, None], ['胡桃夹子', 1, 16, None],
 ['Domain 圣诞颂歌', 19, 19, None], ['圣母大教堂灯光秀', 15, 25, None], ['悉尼到霍巴特帆船赛', 26, 26, None], ['跨年烟花', 31, 31, None]]
def december(t):
    inner = '<div class="cal" id="dc"></div><ul id="dl"></ul>'
    js = """<script>(function(){%s var E=%s,c=document.getElementById('dc'),off=2;
var h='';['一','二','三','四','五','六','日'].forEach(function(x){h+='<b>'+x+'</b>'});for(var i=1;i<off;i++)h+='<span></span>';
function on(d){var w=(d+off-2)%%7+1;return E.filter(function(x){return d>=x[1]&&d<=x[2]&&(!x[3]||x[3].indexOf(w)>=0)})}
for(var d=1;d<=31;d++){var k=on(d).filter(function(x){return x[2]-x[1]<10}).length;h+='<button data-d="'+d+'">'+d+'<i>'+(k?'<s></s>':'')+(k>1?'<s></s>':'')+'</i></button>'}
c.innerHTML=h;function pick(d){[].forEach.call(c.querySelectorAll('button'),function(b){b.classList.toggle('on',+b.dataset.d===d)});
document.getElementById('dl').innerHTML=on(d).map(function(x){return '<li data-n="'+x[0]+'"><b>'+x[0]+'</b><em>'+(x[1]===x[2]?'只有这天':x[1]+' 到 '+x[2]+' 日')+'</em></li>'}).join('');
[].forEach.call(document.querySelectorAll('#dl li'),function(li){li.onclick=function(){go(li.dataset.n)}})}
[].forEach.call(c.querySelectorAll('button'),function(b){b.onclick=function(){pick(+b.dataset.d)}});var t=new Date();pick(t.getMonth()===11?t.getDate():1)})()</script>""" % (JS_GO, json.dumps(DEC, ensure_ascii=False))
    return box('点一天，看那天能去哪', '粉点是这天才有、或者只办几天的活动。', inner, '日期按文中整理，部分活动只在特定日子开放，以官网为准。') + js

# ---------------------------------------------------------------- fruit
FRUIT = [['芒果', [9, 10, 11, 12]], ['菠萝', [9, 10, 11]], ['西瓜蜜瓜', [10, 11]], ['蓝莓', [10, 11]], ['樱桃', [11, 12, 1]], ['枇杷', [11]],
 ['荔枝', [12, 1, 2]], ['桃子', [12, 1, 2]], ['葡萄', [12, 1, 2, 3, 4, 5]], ['红毛丹', [1, 2]], ['山竹', [2, 3]], ['无花果', [2, 3]],
 ['苹果', [3, 4, 5]], ['猕猴桃', [3, 4, 5]], ['亚洲梨', [3, 4, 5]], ['石榴', [3, 4, 5]], ['柿子', [4, 5]], ['释迦', [4, 5, 6, 7]],
 ['柑橘', [6, 7, 8, 9]], ['脐橙', [6, 7, 8]], ['柚子', [6, 7, 8]], ['血橙', [8, 9]], ['草莓', [7, 8, 9, 10]]]
def fruit(t):
    inner = '<div class="row" id="fm"></div><div class="big" id="fn"></div><p class="ws" id="fx"></p>'
    js = """<script>(function(){var F=%s,m=document.getElementById('fm');
m.innerHTML=[1,2,3,4,5,6,7,8,9,10,11,12].map(function(i){return '<button data-m="'+i+'">'+i+'月</button>'}).join('');
function pick(k){[].forEach.call(m.children,function(b){b.classList.toggle('on',+b.dataset.m===k)});var a=F.filter(function(x){return x[1].indexOf(k)>=0});
document.getElementById('fn').innerHTML=a.length+'<small>种水果当季</small>';document.getElementById('fx').textContent=a.map(function(x){return x[0]}).join('、')}
[].forEach.call(m.children,function(b){b.onclick=function(){pick(+b.dataset.m)}});pick(new Date().getMonth()+1)})()</script>""" % json.dumps(FRUIT, ensure_ascii=False)
    return box('这个月该吃什么水果', '默认是这个月，点其他月份看看。', inner, '按文中 Sydney Markets 每月应季清单整理，换季前后会有出入。') + js

# ---------------------------------------------------------------- chinatown timeline
CT = [['1818', '第一位华人麦世英来到悉尼，在 Parramatta 落脚。', 0], ['1848', '第一批契约劳工坐船抵达。', 0], ['1851', '新州发现金矿，大批广东人过来。', 0],
 ['1860s', '第一站：The Rocks。George Street 北段开起杂货店、饭馆和同乡宿舍。', 1], ['1881', '悉尼华人从 1861 年的 189 人增加到 1,321 人。', 1],
 ['1890s', '第二站：Haymarket 的 Campbell Street，靠着 Belmore Markets 菜市场。', 2], ['1906', '市政府拆掉整条 Wexford Street，724 人被赶走。', 2],
 ['1909', '新菜市场在 George Street 西边动工，就是今天的 Paddy\'s Markets。', 3], ['1930s', '第三站：Dixon Street 成为公认的唐人街。', 3],
 ['1942', '中国海员工会在 Dixon Street 成立。', 3], ['1970s', '白澳政策取消，唐人街重新热闹起来。', 3], ['1980', 'Dixon Street 改成步行街，两头立起牌楼。', 3]]
def chinatown(t):
    svg = ('<svg viewBox="0 0 300 220" style="width:100%;display:block;margin:6px 0 4px"><rect width="300" height="220" fill="#1f1f1f"/>'
           '<path d="M0 40 Q80 20 150 30 Q220 45 300 20 V0 H0Z" fill="#0078BF"/><text x="210" y="16" fill="#cfc9bf" font-size="10">海港</text>'
           '<line x1="150" y1="30" x2="150" y2="220" stroke="#555" stroke-width="10"/><text x="156" y="210" fill="#8f8a82" font-size="10">George St</text>'
           '<g id="cts"><circle data-s="1" cx="150" cy="52" r="14"/><circle data-s="2" cx="172" cy="170" r="14"/><circle data-s="3" cx="130" cy="180" r="14"/></g>'
           '<g fill="#F7F3EC" font-size="11" font-weight="700"><text x="168" y="56">1 The Rocks</text><text x="190" y="174">2 Campbell St</text><text x="40" y="184">3 Dixon St</text></g></svg>')
    inner = svg + '<div class="tl" id="ctl"></div>'
    js = """<script>(function(){var C=%s,l=document.getElementById('ctl');l.innerHTML=C.map(function(x,i){return '<button data-i="'+i+'"><b>'+x[0]+'</b>'+x[1]+'</button>'}).join('');
function pick(i){[].forEach.call(l.children,function(b){b.classList.toggle('on',+b.dataset.i===i)});var s=C[i][2];[].forEach.call(document.querySelectorAll('#cts circle'),function(c){c.setAttribute('fill',+c.dataset.s===s?'#FFE800':'#FF48B0');c.setAttribute('opacity',+c.dataset.s===s?1:.45)})}
[].forEach.call(l.children,function(b){b.onclick=function(){pick(+b.dataset.i)}});pick(3)})()</script>""" % json.dumps(CT, ensure_ascii=False)
    return box('一百六十年，三个地址', '点一个年份，看那时候唐人街在哪。', inner, '示意图，不按比例。') + js

# ---------------------------------------------------------------- coffee quadrant
def coffee(t):
    pts = [['Single O', 70, 70, 0], ['Reuben Hills', 100, 95, 0], ['Only Coffee Project', 205, 65, 1], ['Sample Coffee', 235, 100, 1],
           ['The Grounds', 75, 200, 2], ['bills', 105, 230, 2], ['Starbucks', 210, 205, 3], ["Gloria Jean's", 240, 235, 3]]
    desc = ['和朋友一起排队喝单品，顺便点评今天的豆子。', '一个人进店，点一杯手冲，不拍照，喝完就走。', '咖啡是配角，花墙、松饼和合照才是主角。', '要的是一张桌子、一个插座、一段没人打扰的时间。']
    svg = '<svg viewBox="0 0 300 300" id="cq" style="width:100%;display:block;margin-top:6px"><rect width="300" height="300" fill="#1f1f1f"/>'
    for i, (x, y) in enumerate([(0, 0), (150, 0), (0, 150), (150, 150)]):
        svg += '<rect data-q="%d" x="%d" y="%d" width="150" height="150" fill="%s" opacity=".18" style="cursor:pointer"/>' % (i, x, y, ['#FF48B0', '#0078BF', '#FFE800', '#cfc9bf'][i])
    svg += '<line x1="150" y1="0" x2="150" y2="300" stroke="#F7F3EC"/><line x1="0" y1="150" x2="300" y2="150" stroke="#F7F3EC"/>'
    svg += '<g fill="#cfc9bf" font-size="10"><text x="120" y="12">懂咖啡</text><text x="122" y="294">来拍照</text><text x="4" y="146">和朋友</text><text x="254" y="146">一个人</text></g>'
    svg += ''.join('<circle cx="%d" cy="%d" r="6" fill="#FFE800"/><text x="%d" y="%d" fill="#F7F3EC" font-size="10.5">%s</text>' % (x, y, x - 30, y - 10, e(n)) for n, x, y, q in pts) + '</svg>'
    inner = svg + '<p class="ws" id="cqd" style="margin-top:10px;font-size:15px;color:#fff"></p>'
    js = """<script>(function(){var D=%s;[].forEach.call(document.querySelectorAll('#cq rect[data-q]'),function(r){r.onclick=function(){[].forEach.call(document.querySelectorAll('#cq rect[data-q]'),function(x){x.setAttribute('opacity',x===r?.5:.18)});document.getElementById('cqd').textContent=D[+r.dataset.q]}});document.getElementById('cqd').textContent='点一个格子，看看你是哪一种。'})()</script>""" % json.dumps(desc, ensure_ascii=False)
    return box('悉尼咖啡人格坐标', '上面懂咖啡，下面来拍照；左边和朋友，右边一个人。', inner) + js

# ---------------------------------------------------------------- bookings difficulty
def bookings(t):
    D = [['Sano Omakase', 5, '只能排等位'], ['Sushi Oe', 5, '放位几分钟就满'], ["Yoshii's Omakase", 5, '每月 1 号放位'], ['Saint Peter', 4, '提前 6 个月'],
         ['Bistecca', 4, '去酒吧等位'], ['The Gidley', 3, '9 点半那场好订'], ['Firedoor', 3, '周三周四好订']]
    inner = ''.join('<div class="bar" data-n="%s"><span>%s</span><i style="width:%d%%"></i><em>%s</em></div>' % (e(n), e(n), d * 20, '●' * d) for n, d, x in D)
    inner += '<ul>' + ''.join('<li data-n="%s"><b>%s</b><em>%s</em></li>' % (e(n), e(n), e(x)) for n, d, x in D) + '</ul>'
    js = "<script>(function(){%s [].forEach.call(document.querySelectorAll('.wd [data-n]'),function(x){x.style.cursor='pointer';x.onclick=function(){go(x.dataset.n)}})})()</script>" % JS_GO
    return box('难度排行', '五颗点最难。下面一行是每家最有用的一招。', inner, '难度是按 11 月 13 日查到的空位情况给的估计。') + js

# ---------------------------------------------------------------- cocktail flavours
def cocktail(t):
    fl = ['茉莉', '荔枝', '柚子', '梅子', '玄米茶', '芝麻', '茅台', '桂花', '草莓', '抹茶', '姜']
    rows = [[it['name'].split('｜')[-1], it['name'] + it.get('text', '')] for h, it in items(t)]
    inner = '<div class="row" id="cf">%s</div><ul id="cl"></ul>' % ''.join('<button data-f="%s">%s</button>' % (f, f) for f in fl)
    js = """<script>(function(){%s var R=%s,b=document.querySelectorAll('#cf button');function pick(f){[].forEach.call(b,function(x){x.classList.toggle('on',x.dataset.f===f)});
var a=R.filter(function(r){return r[1].indexOf(f)>=0});document.getElementById('cl').innerHTML=a.map(function(r){return '<li data-n="'+r[0]+'"><b>'+r[0]+'</b><em>有'+f+'味</em></li>'}).join('')||'<li><b>暂时没有</b></li>';
[].forEach.call(document.querySelectorAll('#cl li[data-n]'),function(li){li.onclick=function(){var h=[].slice.call(document.querySelectorAll('.ve h3'));for(var i=0;i<h.length;i++)if(h[i].textContent.indexOf(li.dataset.n)>=0){h[i].closest('.ve').scrollIntoView({behavior:'smooth',block:'center'});return}}})}
[].forEach.call(b,function(x){x.onclick=function(){pick(x.dataset.f)}});pick('荔枝')})()</script>""" % (JS_GO, json.dumps(rows, ensure_ascii=False))
    return box('想喝什么味道？', '点一个味道，看看哪几家有。', inner) + js

# ---------------------------------------------------------------- books
def books(t):
    W = [['喜欢摄影', ['Definitive Dupain', 'Passage: The Art of Atong Atem']], ['喜欢时尚', ['Grace: Now', 'Dressing Up: Sandy Liang', 'Schiaparelli: Anglomaniac']],
         ['刚买房、在装修', ['Robson Rak: Permanent Residence', 'How To Start an Art Collection']], ['喜欢种花做饭', ['Diary of an English Garden', 'Flamingo Estate Pleasure Principles']],
         ['预算 $60 以内', ['Simone Gooch: Flowers in the Front Seat', 'Flamingo Estate Pleasure Principles']], ['喜欢澳洲艺术', ['Margaret Preston', 'Definitive Dupain']]]
    inner = '<div class="row" id="bw">%s</div><ul id="bl"></ul>' % ''.join('<button data-i="%d">%s</button>' % (i, e(w[0])) for i, w in enumerate(W))
    js = """<script>(function(){%s var W=%s,b=document.querySelectorAll('#bw button');function pick(i){[].forEach.call(b,function(x){x.classList.toggle('on',+x.dataset.i===i)});
document.getElementById('bl').innerHTML=W[i][1].map(function(n){return '<li data-n="'+n+'"><b>'+n+'</b><em>看介绍</em></li>'}).join('');
[].forEach.call(document.querySelectorAll('#bl li'),function(li){li.onclick=function(){go(li.dataset.n)}})}
[].forEach.call(b,function(x){x.onclick=function(){pick(+x.dataset.i)}});pick(0)})()</script>""" % (JS_GO, json.dumps(W, ensure_ascii=False))
    return box('送给谁？', '选一个人，帮你挑书。', inner) + js

# ---------------------------------------------------------------- season meter (jacaranda, mango)
def season(t, a, b, label, peak):
    js = """<script>(function(){var d=new Date(),y=d.getFullYear(),s=new Date(y,%d,%d),e=new Date(y,%d,%d);if(e<s){if(d<=e){s.setFullYear(y-1)}else{e.setFullYear(y+1)}}var k=Math.max(0,Math.min(1,(d-s)/(e-s)));
document.getElementById('sm').style.left=(k*100)+'%%';document.getElementById('st').textContent=d<s?'还没到季节，%s':d>e?'今年的季节已经过了，明年再来':'现在正是季节，%s'})()</script>""" % (a[0], a[1], b[0], b[1], label, peak)
    inner = ('<div style="position:relative;height:18px;margin:16px 0 6px;background:linear-gradient(90deg,#3a3a3a,#8B5CF6 35%%,#FF48B0 60%%,#3a3a3a)"><i id="sm" style="position:absolute;top:-6px;width:4px;height:30px;background:#FFE800"></i></div>'
             '<div style="display:flex;justify-content:space-between;font-size:12px;color:#cfc9bf"><span>%d 月 %d 日</span><span>%d 月 %d 日</span></div><p class="big" id="st" style="font-size:20px;margin-top:10px"></p>') % (a[0] + 1, a[1], b[0] + 1, b[1])
    return box('现在是不是季节？', '黄线是今天。', inner) + js

# ---------------------------------------------------------------- airport
def airport(t):
    inner = ('<div class="ap"><div class="apq"><span>几个人</span><div class="aps" id="apn">' + ''.join('<button data-v="%d"%s>%d</button>' % (i, ' class="on"' if i == 1 else '', i) for i in range(1, 7)) + '</div></div>'
             '<div class="apq"><span>行李</span><div class="aps" id="apl"><button data-v="0" class="on">轻装</button><button data-v="1">大箱子</button></div></div>'
             '<div class="apq"><span>最在意</span><div class="aps" id="apg"><button data-v="c" class="on">省钱</button><button data-v="t">省时间</button></div></div>'
             '<ol id="apo"></ol></div>')
    css = """<style>.ap .apq{display:flex;align-items:center;gap:10px;margin:8px 0}.ap .apq>span{flex:none;width:52px;font:600 13px var(--sans);color:#bdb6aa}
.ap .aps{display:flex;flex-wrap:wrap;gap:6px}.ap .aps button{all:unset;cursor:pointer;min-width:30px;text-align:center;padding:5px 10px;background:transparent;color:#fff;border:1.5px solid #fff;font:700 13.5px var(--sans)}
.ap .aps button.on{background:#FFE800;color:#141414;border-color:#FFE800}.ap ol{list-style:none;margin:14px 0 0;padding:0}
.ap li{display:grid;grid-template-columns:1fr auto;gap:2px 10px;padding:10px 0;border-top:1px solid #444}.ap li b{font:800 15.5px 'Noto Serif SC',serif}
.ap li em{font-style:normal;font:800 16px var(--sans);text-align:right}.ap li small{grid-column:1/-1;color:#bdb6aa;font-size:12.5px}
.ap li.best{background:#FFE800;margin:0 -10px;padding:10px;border-top-color:#FFE800}.ap li.best b,.ap li.best em,.ap li.best small{color:#141414}.ap li.no{opacity:.4}</style>"""
    js = """<script>(function(){var O=[
{n:'420 路巴士到 Mascot，再坐火车',pp:8,car:0,t:40,lug:0,d:'约 35 到 45 分钟，没有站台费'},
{n:'从 Wolli Creek 走路，再坐火车',pp:4.5,car:0,t:45,lug:0,walk:1,d:'走 20 多分钟，只适合轻装'},
{n:'机场火车直达',pp:23,car:0,t:18,lug:1,d:'约 13 到 20 分钟，含 $18.61 站台费'},
{n:'出租车定价',pp:0,car:60,maxi:80,t:28,lug:1,d:'进 CBD 固定 $60，五人以上叫大车 $80'},
{n:'Uber 或 DiDi',pp:0,car:50,maxi:80,t:28,lug:1,d:'一般 $40 到 $60，下雨和高峰会涨价'}];
var st={n:1,l:0,g:'c'};function sel(id,k,num){var b=document.querySelectorAll('#'+id+' button');[].forEach.call(b,function(x){x.onclick=function(){[].forEach.call(b,function(y){y.classList.remove('on')});x.classList.add('on');st[k]=num?+x.dataset.v:x.dataset.v;draw()}})}
function cost(o){if(o.car)return st.n>4?o.maxi:o.car;return o.pp*st.n}
function draw(){var L=O.map(function(o){var ok=!(st.l&&o.walk);var c=cost(o);var score=st.g=='c'?c+(ok?0:9999)+(st.l&&!o.lug?25*st.n:0):o.t+(ok?0:9999)+c/1000;return {o:o,c:c,ok:ok,s:score}}).sort(function(a,b){return a.s-b.s});
document.getElementById('apo').innerHTML=L.map(function(x,i){return '<li class="'+(i==0&&x.ok?'best':'')+(x.ok?'':' no')+'"><b>'+x.o.n+'</b><em>$'+Math.round(x.c)+'</em><small>'+(x.ok?x.o.d:'带大箱子不建议')+(st.n>1&&x.o.pp?'，'+st.n+' 人合计':'')+'</small></li>'}).join('')}
sel('apn','n',1);sel('apl','l',1);sel('apg','g',0);draw()})()</script>"""
    return box('几个人，怎么进城最划算', '', inner) + css + js


# ---------------------------------------------------------------- inflation bars
def infl(t):
    B = t.get('feature', {}).get('bars') or []
    if not B:
        return ''
    mx = max(b[3] for b in B)
    rows = ''.join('<div class="ib"><span>%s</span><i style="width:%d%%"></i><em>+%d%%</em><small>%s</small></div>' % (e(b[0]), max(8, b[3] / mx * 100), b[3], e(b[1] + ' 到 ' + b[2])) for b in sorted(B, key=lambda b: -b[3]))
    css = """<style>.ib{display:grid;grid-template-columns:72px 1fr 54px;align-items:center;gap:4px 10px;padding:9px 0;border-top:1px solid #444}
.ib span{font:700 14px var(--sans);color:#fff}.ib i{display:block;height:14px;background:#FFE800}.ib em{font-style:normal;font:800 15px var(--sans);color:#fff;text-align:right}
.ib small{grid-column:2/-1;color:#bdb6aa;font-size:12px}</style>"""
    return box('这十来年，什么涨得最多', '', rows) + css


# ---------------------------------------------------------------- crime by LGA
def crime(t):
    C = t.get('feature', {}).get('crime')
    if not C:
        return ''
    btn = ''.join('<button data-i="%d"%s>%s</button>' % (i, ' class="on"' if i == 0 else '', e(k)) for i, k in enumerate(C['keys']))
    inner = '<div class="cr"><div class="crb">%s</div><p class="crn" id="crn"></p><div id="crl"></div></div>' % btn
    css = """<style>.cr .crb{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 10px}.cr .crb button{all:unset;cursor:pointer;padding:5px 9px;border:1.5px solid #fff;color:#fff;font:700 13px var(--sans)}
.cr .crb button.on{background:#FFE800;border-color:#FFE800;color:#141414}.cr .crn{color:#bdb6aa;font-size:12.5px;margin:0 0 6px}
.cr .r{display:grid;grid-template-columns:118px 1fr 44px;align-items:center;gap:8px;padding:4px 0;font:600 12.5px var(--sans);color:#fff}
.cr .r .b{position:relative;height:12px}.cr .r .b i{position:absolute;left:0;top:0;bottom:0;background:#0078BF}.cr .r.hi .b i{background:#FF48B0}
.cr .r .b u{position:absolute;top:-3px;bottom:-3px;width:2px;background:#FFE800}.cr .r em{font-style:normal;text-align:right}</style>"""
    js = """<script>(function(){var C=%s;var l=document.getElementById('crl'),n=document.getElementById('crn'),B=document.querySelectorAll('.cr .crb button');
function draw(i){var rows=C.lga.map(function(x){return [x[0],x[1][i]]}).sort(function(a,b){return b[1]-a[1]});var mx=Math.max(2,rows[0][1]);
n.textContent=C.note[i]+'。黄线是全州平均水平。';
l.innerHTML=rows.map(function(r){return '<div class="r'+(r[1]>=1.2?' hi':'')+'"><span>'+r[0]+'</span><span class="b"><i style="width:'+(r[1]/mx*100)+'%%"></i><u style="left:'+(1/mx*100)+'%%"></u></span><em>'+r[1].toFixed(1)+'</em></div>'}).join('')}
[].forEach.call(B,function(b){b.onclick=function(){[].forEach.call(B,function(x){x.classList.remove('on')});b.classList.add('on');draw(+b.dataset.i)}});draw(0)})()</script>""" % json.dumps(C, ensure_ascii=False)
    sc = ''
    if C.get('sc'):
        W, H, L, B, T_, Rr = 340, 300, 34, 34, 12, 10
        X = lambda v: L + v / 1.6 * (W - L - Rr)
        Y = lambda v: H - B - min(v, 2.0) / 2.0 * (H - B - T_)
        lab = {'City of Sydney': (-8, 4, 'end'), 'Burwood': (8, 4, 'start'), 'Waverley': (8, 4, 'start'), 'Willoughby': (8, 4, 'start'),
               'Penrith': (8, -4, 'start'), 'Strathfield': (8, 11, 'start'), 'Parramatta': (-8, -2, 'end'), 'Randwick': (8, 12, 'start'),
               'Central Coast': (8, 2, 'start'), 'Ku-ring-gai': (8, 4, 'start'), 'Mosman': (8, 4, 'start'), 'Fairfield': (8, 4, 'start')}
        g = ['<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#555" stroke-dasharray="3 3"/>' % (X(0), Y(0), X(1.6), Y(1.6))]
        g.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#FFE800"/><line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#FFE800"/>' % (X(1), T_, X(1), H - B, L, Y(1), W - Rr, Y(1)))
        for nm, rx, vx in C['sc']:
            col = '#FF48B0' if vx > rx * 1.4 else ('#0078BF' if rx > vx * 1.0 else '#fff')
            cy = Y(vx)
            g.append('<circle cx="%.1f" cy="%.1f" r="4.5" fill="%s"/>' % (X(rx), cy, col))
            if nm in lab:
                dx, dy, anchor = lab[nm]
                t = 'CBD %.1f' % vx if nm == 'City of Sydney' else nm
                g.append('<text x="%.1f" y="%.1f" text-anchor="%s" fill="#fff" font-size="10.5">%s</text>' % (X(rx) + dx, cy + dy, anchor, e(t)))
        g.append('<text x="%d" y="%d" fill="#bdb6aa" font-size="10.5" text-anchor="end">居住风险 →</text>' % (W - Rr, H - 10))
        g.append('<text x="12" y="%d" fill="#bdb6aa" font-size="10.5" transform="rotate(-90 12 %d)" text-anchor="end">人流风险 →</text>' % (T_ + 4, T_ + 4))
        g.append('<text x="%d" y="%d" fill="#FF48B0" font-size="11" font-weight="700">商场和夜生活型</text>' % (L + 4, T_ + 12))
        g.append('<text x="%d" y="%d" fill="#0078BF" font-size="11" font-weight="700" text-anchor="end">居住型</text>' % (W - Rr, Y(0.15)))
        svg = '<svg viewBox="0 0 %d %d" width="100%%" style="display:block;font-family:var(--sans)">%s</svg>' % (W, H, ''.join(g))
        sc = box('同样是 1 倍，风险不一样', '', '<p class="crn">横轴是住在这里的风险，纵轴是来这里的风险，黄线是全州平均。粉色的点人流风险远高于居住风险，蓝色的点正好相反。CBD 的人流风险是 3.6 倍，超出了图的范围。</p>' + svg)
    return box('选一种犯罪，看 34 个区排第几', '', inner) + css + js + sc


def render(name, t):
    fn = {'crime': crime, 'infl': infl, 'airport': airport, 'price': price, 'nye': nye, 'ham': ham, 'late': late, 'december': december, 'fruit': fruit, 'chinatown': chinatown, 'coffee': coffee,
          'bookings': bookings, 'cocktail': cocktail, 'books': books,
          'jacaranda': lambda t: season(t, (9, 20), (10, 28), '每年 10 月底开始开花', '去 McDougall Street 看紫色隧道'),
          'mango': lambda t: season(t, (8, 1), (2, 31), '九十月开始', '十二月到一月最好吃')}.get(name)
    return fn(t) if fn else ''
