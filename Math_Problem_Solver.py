import streamlit as st
import math
import re
from collections import Counter
from itertools import permutations


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AI Permutation Calculator",
    page_icon="🔢",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ============================================================
# MODERN BACKGROUND / UI DESIGN
# ============================================================

st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(circle at 10% 10%, rgba(99,102,241,.20), transparent 28%),
        radial-gradient(circle at 90% 20%, rgba(14,165,233,.17), transparent 30%),
        radial-gradient(circle at 50% 100%, rgba(168,85,247,.15), transparent 35%),
        linear-gradient(135deg, #0b1020 0%, #111827 48%, #172554 100%);
    color: #f8fafc;
}
.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    background-image:
        linear-gradient(rgba(255,255,255,.025) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255,255,255,.025) 1px, transparent 1px);
    background-size: 34px 34px;
}
.block-container {
    max-width: 900px;
    padding-top: 3rem;
    padding-bottom: 3rem;
}
h1, h2, h3 { color: #f8fafc !important; }
h1 {
    font-size: 2.7rem !important;
    text-align: center;
}
p, li, label, .stCaption { color: #dbeafe !important; }

div[data-testid="stVerticalBlockBorderWrapper"],
div[data-testid="stExpander"] {
    background: rgba(15,23,42,.62);
    border: 1px solid rgba(148,163,184,.18);
    border-radius: 18px;
    backdrop-filter: blur(14px);
}

/* Input fields: dark text on a light field for maximum readability */
div[data-baseweb="input"] {
    background: #f8fafc !important;
    border: 2px solid rgba(129,140,248,.55);
    border-radius: 14px;
}
div[data-baseweb="input"] input {
    color: #111827 !important;
    -webkit-text-fill-color: #111827 !important;
    background: #f8fafc !important;
    caret-color: #111827 !important;
    font-weight: 600 !important;
}
div[data-baseweb="input"] input::placeholder {
    color: #64748b !important;
    -webkit-text-fill-color: #64748b !important;
    opacity: 1 !important;
}
div[data-baseweb="input"] input:focus {
    color: #111827 !important;
    -webkit-text-fill-color: #111827 !important;
}
textarea {
    color: #111827 !important;
    -webkit-text-fill-color: #111827 !important;
    background: #f8fafc !important;
}
textarea::placeholder {
    color: #64748b !important;
    -webkit-text-fill-color: #64748b !important;
}

.stButton > button {
    border: 0;
    border-radius: 14px;
    padding: .75rem 1rem;
    font-weight: 700;
    color: white;
    background: linear-gradient(135deg, #6366f1, #8b5cf6, #0ea5e9);
    box-shadow: 0 8px 24px rgba(99,102,241,.28);
    transition: all .2s ease;
}
.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 30px rgba(99,102,241,.4);
}

div[data-testid="stMetric"] {
    background: rgba(30,41,59,.62);
    border: 1px solid rgba(148,163,184,.16);
    border-radius: 16px;
    padding: 1rem;
}
code {
    background: rgba(99,102,241,.16) !important;
    color: #c4b5fd !important;
    border-radius: 7px;
}
hr { border-color: rgba(148,163,184,.18) !important; }
div[data-testid="stAlert"] {
    border-radius: 14px;
    backdrop-filter: blur(10px);
}
.stCaption {
    text-align: center;
    opacity: .7;
}

/* Sidebar: high-contrast dark panel */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #111827 0%, #172554 100%) !important;
    border-right: 1px solid rgba(148,163,184,.20);
}
section[data-testid="stSidebar"] * {
    color: #f8fafc !important;
}
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] span {
    color: #f8fafc !important;
}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
    color: #f8fafc !important;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label {
    color: #e0f2fe !important;
    font-size: 1rem !important;
    font-weight: 600 !important;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    color: #ffffff !important;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# MATH SOLVER FUNCTIONS
# ============================================================

def nPr(n, r):
    if n < 0 or r < 0 or r > n:
        raise ValueError("Require n >= r >= 0.")
    return math.factorial(n) // math.factorial(n - r)


def nCr(n, r):
    if n < 0 or r < 0 or r > n:
        raise ValueError("Require n >= r >= 0.")
    return math.comb(n, r)


def clean_word(word):
    return re.sub(r"[^A-Za-z]", "", word).upper()


def word_permutation(word):
    word = clean_word(word)
    if not word:
        return 0
    frequency = Counter(word)
    denominator = math.prod(math.factorial(c) for c in frequency.values())
    return math.factorial(len(word)) // denominator


def generate_arrangements(word):
    word = clean_word(word)
    if len(word) > 8:
        return None
    return sorted({"".join(p) for p in permutations(word)})


