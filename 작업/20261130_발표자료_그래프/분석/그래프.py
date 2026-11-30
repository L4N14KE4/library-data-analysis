# 실행: 프로젝트 폴더에서 .venv/bin/python 작업/20261130_발표자료_그래프/분석/그래프.py
# 검증·재현이 끝난 작업/20261125_* CSV만 읽는다. 원자료를 읽거나 새 수치를 만들지 않는다. 난수 없음.
import csv
from pathlib import Path

from matplotlib import font_manager, pyplot as plt, ticker

FONT = "NanumGothic.ttf"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
plt.rcParams["axes.unicode_minus"] = False
TEXT, GRAY = "#24435e", "#333333"
plt.rcParams.update({
    "font.size": 14, "figure.figsize": (13.33, 7.5), "savefig.dpi": 200, "savefig.facecolor": "white",
    "text.color": TEXT, "axes.labelcolor": TEXT, "xtick.color": GRAY, "ytick.color": GRAY,
    "axes.edgecolor": "#b8c2c8", "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlesize": 15, "axes.axisbelow": True, "grid.color": "#e6eaec", "ytick.major.size": 0, "axes.labelpad": 8,
    "mathtext.fontset": "dejavusans",
})
TEAL, ORANGE, BLUE, LIGHT, SLATE = "#008390", "#cf6f12", "#5566c8", "#d5dcdf", "#8a99a3"
OUT = Path("작업/20261130_발표자료_그래프/분석")
W = Path("작업")
D0, D1, D5 = W / "20261125_결측치_공통정제", W / "20261125_무대출_주제분포", W / "20261125_무대출_구입비비중"
D3, D4, DM = W / "20261125_발행년주제_대출횟수_전체도서", W / "20261125_주제별_예산근거_전체도서", W / "20261125_월별_최근대출일"
TOPICS = {"총류", "철학", "종교", "사회과학", "자연과학", "기술과학", "예술", "언어", "문학", "역사"}


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def nums(d, sub="분석"):
    return {r["번호"]: r["값"] for r in read(d / sub / "핵심수치.csv")}


def topics(path):
    rows = [r for r in read(path) if r["주제분류명"] in TOPICS]
    assert {r["주제분류명"] for r in rows} == TOPICS and len(rows) == 10, path
    return rows


def c(s):  # 천 단위 쉼표만 넣는다 (자릿수 그대로)
    i, dot, f = s.partition(".")
    return f"{int(i):,}{dot}{f}" if not i.startswith("-0") else s


n0, n1, n5, n3, n4, nm = nums(D0, "점검"), nums(D1), nums(D5), nums(D3), nums(D4), nums(DM)
q1 = topics(D1 / "분석/주제별_무대출표.csv")
q3k = topics(D3 / "분석/표2_주제별_대출횟수_유지.csv")
q3x = {r["주제분류명"]: r for r in topics(D3 / "분석/표2_주제별_대출횟수_3SD제외.csv")}
tests = read(D3 / "분석/표3_검정결과.csv")
b1, b2, b3, b4, b5 = [topics(D4 / "분석" / f) for f in (
    "표1_주제별_장서수_대출횟수.csv", "표2_대출이상치_주제별.csv", "표3_주제별_구입가격.csv",
    "표4_배분근거지표.csv", "표5_배분비율_시나리오.csv")]
month = read(DM / "분석/표1_월별권수_내림차순.csv")
S1, S2, S3 = "시나리오 1 ", "시나리오 2 ", "시나리오 3 (대상 장서 구입가격 구성대로)"

# ── 확인
assert len(month) == 36 and sum(int(r["권수"]) for r in month) == int(nm["N119"]) == 13964
assert {r["연-월"] for r in month} == {f"{y}-{m:02d}" for y in (2023, 2024, 2025) for m in range(1, 13)}
assert [r["연-월"] for r in month if r["주석"]] == ["2025-12"]
assert len(tests) == 8
assert sum(int(r["무대출 권수"]) for r in q1) == int(n1["N3"]) == int(n5["N2"]) == 11363
assert sum(int(r["대상 권수"]) for r in q1) == int(n1["N2"]) == 22699
assert [int(r["무대출 권수"]) for r in q1] == sorted(int(r["무대출 권수"]) for r in q1)
assert int(n5["N2"]) + int(n5["N3"]) == int(n5["N1"]) == int(n4["N2"]) == 28000
assert int(n5["N4"]) + int(n5["N5"]) == int(n5["N6"]) == int(n4["N20"])
assert sum(int(r["이상치 권수"]) for r in b2) == int(n4["N7"]) == int(n3["N7"]) == 210
assert n4["N6"] == n3["N6"] == "33.0172"
assert sum(int(r["구입가격 합"]) for r in b3) == int(n4["N20"])
for x in (b2, b3, b4, b5):
    assert [r["주제분류명"] for r in x] == [r["주제분류명"] for r in b1]
