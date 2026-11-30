# 실행: 프로젝트 폴더에서 .venv/bin/python 작업/20261130_발표자료_그래프/분석/그래프_크게.py
# 승인 3·4번: 발표자료 그래프 17장 (그림 크기 2666x1500 그대로, 글자·막대를 크게). 값은 그래프.py와 같은 CSV 글자 그대로.
import csv
from pathlib import Path

from matplotlib import font_manager, pyplot as plt

FONT = "NanumGothic.ttf"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
plt.rcParams["axes.unicode_minus"] = False
TEXT, GRAY = "#24435e", "#333333"
plt.rcParams.update({
    "figure.figsize": (13.33, 7.5), "savefig.dpi": 200, "savefig.facecolor": "white", "text.color": TEXT,
    "axes.labelcolor": TEXT, "xtick.color": GRAY, "ytick.color": GRAY, "axes.edgecolor": "#b8c2c8",
    "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True, "grid.color": "#e6eaec", "ytick.major.size": 0,
})
TEAL, ORANGE, BLUE, LIGHT, SLATE = "#008390", "#cf6f12", "#5566c8", "#d5dcdf", "#8a99a3"
W = Path("작업")
OUT = W / "20261130_발표자료_그래프/분석/크게"
OUT.mkdir(exist_ok=True)
TOPICS = {"총류", "철학", "종교", "사회과학", "자연과학", "기술과학", "예술", "언어", "문학", "역사"}