def show_formula_result(title, formula, steps, answer):
    st.subheader(title)
    st.markdown("### 📐 Formula")
    st.latex(formula)
    st.markdown("### 🧮 Calculation")
    for step in steps:
        st.write(step)
    st.markdown("### 🎯 Final Answer")
    st.success(f"**{answer}**")


def solve_permutation(n, r):
    try:
        answer = nPr(n, r)
    except ValueError as e:
        st.error(str(e))
        return
    show_formula_result(
        "🔢 Permutation",
        r"{}^nP_r=\frac{n!}{(n-r)!}",
        [
            f"n = {n}, r = {r}",
            f"{n}! = {math.factorial(n):,}",
            f"({n}-{r})! = {math.factorial(n-r):,}",
            f"{n}P{r} = {answer:,}"
        ],
        f"{answer:,}"
    )


def solve_combination(n, r):
    try:
        answer = nCr(n, r)
    except ValueError as e:
        st.error(str(e))
        return
    show_formula_result(
        "🧩 Combination",
        r"{}^nC_r=\frac{n!}{r!(n-r)!}",
        [
            f"n = {n}, r = {r}",
            f"{n}! = {math.factorial(n):,}",
            f"{r}! = {math.factorial(r):,}",
            f"({n}-{r})! = {math.factorial(n-r):,}",
            f"{n}C{r} = {answer:,}"
        ],
        f"{answer:,}"
    )


def solve_multiset_permutation(counts):
    counts = [int(x) for x in counts if int(x) >= 0]
    total = sum(counts)
    if total == 0:
        st.error("Enter at least one item count.")
        return
    denominator = math.prod(math.factorial(c) for c in counts)
    answer = math.factorial(total) // denominator
    formula_den = " ".join(
        f"{c}!" for c in counts if c > 1
    ) or "1"
    show_formula_result(
        "🔁 Multiset Permutation",
        rf"\frac{{n!}}{{n_1!n_2!\cdots n_k!}}",
        [
            f"Counts = {counts}",
            f"Total items n = {total}",
            f"Denominator = {formula_den}",
            f"{total}! / ({denominator:,}) = {answer:,}"
        ],
        f"{answer:,} distinct arrangements"
    )


def solve_multiset_combination(n, r):
    if n < 1 or r < 0:
        st.error("Require number of types n >= 1 and selections r >= 0.")
        return
    answer = math.comb(n + r - 1, r)
    show_formula_result(
        "♾️ Multiset Combination",
        r"{}^{n+r-1}C_r=\binom{n+r-1}{r}",
        [
            f"Number of types n = {n}",
            f"Selections r = {r}",
            f"n + r - 1 = {n+r-1}",
            f"{n+r-1}C{r} = {answer:,}"
        ],
        f"{answer:,}"
    )


def solve_gcd(a, b):
    original_a, original_b = a, b
    steps = []
    while b != 0:
        q, rem = divmod(a, b)
        steps.append(f"{a} = {b} × {q} + {rem}")
        a, b = b, rem
    show_formula_result(
        "🔗 Greatest Common Divisor (GCD)",
        r"\gcd(a,b)",
        steps,
        f"gcd({original_a}, {original_b}) = {abs(a):,}"
    )


def solve_congruence(a, b, m):
    if m <= 0:
        st.error("The modulus must be positive.")
        return
    equivalent = (a - b) % m == 0
    st.subheader("≡ Congruence")
    st.markdown("### 📐 Rule")
    st.latex(r"a\equiv b\pmod m\iff m\mid(a-b)")
    st.markdown("### 🧮 Check")
    st.write(f"a - b = {a} - ({b}) = {a-b}")
    st.write(f"(a - b) mod m = ({a-b}) mod {m} = {(a-b)%m}")
    if equivalent:
        st.success(f"**{a} ≡ {b} (mod {m})** is TRUE.")
    else:
        st.error(f"**{a} ≡ {b} (mod {m})** is FALSE.")