assert [int(r["유지 권수"]) for r in b1] == sorted((int(r["유지 권수"]) for r in b1), reverse=True)
for r in b1:  # 질문 3 표와 질문 4 표의 같은 값
    k = next(x for x in q3k if x["주제분류명"] == r["주제분류명"])
    x = q3x[r["주제분류명"]]
    assert (k["권수"], k["대출횟수 총합"], k["평균 대출횟수"]) == (r["유지 권수"], r["유지 대출 합"], r["유지 평균"])
    assert (x["권수"], x["평균 대출횟수"]) == (r["제외 권수"], r["제외 평균"])

# 각주에 글자로 쓴 값도 CSV와 같은지 확인
assert [n4[k] for k in ("N8", "N9", "N10", "N20", "N21", "N23", "N27", "N28")] == ["27790", "70350", "52825", "470333500", "16797.63", "369.00", "5301", "18.93"]
assert n1["N56"] == "50.06" and n0["N1"] == "28000" and n0["N4"] == "14036"

# ── 각주 문구
NO_LOAN = "무대출 = 구입일 2022-12-31 이하이면서 2023-01-01~2025-12-30 대출횟수 0회인 책."
OUTLIER = "이상치 = 대출횟수 평균±3표준편차의 위 경계 33.0172회를 초과한 210권."


def start(title, *a, **k):
    fig, ax = plt.subplots(*a, **k)
    fig.suptitle(title, x=0.02, y=0.975, ha="left", va="top", fontsize=22).set_in_layout(False)
    return fig, ax


def save(fig, name, notes, top=0.91):
    bottom = 0.03 + 0.036 * len(notes)
    fig.text(0.02, 0.02, "\n".join(notes), ha="left", va="bottom", fontsize=12, color=GRAY, linespacing=1.4).set_in_layout(False)
    fig.tight_layout(rect=(0.01, bottom, 0.99, top), w_pad=2)
    fig.savefig(OUT / name)
    plt.close(fig)


def rows_axis(ax, labels):
    ax.set_yticks(range(len(labels)), labels)
    ax.set_ylim(len(labels) - 0.45, -0.55)  # 첫 행이 위
    ax.grid(axis="x")
    ax.xaxis.set_major_locator(ticker.MaxNLocator("auto", steps=[1, 2, 5, 10]))
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:,.2f}".rstrip("0").rstrip("."))


def hbars(ax, labels, series, unit="", height=0.35, xlim=None, size=13):
    """series: [(이름, 색, 글자값 목록)] — 막대 길이와 라벨이 같은 CSV 글자에서 나온다."""
    m = len(series)
    h = (0.5 if len(labels) > 3 else 0.3) if m == 1 else height
    top = max(float(v) for _, _, vs in series for v in vs)
    for j, (name, color, vs) in enumerate(series):
        ys = [i + (j - (m - 1) / 2) * 0.43 for i in range(len(vs))]
        ax.barh(ys, [float(v) for v in vs], h, color=color, label=name)
        for y, v in zip(ys, vs):
            ax.text(float(v) + top * 0.012, y, c(v) + unit, va="center", fontsize=size, color=GRAY)
    rows_axis(ax, labels)
    ax.set_xlim(0, xlim or top * 1.14)


def ref_line_bars(ax, labels, vals, ref, ref_name, xlim, xlabel):
    ax.barh(range(len(vals)), [float(v) for v in vals], 0.55, color=TEAL)
    rows_axis(ax, labels)
    ax.set_xlim(0, xlim)
    ax.axvline(float(ref), color=TEXT, ls="--", lw=1.5)
    ax.text(float(ref), -0.62, f"{ref_name} {ref}%", ha="center", va="bottom", fontsize=14)
    for i, v in enumerate(vals):  # 값은 막대 안쪽 끝, 기준선과 겹치면 기준선 왼쪽으로 옮긴다
        f, rf = float(v), float(ref)
        right = rf if rf < f + xlim * 0.01 and f - xlim * 0.085 < rf else f
        ax.text(right - xlim * 0.008, i, v + "%", va="center", ha="right", fontsize=15, color="white")
    ax.set_xlabel(xlabel)
    ax.set_ylabel("주제")


def col(rows, name):
    return [r[name] for r in rows]


def legend(ax_or_fig, **k):
    k = {"frameon": False, "fontsize": 14, "labelcolor": TEXT, "loc": "lower right", **k}
    return ax_or_fig.legend(**k)


def top_legend(fig, ax, ncol=2):
    h, l = ax.get_legend_handles_labels()
    fig.legend(h, l, ncol=ncol, frameon=False, fontsize=14, labelcolor=TEXT, loc="upper right", bbox_to_anchor=(0.985, 0.93))