def read(path):
    with open(W / path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def nums(path):
    return {r["번호"]: r["값"] for r in read(path)}


def topics(path):
    rows = [r for r in read(path) if r["주제분류명"] in TOPICS]
    assert {r["주제분류명"] for r in rows} == TOPICS and len(rows) == 10
    return rows


def rows_axis(ax, labels, size, yname="주제"):
    if any(labels):  # 세로축 이름은 가로쓰기로 축 맨 위 왼쪽 (다중 패널은 첫 패널만)
        ax.annotate(yname, (0, 1), xycoords="axes fraction", xytext=(-6, 1), textcoords="offset points", ha="right", va="bottom", fontsize=18, color=TEXT)
    ax.set_yticks(range(len(labels)), labels, fontsize=size, **({"linespacing": 1.3} if any("\n" in t for t in labels) else {}))
    ax.set_ylim(len(labels) - 0.5, -0.5)
    ax.grid(axis="x")


def save(fig, name, title, notes, title_size, note_size):
    fig.text(0.01, 0.995, title, fontsize=title_size, ha="left", va="top")
    fig.text(0.01, 0.012, "\n".join(notes), fontsize=note_size, ha="left", va="bottom", color=GRAY, linespacing=1.25)
    fig.canvas.draw()
    box = fig.bbox
    for t in fig.findobj(plt.Text):  # 글자가 그림 밖으로 잘리지 않는지
        if t.get_visible() and t.get_text().strip():
            b = t.get_window_extent()
            assert b.x0 >= box.x0 - 1 and b.x1 <= box.x1 + 1 and b.y0 >= box.y0 - 1 and b.y1 <= box.y1 + 1, (name, t.get_text())
    fig.savefig(OUT / name)
    plt.close(fig)


# ── p10_무대출권수
q1 = topics("20261125_무대출_주제분포/분석/주제별_무대출표.csv")
assert sum(int(r["무대출 권수"]) for r in q1) == 11363 and sum(int(r["대상 권수"]) for r in q1) == 22699
fig = plt.figure()
ax = fig.add_axes([0.115, 0.193, 0.875, 0.7])
ax.barh(range(10), [int(r["대상 권수"]) for r in q1], 0.82, color=LIGHT, label="대상 권수")
ax.barh(range(10), [int(r["무대출 권수"]) for r in q1], 0.82, color=TEAL, label="무대출 권수")
rows_axis(ax, [r["주제분류명"] for r in q1], 24)
for i, r in enumerate(q1):
    ax.text(int(r["대상 권수"]) + 50, i, f"{int(r['무대출 권수']):,} / {int(r['대상 권수']):,}", va="center", fontsize=25, color=GRAY)
ax.set_xlim(0, 7100)
ax.set_xticks(range(0, 6001, 1000))
ax.tick_params(axis="x", labelsize=20)
ax.xaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
ax.set_xlabel("권수 (권)", fontsize=20, labelpad=0)
h, l = ax.get_legend_handles_labels()
ax.legend(h[::-1], l[::-1], frameon=False, fontsize=25, labelcolor=TEXT, loc="upper right", borderaxespad=0, handlelength=1.2)
save(fig, "p10_무대출권수.png", "주제별 무대출 권수와 대상 권수", [
    "무대출 = 구입일 2022-12-31 이하이면서 2023-01-01~2025-12-30 대출횟수 0회인 책 (합계 11,363권).",
    "대상 = 구입일 2022-12-31 이하 22,699권. 회색 막대 전체 길이 = 대상 권수. 주제는 무대출 권수 오름차순."], 32, 16)

# ── p15_시나리오
b5 = topics("20261125_주제별_예산근거_전체도서/분석/표5_배분비율_시나리오.csv")
fig = plt.figure()
PANELS = [("시나리오 1\n대출 비중", ("시나리오 1 유지", "시나리오 1 제외")),
          ("시나리오 2\n대출 비중×구입가격 평균", ("시나리오 2 유지", "시나리오 2 제외")),
          ("시나리오 3\n현재 목록 구입가격 합 구성", ("시나리오 3 (대상 장서 구입가격 구성대로)",)),
          ("시나리오 4\n권수·대출 비중 반반", ("시나리오 4 유지", "시나리오 4 제외"))]
left, right, gap = 0.087, 0.995, 0.012
w = (right - left - 3 * gap) / 4
for k, (ttl, cols) in enumerate(PANELS):
    ax = fig.add_axes([left + k * (w + gap), 0.163, w, 0.68])
    m = len(cols)
    for j, name in enumerate(cols):
        ys = [i + (j - (m - 1) / 2) * 0.46 for i in range(10)]
        ax.barh(ys, [float(r[name]) for r in b5], 0.43 if m == 2 else 0.8, color=SLATE if m == 1 else (TEAL, ORANGE)[j])
        for y, r in zip(ys, b5):
            ax.text(float(r[name]) + 0.5, y, r[name], va="center_baseline", fontsize=18, color=GRAY)
    rows_axis(ax, [r["주제분류명"] for r in b5] if k == 0 else [""] * 10, 18)
    ax.set_xlim(0, 46)
    ax.set_xticks([0, 20, 40])
    ax.tick_params(axis="x", labelsize=14, pad=2)
    ax.set_title(ttl, loc="left", fontsize=18, linespacing=1.2, color=TEXT, pad=4)
fig.text((left + right) / 2, 0.11, "배분 비율 (%)", fontsize=14, ha="center", va="center")
hs = [plt.Rectangle((0, 0), 1, 1, color=x) for x in (TEAL, ORANGE, SLATE)]
fig.legend(hs, ["이상치 유지", "이상치 제외", "처리와 무관"], ncol=3, frameon=False, fontsize=18, labelcolor=TEXT, loc="upper right",
           bbox_to_anchor=(1.0, 0.995), handlelength=1, handletextpad=0.4, columnspacing=1)
save(fig, "p15_시나리오.png", "배분 비율 시나리오 1~4 (%)", [
    "유지 28,000권, 제외 27,790권. 이상치 = 대출횟수 평균±3표준편차의 위 경계 33.0172회 초과 210권. 장서 권수 내림차순.",
    "정해진 식으로 계산한 비율이며 금액·예측이 아니다. 시나리오 4의 반반 무게는 근거에서 나온 값이 아님. 선택은 팀이 함. 열 합이 100.00이 되도록 반올림."], 28, 14)


# ── 나머지 15장
NO_LOAN = "무대출 = 구입일 2022-12-31 이하이면서 2023-01-01~2025-12-30 대출횟수 0회인 책."
OUTLIER = "이상치 = 대출횟수 평균±3표준편차의 위 경계 33.0172회 초과 210권."
n0, n1, n5 = nums("20261125_결측치_공통정제/점검/핵심수치.csv"), nums("20261125_무대출_주제분포/분석/핵심수치.csv"), nums("20261125_무대출_구입비비중/분석/핵심수치.csv")
Q3, Q4 = "20261125_발행년주제_대출횟수_전체도서/분석/", "20261125_주제별_예산근거_전체도서/분석/"
n4 = nums(Q4 + "핵심수치.csv")
q3k = topics(Q3 + "표2_주제별_대출횟수_유지.csv")
q3x = {r["주제분류명"]: r for r in topics(Q3 + "표2_주제별_대출횟수_3SD제외.csv")}
q3x = [q3x[r["주제분류명"]] for r in q3k]
tests = read(Q3 + "표3_검정결과.csv")
b1, b2, b3, b4 = [topics(Q4 + f) for f in ("표1_주제별_장서수_대출횟수.csv", "표2_대출이상치_주제별.csv", "표3_주제별_구입가격.csv", "표4_배분근거지표.csv")]
month = read("20261125_월별_최근대출일/분석/표1_월별권수_내림차순.csv")
NAMES = [r["주제분류명"] for r in b1]
for x in (b2, b3, b4, b5):
    assert [r["주제분류명"] for r in x] == NAMES
assert len(tests) == 8 and len(month) == 36 and sum(int(r["권수"]) for r in month) == 13964
assert sum(int(r["이상치 권수"]) for r in b2) == int(n4["N7"]) == 210 and n4["N6"] == "33.0172"
assert [n4[k] for k in ("N8", "N9", "N10", "N20", "N21", "N23", "N27", "N28")] == ["27790", "70350", "52825", "470333500", "16797.63", "369.00", "5301", "18.93"]
assert n1["N56"] == "50.06" and n1["N4"] == "40.58" and n1["N2"] == "22699" and n5["N2"] == "11363" and n5["N6"] == "470333500" and n0["N1"] == "28000" and n0["N4"] == "14036"


def c(s):  # 천 단위 쉼표만 넣는다 (자릿수 그대로)
    i, dot, f = s.partition(".")
    return f"{int(i):,}{dot}{f}" if not i.startswith("-0") else s


def col(rows, k):
    return [r[k] for r in rows]


def xaxis(ax, label, ticks, size=20):
    ax.set_xticks(ticks)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:,g}" if v < 1e5 else f"{v:,.0f}")
    ax.tick_params(axis="x", labelsize=size)
    ax.set_xlabel(label, fontsize=size, labelpad=4)


