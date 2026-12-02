"""Korean copy for the data-generated parts of the page. Figure labels shared with
the browser come from assets/js/ko.json. Values in braces are filled at build time.
"""
import json
import re
from functools import cache
from pathlib import Path

LABELS = {
    "mixer": "mixer",
    "MLP": "MLP",
    "MLP dictionary": "MLP dictionary",
    "resid_mid.L": "resid_mid.L",
    "resid_post.L": "resid_post.L",
    "State and MLP dictionary reads within one layer": "한 층에서 state dictionary와 MLP dictionary가 읽는 값",
    "residual stream, from the layer before": "앞 층에서 오는 residual stream",
    "GatedDeltaNet or attention": "GatedDeltaNet 또는 attention",
    "read directly: heads and channels": "헤드와 채널에서 직접 읽는다",
    "÷ token RMS": "÷ 토큰 RMS",
    "state dictionary reads": "state dictionary가 읽음",
    "norm": "정규화",
    "÷ token RMS, × learned weight": "÷ 토큰 RMS, × 학습한 가중치",
    "input to output": "입력에서 출력으로",
    "post-norm MLP input": "정규화한 MLP 입력",
    "raw MLP output": "원래 MLP 출력",
    "The residual stream runs from top to bottom, and the mixer first adds its output to the stream. Beside the mixer, a note identifies direct reads of its heads and channels; the norm before the mixer is not drawn. At resid_mid.L, a branch divides the stream by its token RMS before the state dictionary reads and standardises it. The main path enters the model's norm, which divides by token RMS and multiplies by the learned weight. The MLP dictionary reads this post-norm input and reconstructs the raw MLP output. After the MLP output is added to the stream, another branch at resid_post.L divides by token RMS before the state dictionary reads and standardises it.": "residual stream은 위에서 아래로 흐른다. 먼저 mixer가 출력을 더한다. 옆에는 헤드와 채널에서 직접 읽는다고 표시했다. mixer 앞의 정규화 단계는 생략했다. resid_mid.L에서 갈라진 가지에서는 토큰별 RMS로 나눈 값을 state dictionary가 읽고 표준화한다. 주 경로에서는 모델의 정규화 모듈이 토큰별 RMS로 나눈 뒤 학습한 가중치를 곱한다. MLP dictionary는 이렇게 정규화한 입력을 읽고 원래 MLP 출력을 복원한다. MLP 출력을 더한 뒤 resid_post.L에서 다시 가지가 갈라진다. 여기서도 토큰별 RMS로 나눈 값을 state dictionary가 읽고 표준화한다.",

    "Layer": "층",
    "Setting": "설정",
    "Base model": "기반 모델",
    "Layers, width": "층 수, 폭",
    "State dictionary: groups": "state dictionary의 group 구성",
    "State dictionary: active groups per token": "state dictionary에서 토큰마다 선택하는 group 수",
    "State dictionary: training": "state dictionary 학습량",
    "MLP dictionary: transforms": "MLP dictionary의 transform 수",
    "MLP dictionary: rank tiers": "MLP dictionary의 랭크별 transform 수",
    "MLP dictionary: gate": "MLP dictionary의 gate",
    "MLP dictionary: read and write matrices": "MLP dictionary의 읽기·쓰기 행렬",
    "MLP dictionary: sparsity penalty": "MLP dictionary의 희소성 벌점",
    "MLP dictionary: training": "MLP dictionary 학습량",
    "MLP dictionary: learning rate": "MLP dictionary 학습률",
    "free, no skip connection": "두 행렬을 독립적으로 학습하며 건너뛰기 연결은 없음",
    "Files": "파일 수",
    "Size": "용량",
    "{n} of rank {rank}": "랭크 {rank}에 {n}개",
    "{n} groups of {size} directions": "group {n}개, 각각 {size}개 방향",
    "{tokens} tokens over {steps} steps": "{steps}단계에 걸쳐 {tokens}토큰",
    "tanh, coefficient {coef} at all {layers} layers": "tanh, {layers}개 층 모두 계수 {coef}",
    "tanh, coefficient {coef} at layers {first} to {last}, {final_coef} at layer {final}":
        "tanh, {first}~{last}층의 계수는 {coef}, {final}층은 {final_coef}",
    "{steps} steps of {tokens} tokens, or {millions} million tokens, per layer":
        "층마다 {tokens}토큰씩 {steps}단계, 총 {millions}백만 토큰",
    "{n} weight and config files": "가중치와 설정 파일 {n}개",
    "about {total} GiB: state about {state} GiB, MLP about {mlp} GiB":
        "약 {total} GiB (상태 약 {state} GiB, MLP 약 {mlp} GiB)",
    "This table lists the dictionary sizes, training settings, file counts, and file sizes for our {model} set, using values from the README, model card, and manifest.":
        "{model}에 맞춰 학습한 사전의 크기와 학습 설정, 파일 수와 용량이다. README와 모델 카드, 매니페스트의 값을 사용했다.",
    "Numbers per layer. The first three value columns were re-measured with the published reader with position 0 dropped. The next three were recorded at training by us.":
        "층별 측정값이다. 앞의 세 수치 열은 위치 0을 제외하고 공개한 판독 도구로 다시 측정했다. 다음 세 열은 학습할 때 기록했다.",
    "Qwen3.5-4B set, numbers per layer. The first three value columns were re-measured with the published reader with position 0 dropped. Training records supply MLP FVU, transforms on per token and transforms alive. The last two columns were measured after training. The counts use FineWeb-Edu and held-out training-mix tokens respectively. The write energy uses FineWeb-Edu.":
        "Qwen3.5-4B 사전의 층별 측정값이다. 앞의 세 수치 열은 위치 0을 제외하고 공개한 판독 도구로 다시 측정했다. MLP FVU, 토큰당 활성 transform 수, 한 번이라도 활성화된 transform 수는 학습 기록에서 가져왔다. 마지막 두 열은 학습 후에 측정했다. 개수는 각각 FineWeb-Edu와 따로 떼어 둔 학습 혼합물의 토큰에서 셌고, 쓰기 에너지는 FineWeb-Edu에서 측정했다.",
    "Fraction of summed write energy carried by those transforms on web text":
        "웹 텍스트에서 이 transform들이 차지하는 쓰기 에너지의 비율",
    "Spliced-in loss: increase in cross-entropy in nats, from the training evaluation. The final-layer MLP value comes from a separate measurement on the same kind of text.":
        "사전을 끼워 넣었을 때 교차 엔트로피가 얼마나 늘었는지 nats 단위로 나타냈다. 학습 평가에서 얻은 값이다. 마지막 층의 MLP 값은 같은 종류의 텍스트에서 따로 측정했다.",
    "Shares on even-numbered items, with the bootstrap interval in parentheses.":
        "짝수 번호 항목에서 구한 재현 비율이다. 괄호 안은 부트스트랩 신뢰구간이다.",
    "Swap": "교체 대상",
    "Shares on even-numbered items, written A / B (C). A: {F2}. B: {T2}. C: {down}. The last row has no C.":
        "짝수 번호 항목에서 구한 재현 비율을 A / B (C)로 적었다. A는 {F2} 잰 값이고, B는 {T2} 잰 값이다. C는 {down}에서 잰 값이다. 마지막 행에는 C가 없다.",
    "Change at the L9 mixer output": "9층 mixer 출력에서 바꾼 성분",
    "Fraction of tokens at which each transform's gate is open, on the clean texts of the two count conditions.":
        "글자 수를 바꾼 두 조건의 원본 텍스트에서 각 transform의 gate가 열린 토큰의 비율이다.",
    "Tokens": "토큰",
    "first token of a line": "줄의 첫 토큰",
    "line-break token": "줄바꿈 토큰",
    "any other token": "그 밖의 토큰",
    "other token, {bin} characters in the line": "그 밖의 토큰 중 줄의 글자 수가 {bin}인 경우",
    "Subspace": "부분공간",
    "One learned group of the state dictionary": "state dictionary가 학습한 group 하나",
    "Four scalar SAE decoder directions": "스칼라 SAE의 디코더 방향 네 개",
    "Four principal components (PCA)": "주성분 네 개(PCA)",
    "Percentage of the full mixer effect retained through the six transforms, with paired 95% bootstrap intervals over new document pairs.":
        "여섯 transform을 거칠 때 mixer 전체 효과가 얼마나 남는지 백분율로 나타냈다. 새 문서 쌍에서 짝지은 부트스트랩으로 95% 신뢰구간을 구했다.",
    "No edit": "편집 없음",
    "Head edit (head 13, toward width 40)": "헤드 편집 (13번 헤드, 폭 40 방향)",
    "Permuted control": "순열 대조",
    "In-frame part (group {group})": "frame 안 성분 (group {group})",
    "The rest": "나머지 성분",
    "State edit (group {group}, toward width 40)": "상태 편집 (group {group}, 폭 40 방향)",
    "Random direction in the frame": "frame 안의 무작위 방향",
    "Fixed-text edits. Size is the root mean square (RMS) of the edit divided by the RMS of the mixer output. Brackets give 95% bootstrap intervals over documents where measured.":
        "텍스트를 고정하고 편집했다. 편집 크기는 편집 벡터의 제곱평균제곱근(RMS)을 mixer 출력의 RMS로 나눈 값이다. 문서 단위로 95% 부트스트랩 신뢰구간을 구한 경우 대괄호 안에 표시했다.",
    "Edit": "편집",
    "Relative size": "상대 크기",
    "First crossing (characters)": "처음 기준에 도달한 글자 수",
    "Mean margin at counts 48–50": "48~50글자에서의 평균 마진",
    "Margin before a line break": "줄바꿈 직전 마진",
    "Completed non-empty lines in the sampled continuations. The interval on the median resamples documents.":
        "모델이 샘플링으로 이어 쓴 글에서 끝까지 생성한 줄만 세고 빈 줄은 뺐다. 중앙값의 신뢰구간은 문서를 재표집해 구했다.",
    "Condition": "조건",
    "Lines": "줄 수",
    "Median [95% interval]": "중앙값 [95% 신뢰구간]",
    "Mean": "평균",
    "mean": "평균",
    "Median": "중앙값",
    "At most 60 characters": "60자 이하",
    "At least 80 characters": "80자 이상",
    "Head edit to width 40": "폭 40으로 헤드 편집",
    "In-frame part of the head edit": "헤드 편집의 frame 안 성분",
    "State edit": "상태 편집",
    "Width-40 reference": "폭 40 기준",
    "Permuted head edit": "순열을 적용한 헤드 편집",
    "State edit built for another group": "다른 group에 맞춘 상태 편집",
    "Controls": "대조 조건",
    "Characters": "글자 수",
    "Show remaining lines": "나머지 줄 보기",
    "Comparison": "비교 조건",
    "{label} continuation": "{label} 이어 쓴 글",
    "Generated Python on the main wording. Percentages with 95% bootstrap intervals over tasks. Rejection means a raise statement in the generated code fired.":
        "주 실험의 프롬프트로 생성한 Python 코드의 결과다. 백분율과 과제 단위로 구한 95% 부트스트랩 신뢰구간을 표시했다. 생성한 코드가 raise 문을 실행하면 입력을 거부한 것으로 셌다.",
    "Contains raise or isinstance": "raise 또는 isinstance 포함",
    "Wrong types rejected": "잘못된 자료형 거부",
    "Wrong values rejected": "잘못된 값 거부",
    "Passes every valid case": "모든 유효한 입력에서 통과",
    "Mean dose": "평균 편집량",
    "Twice the dose": "평균 편집량의 두 배",
    "Four times the dose": "평균 편집량의 네 배",
    "Written instruction": "명시적 지시문",
    "Whole prompt difference": "프롬프트 차이 전체",
    "Change in percentage points with 95% paired bootstrap intervals over tasks. Each prompt is compared with its own unedited run. The last two rows compare the main edit with pooled control directions at its dose.":
        "변화량은 퍼센트포인트로 나타냈다. 과제별로 짝을 지어 95% 부트스트랩 신뢰구간을 구했다. 각 프롬프트에서 편집 전후를 비교했다. 마지막 두 행은 주 실험의 편집과 같은 편집량을 적용한 대조 방향들의 결과를 모아 비교했다.",
    "Second neutral sentence, twice": "두 번째 중립 문장, 평균 편집량의 두 배",
    "Third neutral sentence, twice": "세 번째 중립 문장, 평균 편집량의 두 배",
    "Mean dose versus pooled controls": "평균 편집량과 대조 방향 전체 비교",
    "Twice the dose versus pooled controls": "평균 편집량의 두 배와 대조 방향 전체 비교",
    "Out-of-fold R² for character count c, wrapping width W and signed remaining distance c − W on 32 held-out documents across four wrapping widths, with gradient cosine inside each six-direction frame.":
        "네 가지 줄바꿈 폭으로 구성한 별도 평가 문서 32개에서 글자 수 c, 줄 폭 W, 부호 있는 남은 거리 c − W를 예측한 교차 검증 R²와 여섯 방향 frame 안에서의 기울기 코사인이다.",
    "Stage and subspace": "단계와 부분공간",
    "R²(c)": "R²(c)",
    "R²(W)": "R²(W)",
    "R²(c − W)": "R²(c − W)",
    "Gradient cosine": "기울기 코사인",
    "L9 full residual (1,024 directions)": "9층 residual stream 전체 (1,024개 방향)",
    "L9 SASA group 930 (6 directions)": "9층 SASA group 930 (6개 방향)",
    "L9 runner-up group 2555 (6 directions)": "9층 차순위 group 2555 (6개 방향)",
    "L12 full residual (1,024 directions)": "12층 residual stream 전체 (1,024개 방향)",
    "L12 SASA group 3731 (6 directions)": "12층 SASA group 3731 (6개 방향)",
    "L12 runner-up group 1754 (6 directions)": "12층 차순위 group 1754 (6개 방향)",
    "Transitions driven by the shared layer-19 attention operators 414 (+1) and 1368 (-1) across calendar cycles, unseen ordered sets and synthetic circular frames in Qwen3.5-0.8B.":
        "Qwen3.5-0.8B에서 19층의 공통 attention 연산자 414 (+1)와 1368 (-1)이 달력 순환군, 사전에 다루지 않은 순서 집합, 합성 원형 frame에서 일으키는 전이 결과다.",
    "Domain and intervention": "영역과 개입 조건",
    "Elements": "원소 수",
    "Step (°)": "한 단계 각도 (°)",
    "Baseline +1": "편집 전 +1 정확도",
    "Steered +1": "개입 후 +1 정확도",
    "Phase shift (°)": "위상 이동 (°)",
    "Logit shift": "logit 마진 변화",
    "Months, 2-operator swap (414 and 1368)": "월 이름, 연산자 2개 교체 (414와 1368)",
    "Weekdays, 2-operator swap (414 and 1368)": "요일 이름, 연산자 2개 교체 (414와 1368)",
    "Seasons, operator 414 clamped (3×)": "계절 이름, 연산자 414 고정 (3×)",
    "Ordinal words, operator 414 clamped (3×)": "서수 단어, 연산자 414 고정 (3×)",
    "Number words, operator 414 clamped (3×)": "기수 단어, 연산자 414 고정 (3×)",
    "Synthetic rings, 414 vs 1368 (2.5×)": "합성 원형 고리, 414 대 1368 (2.5×)",
}