# ── p07
fig, ax = start("정제 점검 항목별 해당 행 수")
hbars(ax, ["최근대출일 빈칸", "최근대출일 = 구입일", "자료ID만 다르고\n나머지 사용 열이 같은 행"],
      [("행 수", TEAL, [n0["N4"], n0["N15"], n0["N14"]])], unit="행", xlim=28000, size=17)
ax.set_yticks(ax.get_yticks(), ax.get_yticklabels(), fontsize=16, linespacing=1.35)
ax.set_xticks(range(0, 28001, 4000))
ax.set_xlabel("해당 행 수 (행)"), ax.set_ylabel("점검 항목")
save(fig, "p07_정제점검_해당행수.png", ["대상: 원자료 28,000행 (가로축 끝 = 28,000행). 세 항목 모두 '유지'로 처리했다.",
     "'자료ID만 다른 행'은 자료ID를 뺀 7개 사용 열이 모두 같은 행 (16쌍 32행)."])

# ── p10
names = col(q1, "주제분류명")
fig, ax = start("주제별 무대출 권수와 대상 권수")
y = range(10)
ax.barh(y, [int(v) for v in col(q1, "대상 권수")], 0.6, color=LIGHT, label="대상 권수")
ax.barh(y, [int(v) for v in col(q1, "무대출 권수")], 0.6, color=TEAL, label="무대출 권수")
rows_axis(ax, names)
for i, r in enumerate(q1):
    ax.text(int(r["대상 권수"]) + 50, i, f"{c(r['무대출 권수'])} / {c(r['대상 권수'])}", va="center", fontsize=15, color=GRAY)
ax.set_xlim(0, 6600)
ax.set_xlabel("권수 (권)"), ax.set_ylabel("주제 (무대출 권수 오름차순)")
h, l = ax.get_legend_handles_labels()
ax.legend(h[::-1], l[::-1], frameon=False, fontsize=15, labelcolor=TEXT, loc="upper right")
save(fig, "p10_무대출권수.png", ["대상: 구입일 2022-12-31 이하 22,699권 (무대출 합계 11,363권). 회색 막대 전체 길이 = 대상 권수. 막대 끝 숫자 = 무대출 권수 / 대상 권수.", NO_LOAN])

fig, ax = start("주제 안 무대출 비율")
ref_line_bars(ax, names, col(q1, "주제 안 무대출 비율(%)"), n1["N56"], "대상 전체", 70, "주제 안 무대출 비율 (%)")
ax.set_ylabel("주제 (무대출 권수 오름차순)")
save(fig, "p10_주제안_무대출비율.png", ["주제 안 무대출 비율 = 주제 무대출 권수 ÷ 그 주제의 구입일 2022-12-31 이하 권수. 점선 = 대상 22,699권 전체 비율 50.06%.", NO_LOAN], top=0.9)

fig, ax = start("무대출 전체 중 주제별 비중")
hbars(ax, names, [("비중", TEAL, col(q1, "무대출 전체 중 비중(%)"))], unit="%", size=15)
ax.set_xlabel("무대출 전체 중 비중 (%)"), ax.set_ylabel("주제 (무대출 권수 오름차순)")
save(fig, "p10_무대출중_비중.png", ["분모: 무대출 11,363권. 반올림 때문에 주제 10개 값의 합은 100.02%다.", NO_LOAN])

# ── p11
fig, axes = start("무대출 책의 권수와 구입가격 합계", 1, 2)
for ax, vals, center, labs in [
    (axes[0], (n5["N2"], n5["N3"]), f"권수\n총 {c(n5['N1'])}권", (f"무대출\n{c(n5['N2'])}권\n{n1['N4']}%", f"나머지\n{c(n5['N3'])}권")),
    (axes[1], (n5["N4"], n5["N5"]), f"구입가격 합계\n총 {c(n5['N6'])}원", (f"무대출\n{c(n5['N4'])}원\n{n5['N7']}%", f"나머지\n{c(n5['N5'])}원\n{n5['N8']}%")),
]:
    w, t = ax.pie([int(v) for v in vals], colors=[TEAL, LIGHT], startangle=90, counterclock=False, labels=labs,
                  labeldistance=1.1, radius=0.95, wedgeprops={"width": 0.3, "edgecolor": "white", "linewidth": 2},
                  textprops={"fontsize": 15, "color": TEXT, "linespacing": 1.35})
    ax.text(0, 0, center, ha="center", va="center", fontsize=15, linespacing=1.5)
    ax.set_xlim(-1.75, 1.75), ax.set_ylim(-1.05, 1.05)
fig.legend(w, ["무대출", "나머지"], ncol=2, frameon=False, fontsize=15, labelcolor=TEXT, loc="upper right", bbox_to_anchor=(0.985, 0.93))
save(fig, "p11_구입가격_비중.png", ["분모: 현재 목록 28,000권과 그 구입가격 합계 470,333,500원 (구입 당시 가격). 나머지 = 무대출이 아닌 책 전체(2023년 이후 구입한 책 포함).",
     NO_LOAN + " 구입가격 합계는 도서관 예산 집행액이 아님.",
     "40.58%의 분모는 28,000권이며, 10쪽 50.06%의 분모 22,699권(구입일 2022-12-31 이하)과 다르다."])