def value(ax, x, y, s, size, ha="left", color=GRAY):  # 숫자 높이의 가운데를 막대 가운데에 맞춘다
    ax.annotate(s, (x, y), xytext=(0, -0.36 * size), textcoords="offset points", ha=ha, va="baseline", fontsize=size, color=color)


def hbars(ax, labels, series, size, label_size, xlim, unit="", yname="주제"):
    m = len(series)
    for j, (name, color, vs) in enumerate(series):
        ys = [i + (j - (m - 1) / 2) * 0.48 for i in range(len(vs))]
        ax.barh(ys, [float(v) for v in vs], 0.82 if m == 1 else 0.44, color=color, label=name)
        for y, v in zip(ys, vs):
            value(ax, float(v) + xlim * 0.008, y, c(v) + unit, size)
    rows_axis(ax, labels, label_size, yname)
    ax.set_xlim(0, xlim)


def single(notes=2, left=0.115, right=0.99, top=0.905):
    fig = plt.figure()
    b = 0.117 + 0.038 * notes
    top -= 0.012
    return fig, fig.add_axes([left, b, right - left, top - b])


def legend(ax, size=24, **k):
    ax.legend(**{"frameon": False, "fontsize": size, "labelcolor": TEXT, "loc": "upper right", "borderaxespad": 0, "handlelength": 1.2, **k})