@cache
def figure_labels():
    with (Path(__file__).resolve().parents[1] / "assets/js/ko.json").open(encoding="utf-8") as f:
        return json.load(f)


def label(message, lang, **fields):
    """Translate a label, then insert the same display values in either language."""
    if lang == "ko" and not re.search(r"[가-힣]", message):
        shared = figure_labels()
        if message in LABELS:
            message = LABELS[message]
        elif message in shared:
            message = shared[message]
        elif re.fullmatch(r"(?:count|width):\d+|[\w.-]+/[\w.-]+", message):
            pass  # An experiment identifier or a model repository name.
        else:
            numbers = re.findall(r"\d+", message)
            positions = iter(range(len(numbers)))
            key = re.sub(r"\d+", lambda _: "{%d}" % next(positions), message)
            if key not in shared:
                raise ValueError(f"Missing Korean table or figure label: {message!r}")
            message = shared[key].format(*numbers)
    return message.format(**fields) if fields else message


def display_value(value: str, lang: str) -> str:
    """Translate only number words and separators in display values (never code or prompts)."""
    if lang == "ko":
        if value in ("five", "six"):
            return {"five": "다섯", "six": "여섯"}[value]
        if re.fullmatch(r"\d+-\d+", value):
            return value.replace("-", "~")
        # A point estimate followed by its two confidence bounds.
        number = r"[+-]?\d[\d,]*(?:\.\d+)?%?"
        if re.fullmatch(rf"{number} \[{number}, {number}\]", value):
            return value.replace(", ", "~")
        if re.fullmatch(r"[-+\d.,% ]+(?:(?:to|and) [-+\d.,% ]+)+", value):
            return value.replace(" to ", "~").replace(" and ", ", ")
    return value