# ── p12·p13
names3 = col(q3k, "주제분류명")
xrows = [q3x[t] for t in names3]
fig, ax = start("주제별 평균 대출횟수 (이상치 유지·제외)")
hbars(ax, names3, [("이상치 유지", TEAL, col(q3k, "평균 대출횟수")), ("이상치 제외", ORANGE, col(xrows, "평균 대출횟수"))], unit="회")
ax.set_xlabel("평균 대출횟수 (회, 3년 합계 기준)"), ax.set_ylabel("주제 (유지 평균 오름차순)")
legend(ax, loc="upper right", fontsize=15)
save(fig, "p12_p13_주제별_평균대출.png", ["대상: 유지 28,000권, 제외 27,790권. 대출횟수는 2023-01-01~2025-12-30 합계다.", OUTLIER])

fig, ax = start("주제별 권수 (이상치 유지·제외)")
hbars(ax, names3, [("이상치 유지", TEAL, col(q3k, "권수")), ("이상치 제외", ORANGE, col(xrows, "권수"))], unit="권")
ax.set_xlabel("권수 (권)"), ax.set_ylabel("주제 (유지 평균 대출횟수 오름차순)")
legend(ax, loc="lower right", fontsize=15, bbox_to_anchor=(1, 0.1))
save(fig, "p12_주제별_권수_유지제외.png", ["대상: 유지 28,000권, 제외 27,790권. 주제 순서는 발표자료 12쪽 표와 같다.", OUTLIER])

fig, axes = start("검정별 효과크기와 95% 신뢰구간", 1, 2, sharex=True, sharey=True)
for ax, es, ttl in zip(axes, ("η²", "ε²"), ("η$^2$ (웰치 분산분석)", "ε$^2$ (크러스컬-월리스 검정)")):
    rs = [r for r in tests if r["효과크기 이름"] == es]
    assert len(rs) == 4
    labels = [("유지" if r["처리"] == "유지" else "제외") + "·" + r["구분"] for r in rs]
    for i, r in enumerate(rs):
        p, lo, hi = (float(r[k]) for k in ("효과크기", "95% 신뢰구간 하한", "95% 신뢰구간 상한"))
        color = TEAL if r["처리"] == "유지" else ORANGE
        ax.plot([lo, hi], [i, i], color=color, lw=7, solid_capstyle="butt", alpha=0.45)
        ax.plot(p, i, "o", ms=6, color=color)
        lab = f"{r['효과크기']} ({r['95% 신뢰구간 하한']}~{r['95% 신뢰구간 상한']})"
        far = hi > 0.03
        ax.text(lo - 0.001 if far else max(hi, 0.01) + 0.0012, i, lab, ha="right" if far else "left", va="center", fontsize=14, color=GRAY, bbox={"fc": "white", "ec": "none", "pad": 1}, zorder=2)
    rows_axis(ax, labels)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.2f}")
    ax.set_ylim(3.5, -0.75)
    ax.axvline(0.01, color=TEXT, ls=":", lw=2, zorder=1)
    ax.text(0.0104, 3.45, "0.01 (참고 관례값)", va="bottom", fontsize=13)
    ax.set_title(ttl, loc="left"), ax.set_xlabel("효과크기")
    ax.set_xlim(0, 0.06)
axes[0].set_ylabel("이상치 처리·구분")
hs = [plt.Line2D([], [], marker="o", ms=6, lw=4, color=x) for x in (TEAL, ORANGE)]
fig.legend(hs, ["이상치 유지", "이상치 제외"], ncol=2, frameon=False, fontsize=14, labelcolor=TEXT, loc="upper right", bbox_to_anchor=(0.985, 0.975))
save(fig, "p12_효과크기.png", [
    "점 = 효과크기, 굵은 선 = 95% 신뢰구간 (같은 방법으로 조사를 반복하면 100번 중 약 95번은 실제 값을 포함하도록 만든 범위,",
    "부트스트랩 5,000회·시드 20261117). η$^2$ = 대출횟수가 책마다 다른 정도 가운데 집단 평균 차이로 갈리는 몫, ε$^2$ = 같은 것을 순위로 본 몫 (0~1).",
    "0.01 = Cohen(1988) 관례값, 도서관 업무에서 의미 있는 차이를 정한 기준이 아님. 2023~2025년 발행 책은 모두 2023년 이후 구입.",
    "검정은 모두 8회. 대상: 유지 28,000권, 제외 27,790권. " + OUTLIER], top=0.92)