def ref_bars(name, title, labels, vals, ref, ref_name, xlim, ticks, xlabel, notes):
    fig, ax = single(top=0.85)
    ax.barh(range(10), [float(v) for v in vals], 0.82, color=TEAL)
    rows_axis(ax, labels, 24)
    ax.set_xlim(0, xlim)
    rf = float(ref)
    ax.axvline(rf, color=TEXT, ls="--", lw=2.5)
    ax.text(rf, -0.55, f"{ref_name} {ref}%", ha="center", va="bottom", fontsize=22)
    for i, v in enumerate(vals):  # 값은 막대 안쪽 끝, 기준선과 겹치면 기준선 왼쪽으로 옮긴다
        f = float(v)
        right = rf if rf < f + xlim * 0.005 and f - xlim * 0.125 < rf else f
        value(ax, right - xlim * 0.008, i, v + "%", 24, "right", "white")
    xaxis(ax, xlabel, ticks)
    save(fig, name, title, notes, 32, 15)


# p07
fig, ax = single(left=0.27, right=0.955)
hbars(ax, ["최근대출일 빈칸", "최근대출일 = 구입일", "자료ID만 다르고\n나머지 열이 같은 행"], [("행 수", TEAL, [n0["N4"], n0["N15"], n0["N14"]])], 30, 24, 28000, "행", "점검 항목")
xaxis(ax, "해당 행 수 (행)", range(0, 28001, 7000))
save(fig, "p07_정제점검_해당행수.png", "정제 점검 항목별 해당 행 수", ["대상: 원자료 28,000행 (가로축 끝 = 28,000행). 세 항목 모두 '유지'로 처리했다.",
     "'자료ID만 다른 행' = 자료ID를 뺀 7개 사용 열이 모두 같은 행 (16쌍 32행)."], 32, 16)

# p10
ref_bars("p10_주제안_무대출비율.png", "주제 안 무대출 비율", col(q1, "주제분류명"), col(q1, "주제 안 무대출 비율(%)"), n1["N56"], "대상 전체", 69, range(0, 61, 10), "주제 안 무대출 비율 (%)",
         [NO_LOAN + " 주제는 무대출 권수 오름차순.", "분모 = 그 주제의 구입일 2022-12-31 이하 권수. 점선 = 대상 22,699권 전체 비율 50.06%."])
fig, ax = single()
hbars(ax, col(q1, "주제분류명"), [("비중", TEAL, col(q1, "무대출 전체 중 비중(%)"))], 25, 24, 22.2, "%")
xaxis(ax, "무대출 전체 중 비중 (%)", range(0, 21, 5))
save(fig, "p10_무대출중_비중.png", "무대출 전체 중 주제별 비중", [NO_LOAN + " 주제는 무대출 권수 오름차순.", "분모: 무대출 11,363권. 반올림 때문에 주제 10개 값의 합은 100.02%다."], 32, 15)

# p11
fig = plt.figure()
for x, vals, center, lines in [
    (0.25, (n5["N2"], n5["N3"]), f"권수\n총 {c(n5['N1'])}권", (f"무대출 {c(n5['N2'])}권 ({n1['N4']}%)", f"나머지 {c(n5['N3'])}권")),
    (0.75, (n5["N4"], n5["N5"]), f"구입가격 합계\n총 {c(n5['N6'])}원", (f"무대출 {c(n5['N4'])}원 ({n5['N7']}%)", f"나머지 {c(n5['N5'])}원 ({n5['N8']}%)")),
]:
    ax = fig.add_axes([x - 0.17, 0.29, 0.34, 0.34 * 13.33 / 7.5])
    ax.pie([int(v) for v in vals], colors=[TEAL, LIGHT], startangle=90, counterclock=False, radius=1,
           wedgeprops={"width": 0.31, "edgecolor": "white", "linewidth": 3})
    ax.set_xlim(-1.01, 1.01), ax.set_ylim(-1.01, 1.01)
    ax.text(0, 0, center, ha="center", va="center", fontsize=24, linespacing=1.4)
    for y, color, t in zip((0.25, 0.19), (TEAL, LIGHT), lines):
        fig.patches.append(plt.Rectangle((x - 0.205, y - 0.018), 0.02, 0.036, color=color, transform=fig.transFigure, figure=fig))
        fig.text(x - 0.178, y, t, fontsize=24, va="center", ha="left")
