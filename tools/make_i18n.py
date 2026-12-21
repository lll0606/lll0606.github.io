"""Writes assets/i18n.js: Chinese and Spanish versions of the page text.

English lives in index.html itself (elements with data-i18n="key"); this file holds zh and es.
Paper titles and the full publication list stay in English on purpose.
Usage:  python3 tools/make_i18n.py
"""
import hashlib, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "i18n.js"

LOPEZ = "https://iciq.org/research-group/prof-nuria-lopez/overview/"
A = lambda href, text, cls="": f'<a{" class=" + chr(34) + cls + chr(34) if cls else ""} href="{href}">{text}</a>'
FHI = "https://www.fhi.mpg.de/2344301/2026_ertl_lecture"
AIM = "https://cordis.europa.eu/project/id/101306664"
KICK = "https://iciq.org/new/eu-funds-aim-project-to-develop-ai-driven-digital-twins-for-waste-to-value-technologies/"
LINDAU = "https://mediatheque.lindau-nobel.org/meetings/2026"
ICTAC = "https://ictac20.nl/"
JACS = "https://doi.org/10.1021/jacs.5c13140"
ADAMOX = "https://cordis.europa.eu/project/id/101149049"
SUPERVAL = "https://cordis.europa.eu/project/id/101115456"
NATCOM = "https://www.nature.com/articles/s41467-024-54274-2"
RESEARCH = "https://spj.science.org/doi/10.34133/research.0067"
CSR = "https://pubs.rsc.org/en/content/articlelanding/2020/cs/d0cs00795a"
AEL = "https://pubs.acs.org/doi/10.1021/acsenergylett.9b02749"
IOCHEM = "https://www.iochem-bd.org/"
MOTTO_ZH = '<span lang="zh-CN">流水不争先，争的是滔滔不绝。</span>'