# ── p13
names4 = col(b1, "주제분류명")
fig, axes = start("주제별 장서 권수와 대출 합", 1, 2, sharey=True)
hbars(axes[0], names4, [("장서 권수", BLUE, col(b1, "유지 권수"))], xlim=8200, size=15)
hbars(axes[1], names4, [("대출 합", TEAL, col(b1, "유지 대출 합"))], xlim=27500, size=15)
axes[0].set_title("장서 권수 (권)", loc="left"), axes[1].set_title("대출 합, 이상치 유지 (회)", loc="left")
axes[0].set_xlabel("권수 (권)"), axes[1].set_xlabel("대출 합 (회)"), axes[0].set_ylabel("주제 (장서 권수 내림차순)")
save(fig, "p13_장서수_대출합.png", ["대상: 전체 28,000권, 대출 합 70,350회 (2023-01-01~2025-12-30). 두 그림은 단위가 다르다.", OUTLIER + " 이 그림은 이상치를 유지한 값이다."])

fig, ax = start("주제별 2023년 이후 구입 비율")
ref_line_bars(ax, names4, col(b1, "2023년 이후 구입 비율%"), n4["N28"], "전체", 23, "2023년 이후 구입 비율 (%)")
ax.set_ylabel("주제 (장서 권수 내림차순)")
save(fig, "p13_2023년이후_구입비율.png", ["비율 = 주제별 2023년 이후 구입 권수 ÷ 주제별 권수. 점선 = 전체 28,000권 기준 18.93% (5,301권).",
     "[추정] 2023년 이후 구입분은 대출될 수 있었던 기간이 집계 기간(3년)보다 짧거나 같았다."], top=0.9)

# ── p14
assert len(b2) == 10
lab = [f"{r['주제분류명']} ({r['이상치 권수']}권)" for r in b2]
fig, axes = start("주제별 이상치 중 비중과 권수 비중", 1, 2, sharey=True, gridspec_kw={"width_ratios": [1.25, 1]})
hbars(axes[0], lab, [("이상치 중 비중", ORANGE, col(b2, "이상치 중 비중%")), ("권수 비중", BLUE, col(b2, "권수 비중%"))], unit="%", xlim=36)
axes[0].set_xlabel("비중 (%)"), axes[0].set_ylabel("주제 (괄호: 이상치 권수)")
axes[0].set_title("비중", loc="left"), axes[1].set_title("차이 (이상치 중 비중 - 권수 비중)", loc="left")
legend(axes[0])
ax = axes[1]
for i, r in enumerate(b2):
    v = r["차이 %p"]
    f = float(v)
    ax.barh(i, f, 0.55, color=ORANGE if f > 0 else BLUE)
    ax.text(f + (0.15 if f > 0 else -0.15), i, ("+" + v) if f > 0 else v, va="center", ha="left" if f > 0 else "right", fontsize=15, color=GRAY)
rows_axis(ax, lab)
ax.axvline(0, color=SLATE, lw=1)
ax.set_xlim(-8.5, 8.5), ax.set_xlabel("차이 (%p)")
save(fig, "p14_이상치_비중차이.png", ["이상치 중 비중의 분모 = 이상치 210권, 권수 비중의 분모 = 전체 28,000권. 차이는 반올림 전 값에서 뺀 값이다.", OUTLIER])

fig, ax = start("이상치가 전체 권수와 대출 합에서 차지하는 비율")
shares = [(f"권수\n(전체 {c(n4['N2'])}권)", n4["N13"], f"{n4['N7']}권 ({n4['N13']}%)"),
          (f"대출 합\n(전체 {c(n4['N9'])}회)", n4["N12"], f"{c(n4['N11'])}회 ({n4['N12']}%)")]
for i, (_, p, t) in enumerate(shares):
    ax.barh(i, 100, 0.36, color=LIGHT, label="나머지" if i == 0 else None)
    ax.barh(i, float(p), 0.36, color=ORANGE, label="이상치" if i == 0 else None)
    ax.text(float(p) + 1, i, t, va="center", fontsize=20, color=GRAY)
rows_axis(ax, [s[0] for s in shares])
ax.set_yticks(ax.get_yticks(), ax.get_yticklabels(), fontsize=17, linespacing=1.35)
ax.set_xlim(0, 100), ax.set_xlabel("비율 (%)"), ax.set_ylabel("구분")
h, l = ax.get_legend_handles_labels()
fig.legend(h[::-1], l[::-1], ncol=2, frameon=False, fontsize=15, labelcolor=TEXT, loc="upper right", bbox_to_anchor=(0.985, 0.975))
save(fig, "p14_이상치_권수와대출합.png", ["대상: 전체 28,000권, 2023-01-01~2025-12-30 대출 합 70,350회.", OUTLIER])

fig, ax = start("주제별 구입가격 합")
hbars(ax, names4, [("구입가격 합", TEAL, col(b3, "구입가격 합"))], unit="원", xlim=136000000, size=15)
ax.set_xticks(range(0, 120000001, 30000000))
ax.set_xlabel("구입가격 합 (원)"), ax.set_ylabel("주제 (장서 권수 내림차순)")
save(fig, "p14_구입가격_합.png", ["대상: 현재 목록 전체 28,000권, 구입가격 합계 470,333,500원. [추정] 구입 당시 가격으로 읽히며 2027년 단가가 아니다."])