save(fig, "p11_구입가격_비중.png", "무대출 책의 권수와 구입가격 합계", [
    "무대출 = 구입일 2022-12-31 이하이면서 3년(2023-01-01~2025-12-30) 대출 0회. 나머지 = 무대출이 아닌 책 전체(2023년 이후 구입한 책 포함).",
    "분모: 현재 목록 28,000권과 구입가격 합계(구입 당시 가격). 구입가격 합계는 도서관 예산 집행액이 아님.",
    "40.58%의 분모는 28,000권이며, 10쪽 50.06%의 분모 22,699권(구입일 2022-12-31 이하)과 다르다."], 32, 15)

# p12
KX = ("이상치 유지", "이상치 제외")
for name, title, key, xlim, ticks, xlabel, kw in [
    ("p12_p13_주제별_평균대출.png", "주제별 평균 대출횟수 (이상치 유지·제외)", "평균 대출횟수", 3.75, (0, 1, 2, 3), "평균 대출횟수 (회, 3년 합계 기준)", {}),
    ("p12_주제별_권수_유지제외.png", "주제별 권수 (이상치 유지·제외)", "권수", 7700, range(0, 7001, 1000), "권수 (권)", {"loc": "lower right", "bbox_to_anchor": (1, 0.2)}),
]:
    fig, ax = single()
    hbars(ax, col(q3k, "주제분류명"), [(KX[0], TEAL, col(q3k, key)), (KX[1], ORANGE, col(q3x, key))], 20 if key != "권수" else 18, 24, xlim)
    xaxis(ax, xlabel, ticks)
    legend(ax, **kw)
    save(fig, name, title, ["대상: 유지 28,000권, 제외 27,790권. 대출횟수는 2023-01-01~2025-12-30 합계다. 주제는 유지 평균 대출횟수 오름차순.", OUTLIER], 32, 15)

fig = plt.figure()
for k, (es, ttl) in enumerate((("η²", "η$^2$ (웰치 분산분석)"), ("ε²", "ε$^2$ (크러스컬-월리스 검정)"))):
    ax = fig.add_axes([0.152 + k * 0.43, 0.295, 0.41, 0.565])
    rs = [r for r in tests if r["효과크기 이름"] == es]
    assert len(rs) == 4
    for i, r in enumerate(rs):
        p, lo, hi = (float(r[x]) for x in ("효과크기", "95% 신뢰구간 하한", "95% 신뢰구간 상한"))
        color = TEAL if r["처리"] == "유지" else ORANGE
        ax.plot([lo, hi], [i + 0.12, i + 0.12], color=color, lw=12, solid_capstyle="butt", alpha=0.45)
        ax.plot(p, i + 0.12, "o", ms=8, color=color)
        ax.text(0.0108, i - 0.06, f"{r['효과크기']} ({r['95% 신뢰구간 하한']}~{r['95% 신뢰구간 상한']})", va="bottom", fontsize=20, color=GRAY)
    rows_axis(ax, [("유지" if r["처리"] == "유지" else "제외") + "·" + r["구분"] for r in rs] if k == 0 else [""] * 4, 22, "이상치 처리·구분")
    ax.axvline(0.01, color=TEXT, ls=":", lw=3, zorder=1)
    ax.text(0.0108, 3.48, "0.01 (참고 관례값)", va="bottom", fontsize=16)
    ax.set_title(ttl, loc="left", fontsize=22, color=TEXT, pad=6)
    ax.set_xlim(0, 0.052)
    ax.set_ylim(3.6, -0.5)
    xaxis(ax, "효과크기", [0, 0.01, 0.02, 0.03, 0.04], 18)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.2f}")
