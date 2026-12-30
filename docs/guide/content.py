"""Text and drawings of the beginner's guide. AR{...}AR marks Arabic inside drawings and tables."""
from math import cos, pi, sin

BLUE, ORANGE, GREEN, PINK, PURPLE, RED, TEAL = ("#257de0", "#f47230", "#009e73", "#d83a7c", "#6a4ce2",
                                                "#d6393a", "#00857a")


def beads():
    cols = [BLUE, ORANGE, GREEN, PINK, PURPLE, "#f2a600"]
    a = [(35 + i * 27, 80 + 9 * sin(i * 1.3)) for i in range(10)]
    b = [(545 + (18 + 3.1 * i) * cos(i * .85), 82 + (14 + 2.4 * i) * sin(i * .85)) for i in range(18)]

    def chain(p):
        line = " ".join(f"{x:.0f},{y:.0f}" for x, y in p)
        return f'<polyline points="{line}" fill="none" stroke="#8b93a3" stroke-width="4"/>' + "".join(
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="11" fill="{cols[i % 6]}" stroke="#fff" stroke-width="2"/>'
            for i, (x, y) in enumerate(p))
    return f'''<svg viewBox="0 0 680 190">{chain(a)}{chain(b)}
<path d="M330 80h95" stroke="#20242c" stroke-width="4"/><path d="M420 70l18 10-18 10z"/>
<text x="380" y="60" text-anchor="middle" class="b">folds · ينطوي</text>
<text x="155" y="165" text-anchor="middle">chain of amino acids · سلسلة أحماض أمينية</text>
<text x="545" y="180" text-anchor="middle">3D shape · شكل ثلاثي الأبعاد</text></svg>'''


def flow(steps, color):
    w, out = 680 / len(steps), ""
    for i, (en, ar) in enumerate(steps):
        x = i * w
        out += (f'<rect x="{x + 5}" y="22" width="{w - 22}" height="86" rx="12" fill="{color}"/>'
                f'<circle cx="{x + 5 + (w - 22) / 2}" cy="22" r="16" fill="#fff" stroke="{color}" stroke-width="3"/>'
                f'<text x="{x + 5 + (w - 22) / 2}" y="27" text-anchor="middle" class="b">{i + 1}</text>'
                f'<text x="{x + 5 + (w - 22) / 2}" y="64" text-anchor="middle" class="b w">{en}</text>'
                f'<text x="{x + 5 + (w - 22) / 2}" y="91" text-anchor="middle" class="w">{ar}</text>')
        if i < len(steps) - 1:
            out += f'<path d="M{x + w - 14} 57l13 8-13 8z" fill="#20242c"/>'
    return f'<svg viewBox="0 0 680 112">{out}</svg>'


def superpose():
    p = [(0, 60), (35, 25), (75, 45), (110, 10), (150, 35)]
    q = [(0, 55), (37, 30), (74, 38), (113, 16), (165, 5)]

    def ch(pts, dx, dy, c, rot=0):
        s = " ".join(f"{x},{y}" for x, y in pts)
        return (f'<g transform="translate({dx},{dy}) rotate({rot},75,35)"><polyline points="{s}" fill="none" stroke="{c}" stroke-width="5"/>'
                + "".join(f'<circle cx="{x}" cy="{y}" r="8" fill="{c}" stroke="#fff" stroke-width="2"/>' for x, y in pts) + "</g>")
    gaps = "".join(f'<path d="M{480 + a} {45 + b}L{480 + c} {45 + d}" stroke="{RED}" stroke-width="3"/>'
                   for (a, b), (c, d) in zip(p, q))
    return f'''<svg viewBox="0 0 680 165">{ch(p, 25, 20, BLUE)}{ch(q, 190, 55, ORANGE, 65)}
<path d="M375 75h55" stroke="#20242c" stroke-width="4"/><path d="M426 65l18 10-18 10z"/>
{ch(p, 480, 45, BLUE)}{ch(q, 480, 45, ORANGE)}{gaps}
<text x="165" y="158" text-anchor="middle">before · قبل</text>
<text x="560" y="140" text-anchor="middle">after: one on top of the other</text>
<text x="560" y="160" text-anchor="middle">بعد المطابقة: أحدهما فوق الآخر</text></svg>'''


def pic(name, title_en, title_ar, color, big=""):
    return (f'<div class="card"><img src="{{{{img:{name}}}}}"><div class="big" style="color:{color}">{big}</div>'
            f'<b>{title_en}</b><div dir="rtl">AR{{{title_ar}}}AR</div></div>')


def sw(c, t):
    return f'<span><span class="sw" style="background:{c}"></span>{t}</span>'


def table(head, rows, dirs=("ltr", "ltr", "rtl")):
    def row(tag, cells):
        return "<tr>" + "".join(
            f'<{tag} dir="{d}">' + (f"AR{{{c}}}AR" if d == "rtl" else c) + f"</{tag}>" for c, d in zip(cells, dirs)) + "</tr>"
    return "<table>" + row("th", head) + "".join(row("td", r) for r in rows) + "</table>"