fig, ax = start("주제별 구입가격 평균과 중앙값")
hbars(ax, names4, [("평균", TEAL, col(b3, "평균")), ("중앙값", BLUE, col(b3, "중앙값"))], unit="원", xlim=20500)
ax.set_xlabel("구입가격 (원)"), ax.set_ylabel("주제 (장서 권수 내림차순)")
top_legend(fig, ax)
assert n4["N23"] == "369.00"
save(fig, "p14_구입가격_평균중앙값.png", ["대상: 전체 28,000권 (평균 16,797.63원). 주제별 평균의 최댓값 - 최솟값 = 369.00원. 중앙값 = 값을 크기순으로 놓았을 때 가운데 값.",
     "[추정] 구입 당시 단가로 읽히며 2027년 단가가 아니다."], top=0.89)

# ── p15
fig, axes = start("주제별 권수·대출·가격합 비중", 1, 4, sharey=True, sharex=True)
for ax, (k, ttl, color) in zip(axes, [("권수 비중%", "권수 비중", BLUE), ("대출 비중% 유지", "대출 비중 (이상치 유지)", TEAL),
                                      ("대출 비중% 제외", "대출 비중 (이상치 제외)", ORANGE), ("가격합 비중%", "가격합 비중", SLATE)]):
    hbars(ax, names4, [(ttl, color, col(b4, k))], unit="%", xlim=49, size=14)
    ax.set_title(ttl, loc="left", fontsize=15), ax.set_xlabel("비중 (%)")
axes[0].set_ylabel("주제 (장서 권수 내림차순)")
save(fig, "p15_비중비교.png", ["분모: 권수 28,000권 / 대출 합 유지 70,350회·제외 52,825회 / 구입가격 합 470,333,500원. 비중은 하나씩 반올림해 합이 100%와 조금 다를 수 있다.", OUTLIER])

fig, axes = start("배분 비율 시나리오 1~4", 1, 4, sharey=True, sharex=True)
for ax, (ttl, ks) in zip(axes, [
    ("시나리오 1\n대출 비중", (S1 + "유지", S1 + "제외")), ("시나리오 2\n대출 비중×구입가격 평균", (S2 + "유지", S2 + "제외")),
    ("시나리오 3\n현재 목록 구입가격 합 구성", (S3,)), ("시나리오 4\n권수·대출 비중 반반", ("시나리오 4 유지", "시나리오 4 제외"))]):
    sr = [("이상치 유지", TEAL, col(b5, ks[0])), ("이상치 제외", ORANGE, col(b5, ks[1]))] if len(ks) == 2 else [("이상치 처리와 무관", SLATE, col(b5, ks[0]))]
    hbars(ax, names4, sr, xlim=44)
    ax.set_title(ttl, loc="left", fontsize=14, linespacing=1.4), ax.set_xlabel("배분 비율 (%)")
axes[0].set_ylabel("주제 (장서 권수 내림차순)")
h, l = [a + b for a, b in zip(axes[0].get_legend_handles_labels(), axes[2].get_legend_handles_labels())]
fig.legend(h, l, ncol=3, frameon=False, fontsize=14, labelcolor=TEXT, loc="upper right", bbox_to_anchor=(0.985, 0.975))
save(fig, "p15_시나리오.png", ["정해진 식으로 계산한 비율. 막대 끝 숫자의 단위는 %. 대상: 유지 28,000권, 제외 27,790권. 시나리오마다 열 합이 100.00이 되도록 반올림한 값이다.",
     OUTLIER + " 금액이나 예측 값이 아니다.",
     "시나리오 4의 반반 무게는 근거에서 나온 값이 아님. 선택은 팀이 함."], top=0.93)

# ── p16
chron = sorted(month, key=lambda r: r["연-월"])
fig, ax = start("최근대출일의 연-월별 책 권수 (2023-01~2025-12)")
for i, r in enumerate(chron):
    yr = r["연-월"][:4]
    ax.bar(i, int(r["권수"]), 0.6, color={"2023": TEAL, "2024": ORANGE, "2025": BLUE}[yr], label=yr + "년" if r["연-월"].endswith("-01") else None)
    if r["주석"]:
        ax.text(i + 0.8, int(r["권수"]) + 15, f"{r['주석']}\n{c(r['권수'])}", ha="right", va="bottom", fontsize=14, color=GRAY, linespacing=1.3)
    else:
        ax.text(i, int(r["권수"]) + 15, c(r["권수"]), ha="center", va="bottom", rotation=90, fontsize=14, color=GRAY)