hs = [plt.Line2D([], [], marker="o", ms=13, lw=6, color=x) for x in (TEAL, ORANGE)]
fig.legend(hs, KX, ncol=2, frameon=False, fontsize=20, labelcolor=TEXT, loc="upper right", bbox_to_anchor=(1.0, 1.0), handlelength=1.3, columnspacing=1)
save(fig, "p12_효과크기.png", "검정별 효과크기와 95% 신뢰구간", [
    "점 = 효과크기, 굵은 선 = 95% 신뢰구간 (같은 방법으로 조사를 반복하면 100번 중 약 95번은 실제 값을 포함하도록 만든 범위, 부트스트랩 5,000회).",
    "η$^2$ = 대출횟수가 책마다 다른 정도 가운데 집단 평균 차이로 갈리는 몫(0~1), ε$^2$ = 같은 것을 순위로 본 몫(0~1). 검정은 모두 8회.",
    "0.01 = Cohen(1988) 관례값, 도서관 업무에서 의미 있는 차이를 정한 기준이 아님. 부트스트랩 시드 20261117.",
    "2023~2025년 발행 책은 모두 2023년 이후 구입. 발행년이 최근인 것과 대출될 수 있었던 기간이 짧은 것을 이 자료로 떼어 볼 수 없음.",
    "대상: 유지 28,000권, 제외 27,790권. " + OUTLIER], 30, 14)

# p13
fig = plt.figure()
for k, (ttl, color, key, xlim, ticks, xl) in enumerate([("장서 권수", BLUE, "유지 권수", 8500, range(0, 8001, 2000), "권수 (권)"), ("대출 합 (이상치 유지)", TEAL, "유지 대출 합", 29500, range(0, 20001, 10000), "대출 합 (회)")]):
    ax = fig.add_axes([0.115 + k * 0.447, 0.205, 0.425, 0.64])
    hbars(ax, NAMES if k == 0 else [""] * 10, [(ttl, color, col(b1, key))], 24, 24, xlim)
    xaxis(ax, xl, ticks, 18)
    ax.set_title(ttl, loc="left", fontsize=24, color=TEXT, pad=4)
save(fig, "p13_장서수_대출합.png", "주제별 장서 권수와 대출 합", ["대상: 28,000권, 대출 합 70,350회 (2023-01-01~2025-12-30, 이상치 유지). 두 그림은 단위가 다르다.", OUTLIER + " 주제는 장서 권수 내림차순."], 32, 15)
ref_bars("p13_2023년이후_구입비율.png", "주제별 2023년 이후 구입 비율", NAMES, col(b1, "2023년 이후 구입 비율%"), n4["N28"], "전체", 21.3, range(0, 21, 5), "2023년 이후 구입 비율 (%)",
         ["분모 = 주제별 권수. 점선 = 전체 28,000권 기준 18.93% (5,301권). 주제는 장서 권수 내림차순.", "[추정] 2023년 이후 구입분은 대출될 수 있었던 기간이 집계 기간(3년)보다 짧거나 같았다."])

# p14
lab = [f"{r['주제분류명']} ({r['이상치 권수']}권)" for r in b2]
fig = plt.figure()
ax = fig.add_axes([0.165, 0.205, 0.46, 0.665])
hbars(ax, lab, [("이상치 중 비중", ORANGE, col(b2, "이상치 중 비중%")), ("권수 비중", BLUE, col(b2, "권수 비중%"))], 18, 20, 35.5)
xaxis(ax, "비중 (%)", range(0, 31, 10), 18)
ax.set_title("비중 (%)", loc="left", fontsize=22, color=TEXT, pad=4)
legend(ax, 22, loc="lower right")
ax = fig.add_axes([0.645, 0.205, 0.345, 0.665])
for i, r in enumerate(b2):
    v = r["차이 %p"]
    f = float(v)
    ax.barh(i, f, 0.82, color=ORANGE if f > 0 else BLUE)
    value(ax, f + (0.2 if f > 0 else -0.2), i, ("+" + v) if f > 0 else v, 22, "left" if f > 0 else "right")