def extended_gcd(a, b):
    if b == 0:
        return abs(a), 1 if a >= 0 else -1, 0
    g, x1, y1 = extended_gcd(b, a % b)
    return g, y1, x1 - (a // b) * y1


def solve_linear_congruence(a, b, m):
    if m <= 0:
        st.error("The modulus must be positive.")
        return

    g = math.gcd(a, m)

    st.subheader("📏 Linear Congruence")
    st.markdown("### 📐 Equation")
    st.latex(r"ax\equiv b\pmod m")
    st.write(f"Equation: **{a}x ≡ {b} (mod {m})**")
    st.write(f"gcd(a, m) = gcd({a}, {m}) = **{g}**")

    if b % g != 0:
        st.error(
            f"No solution because gcd(a, m) = {g} does not divide b = {b}."
        )
        return

    a1, b1, m1 = a // g, b // g, m // g
    _, inv, _ = extended_gcd(a1, m1)
    inv %= m1
    x0 = (inv * b1) % m1

    st.markdown("### 🧮 Calculation")
    st.write(f"Reduced equation: **{a1}x ≡ {b1} (mod {m1})**")
    st.write(f"Inverse of {a1} modulo {m1} = **{inv}**")
    st.write(f"x ≡ {inv} × {b1} (mod {m1})")
    st.write(f"x ≡ **{x0} (mod {m1})**")

    solutions = [
        x0 + k * m1 for k in range(g)
    ]
    st.markdown("### 🎯 Final Answer")
    st.success(
        f"**x ≡ {x0} (mod {m1})**"
        + (f"  → solutions mod {m}: {solutions}" if g > 1 else "")
    )


def word_problem_solver(problem):
    """Simple keyword-based word-problem router for the supported topics."""
    p = problem.lower()
    nums = [int(x) for x in re.findall(r"-?\d+", problem)]

    if not nums:
        st.warning("Please include the numbers needed for the problem.")
        return

    if any(k in p for k in ["gcd", "greatest common divisor", "highest common factor"]):
        if len(nums) >= 2:
            solve_gcd(nums[0], nums[1])
            return

    if any(k in p for k in ["linear congruence", "solve ax", "modulo equation"]):
        if len(nums) >= 3:
            solve_linear_congruence(nums[0], nums[1], nums[2])
            return

    if "congruence" in p and len(nums) >= 3:
        solve_congruence(nums[0], nums[1], nums[2])
        return

    if any(k in p for k in ["combination", "choose", "committee", "select"]):
        if len(nums) >= 2:
            solve_combination(nums[0], nums[1])
            return

    if any(k in p for k in ["multiset combination", "repetition allowed", "with repetition"]):
        if len(nums) >= 2:
            solve_multiset_combination(nums[0], nums[1])
            return

    if any(k in p for k in ["multiset permutation", "repeated items", "repeated letters"]):
        if len(nums) >= 1:
            # For a word, use its letter counts; otherwise use counts such as 3,2,1.
            word_match = re.search(r"\b[A-Za-z]{2,}\b", problem)
            if word_match:
                word = clean_word(word_match.group(0))
                solve_multiset_permutation(Counter(word).values())
            else:
                solve_multiset_permutation(nums)
            return

    if any(k in p for k in ["permutation", "arrange", "arrangement", "seat", "position"]):
        if len(nums) >= 2:
            solve_permutation(nums[0], nums[1])
            return

    # Word arrangement fallback
    word_match = re.search(r"\b[A-Za-z]{2,}\b", problem)
    if word_match:
        word = clean_word(word_match.group(0))
        if word.lower() not in {"how", "many", "ways", "letters", "word", "arrange"}:
            st.info("Interpreting this as a word-arrangement problem.")
            word_solution(word)
            return

    st.error("I couldn't identify the math topic. Choose a topic from the sidebar.")


def word_solution(word):
    word = clean_word(word)
    if not word:
        st.error("Enter a valid word.")
        return

    frequency = Counter(word)
    answer = word_permutation(word)

    st.subheader("📝 Word Problem Solver")
    st.write(f"**Word:** `{word}`")
    st.write(f"**Number of letters:** {len(word)}")
    st.write(" | ".join(f"**{k}** = {v}" for k, v in frequency.items()))

    repeated = [c for c in frequency.values() if c > 1]
    if repeated:
        denominator = math.prod(math.factorial(c) for c in repeated)
        st.latex(rf"\frac{{{len(word)}!}}{{{denominator}}} = {answer:,}")
    else:
        st.latex(rf"{len(word)}! = {answer:,}")

    st.success(f"**{answer:,} distinct arrangements**")

    arrangements = generate_arrangements(word)
    if arrangements:
        st.markdown("### 🔄 Possible Arrangements")
        st.write(", ".join(arrangements))
    else:
        st.info("The word has too many arrangements to display individually.")


# ============================================================
# TOPIC UI
# ============================================================

TOPICS = [
    "Permutation",
    "Combination",
    "Multiset Permutation",
    "Multiset Combination",
    "GCD",
    "Congruence",
    "Linear Congruence",
    "Word Problem Solver",
]

st.sidebar.markdown("## 🧮 Math Problem Solver")
st.sidebar.caption("Choose a topic")

topic = st.sidebar.radio(
    "Topics",
    TOPICS,
    label_visibility="collapsed"
)

st.title("🧮 AI Math Problem Solver")
st.markdown(
    f"<div style='text-align:center;color:#bfdbfe;font-size:1.05rem;margin-bottom:1.5rem;'>"
    f"Currently solving: <b>{topic}</b>"
    f"</div>",
    unsafe_allow_html=True
)

st.divider()


# ============================================================
# PERMUTATION
# ============================================================

if topic == "Permutation":
    st.subheader("🔢 Permutation")
    st.caption("Order matters — calculate nPr.")

    c1, c2 = st.columns(2)
    with c1:
        n = st.number_input("n", min_value=0, value=5, step=1)
    with c2:
        r = st.number_input("r", min_value=0, value=3, step=1)

    if st.button("🚀 Calculate Permutation", use_container_width=True):
        solve_permutation(int(n), int(r))


# ============================================================
# COMBINATION
# ============================================================

elif topic == "Combination":
    st.subheader("🧩 Combination")
    st.caption("Order does not matter — calculate nCr.")

    c1, c2 = st.columns(2)
    with c1:
        n = st.number_input("n", min_value=0, value=5, step=1)
    with c2:
        r = st.number_input("r", min_value=0, value=2, step=1)

    if st.button("🚀 Calculate Combination", use_container_width=True):
        solve_combination(int(n), int(r))


# ============================================================
# MULTISET PERMUTATION
# ============================================================

elif topic == "Multiset Permutation":
    st.subheader("🔁 Multiset Permutation")
    st.caption("Use repeated-item counts, e.g. 3, 2, 1 or a word like MISSISSIPPI.")

    counts_text = st.text_input(
        "Item counts",
        value="3,2,1",
        placeholder="Example: 3,2,1"
    )

    if st.button("🚀 Calculate Multiset Permutation", use_container_width=True):
        try:
            counts = [int(x.strip()) for x in counts_text.split(",") if x.strip()]
            solve_multiset_permutation(counts)
        except ValueError:
            st.error("Enter counts separated by commas, e.g. 3,2,1.")


# ============================================================
# MULTISET COMBINATION
# ============================================================

elif topic == "Multiset Combination":
    st.subheader("♾️ Multiset Combination")
    st.caption("Combination with repetition allowed.")

    c1, c2 = st.columns(2)
    with c1:
        n = st.number_input("Number of types (n)", min_value=1, value=4, step=1)
    with c2:
        r = st.number_input("Number selected (r)", min_value=0, value=3, step=1)

    if st.button("🚀 Calculate Multiset Combination", use_container_width=True):
        solve_multiset_combination(int(n), int(r))


# ============================================================
# GCD
# ============================================================

elif topic == "GCD":
    st.subheader("🔗 Greatest Common Divisor")
    st.caption("Find the GCD using the Euclidean algorithm.")

    c1, c2 = st.columns(2)
    with c1:
        a = st.number_input("First number", value=48, step=1)
    with c2:
        b = st.number_input("Second number", value=18, step=1)

    if st.button("🚀 Calculate GCD", use_container_width=True):
        solve_gcd(int(a), int(b))


# ============================================================
# CONGRUENCE
# ============================================================

elif topic == "Congruence":
    st.subheader("≡ Congruence")
    st.caption("Check whether a ≡ b (mod m).")

    c1, c2, c3 = st.columns(3)
    with c1:
        a = st.number_input("a", value=17, step=1)
    with c2:
        b = st.number_input("b", value=5, step=1)
    with c3:
        m = st.number_input("mod m", min_value=1, value=6, step=1)

    if st.button("🚀 Check Congruence", use_container_width=True):
        solve_congruence(int(a), int(b), int(m))


# ============================================================
# LINEAR CONGRUENCE
# ============================================================

elif topic == "Linear Congruence":
    st.subheader("📏 Linear Congruence")
    st.caption("Solve ax ≡ b (mod m).")

    c1, c2, c3 = st.columns(3)
    with c1:
        a = st.number_input("a", value=3, step=1)
    with c2:
        b = st.number_input("b", value=5, step=1)
    with c3:
        m = st.number_input("mod m", min_value=1, value=7, step=1)

    if st.button("🚀 Solve Linear Congruence", use_container_width=True):
        solve_linear_congruence(int(a), int(b), int(m))


# ============================================================
# WORD PROBLEM SOLVER
# ============================================================

else:
    st.subheader("📝 Word Problem Solver")
    st.caption("Type a natural-language math problem and the app will identify a supported topic.")

    problem = st.text_area(
        "Enter your problem",
        placeholder=(
            "Examples:\n"
            "• In how many ways can 6 people be arranged in 3 seats?\n"
            "• How many ways can 5 students be selected from 10?\n"
            "• Find GCD of 84 and 30\n"
            "• Check whether 17 is congruent to 5 modulo 6\n"
            "• Solve 3x ≡ 5 (mod 7)"
        ),
        height=150
    )

    if st.button("🤖 Solve Problem", use_container_width=True):
        if problem.strip():
            word_problem_solver(problem)
        else:
            st.warning("Please enter a problem first.")


st.divider()
st.caption("AI Math Problem Solver | Python + Streamlit")