ax.set_xticks(range(36), col(chron, "연-월"), rotation=90, fontsize=13)
ax.set_xlim(-0.7, 35.9), ax.set_ylim(0, 1800), ax.grid(axis="y")
ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}")
ax.set_xlabel("최근대출일의 연-월"), ax.set_ylabel("책 권수 (권)")
legend(ax, loc="upper left", fontsize=15)
save(fig, "p16_월별_최근대출일.png", ["책마다 마지막 대출일 하나로 센 값이며 그 달의 대출 건수가 아니다. 대상: 최근대출일이 있는 13,964권 (빈칸 14,036권 제외).",
     "2025-12는 30일까지의 값이다. 권수는 구조적으로 뒤쪽 달로 쌓이며, 이 증가를 대출이 늘었다로 읽을 수 없다."])

# ── 발표자료 표와 대조 (발표값은 표 이미지를 눈으로 읽어 옮긴 발표자료_표값.csv)
V = {}
for r in read(D1 / "분석/주제별_무대출표.csv"):
    if r["순위"] == "주":
        continue
    t = r["주제분류명"]
    for a, b in (("대상 권수", "대상 권수"), ("무대출 권수", "무대출 권수"), ("주제 안 비율(%)", "주제 안 무대출 비율(%)"), ("무대출 중 비중(%)", "무대출 전체 중 비중(%)")):
        V["10", t, a] = r[b]
for k, n in zip(("전체 권수", "무대출 권수", "나머지 권수", "무대출 구입가격 합계", "나머지 구입가격 합계", "전체 구입가격 합계(현재 목록)", "무대출 비중", "나머지 비중"), range(1, 9)):
    V["11", k, "값"] = n5[f"N{n}"]
for r in q3k:
    t = r["주제분류명"]
    V.update({("12", t, "유지 권수"): r["권수"], ("12", t, "유지 평균"): r["평균 대출횟수"], ("12", t, "제외 권수"): q3x[t]["권수"], ("12", t, "제외 평균"): q3x[t]["평균 대출횟수"]})
for r in tests:
    t = f"{'유지' if r['처리'] == '유지' else '제외'}·{r['구분']}·{'웰치' if '웰치' in r['검정'] else r['검정']}"
    V.update({("12", t, "통계량"): r["통계량"], ("12", t, "p값"): r["p"], ("12", t, "효과크기"): r["효과크기 이름"] + " " + r["효과크기"],
              ("12", t, "95% 하한"): r["95% 신뢰구간 하한"], ("12", t, "95% 상한"): r["95% 신뢰구간 상한"]})
for rows, p, cols in ((b1, "13", {"장서 권수": "유지 권수", "대출 합(유지)": "유지 대출 합", "평균(유지)": "유지 평균", "평균(제외)": "제외 평균", "2023년 이후 구입 비율": "2023년 이후 구입 비율%"}),
                      (b2, "14", {"이상치 권수": "이상치 권수", "이상치 중 비중": "이상치 중 비중%", "권수 비중": "권수 비중%", "차이(%p)": "차이 %p"}),
                      (b3, "14", {"구입가격 합계(원)": "구입가격 합", "평균(원)": "평균", "중앙값(원)": "중앙값"}),
                      (b4, "15", {"권수 비중": "권수 비중%", "대출 비중 유지": "대출 비중% 유지", "대출 비중 제외": "대출 비중% 제외", "가격합 비중": "가격합 비중%"}),
                      (b5, "15", {"시나리오1 유지": S1 + "유지", "시나리오1 제외": S1 + "제외", "시나리오2 유지": S2 + "유지", "시나리오2 제외": S2 + "제외",
                                  "시나리오3": S3, "시나리오4 유지": "시나리오 4 유지", "시나리오4 제외": "시나리오 4 제외"})):
    for r in rows:
        V.update({(p, r["주제분류명"], a): r[b] for a, b in cols.items()})
for r in month:
    m = r["연-월"] + ("*" if r["주석"] else "")
    V.update({("16", m, "순위"): r["순위"], ("16", m, "권수"): r["권수"], ("16", m, "비율"): r["비율(%)"]})