rows_axis(ax, [""] * 10, 20)
ax.axvline(0, color=SLATE, lw=1)
ax.set_xlim(-10.3, 10.3)
xaxis(ax, "차이 (%p)", (-5, 0, 5), 18)
ax.set_title("차이 (이상치 중 비중 - 권수 비중)", loc="left", fontsize=20, color=TEXT, pad=4)
save(fig, "p14_이상치_비중차이.png", "주제별 이상치 중 비중과 권수 비중", ["분모: 이상치 중 비중 = 이상치 210권, 권수 비중 = 전체 28,000권. 차이는 반올림 전 값에서 뺀 값. 괄호 = 이상치 권수.", OUTLIER + " 주제는 장서 권수 내림차순."], 32, 15)

fig, ax = single(left=0.215, right=0.965, top=0.86)
for i, (p, t) in enumerate([(n4["N13"], f"{n4['N7']}권 ({n4['N13']}%)"), (n4["N12"], f"{c(n4['N11'])}회 ({n4['N12']}%)")]):
    ax.barh(i, 100, 0.7, color=LIGHT, label="나머지" if i == 0 else None)
    ax.barh(i, float(p), 0.7, color=ORANGE, label="이상치" if i == 0 else None)
    value(ax, float(p) + 1.2, i, t, 36)
rows_axis(ax, [f"권수\n(전체 {c(n4['N2'])}권)", f"대출 합\n(전체 {c(n4['N9'])}회)"], 24, "구분")
ax.set_xlim(0, 100)
xaxis(ax, "비율 (%)", range(0, 101, 20))
h, l = ax.get_legend_handles_labels()
fig.legend(h[::-1], l[::-1], ncol=2, frameon=False, fontsize=22, labelcolor=TEXT, loc="upper right", bbox_to_anchor=(1.0, 1.0), handlelength=1, columnspacing=1)
save(fig, "p14_이상치_권수와대출합.png", "이상치가 전체 권수와 대출 합에서 차지하는 비율", ["대상: 전체 28,000권, 2023-01-01~2025-12-30 대출 합 70,350회.", OUTLIER], 28, 16)

fig, ax = single(notes=1)
hbars(ax, NAMES, [("구입가격 합", TEAL, col(b3, "구입가격 합"))], 25, 24, 146000000, "원")
xaxis(ax, "구입가격 합 (원)", range(0, 120000001, 30000000))
save(fig, "p14_구입가격_합.png", "주제별 구입가격 합", ["대상: 현재 목록 28,000권, 합계 470,333,500원. [추정] 구입 당시 가격으로 읽히며 2027년 단가가 아니다. 장서 권수 내림차순."], 32, 15)
fig, ax = single(top=0.895)
hbars(ax, NAMES, [("평균", TEAL, col(b3, "평균")), ("중앙값", BLUE, col(b3, "중앙값"))], 18, 24, 19700)
xaxis(ax, "구입가격 (원)", range(0, 15001, 5000))
h, l = ax.get_legend_handles_labels()
fig.legend(h, l, ncol=2, frameon=False, fontsize=24, labelcolor=TEXT, loc="upper right", bbox_to_anchor=(1.0, 1.0), handlelength=1, columnspacing=1)
save(fig, "p14_구입가격_평균중앙값.png", "주제별 구입가격 평균과 중앙값", ["대상: 28,000권 (평균 16,797.63원). 주제별 평균의 최댓값 - 최솟값 = 369.00원. 중앙값 = 값을 크기순으로 놓았을 때 가운데 값.",
     "[추정] 구입 당시 단가로 읽히며 2027년 단가가 아니다. 주제는 장서 권수 내림차순."], 32, 15)