ZH = {
    "cnname": "李璐璐（曾用名 李陆陆）",
    "role": "计算化学研究者<br>ICIQ，塔拉戈纳",
    "touch": "联系我",
    "reveal": "长按 3 秒显示",
    "l_email": "邮箱", "l_papers": "发表论文", "l_id": "ID", "l_code": "代码", "l_social": "社交",
    "n_path": "经历", "n_research": "研究", "n_news": "动态", "n_papers": "论文", "n_beyond": "科研之外", "n_places": "我的地图",
    "hello": "你好，我是璐璐",
    "intro1": f"我是一名计算化学研究者，在西班牙塔拉戈纳的加泰罗尼亚化学研究所（ICIQ）{A(LOPEZ, 'Núria López 教授课题组')}做博士后，同时担任课题组的科研小组负责人。",
    "intro2": f"我用 DFT 模拟、机器学习势和分子动力学研究工况下的催化剂，并把模拟数据公开分享在 {A(IOCHEM, 'ioChem-BD', 'nowrap')} 上。",
    "intro3": "我的计算化学之路从大连开始，在天津读博期间把模拟和自己做的实验结合起来，2023 年来到了塔拉戈纳。",
    "lately": "最近我主要在做 EIC 项目 AIM。",
    "outside": "工作之外，我喜欢运动和设计，尤其是把图画得好看，也喜欢拍照（还在练习中）。我还很好奇大脑是怎么学习的，和我训练的神经网络有什么不同。",
    "motto": MOTTO_ZH,
    "h_path": "经历", "h_research": "研究", "h_news": "动态", "h_papers": "论文", "h_beyond": "科研之外", "h_places": "我的地图",
    "py1": "2026 至今", "py2": "2024 至 2026", "py3": "2023 至 2024", "py4": "2017 至 2023", "py5": "2013 至 2017",
    "pt1": f"EIC 项目 {A(AIM, 'AIM')} 博士后，科研小组负责人，{A(LOPEZ, 'López 课题组')}，ICIQ",
    "pt2": f"玛丽·居里博士后学者（{A(ADAMOX, 'ADAMox')}），{A(LOPEZ, 'López 课题组')}，ICIQ",
    "pt3": f"EIC Pathfinder 项目 {A(SUPERVAL, 'SUPERVAL')} 博士后研究员，{A(LOPEZ, 'López 课题组')}，ICIQ，西班牙",
    "pt4": f"化学工程硕士、博士，{A('https://gonglab.tju.edu.cn/', 'ECAT')}，天津大学，中国",
    "pt5": "应用化学学士，大连理工大学，中国",
    "r1t": "氧化物的重构与非晶化", "r1d": "氧化物催化剂在反应条件下如何被还原、发生重构并走向非晶化。",
    "r2t": "值得信赖的机器学习势", "r2d": "用隐空间地图挑选训练数据，让势函数保持可靠。",
    "r3t": "极化子与自旋", "r3d": "极化子如何在可还原氧化物上迁移、改变负载的金属团簇，以及电催化剂中自旋与晶格如何耦合。",
    "r4t": "电极上的水和离子", "r4d": "界面水和碱金属阳离子在 CO<sub>2</sub> 还原和析氧反应中起什么作用。",
    "jacscover": "JACS 2026，封面",
    "m1": f"在柏林获得 {A(FHI, 'Clara Immerwahr Award 2026')}，并作获奖报告。",
    "m2": f"开始参与 EIC Pathfinder 项目 {A(AIM, 'AIM')}，11 月 3 日在巴塞罗那参加项目{A(KICK, '启动会')}。",
    "m3": f"开始担任{A(LOPEZ, 'López 课题组')}的科研小组负责人。",
    "m4": f"参加{A(LINDAU, '第 75 届林道诺贝尔奖得主大会')}，并在代尔夫特的 {A(ICTAC, 'ICTAC 2026')} 作报告。",
    "m5": f"我们关于极化子的论文登上了 {A(JACS, 'JACS 封面')}。",
    "ro1": "第一作者兼共同通讯作者 · 封面", "ro2": "共同第一作者", "ro3": "共同第一作者 · 封面", "ro4": "第一作者", "ro5": "共同第一作者",
    "allpapers": "全部 42 篇论文和 2 篇预印本",
    "legend": "<sup>†</sup> 共同第一作者 · <sup>*</sup> 通讯作者",
    "preprints": "预印本",
    "beyond": "我指导博士生和访问学生，在欧洲研究人员之夜向公众介绍催化研究，也和年轻研究者分享玛丽·居里项目的申请经验。",
    "mk_lived": "生活过", "mk_visited": "去过", "mk_hint": "拖动地图可移动，双指缩放或点击 + 和 &minus; 放大缩小", "mk_note": "多走走，多感受。",
    "footer": "ICIQ，Avinguda dels Països Catalans 16, 43007 Tarragona，西班牙 · 最后更新于 <span class=\"upd\"></span> · © <span class=\"upd-y\"></span> Lulu Li",
}