p7 = {"최근대출일 빈칸": "N4", "최근대출일=구입일": "N15", "자료ID만 다르고 나머지 사용 열 동일": "N14", "KDC 실제 표기와 코드북 범위 차이": "N16", "발행년 자료형": "N1", "분석 불필요 7열": "N1"}
V.update({("7", k, "해당 행 수"): n0[v] for k, v in p7.items()})
assert n0["N10"] == n0["N11"] == n0["N12"] == "0"
V["7", "논리적으로 불가능한 날짜·연도", "해당 행 수"] = n0["N10"]
# 8쪽: 검증 문서의 문구가 실제로 있는지 확인하고 건수·이름을 대조한다
DOC = {
    ("공통 정제", "검산 결과"): ("핵심 수치(N1~N20) 20/20 일치, 규칙 위반 0건", "이름 다름", [(D0, "대조표.md", "일치 20/20, 불일치 0"), (D0, "규칙점검표.md", "규칙 위반: 0건")], "20/20은 '정제 규칙 점검'이 아니라 핵심 수치 대조 건수. 규칙 점검은 규칙 10개 점검으로 따로 있음"),
    ("공통 정제", "재현 결과·비고"): ("28,000행 유지 (재현 실행은 해당 없음)", "일치", [(D0, "대조표.md", "처리 후 행 수 | 28000 | 28000 | 일치")], ""),
    ("질문 1", "검산 결과"): ("핵심 수치 56/56 일치", "일치", [(D1, "대조표.md", "일치 56/56")], ""),
    ("질문 1", "재현 결과·비고"): ("재현 파일 3/3, 핵심 수치 56/56", "건수 없음", [(D1, "재현.md", "재현 일치 3/3 파일 (값 기준 핵심수치 56/56)")], "발표자료에 재현 건수가 없음"),
    ("질문 5", "검산 결과"): ("핵심 수치 9/9, 그래프 숫자 6/6", "일치", [(D5, "대조표.md", "일치 9/9"), (D5, "해석검토.md", "6/6 일치")], ""),
    ("질문 5", "재현 결과·비고"): ("재현 일치 9/9", "건수 없음", [(D5, "재현.md", "재현 일치 9/9")], "발표자료에 재현 건수가 없음"),
    ("질문 3", "검산 결과"): ("핵심 수치 752/752 일치 (표 8개 숫자 칸은 852/852)", "이름 다름", [(D3, "대조표.md", "일치 752/752"), (D3, "대조표.md", "852/852")], "752/752는 '발행년 표 셀'이 아니라 핵심 수치 N1~N752 전체. 표 칸은 852/852"),
    ("질문 3", "재현 결과·비고"): ("핵심 수치 752/752, CSV 칸 3,506/3,506", "건수 없음", [(D3, "재현.md", "CSV 칸 3,506/3,506), 핵심 수치 752/752")], "발표자료에 재현 건수가 없음"),
    ("질문 4", "검산 결과"): ("핵심 수치 378/378 일치 (표 5개 칸은 440/440)", "이름 다름", [(D4, "대조표.md", "일치 378/378"), (D4, "대조표.md", "칸 440개")], "378/378은 '표 14 셀'이 아니라 핵심 수치 N1~N378. 분석 표는 표 1~5이고 표 칸은 440개"),
    ("질문 4", "재현 결과·비고"): ("핵심 수치 378/378, CSV 값 칸 818/818", "건수 없음", [(D4, "재현.md", "재현 일치 818/818"), (D4, "재현.md", "378/378 일치")], "발표자료에 재현 건수가 없음"),
    ("추가 질문", "검산 결과"): ("핵심 수치 119/119 일치", "일치", [(DM, "대조표.md", "일치 119/119")], ""),
    ("추가 질문", "재현 결과·비고"): ("표 1 180/180칸, 보조값 3/3 (재현 핵심 수치 119/119)", "일치", [(DM, "재현.md", "180/180"), (DM, "재현.md", "3/3")], ""),
}


def plain(s):
    s = s.split("(")[0] if "행(" in s else s
    s = s.replace("행('000' 표기)", "").replace("행의 해당 열", "")
    for x in (",", "%", "권", "원", "행", "F=", "H=", "+"):
        s = s.replace(x, "")
    return s.strip()


out = []
for r in read(OUT / "발표자료_표값.csv"):
    key, note = (r["쪽"], r["행"], r["열"]), ""
    if r["쪽"] == "8":
        a, verdict, refs, note = DOC[r["행"], r["열"]]
        for d, f, s in refs:
            assert s in (d / "검증" / f).read_text(encoding="utf-8"), (d, f, s)
    else:
        a, p = V.pop(key), r["발표값"]
        if r["열"] == "p값":
            ok = float(a) < (1e-300 if "300" in p else 0.001)
            note = "구간 표기 (계산명세 문구는 '계산 한계(약 1e-300) 미만')" if "300" in p else "구간 표기"
        else:
            ok = plain(p) == plain(a)
        verdict = "일치" if ok else "불일치"
    out.append([r["쪽"], r["표"], r["행"], r["열"], r["발표값"], a, verdict, note])
assert not V, V  # 분석 값 쪽에 남은 칸 없음
with open(OUT / "발표자료_대조.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["쪽", "표", "행", "열", "발표값", "분석값", "판정", "비고"])
    w.writerows(out)
for t in dict.fromkeys(r[1] for r in out):
    rs = [r for r in out if r[1] == t]
    print(t, f"{sum(r[6] == '일치' for r in rs)}/{len(rs)}", [r[2:7] for r in rs if r[6] != "일치"])
print("전체", sum(r[6] == "일치" for r in out), len(out), "| 8쪽 제외", sum(r[6] == "일치" for r in out if r[0] != "8"), sum(r[0] != "8" for r in out))