PAGES = [
    {"cover": True, "html": '''<div><h1>How good is an AI-predicted protein?</h1><p style="margin-top:5mm">A beginner's guide to our project. No biology or programming needed.</p></div>
<div class="pic"><img src="{{img:overlay_4AKE_A_core_fit.png}}"><div style="display:flex;justify-content:space-between;margin-top:3mm"><span><span class="sw" style="background:#257de0"></span>Real structure · البنية الحقيقية</span><span><span class="sw" style="background:#f47230"></span>AI prediction · تنبؤ الذكاء الاصطناعي</span></div></div>
<div dir="rtl" lang="ar"><h1 class="arh">ما مدى دقة تنبؤ الذكاء الاصطناعي بشكل البروتين؟</h1><p style="margin-top:4mm">دليل المبتدئين لمشروعنا. لا تحتاج إلى معرفة سابقة بالأحياء أو البرمجة.</p></div>'''},

    {"en": "What is a protein?", "ar": "ما هو البروتين؟", "color": PURPLE, "tint": "#efebfd", "visual": beads(), "text": [
        ('''<h3>A tiny machine</h3><p>Proteins are tiny machines inside every living cell. They digest food, carry oxygen and move muscles.</p><p>A protein is a chain of small pieces called <b>amino acids</b>, like beads on a string. In the project, each bead is called a <b>residue</b> and has a number: 1, 2, 3 and so on.</p>''',
         '''<h3>آلة صغيرة جدًا</h3><p>البروتينات آلات صغيرة جدًا داخل كل خلية حية. تهضم الطعام وتنقل الأكسجين وتحرك العضلات.</p><p>البروتين سلسلة من قطع صغيرة تسمى <b>الأحماض الأمينية</b>، مثل خرز في خيط. في هذا المشروع تسمى كل خرزة <b>وحدة بنائية</b> (residue) ولها رقم: 1 ثم 2 ثم 3 وهكذا.</p>'''),
        ('''<h3>Shape decides the job</h3><p>The chain folds into a 3D shape. The shape decides what the protein can do, just as the shape of a key decides which lock it opens.</p><p>That is why scientists want to know the exact shape. It helps them understand diseases and design medicines.</p>''',
         '''<h3>الشكل يحدد الوظيفة</h3><p>تنطوي السلسلة لتكوّن شكلًا ثلاثي الأبعاد. هذا الشكل يحدد ما يستطيع البروتين فعله، كما يحدد شكل المفتاح القفل الذي يفتحه.</p><p>لذلك يريد العلماء معرفة الشكل بدقة، فهذا يساعدهم على فهم الأمراض وتصميم الأدوية.</p>'''),
        ('''<div class="tip"><b>How small?</b> We measure in <b>ångströms (Å)</b>. One ångström is a ten-billionth of a metre. Two neighbouring beads are about 3.8 Å apart.</div>''',
         '''<div class="tip"><b>ما مدى صغره؟</b> نقيس بوحدة <b>الأنغستروم (Å)</b>، وهي جزء من عشرة مليارات جزء من المتر. المسافة بين خرزتين متجاورتين نحو 3.8 Å.</div>''')]},

    {"en": "Two ways to find the shape", "ar": "طريقتان لمعرفة الشكل", "color": BLUE, "tint": "#e6f0fc", "visual": f'''<svg viewBox="0 0 680 150">
<rect x="5" y="5" width="325" height="140" rx="16" fill="{BLUE}"/><rect x="350" y="5" width="325" height="140" rx="16" fill="{ORANGE}"/>
<g stroke="#fff" stroke-width="4" fill="none"><path d="M35 75h60"/><path d="M95 55l24 20-24 20-14-20z" fill="#fff"/><path d="M125 70l45-30M127 75h50M125 80l45 30"/></g><g fill="#fff"><circle cx="190" cy="32" r="5"/><circle cx="196" cy="75" r="5"/><circle cx="190" cy="118" r="5"/></g>
<text x="263" y="62" text-anchor="middle" class="b w">Experiment</text><text x="263" y="88" text-anchor="middle" class="w">التجربة</text><text x="263" y="114" text-anchor="middle" class="w s">X-rays + crystal</text>
<g stroke="#fff" stroke-width="2.5">{"".join(f'<path d="M{385 + 45 * c} {35 + 40 * a}L{430 + 45 * c} {35 + 40 * b}"/>' for c in range(2) for a in range(3) for b in range(3))}</g><g fill="#fff">{"".join(f'<circle cx="{385 + 45 * c}" cy="{35 + 40 * a}" r="8"/>' for c in range(3) for a in range(3))}</g>
<text x="585" y="62" text-anchor="middle" class="b w">Prediction</text><text x="585" y="88" text-anchor="middle" class="w">التنبؤ</text><text x="585" y="114" text-anchor="middle" class="w s">AI: AlphaFold</text></svg>''', "text": [
        ('''<h3>1. Experiment: measure it</h3><p>Scientists grow crystals of the protein and shine X-rays on them. The pattern shows where the atoms are. This is called <b>X-ray crystallography</b>. It is reliable, but can take months or years.</p><p>The results are shared in a free library, the <b>Protein Data Bank (PDB)</b>. Each structure has a short code such as <b>4AKE</b>.</p>''',
         '''<h3>1. التجربة: نقيس الشكل</h3><p>يصنع العلماء بلورات من البروتين ويسلطون عليها الأشعة السينية، فيكشف النمط الناتج أماكن الذرات. تسمى هذه الطريقة <b>علم البلورات بالأشعة السينية</b>. وهي موثوقة لكنها قد تستغرق شهورًا أو سنوات.</p><p>تُنشر النتائج في مكتبة مجانية هي <b>بنك بيانات البروتين (PDB)</b>، ولكل بنية رمز قصير مثل 4AKE.</p>'''),
        ('''<h3>2. Prediction: let AI work it out</h3><p><b>AlphaFold</b> is an artificial intelligence program. It reads the list of amino acids and predicts the 3D shape. It learned from the many structures already in the PDB.</p><p>It is fast and often very accurate, but it is still a prediction.</p>''',
         '''<h3>2. التنبؤ: الذكاء الاصطناعي يستنتجه</h3><p><b>AlphaFold</b> برنامج ذكاء اصطناعي يقرأ قائمة الأحماض الأمينية ويتنبأ بالشكل ثلاثي الأبعاد. وقد تعلّم من البنى الكثيرة الموجودة في PDB.</p><p>هو سريع ودقيق جدًا في الغالب، لكنه يبقى تنبؤًا.</p>'''),
        ('''<div class="tip"><b>Our question:</b> if we put the AI's shape on top of the real one, how different are they, where, and why?</div>''',
         '''<div class="tip"><b>سؤالنا:</b> إذا وضعنا شكل الذكاء الاصطناعي فوق الشكل الحقيقي، فما مقدار الاختلاف؟ وأين؟ ولماذا؟</div>''')]},

    {"en": "Meet our protein", "ar": "تعرّف على البروتين", "color": GREEN, "tint": "#e2f5ee", "visual": '<div class="two">'
     + pic("open.png", "Open (4AKE)", "الشكل المفتوح (4AKE)", GREEN) + pic("closed.png", "Closed (1AKE)", "الشكل المغلق (1AKE)", GREEN)
     + '</div><div style="display:flex;justify-content:space-around;margin-top:3mm">' + sw(BLUE, "CORE · الجزء الثابت") + sw(GREEN, "NMP") + sw(PINK, "LID · الغطاء") + "</div>", "text": [
        ('''<h3>Adenylate kinase</h3><p>Our protein comes from the bacterium <i>E. coli</i>. It has <b>214 residues</b>. It helps the cell manage its energy by moving a small chemical group between energy molecules: ATP + AMP become 2 ADP.</p>''',
         '''<h3>أدينيلات كيناز</h3><p>البروتين الذي اخترناه من بكتيريا E. coli ويتكون من <b>214 وحدة</b>. يساعد الخلية على إدارة طاقتها بنقل مجموعة كيميائية صغيرة بين جزيئات الطاقة، فيتحول ATP مع AMP إلى جزيئين من ADP.</p>'''),
        ('''<h3>It opens and closes like a hand</h3><p>It has three parts, called <b>domains</b>:</p><p><b>CORE</b> is the palm and hardly moves.<br><b>NMP</b> and <b>LID</b> are like fingers that close over the molecules it works on.</p>''',
         '''<h3>ينفتح وينغلق مثل اليد</h3><p>له ثلاثة أجزاء تسمى <b>نطاقات</b>:</p><p><b>CORE</b> مثل راحة اليد ولا يكاد يتحرك.<br><b>NMP</b> و <b>LID</b> مثل الأصابع، ينغلقان على الجزيئات التي يعمل عليها البروتين.</p>'''),
        ('''<div class="tip"><b>Why this protein?</b> The PDB has it both open and closed. So we can check whether a difference is an AI mistake or just movement.</div>''',
         '''<div class="tip"><b>لماذا هذا البروتين؟</b> لأنه موجود في PDB بالشكلين المفتوح والمغلق، فنستطيع معرفة هل الاختلاف خطأ من الذكاء الاصطناعي أم مجرد حركة.</div>''')]},

    {"en": "What the project does", "ar": "ماذا يفعل المشروع؟", "color": TEAL, "tint": "#dff3f1", "visual": flow(
        [("Download", "تنزيل"), ("Clean", "تنظيف"), ("Match", "مطابقة"), ("Overlay", "تراكب"), ("Measure", "قياس"), ("Draw", "رسم")], TEAL), "text": [
        ('''<h3>1. Download</h3><p>Get the real structures from the PDB and the predicted one from the AlphaFold database.</p><h3>2. Clean</h3><p>Remove water and other molecules. Keep one protein chain.</p>''',
         '''<h3>1. التنزيل</h3><p>نحصل على البنى الحقيقية من PDB وعلى البنية المتوقعة من قاعدة بيانات AlphaFold.</p><h3>2. التنظيف</h3><p>نحذف الماء والجزيئات الأخرى ونحتفظ بسلسلة بروتين واحدة.</p>'''),
        ('''<h3>3. Match</h3><p>Pair each residue with the same residue in the other structure. Here, all 214 match.</p><h3>4. Overlay</h3><p>Turn and slide one structure until it lies on the other as closely as possible. This is <b>superposition</b>.</p>''',
         '''<h3>3. المطابقة</h3><p>نربط كل وحدة بنظيرتها في البنية الأخرى. هنا تطابقت الوحدات كلها وعددها 214.</p><h3>4. التراكب</h3><p>ندير إحدى البنيتين ونحركها حتى تنطبق على الأخرى بأقرب شكل ممكن. يسمى هذا <b>التراكب</b> (superposition).</p>'''),
        ('''<h3>5. Measure</h3><p>Calculate how far apart the matching residues are, and sum it up in one number: the <b>RMSD</b>.</p><h3>6. Draw</h3><p>Make the 3D pictures, charts and tables.</p>''',
         '''<h3>5. القياس</h3><p>نحسب المسافة بين كل وحدتين متناظرتين، ونلخصها في رقم واحد هو <b>RMSD</b>.</p><h3>6. الرسم</h3><p>ننتج الصور ثلاثية الأبعاد والرسوم البيانية والجداول.</p>'''),
        ('''<div class="tip"><b>The structures we used:</b> 4AKE (real, open), 1AKE (real, closed) and the AlphaFold model of the same protein, code P69441.</div>''',
         '''<div class="tip"><b>البنى التي استخدمناها:</b> 4AKE (حقيقية ومفتوحة)، و 1AKE (حقيقية ومغلقة)، ونموذج AlphaFold للبروتين نفسه ورمزه P69441.</div>''')]},

    {"en": "RMSD: one number for “how different”", "ar": "RMSD: رقم واحد يقيس الاختلاف", "color": RED, "tint": "#fdeaea", "visual": superpose(), "text": [
        ('''<h3>The idea</h3><p>After the overlay, measure the gap between each pair of matching points (the red lines). RMSD is a kind of average of these gaps.</p><p>We measure at one atom in each residue, the <b>Cα</b> (“C alpha”), which marks where the bead is.</p>''',
         '''<h3>الفكرة</h3><p>بعد التراكب نقيس الفجوة بين كل نقطتين متناظرتين (الخطوط الحمراء). RMSD هو نوع من المتوسط لهذه الفجوات.</p><p>نقيس عند ذرة واحدة في كل وحدة تسمى <b>Cα</b> (كربون ألفا)، وهي تحدد مكان الخرزة.</p>'''),
        ('''<h3>A small example</h3><p>Three gaps: 1, 2 and 2 Å.</p><p><b>Square</b> them: 1, 4, 4<br><b>Average</b>: 9 ÷ 3 = 3<br><b>Square root</b> of 3 = <b>1.73 Å</b></p>''',
         '''<h3>مثال صغير</h3><p>لدينا ثلاث فجوات: 1 و 2 و 2 أنغستروم.</p><p><b>نربّع</b> كل فجوة: 1 و 4 و 4<br><b>المتوسط</b>: 9 على 3 يساوي 3<br><b>الجذر التربيعي</b> للعدد 3 يساوي <b>1.73 Å</b></p>''')],
     "after": table(["RMSD", "Rough meaning for the same protein", "المعنى التقريبي للبروتين نفسه"], [
         ["0 Å", "Identical", "متطابقان تمامًا"], ["Below about 1 Å", "Almost the same", "متشابهان جدًا"],
         ["About 2–3 Å", "Similar, with some differences", "متشابهان مع بعض الاختلافات"],
         ["Much higher", "Something big differs: look closer!", "يوجد اختلاف كبير، ويجب أن ننظر بدقة!"]])
     + '<div class="pair"><div class="en">These are rules of thumb, not fixed limits.</div><div class="ar" dir="rtl">هذه قواعد تقريبية وليست حدودًا ثابتة.</div></div>'},

    {"en": "The main result", "ar": "النتيجة الرئيسية", "color": ORANGE, "tint": "#feeee5", "visual": '<div class="two">'
     + pic("overlay_4AKE_A_core_fit.png", "AI vs real OPEN shape", "الذكاء الاصطناعي مقابل الشكل المفتوح", RED, "7.20 Å")
     + pic("overlay_1AKE_A_global_fit.png", "AI vs real CLOSED shape", "الذكاء الاصطناعي مقابل الشكل المغلق", GREEN, "0.75 Å")
     + '</div><div style="display:flex;justify-content:space-around;margin-top:3mm">' + sw(BLUE, "Real · الحقيقي") + sw(ORANGE, "AlphaFold") + "</div>", "text": [
        ('''<h3>What do we see?</h3><p>On the left, the blue and orange shapes agree in the middle, but the outer parts are in different places. RMSD is large: <b>7.20 Å</b>.</p><p>On the right, they lie almost exactly on each other. RMSD is tiny: <b>0.75 Å</b>.</p>''',
         '''<h3>ماذا نرى؟</h3><p>في الصورة اليسرى يتفق الأزرق والبرتقالي في الوسط، لكن الأجزاء الخارجية في أماكن مختلفة. قيمة RMSD كبيرة: <b>7.20 Å</b>.</p><p>في الصورة اليمنى ينطبق الشكلان تقريبًا. قيمة RMSD صغيرة جدًا: <b>0.75 Å</b>.</p>'''),
        ('''<h3>What does it mean?</h3><p>AlphaFold did <b>not</b> fold the protein wrongly. It predicted the <b>closed</b> shape, and 4AKE shows the <b>open</b> one.</p><p>Think of comparing a photo of a closed hand with an open hand. It is the same hand.</p>''',
         '''<h3>ما معنى ذلك؟</h3><p>لم يخطئ AlphaFold في طيّ البروتين، بل تنبأ بالشكل <b>المغلق</b>، بينما تُظهر 4AKE الشكل <b>المفتوح</b>.</p><p>تخيل أنك تقارن صورة يد مغلقة بصورة يد مفتوحة. إنها اليد نفسها.</p>'''),
        ('''<div class="tip"><b>Is 0.75 Å good?</b> Yes. Two real copies of the protein inside one crystal already differ by 0.61 Å.</div>''',
         '''<div class="tip"><b>هل 0.75 Å نتيجة جيدة؟</b> نعم، فنسختان حقيقيتان من البروتين داخل البلورة نفسها تختلفان بمقدار 0.61 Å.</div>''')]},

    {"en": "Where are they different?", "ar": "أين يقع الاختلاف؟", "color": "#1b64be", "tint": "#e6f0fc", "visual": '<div class="chart"><img class="wide" src="{{img:per_residue_deviation.png}}"></div>', "text": [
        ('''<h3>How to read this chart</h3><p><b>Left to right:</b> the residues, from 1 to 214.<br><b>Height:</b> how far apart the two structures are there.<br><b>Low line</b> = same place. <b>High peak</b> = far apart.</p><p>The blue line overlays the parts that do not move (the rigid core). The orange line overlays everything.</p>''',
         '''<h3>كيف نقرأ هذا الرسم؟</h3><p><b>من اليسار إلى اليمين:</b> الوحدات من 1 إلى 214.<br><b>الارتفاع:</b> المسافة بين البنيتين عند كل وحدة.<br><b>خط منخفض</b> يعني المكان نفسه، و<b>قمة عالية</b> تعني أنهما متباعدان.</p><p>الخط الأزرق ناتج عن مطابقة الأجزاء الثابتة فقط، والبرتقالي عن مطابقة كل الوحدات.</p>'''),
        ('''<h3>What it shows</h3><p><b>Top (open):</b> two big peaks, exactly at the moving “fingers” NMP and LID. The largest gap is 24.5 Å, at residue 149.</p><p><b>Bottom (closed):</b> almost flat. Only a short loop at residues 45–47 differs a little.</p>''',
         '''<h3>ماذا يوضح؟</h3><p><b>الأعلى (المفتوح):</b> قمتان كبيرتان عند «الأصابع» المتحركة NMP و LID بالضبط. أكبر فجوة 24.5 Å عند الوحدة 149.</p><p><b>الأسفل (المغلق):</b> شبه مستوٍ. فقط حلقة قصيرة عند الوحدات 45–47 تختلف قليلًا.</p>''')]},

    {"en": "Moved, or the wrong shape?", "ar": "هل تحرّك الجزء أم أن شكله خاطئ؟", "color": PINK, "tint": "#fce8f0", "visual": '<div class="chart"><img class="wide" style="width:88%;margin:auto" src="{{img:domain_rmsd.png}}"></div>', "text": [
        ('''<h3>A clever test</h3><p>We overlay each part in two ways:</p><p><b>Orange bar:</b> overlay the core, then see how far away this part is. It tests the <b>position</b>.</p><p><b>Blue bar:</b> overlay only this part by itself. It tests the <b>shape</b>.</p>''',
         '''<h3>اختبار ذكي</h3><p>نطابق كل جزء بطريقتين:</p><p><b>العمود البرتقالي:</b> نطابق الجزء الثابت ثم نرى كم يبعد هذا الجزء. هذا يختبر <b>المكان</b>.</p><p><b>العمود الأزرق:</b> نطابق هذا الجزء وحده. هذا يختبر <b>الشكل</b>.</p>'''),
        ('''<h3>The answer: they moved</h3><p>For NMP and LID, the orange bars are long (11.90 and 15.99 Å), but the blue bars are short (1.13 and 0.62 Å).</p><p>So the AI got their <b>shape right</b>, but they sit in another <b>position</b>. Each one is turned by about <b>50 degrees</b>, like a door on its hinge.</p>''',
         '''<h3>الجواب: لقد تحرّكت الأجزاء</h3><p>في NMP و LID الأعمدة البرتقالية طويلة (11.90 و 15.99 Å) لكن الزرقاء قصيرة (1.13 و 0.62 Å).</p><p>إذن <b>الشكل صحيح</b> لكن <b>المكان مختلف</b>. كل جزء منهما مُدار بنحو <b>50 درجة</b>، مثل باب يدور على مفصلته.</p>'''),
        ('''<div class="tip">A door that is open and a door that is closed are the same door. Only its angle changed.</div>''',
         '''<div class="tip">الباب المفتوح والباب المغلق هما الباب نفسه، والذي تغيّر هو الزاوية فقط.</div>''')]},

    {"en": "Why did it happen?", "ar": "لماذا حدث ذلك؟", "color": PURPLE, "tint": "#efebfd", "visual": flow(
        [("Movement", "الحركة"), ("Binding", "الارتباط"), ("One model", "نموذج واحد"), ("Training", "التدريب"), ("Crystal", "البلورة")], PURPLE), "text": [
        ('''<p><b>1. Proteins move.</b> This is the main reason. The real protein opens and closes.</p><p><b>2. Something was bound.</b> In 1AKE, a molecule called Ap5A holds the protein closed. In 4AKE nothing is bound, so it is open.</p><p><b>3. One answer only.</b> The AlphaFold database gives one shape for each protein, even if the real one has several.</p>''',
         '''<p><b>1. البروتينات تتحرك.</b> هذا هو السبب الرئيسي، فالبروتين الحقيقي ينفتح وينغلق.</p><p><b>2. وجود جزيء مرتبط.</b> في 1AKE يوجد جزيء اسمه Ap5A يُبقي البروتين مغلقًا. وفي 4AKE لا يوجد شيء مرتبط فهو مفتوح.</p><p><b>3. إجابة واحدة فقط.</b> تعطي قاعدة بيانات AlphaFold شكلًا واحدًا لكل بروتين، حتى لو كان له عدة أشكال.</p>'''),
        ('''<p><b>4. What it learned from.</b> AlphaFold may have seen more closed examples. We cannot prove this.</p><p><b>5. Crystal effects.</b> Packing in a crystal shifts things slightly, but only by about 0.6 Å here. That is far too small to explain 7 Å.</p>''',
         '''<p><b>4. ما تعلّم منه.</b> ربما رأى AlphaFold أمثلة مغلقة أكثر، لكننا لا نستطيع إثبات ذلك.</p><p><b>5. تأثير البلورة.</b> تراصّ البروتينات في البلورة يغيّر الأماكن قليلًا، بنحو 0.6 Å هنا، وهذا أصغر بكثير من أن يفسر 7 Å.</p>'''),
        ('''<h3>Did AlphaFold warn us?</h3><p>Hardly. It gives each residue a confidence score, <b>pLDDT</b>, from 0 to 100. Our average is <b>95.9</b>. Even the residues more than 10 Å away score about 95.</p><p>High confidence does not mean “this is the only shape”.</p>''',
         '''<h3>هل حذّرنا AlphaFold؟</h3><p>بالكاد. يعطي البرنامج كل وحدة درجة ثقة تسمى <b>pLDDT</b> من 0 إلى 100. المتوسط هنا <b>95.9</b>، وحتى الوحدات التي تبعد أكثر من 10 Å درجتها نحو 95.</p><p>الثقة العالية لا تعني أن «هذا هو الشكل الوحيد».</p>''')]},

    {"en": "Be careful with RMSD", "ar": "احذر عند استخدام RMSD", "color": "#b85c00", "tint": "#fdf0df", "visual": f'''<svg viewBox="0 0 680 165">
{"".join(f'<rect x="{40 + i * 62}" y="{125 - h * 11}" width="42" height="{h * 11}" rx="4" fill="{c}"/><text x="{61 + i * 62}" y="{118 - h * 11}" text-anchor="middle" class="b">{h} Å</text>' for i, (h, c) in enumerate([(1, BLUE), (1, BLUE), (1, BLUE), (9, RED)]))}
<path d="M30 125h250" stroke="#20242c" stroke-width="2"/><text x="155" y="150" text-anchor="middle">four gaps · أربع فجوات</text>
<text x="490" y="45" text-anchor="middle">normal average · المتوسط العادي</text><text x="490" y="70" text-anchor="middle" class="b" style="font-size:22px">3 Å</text>
<text x="490" y="110" text-anchor="middle">RMSD</text><text x="490" y="138" text-anchor="middle" class="b" style="font-size:26px;fill:{RED}">4.6 Å</text></svg>''', "text": [
        ('''<h3>1. Big gaps take over</h3><p>Squaring makes large gaps count much more. In the example above, one bad point raises the whole result. In our protein, 39% of the residues cause 98% of the squared error (after overlaying the core).</p>''',
         '''<h3>1. الفجوات الكبيرة تسيطر</h3><p>التربيع يجعل الفجوات الكبيرة أكثر تأثيرًا. في المثال أعلاه نقطة واحدة سيئة ترفع النتيجة كلها. وفي البروتين الذي درسناه 39% من الوحدات تسبب 98% من مربع الخطأ (بعد مطابقة الجزء الثابت).</p>'''),
        ('''<h3>2. It does not say where or why</h3><p>7.20 Å alone looks like a bad prediction. Only the charts show that parts moved.</p>''',
         '''<h3>2. لا يخبرنا أين ولا لماذا</h3><p>الرقم 7.20 Å وحده يوحي بأن التنبؤ سيئ. الرسوم فقط توضح أن بعض الأجزاء تحركت.</p>'''),
        ('''<h3>3. It depends on what you include</h3><p>All 214 residues give 7.20 Å. Only the 111 that fit best give 0.94 Å. Always say which residues you used.</p>''',
         '''<h3>3. يعتمد على ما نختاره</h3><p>كل الوحدات (214) تعطي 7.20 Å، أما أفضل 111 وحدة تطابقًا فتعطي 0.94 Å. اذكر دائمًا الوحدات التي استخدمتها.</p>'''),
        ('''<div class="tip"><b>Other scores help.</b> <b>lDDT</b> compares local neighbourhoods and <b>TM-score</b> is less upset by a few big gaps. For both, 1 is a perfect match.</div>''',
         '''<div class="tip"><b>مقاييس أخرى تساعدنا.</b> يقارن <b>lDDT</b> الجوار القريب لكل وحدة، ويتأثر <b>TM-score</b> أقل بالفجوات الكبيرة القليلة. في كليهما الرقم 1 يعني تطابقًا تامًا.</div>''')]},

    {"en": "Try it yourself", "ar": "جرّب بنفسك", "color": GREEN, "tint": "#e2f5ee", "visual": '''<div class="card"><b style="font-size:13pt"><a style="color:#00694d" href="https://ahmed-saber-mohammed.github.io/structural_project/">ahmed-saber-mohammed.github.io/structural_project</a></b><div dir="rtl">الموقع مجاني ويعمل من المتصفح دون تثبيت أي شيء</div><div>Free, works in the browser, nothing to install</div></div>''', "text": [
        ('''<h3>On the website</h3><p><b>1.</b> Press the example “Adenylate kinase, open”.<br><b>2.</b> Drag the 3D picture to turn it. Scroll to zoom.<br><b>3.</b> Under “Colour by”, choose “Distance”. Red parts are far apart.<br><b>4.</b> Move the mouse over the chart. The residue lights up in 3D.<br><b>5.</b> Press “Adenylate kinase, closed” and compare.</p>''',
         '''<h3>على الموقع</h3><p><b>1.</b> اضغط على المثال “Adenylate kinase, open”.<br><b>2.</b> اسحب الصورة ثلاثية الأبعاد لتدويرها، ومرّر للتكبير.<br><b>3.</b> من “Colour by” اختر “Distance”. الأجزاء الحمراء متباعدة.<br><b>4.</b> حرّك الفأرة فوق الرسم البياني فتظهر الوحدة في الشكل.<br><b>5.</b> اضغط “Adenylate kinase, closed” وقارن.</p>'''),
        ('''<h3>Another protein</h3><p>You need two codes: a <b>UniProt</b> code (the protein's ID) and a <b>PDB</b> code with its chain letter. Try <b>P02925</b> and <b>2DRI:A</b>. You should get 0.29 Å.</p>''',
         '''<h3>بروتين آخر</h3><p>تحتاج إلى رمزين: رمز <b>UniProt</b> (هوية البروتين) ورمز <b>PDB</b> مع حرف السلسلة. جرّب P02925 مع 2DRI:A، ويجب أن تحصل على 0.29 Å.</p>'''),
        ('''<h3>On your computer</h3><p>Open a terminal in the project folder:</p><p><code>uv run python run.py</code><br>makes all numbers and pictures</p><p><code>uv run python app.py</code><br>opens the web page</p>''',
         '''<h3>على جهازك</h3><p>افتح نافذة الأوامر (terminal) داخل مجلد المشروع:</p><p><code>uv run python run.py</code><br>ينتج كل الأرقام والصور</p><p><code>uv run python app.py</code><br>يفتح صفحة الويب</p>''')],
     "after": table(["File", "What it does", "وظيفته"], [
         ["<code>fetch.py</code>", "Downloads the structures", "ينزّل البنى"],
         ["<code>structures.py</code>", "Cleans them", "ينظفها"],
         ["<code>align.py</code>", "Matches the residues", "يطابق الوحدات"],
         ["<code>metrics.py</code>", "Overlay, RMSD and other scores", "التراكب وRMSD والمقاييس الأخرى"],
         ["<code>plots.py</code>, <code>render.py</code>", "Charts and 3D pictures", "الرسوم والصور ثلاثية الأبعاد"]])},

    {"en": "Questions you may be asked", "ar": "أسئلة قد تُطرح عليك", "color": BLUE, "tint": "#e6f0fc", "visual": '''<div style="display:flex;justify-content:space-between;font-size:14pt;font-weight:700"><span>Practise answering in your own words</span><span dir="rtl">تدرّب على الإجابة بأسلوبك</span></div>''', "text": [
        ('''<h3>What did you do?</h3><p>We overlaid AlphaFold's prediction on real structures of the same protein and measured the difference.</p>''',
         '''<h3>ماذا فعلتم؟</h3><p>طابقنا تنبؤ AlphaFold مع بنى حقيقية للبروتين نفسه وقسنا الاختلاف.</p>'''),
        ('''<h3>RMSD is 7.20 Å. Is AlphaFold wrong?</h3><p>No. It predicted the closed shape. Against the closed structure, the RMSD is only 0.75 Å.</p>''',
         '''<h3>قيمة RMSD هي 7.20 Å، فهل أخطأ AlphaFold؟</h3><p>لا، لقد تنبأ بالشكل المغلق. وعند مقارنته بالبنية المغلقة تكون القيمة 0.75 Å فقط.</p>'''),
        ('''<h3>How do you know the parts moved?</h3><p>Fitted on their own, NMP and LID match well (1.13 and 0.62 Å). Only their position differs.</p>''',
         '''<h3>كيف عرفتم أن الأجزاء تحركت؟</h3><p>عند مطابقة NMP و LID كلٍّ وحده يتطابقان جيدًا (1.13 و 0.62 Å). الاختلاف في المكان فقط.</p>'''),
        ('''<h3>How does the overlay work?</h3><p>With the <b>Kabsch algorithm</b>. It finds the turn and shift that give the smallest RMSD.</p>''',
         '''<h3>كيف يتم التراكب؟</h3><p>باستخدام <b>خوارزمية كابش</b> (Kabsch)، وهي تجد الدوران والإزاحة اللذين يعطيان أصغر قيمة RMSD.</p>'''),
        ('''<h3>Why is RMSD not enough?</h3><p>Big gaps dominate it, and it does not say where or why the structures differ.</p>''',
         '''<h3>لماذا لا يكفي RMSD وحده؟</h3><p>لأن الفجوات الكبيرة تسيطر عليه، ولأنه لا يوضح مكان الاختلاف ولا سببه.</p>'''),
        ('''<h3>What are the limits of your project?</h3><p>We studied one protein, chosen because it moves. AlphaFold may also have learned from these same structures, so this is not a blind test.</p>''',
         '''<h3>ما حدود مشروعكم؟</h3><p>درسنا بروتينًا واحدًا اخترناه لأنه يتحرك. وربما تعلّم AlphaFold من هذه البنى نفسها، لذلك فهذا ليس اختبارًا لبروتين مجهول له.</p>''')]},

    {"en": "Mini dictionary", "ar": "قاموس صغير", "color": PINK, "tint": "#fce8f0", "visual": table(["Word", "Simple meaning", "المعنى المبسط"], [
        ["Protein", "A tiny machine in living cells", "بروتين: آلة صغيرة جدًا في الخلايا الحية"],
        ["Amino acid", "One building piece of a protein", "حمض أميني: قطعة بناء في البروتين"],
        ["Residue", "An amino acid inside the chain, with a number", "وحدة بنائية: حمض أميني داخل السلسلة وله رقم"],
        ["Structure", "The 3D shape: where every atom is", "بنية: الشكل ثلاثي الأبعاد وأماكن الذرات"],
        ["Chain", "One string of residues in a file", "سلسلة: خيط واحد من الوحدات في الملف"],
        ["Domain", "A part of a protein that acts as a unit", "نطاق: جزء من البروتين يعمل كوحدة واحدة"],
        ["Ligand", "A small molecule that binds to a protein", "ربيطة: جزيء صغير يرتبط بالبروتين"],
        ["Conformation", "One of the shapes a protein can take", "هيئة: أحد الأشكال التي يتخذها البروتين"],
        ["PDB", "Free library of measured structures", "مكتبة مجانية للبنى المقاسة تجريبيًا"],
        ["AlphaFold", "AI that predicts protein shapes", "ذكاء اصطناعي يتنبأ بأشكال البروتينات"],
        ["Å (ångström)", "Tiny unit of length: 0.1 nanometre", "أنغستروم: وحدة طول صغيرة جدًا تساوي 0.1 نانومتر"],
        ["Cα (C alpha)", "The central carbon atom of a residue", "كربون ألفا: ذرة الكربون المركزية في الوحدة"],
        ["Superposition", "Laying one structure on another", "تراكب: وضع بنية فوق أخرى"],
        ["RMSD", "Typical gap after the overlay; lower is closer", "مقدار الفجوة المعتاد بعد التراكب، والأقل أقرب"],
        ["Rigid core", "The residues that stay in place", "الجزء الثابت: الوحدات التي لا تتحرك"],
        ["pLDDT", "AlphaFold's confidence, 0 to 100", "درجة ثقة AlphaFold من 0 إلى 100"],
        ["PAE", "AlphaFold's expected error in position between two parts", "الخطأ المتوقع في موضع جزء بالنسبة إلى آخر"],
        ["lDDT, TM-score", "Other similarity scores; 1 is perfect", "مقاييس تشابه أخرى، والرقم 1 تطابق تام"]]), "text": [
        ('''<div class="tip"><b>The whole project in one sentence:</b> AlphaFold got this protein's shape right, but it showed the closed form, so comparing it with the open form gives a large RMSD.</div>''',
         '''<div class="tip"><b>المشروع كله في جملة واحدة:</b> تنبأ AlphaFold بشكل البروتين بصورة صحيحة لكنه أظهر الهيئة المغلقة، ولذلك تعطي مقارنته بالهيئة المفتوحة قيمة RMSD كبيرة.</div>''')]},
]