ES = {
    "cnname": "",
    "role": "Química computacional<br>ICIQ, Tarragona",
    "touch": "Escríbeme",
    "reveal": "Mantén pulsado 3 s",
    "l_email": "Correo", "l_papers": "Publicaciones", "l_id": "ID", "l_code": "Código", "l_social": "Redes",
    "n_path": "Trayectoria", "n_research": "Investigación", "n_news": "Noticias", "n_papers": "Publicaciones", "n_beyond": "Más allá de la investigación", "n_places": "Mi mapa",
    "hello": "Hola, soy Lulu",
    "intro1": f"Soy química computacional e investigadora posdoctoral en el {A(LOPEZ, 'grupo de la Prof. Núria López')} del ICIQ, en Tarragona, donde también soy coordinadora científica del grupo.",
    "intro2": f"Simulo catalizadores en condiciones de operación con simulaciones DFT, potenciales de aprendizaje automático y dinámica molecular, y comparto en abierto los datos de las simulaciones en {A(IOCHEM, 'ioChem-BD', 'nowrap')}.",
    "intro3": "Mi camino en la química computacional empezó en Dalian, creció durante el doctorado en Tianjin, donde combiné simulaciones con mis propios experimentos, y me trajo a Tarragona en 2023.",
    "lately": "Últimamente trabajo en el proyecto AIM del EIC.",
    "outside": "Fuera del trabajo me gustan el deporte, el diseño (sobre todo hacer gráficos bonitos) y hacer fotos, aunque todavía estoy practicando. Me encantaría vivir una vida larga y próspera, y también me interesa cómo aprende el cerebro, comparado con las redes neuronales que entreno.",
    "motto": MOTTO_ZH + " <em>El agua que fluye no compite por llegar primero, sino por no dejar nunca de fluir.</em>",
    "h_path": "Trayectoria", "h_research": "Investigación", "h_news": "Noticias", "h_papers": "Publicaciones", "h_beyond": "Más allá de la investigación", "h_places": "Mi mapa",
    "py1": "2026 hasta hoy", "py2": "2024 a 2026", "py3": "2023 a 2024", "py4": "2017 a 2023", "py5": "2013 a 2017",
    "pt1": f"Posdoc en el proyecto EIC {A(AIM, 'AIM')} y coordinadora científica del grupo, {A(LOPEZ, 'grupo López')}, ICIQ",
    "pt2": f"Investigadora posdoctoral Marie Skłodowska-Curie ({A(ADAMOX, 'ADAMox')}), {A(LOPEZ, 'grupo López')}, ICIQ",
    "pt3": f"Investigadora posdoctoral en el proyecto EIC Pathfinder {A(SUPERVAL, 'SUPERVAL')}, {A(LOPEZ, 'grupo López')}, ICIQ, España",
    "pt4": f"Máster y doctorado en Ingeniería Química, {A('https://gonglab.tju.edu.cn/', 'ECAT')}, Universidad de Tianjin, China",
    "pt5": "Grado en Química Aplicada, Universidad Tecnológica de Dalian, China",
    "r1t": "Reestructuración y amorfización de óxidos", "r1d": "Cómo los catalizadores de óxido se reducen, se reestructuran y se vuelven amorfos en condiciones de reacción.",
    "r2t": "Potenciales de aprendizaje automático fiables", "r2d": "Uso mapas del espacio latente para elegir los datos de entrenamiento, para que los potenciales sigan siendo fiables.",
    "r3t": "Polarones y espines", "r3d": "Cómo se mueven los polarones en óxidos reducibles y cambian los clústeres metálicos soportados, y cómo se acoplan el espín y la red en los electrocatalizadores.",
    "r4t": "Agua e iones en los electrodos", "r4d": "Qué hacen el agua interfacial y los cationes alcalinos durante la reducción de CO<sub>2</sub> y la evolución de oxígeno.",
    "jacscover": "JACS 2026, portada",
    "m1": f"Recibí el {A(FHI, 'Clara Immerwahr Award 2026')} en Berlín y di la conferencia del premio.",
    "m2": f"Empecé en el proyecto EIC Pathfinder {A(AIM, 'AIM')}, con la {A(KICK, 'reunión de lanzamiento')} en Barcelona el 3 de noviembre.",
    "m3": f"Empecé como coordinadora científica del {A(LOPEZ, 'grupo López')}.",
    "m4": f"{A(LINDAU, '75.ª Reunión de Premios Nobel de Lindau')} y una charla en {A(ICTAC, 'ICTAC 2026')}, en Delft.",
    "m5": f"Nuestro artículo sobre polarones fue {A(JACS, 'portada de JACS')}.",
    "ro1": "primera autora y coautora de correspondencia · portada", "ro2": "coprimera autora", "ro3": "coprimera autora · portada", "ro4": "primera autora", "ro5": "coprimera autora",
    "allpapers": "Los 42 artículos y 2 preprints",
    "legend": "<sup>†</sup> coprimera autoría · <sup>*</sup> autoría de correspondencia",
    "preprints": "Preprints",
    "beyond": "Superviso a estudiantes de doctorado y visitantes, hablo de catálisis con el público en la Noche Europea de los Investigadores y comparto consejos sobre las becas MSCA con investigadores más jóvenes.",
    "mk_lived": "he vivido", "mk_visited": "he visitado", "mk_hint": "arrastra para moverte; pellizca o usa + y &minus; para hacer zoom", "mk_note": "Viaja más, siente más.",
    "footer": "ICIQ, Avinguda dels Països Catalans 16, 43007 Tarragona, España · Actualizado en <span class=\"upd\"></span> · © <span class=\"upd-y\"></span> Lulu Li",
}