# p15_비중비교
fig = plt.figure()
for k, (key, ttl, color) in enumerate([("권수 비중%", "권수 비중", BLUE), ("대출 비중% 유지", "대출 비중\n(이상치 유지)", TEAL), ("대출 비중% 제외", "대출 비중\n(이상치 제외)", ORANGE), ("가격합 비중%", "가격합 비중", SLATE)]):
    ax = fig.add_axes([0.105 + k * 0.225, 0.18, 0.213, 0.64])
    hbars(ax, NAMES if k == 0 else [""] * 10, [(ttl, color, col(b4, key))], 22, 22, 50)
    xaxis(ax, "", (0, 20, 40), 16)
    ax.set_title(ttl, loc="left", fontsize=20, linespacing=1.2, color=TEXT, pad=4)
fig.text(0.55, 0.112, "비중 (%)", fontsize=18, ha="center", va="center")
save(fig, "p15_비중비교.png", "주제별 권수·대출·가격합 비중 (%)", [
    "분모: 권수 28,000권 / 대출 합 유지 70,350회·제외 52,825회 / 구입가격 합 470,333,500원. 반올림으로 합이 100%와 조금 다를 수 있다.", OUTLIER + " 주제는 장서 권수 내림차순."], 30, 14)

# p16
chron = sorted(month, key=lambda r: r["연-월"])
assert [r["연-월"] for r in chron] == [f"{y}-{m:02d}" for y in (2023, 2024, 2025) for m in range(1, 13)]
fig = plt.figure()
ax = fig.add_axes([0.1, 0.25, 0.89, 0.65])
YC = {"2023": TEAL, "2024": ORANGE, "2025": BLUE}
for i, r in enumerate(chron):
    v = int(r["권수"])
    yr = r["연-월"][:4]
    ax.bar(i, v, 0.82, color=YC[yr], label=yr + "년" if i % 12 == 0 else None)
    if r["주석"]:
        ax.text(i + 0.5, v + 12, f"{r['주석']}\n{c(r['권수'])}", ha="right", va="bottom", fontsize=20, color=GRAY, linespacing=1.2)
    else:
        ax.text(i, v + 15, c(r["권수"]), ha="center", va="bottom", rotation=90, fontsize=20, color=GRAY)
for k, y in enumerate(YC):
    ax.text(k * 12 + 5.5, -0.085, y + "년", transform=ax.get_xaxis_transform(), ha="center", va="top", fontsize=20, color=GRAY)
    if k:
        ax.axvline(k * 12 - 0.5, color="#b8c2c8", lw=1, zorder=0)
ax.set_xticks(range(36), [str(int(r["연-월"][5:])) for r in chron], fontsize=17)
ax.set_xlim(-0.6, 35.6), ax.set_ylim(0, 1850), ax.grid(axis="y")
ax.set_yticks(range(0, 1501, 500))
ax.tick_params(axis="y", labelsize=18)
ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
ax.set_ylabel("책 권수 (권)", fontsize=20, labelpad=6)
fig.text(0.54, 0.118, "최근대출일의 연-월", fontsize=18, ha="center", va="center")
legend(ax, 24, loc="upper left", bbox_to_anchor=(0.01, 1))
save(fig, "p16_월별_최근대출일.png", "최근대출일의 연-월별 책 권수 (2023-01~2025-12)", [
    "책마다 마지막 대출일 하나로 센 값이며 그 달의 대출 건수가 아니다. 대상: 최근대출일이 있는 13,964권 (빈칸 14,036권 제외).",
    "2025-12는 30일까지의 값이다. 권수는 구조적으로 뒤쪽 달로 쌓이며, 이 증가를 대출이 늘었다로 읽을 수 없다."], 30, 15)