MONTHS = {
    "zh": [""] + [f"{i} 月" for i in range(1, 13)],
    "es": ["", "ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"],
}

CODE = r"""
(function () {
  var nodes = [].slice.call(document.querySelectorAll('[data-i18n]'));
  nodes.forEach(function (n) { n._en = n.innerHTML; });
  var months = [].slice.call(document.querySelectorAll('[data-m]'));
  months.forEach(function (n) { n._en = n.textContent; });
  var buttons = [].slice.call(document.querySelectorAll('.lang button'));
  function apply(l) {
    if (l !== 'zh' && l !== 'es') l = 'en';
    nodes.forEach(function (n) {
      var v = l === 'en' ? n._en : I18N[l][n.getAttribute('data-i18n')];
      n.innerHTML = v === undefined ? n._en : v;
    });
    months.forEach(function (n) {
      var m = +n.getAttribute('data-m');
      var y = n.getAttribute('data-y') || '';
      if (l === 'en' || !m) n.textContent = n._en;
      else n.textContent = l === 'zh' ? (y ? y + '.' + (m < 10 ? '0' : '') + m : I18N_MONTHS.zh[m]) : I18N_MONTHS.es[m] + (y ? ' ' + y : '');
    });
    // "last updated": the month the page was last published (from the server's Last-Modified date)
    var d = new Date(document.lastModified);
    if (!isNaN(d)) {
      var mi = d.getMonth() + 1, y = d.getFullYear();
      var EN_M = ['', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
      var ES_M = ['', 'enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'];
      var txt = l === 'zh' ? y + ' 年 ' + mi + ' 月' : l === 'es' ? ES_M[mi] + ' de ' + y : EN_M[mi] + ' ' + y;
      [].forEach.call(document.querySelectorAll('.upd'), function (n) { n.textContent = txt; });
      [].forEach.call(document.querySelectorAll('.upd-y'), function (n) { n.textContent = y; });
    }
    document.documentElement.lang = l === 'zh' ? 'zh-CN' : l;
    buttons.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-lang') === l ? 'true' : 'false'); });
    try { localStorage.setItem('lang', l); } catch (e) {}
    document.dispatchEvent(new CustomEvent('langchange', { detail: l }));
  }
  buttons.forEach(function (b) { b.addEventListener('click', function () { apply(b.getAttribute('data-lang')); }); });
  var saved = 'en';
  try { saved = localStorage.getItem('lang') || 'en'; } catch (e) {}
  apply(saved);
})();
"""

def stamp_version(path, name):
    """Give index.html a new ?v= for this file whenever its content changes, so browsers never show an old copy."""
    index = path.parent.parent / "index.html"
    v = hashlib.sha1(path.read_bytes()).hexdigest()[:8]
    t = index.read_text(encoding="utf-8")
    index.write_text(re.sub(r"assets/" + re.escape(name) + r"\?v=[0-9a-zA-Z]+", "assets/" + name + "?v=" + v, t), encoding="utf-8")


def main():
    OUT.write_text("/* generated by tools/make_i18n.py */\nvar I18N = " + json.dumps({"zh": ZH, "es": ES}, ensure_ascii=False, indent=1)
                   + ";\nvar I18N_MONTHS = " + json.dumps(MONTHS, ensure_ascii=False) + ";\n" + CODE, encoding="utf-8")
    print("saved", OUT, len(ZH), "zh keys,", len(ES), "es keys")

if __name__ == "__main__":
    main()
    stamp_version(OUT, "i18n.js")
