import streamlit as st

import ast
import operator
import math

_ALLOWED_BINOPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod}
_ALLOWED_UNARYOPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}

def evaluate_expression(expression):
    expression = str(expression).strip().replace('^', '**')
    if not expression: raise ValueError('Enter a number or arithmetic expression.')
    tree = ast.parse(expression, mode='eval')
    def visit(node):
        if isinstance(node, ast.Expression): return visit(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool): return float(node.value)
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINOPS:
            left, right = visit(node.left), visit(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 100: raise ValueError('Exponent is too large.')
            result = _ALLOWED_BINOPS[type(node.op)](left, right)
            if not math.isfinite(result): raise ValueError('Result must be finite.')
            return result
        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARYOPS: return _ALLOWED_UNARYOPS[type(node.op)](visit(node.operand))
        raise ValueError('Use only numbers, parentheses, +, -, *, /, ^ and %.')
    return visit(tree)

from calculations.formatting import format_number as fmt

def numeric_input(label, value, min_value=None, step=None, format=None, key=None, **kwargs):
    raw = st.text_input(label, value=fmt(value), key=key)
    try:
        result = evaluate_expression(raw)
        if min_value is not None and result < min_value:
            st.error(fr'{label}: value must be at least {fmt(min_value)}.')
            st.stop()
        return result
    except (ValueError, SyntaxError, ZeroDivisionError, OverflowError) as exc:
        st.error(fr'{label}: {exc}')
        st.stop()

def integer_input(label, value, min_value=1, max_value=20, key=None):
    result = numeric_input(label, value=value, min_value=min_value, key=key)
    if not float(result).is_integer():
        st.error(fr"{label}: enter a whole number.")
        st.stop()
    if result > max_value:
        st.error(fr"{label}: maximum allowed value is {fmt(max_value)}.")
        st.stop()
    return int(result)
import pandas as pd

def display_table(data, **kwargs):
    """Render tables with compact numbers while keeping underlying values unchanged."""
    frame = data if isinstance(data, pd.DataFrame) else pd.DataFrame(data)
    st.dataframe(frame.style.format(fmt, na_rep=''), **kwargs)
from calculations.problem1 import silver_meal, cascade_two_stage
from calculations.problem2 import solve_serial_reorder_points
from calculations.problem3 import solve_arborescent
from calculations.problem4 import solve_po2

st.set_page_config(page_title="Assignment 5", layout="wide")

st.markdown("""
<style>
html, body, [class*="css"], [data-testid="stMarkdownContainer"] { font-family: "Segoe UI", Arial, sans-serif; }
[data-testid="stSidebar"] > div:first-child { padding-top: 1rem; }
[data-testid="stSidebar"] [data-testid="stRadio"] > label { display: none; }
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] { gap: 0.35rem; }
[data-testid="stSidebar"] [role="radio"] { padding: 0.45rem 0.55rem; border-radius: 0.55rem; }
[data-testid="stTabs"] [role="tab"] { font-weight: 600; padding-top: 0.8rem; padding-bottom: 0.8rem; }
[data-testid="stTabs"] [aria-selected="true"] { border-bottom-width: 3px; }
[data-testid="stMetric"] { background: var(--secondary-background-color); border: 1px solid rgba(128,128,128,.18); padding: .8rem 1rem; border-radius: .7rem; }
[data-testid="stForm"] { border: 1px solid rgba(128,128,128,.18); border-radius: .7rem; padding: 1rem; }
[data-testid="stExpander"] { border: 1px solid rgba(128,128,128,.16); border-radius: .6rem; }
.stButton > button[kind="primary"] { min-height: 2.8rem; font-weight: 650; }
.study-intro { padding: .9rem 1rem; border-left: 3px solid var(--primary-color); background: var(--secondary-background-color); border-radius: .35rem; margin: .5rem 0 1.2rem; }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    problem = st.radio("Choose a problem", ["Problem 1  -  Time-varying demand", "Problem 2  -  Probabilistic serial system",
                        "Problem 3  -  Arborescent system", "Problem 4  -  PO2 policy"], label_visibility="collapsed")

def demand_editor(defaults, label):
    st.subheader(label)
    mode = st.radio("Input method", ["Manual", "Upload Excel"], horizontal=True, key=label+"_mode")
    st.caption("Enter a number or arithmetic expression, e.g. 5^2 or (100+50)/3.")
    if mode == "Upload Excel":
        up = st.file_uploader("Upload .xlsx or .csv with a numeric column named demand (or first numeric column)",
                              type=["xlsx", "csv"], key=label+"_upload")
        if up is not None:
            try:
                df = pd.read_csv(up) if up.name.endswith(".csv") else pd.read_excel(up)
                candidates = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
                col = "demand" if "demand" in df.columns else (candidates[0] if candidates else None)
                if col is None: st.error("No numeric demand column found."); return defaults
                vals = df[col].dropna().astype(float).tolist()
                display_table(pd.DataFrame({"Period": range(1,len(vals)+1), "Demand": vals}), use_container_width=True)
                return vals
            except Exception as e:
                st.error(fr"Could not read file: {e}")
    period_count = int(st.number_input(
        "Number of periods", min_value=1, max_value=60,
        value=len(defaults), step=1, key=label + "_period_count"
    ))
    period_col, data_col = st.columns([1, 5], gap="small")
    vals = []
    with period_col:
        st.markdown("**Period**")
        for i in range(period_count):
            st.markdown(f"{i + 1}")
    with data_col:
        st.markdown("**Demand**")
        for i in range(period_count):
            default = float(defaults[i]) if i < len(defaults) else 0.0
            vals.append(numeric_input(
                f"Demand  -  period {i + 1}", min_value=0.0, value=default,
                step=1.0, key=f"{label}_{i}"
            ))
    return vals

if problem.startswith("Problem 1"):
    input_tab, solution_tab = st.tabs(["Input", "Solution"])
    with input_tab:
        st.header("Problem 1  -  Time-varying demand")
        st.write("Sequential, unmodified Silver-Meal lot sizing: solve the finishing stage first, then use its replenishments as the primary-stage requirements.")
        d = demand_editor([10,62,12,130,154,122,88,52], "Monthly demand")
        c1,c2,c3,c4 = st.columns(4)
        with c1:
            st.latex(r"A_R")
            A_R=numeric_input("Finishing setup cost ($)", value=30.0, min_value=0.0)
        with c2:
            st.latex(r"v_R")
            v_R=numeric_input("Finishing unit value ($/box)", value=20.0, min_value=0.0)
        with c3:
            st.latex(r"A_W")
            A_W=numeric_input("Primary setup cost ($)", value=24.0, min_value=0.0)
        with c4:
            st.latex(r"v_W")
            v_W=numeric_input("Primary unit value ($/box)", value=15.0, min_value=0.0)
        st.latex(r"r")
        r=numeric_input("Carrying charge (per month)", value=0.02, min_value=0.0, format="%.4fr")
        st.caption("Parameters follow the matching two-stage example in the course textbook, Problem 11.4.")
        st.latex(r"A_R=30,\quad v_R=20,\quad A_W=24,\quad v_W=15,\quad r=0.02")
        st.caption("The finishing-stage Silver-Meal run uses the full unit value; the primary stage uses its own unit value.")
        if st.button("Calculate Problem 1", type="primary"):
            st.session_state["_hw5_result_p1"] = cascade_two_stage(d,A_R,v_R,A_W,v_W,r)
            st.session_state["_hw5_signature_p1"] = (d, A_R, v_R, A_W, v_W, r)

    with solution_tab:
        if "_hw5_result_p1" not in st.session_state:
            st.info("No solution yet. Complete the inputs and select **Calculate** in the Input tab.")
        elif st.session_state.get("_hw5_signature_p1") != (d, A_R, v_R, A_W, v_W, r):
            st.warning("The inputs have changed since this solution was calculated. Return to Input and calculate again to refresh the result.")
        else:
            result = st.session_state["_hw5_result_p1"]
            st.header("Solution")
            st.markdown("### Step 1  -  Finishing stage: Silver-Meal")
            st.caption("Assignment Silver-Meal: compare (setup + unit acquisition cost + carrying cost) / periods; stop at the first increase and retain the preceding eligible horizon. Apply the specific zero-demand jump in the §5.6.1 footnote.")
            st.latex(r"h_R=rv_R")
            st.latex(r"TRCUT_t(m)=\frac{A_R+v_R\sum_{j=0}^{m-1}d_{t+j}+h_R\sum_{j=1}^{m-1}j d_{t+j}}{m},\quad Q_t=\sum_{j=0}^{m-1}d_{t+j}")
            for step, order in zip(result["retailer"]["decision_steps"], result["retailer"]["schedule"]):
                st.markdown(fr"#### Start period {step['Start period']}")
                candidate_rows = []
                for c in step["Candidates"]:
                    candidate_rows.append({"Periods m": c["Periods"], "Purchase cost (included in average)": c["Purchase cost"], "Holding cost": c["Holding cost"],
                                           "Average total cost per period": c["Average total cost"],
                                           "Decision": "SELECT" if c["Selected"] else "Continue"})
                display_table(pd.DataFrame(candidate_rows), use_container_width=True, hide_index=True)
                t0=step["Start period"]-1
                for c in step["Candidates"]:
                    m=c["Periods"]
                    terms=[fr"{j}\times {d[t0+j]:g}\times {r*v_R:g}" for j in range(1,m)]
                    hold_expr="+".join(terms) if terms else "0"
                    st.latex(r"H_t("+str(m)+r")="+hold_expr+"="+fr"{fmt(c['Holding cost'])}")
                    st.latex(r"TRCUT_t("+str(m)+r")=\frac{"+fr"{A_R:g}+{fmt(c['Holding cost'])}"+r"}{"+str(m)+r"}="+fr"{fmt(c['Average total cost'])}")
                st.latex(r"Q_t=" + "+".join(fr"{x:g}" for x in d[step["Start period"]-1:step["Start period"]-1+order["Periods covered"]]) + fr"={order['Order quantity']:g}")
                st.latex(r"TRCUT_t(" + str(order["Periods covered"]) + r")=\frac{" + fr"{A_R:g}+{fmt(order['Holding cost'])}" + r"}{" + str(order["Periods covered"]) + r"}=" + fr"{fmt(order['Average total cost/period'])}")
            st.markdown("### Step 2  -  Primary stage requirements")
            req = result["primary_requirements"]
            st.write("The finishing-stage replenishment quantities become primary-stage requirements in the same calendar month. Months with no finishing replenishment remain zero; do not compress the timeline.")
            st.latex(r"d^W=(" + ", ".join(fr"{fmt(x)}" for x in req) + r")")
            st.markdown("### Step 3  -  Primary stage: Silver-Meal")
            st.caption("Apply the textbook Silver-Meal rule at the primary stage too. When D(j−1)>0, D(j)>0, D(j+1)=0, D(j+2)>0, skip candidate T=j and compare T=j−1 with T=j+1; otherwise stop at the first increase.")
            st.latex(r"h_W=rv_W")
            st.latex(r"TRCUT^W_t(m)=\frac{A_W+h_W\sum_{j=1}^{m-1}j d^W_{t+j}}{m},\quad Q^W_t=\sum_{j=0}^{m-1}d^W_{t+j}")
            for step, order in zip(result["warehouse"]["decision_steps"], result["warehouse"]["schedule"]):
                st.markdown(fr"#### Start requirement period {step['Start period']}")
                candidate_rows = [{"Periods m": c["Periods"], "Purchase cost (included in average)": c["Purchase cost"], "Holding cost": c["Holding cost"],
                                   "Average total cost per period": c["Average total cost"],
                                   "Decision": "SELECT" if c["Selected"] else "Continue"}
                                  for c in step["Candidates"]]
                display_table(pd.DataFrame(candidate_rows), use_container_width=True, hide_index=True)
                t=step["Start period"]-1
                for c in step["Candidates"]:
                    m=c["Periods"]
                    terms=[fr"{j}\times {req[t+j]:g}\times {r*v_W:g}" for j in range(1,m)]
                    hold_expr="+".join(terms) if terms else "0"
                    st.latex(r"H^W_t("+str(m)+r")="+hold_expr+"="+fr"{fmt(c['Holding cost'])}")
                    st.latex(r"TRCUT^W_t("+str(m)+r")=\frac{"+fr"{A_W:g}+{fmt(c['Holding cost'])}"+r"}{"+str(m)+r"}="+fr"{fmt(c['Average total cost'])}")
                st.latex(r"Q^W_t=" + "+".join(fr"{x:g}" for x in req[t:t+order["Periods covered"]]) + fr"={order['Order quantity']:g}")
                st.latex(r"TRCUT^W_t(" + str(order["Periods covered"]) + r")=\frac{" + fr"{A_W:g}+{fmt(order['Holding cost'])}" + r"}{" + str(order["Periods covered"]) + r"}=" + fr"{fmt(order['Average total cost/period'])}")
            st.markdown("### Step 4  -  Total cost")
            st.latex(r"C_{total}=v_W\sum d+(v_R-v_W)\sum d+C_{setup}+C_{holding}")
            st.write(fr"Finishing value added: purchase = {fmt(result['retailer']['purchase'])}, setup = {fmt(result['retailer']['setup'])}, holding = {fmt(result['retailer']['holding'])}.")
            st.write(fr"Primary: purchase = {fmt(result['warehouse']['purchase'])}, setup = {fmt(result['warehouse']['setup'])}, holding = {fmt(result['warehouse']['holding'])}.")
            st.latex(r"C_{total}=" + fr"{fmt(result['total_cost'])}")
            st.subheader("Finishing stage")
            display_table(pd.DataFrame(result["retailer"]["schedule"]), use_container_width=True)
            st.subheader("Primary stage")
            display_table(pd.DataFrame(result["warehouse"]["schedule"]), use_container_width=True)
            st.subheader("Cost breakdown")
            display_table(pd.DataFrame(result["costs"]), use_container_width=True)
            st.metric("Total system cost ($)", fr'{fmt(result["total_cost"])}')
            st.markdown("**Silver-Meal average relevant cost for a candidate cycle of n periods**")
            st.caption("Purchase cost is reported in the total-cost breakdown, not used to select the Silver-Meal horizon.")
            st.latex(r"TRCUT(n)=\frac{A+h\sum_{t=1}^{n}(t-1)d_t}{n},\qquad h=rv")

elif problem.startswith("Problem 2"):
    input_tab, solution_tab = st.tabs(["Input", "Solution"])
    with input_tab:
        st.header("Problem 2  -  Probabilistic demand (two-stage serial system)")
        st.write("The lecture's serial-system framework uses a retailer reorder point and a warehouse echelon reorder point.")
        a,b,c=st.columns(3)
        with a:
            st.latex(r"\mu")
            mu=numeric_input("Mean daily demand (L/day)", value=450.0, min_value=0.01)
        with b:
            st.latex(r"\sigma")
            sigma=numeric_input("Daily standard deviation (L/day)", value=125.0, min_value=0.0)
        with c:
            st.latex(r"L_R")
            L_R=numeric_input("Retailer lead time (days)", value=2.0, min_value=0.0)
        d,e,f=st.columns(3)
        with d:
            st.latex(r"L_W")
            L_W=numeric_input("Warehouse lead time (days)", value=12.0, min_value=0.0)
        with e:
            st.latex(r"v_W")
            vW=numeric_input("Warehouse unit value ($/L)", value=0.15, min_value=0.0)
        with f:
            st.latex(r"v_R-v_W")
            add=numeric_input("Value added at retailer ($/L)", value=0.04, min_value=0.0)
        g,h=st.columns(2)
        with g:
            st.latex(r"r")
            r=numeric_input("Carrying charge (per year)", value=0.26, min_value=0.0)
        with h:
            st.latex(r"c_p")
            shortage_cost=numeric_input("Propane cost ($/L)", value=0.28, min_value=0.0001)
        st.latex(r"Q_R")
        Q=numeric_input("Retailer order quantity (L)", value=3000.0, min_value=0.01)
        vR=vW+add
        B2=(shortage_cost-vR)/vR
        st.caption("B2 is the incremental propane premium per unit short, expressed as a fraction of the retailer unit value.")
        if st.button("Calculate Problem 2", type="primary"):
            if B2 <= 0:
                st.error("The shortage charge must be positive.")
            else:
                st.session_state["_hw5_result_p2"] = solve_serial_reorder_points(mu,sigma,L_R,L_W,vW,vR,r,B2,Q)
                st.session_state["_hw5_signature_p2"] = (mu, sigma, L_R, L_W, vW, add, r, shortage_cost, Q)

    with solution_tab:
        if "_hw5_result_p2" not in st.session_state:
            st.info("No solution yet. Complete the inputs and select **Calculate** in the Input tab.")
        elif st.session_state.get("_hw5_signature_p2") != (mu, sigma, L_R, L_W, vW, add, r, shortage_cost, Q):
            st.warning("The inputs have changed since this solution was calculated. Return to Input and calculate again to refresh the result.")
        else:
            out = st.session_state["_hw5_result_p2"]
            st.latex(r"s_R")
            st.metric("Retailer reorder point (L)", fr'{fmt(out["s_R"])}')
            st.latex(r"s_W")
            st.metric("Warehouse echelon reorder point (L)", fr'{fmt(out["s_W"])}')
            D=mu*365.0
            vR=vW+add
            st.header("Solution")
            st.markdown("### Step 1  -  Convert daily demand to annual demand")
            st.latex(r"D=365\mu=365\times "+fr"{mu:g}={fmt(D)}\;\text{{ L/year}}")
            st.markdown("### Step 2  -  Retailer safety factor")
            st.latex(r"B_2=\frac{c_p-v_R}{v_R}="+fr"\frac{{{shortage_cost:g}-{vR:g}}}{{{vR:g}}}={fmt(B2)}")
            st.latex(r"p_R=\frac{Q_R(v_R-v_W)r}{B_2v_RD}")
            st.latex(r"p_R=\frac{"+fr"{Q:g}({vR:g}-{vW:g})({r:g})"+r"}{"+fr"({B2:g})({vR:g})({fmt(D)})"+r"}="+fr"{fmt(out['p_R'])}")
            st.latex(r"P(Z\ge k_R)=1-\Phi(k_R)=p_R")
            st.latex(r"k_R=\Phi^{-1}(1-p_R)="+fr"{fmt(out['k_R'])}")
            st.markdown("### Step 3  -  Retailer reorder point")
            st.latex(r"\widehat{x}_{L_R}=\mu L_R="+fr"{mu:g}\times {L_R:g}={fmt(mu*L_R)}")
            st.latex(r"\sigma_{L_R}=\sigma\sqrt{L_R}="+fr"{sigma:g}\sqrt{{{L_R:g}}}={fmt(sigma*(L_R**0.5))}")
            st.latex(r"s_R=\widehat{x}_{L_R}+k_R\sigma_{L_R}="+fr"{fmt(mu*L_R)}+{fmt(out['k_R'])}({fmt(sigma*(L_R**0.5))})={fmt(out['s_R'])}\;\text{{ L}}")
            st.markdown("### Step 4  -  Warehouse safety factor")
            st.caption("The tanker-to-truck batch ratio is 15,000 / 3,000 = 5.")
            st.latex(r"n=\frac{15000}{3000}=5")
            st.latex(r"p_W=\frac{Q_R[v_R+(n-1)v_W]r}{B_2v_RD}")
            st.latex(r"p_W=\frac{"+fr"{Q:g}[{vR:g}+(5-1)({vW:g})]({r:g})"+r"}{"+fr"({B2:g})({vR:g})({fmt(D)})"+r"}="+fr"{fmt(out['p_W'])}")
            st.latex(r"k_W=\Phi^{-1}(1-p_W)="+fr"{fmt(out['k_W'])}")
            st.markdown("### Step 5  -  Warehouse echelon reorder point")
            meanW=mu*(L_W+L_R)
            sdW=sigma*((L_W+L_R)**0.5)
            st.latex(r"\widehat{x}_{L_W+L_R}=\mu(L_W+L_R)="+fr"{mu:g}({L_W:g}+{L_R:g})={fmt(meanW)}")
            st.latex(r"\sigma_{L_W+L_R}=\sigma\sqrt{{L_W+L_R}}="+fr"{sigma:g}\sqrt{{{L_W+L_R:g}}}={fmt(sdW)}")
            st.latex(r"s_W=\widehat{x}_{L_W+L_R}+k_W\sigma_{L_W+L_R}="+fr"{fmt(meanW)}+{fmt(out['k_W'])}({fmt(sdW)})={fmt(out['s_W'])}\;\text{{ L}}")

elif problem.startswith("Problem 3"):
    input_tab, solution_tab = st.tabs(["Input", "Solution"])
    with input_tab:
        st.header("Problem 3  -  Arborescent system")
        st.write("Warehouse is a break-bulk facility; periodic review and normally distributed retailer demand are assumed.")
        a,b,c=st.columns(3)
        with a:
            st.latex(r"R")
            R=integer_input("Review period (weeks)", value=2, min_value=1, max_value=52, key="p3_R")
        with b:
            st.latex(r"J")
            J=integer_input("Number of retailers", value=5, min_value=1, max_value=12, key="p3_J")
        with c:
            st.latex(r"B_3")
            B3=numeric_input("Retail shortage cost (per year)", value=0.35, min_value=0.0001)
        d,e,f=st.columns(3)
        with d:
            st.latex(r"r")
            r=numeric_input("Carrying charge (per year)", value=0.24, min_value=0.0, key="p3r")
        with e:
            st.latex(r"L_{RE}")
            LRE=numeric_input("Warehouse-to-retailer lead time (weeks)", value=2.5, min_value=0.0)
        with f:
            st.latex(r"L_W")
            LW=numeric_input("Lead time to warehouse (weeks)", value=2.0, min_value=0.0)
        g,h=st.columns(2)
        with g:
            st.latex(r"\mu_j")
            mu_j=numeric_input("Weekly demand per retailer (units)", value=45.0, min_value=0.0)
        with h:
            st.latex(r"\sigma_j")
            sd_j=numeric_input("Weekly demand SD per retailer (units)", value=12.0, min_value=0.0)
        st.caption("The slide assumes independent retailer demands. Therefore the system variance is derived as the sum of retailer variances.")
        sigma=sd_j*J
        sigma_bar=sd_j*J**0.5
        ips=[]
        st.subheader("Retailer inventory positions")
        cols=st.columns(J)
        for j in range(J):
            with cols[j]:
                st.latex(fr"IP_{{{j+1}}}")
                ips.append(numeric_input("Inventory position", value=160.0 if j<3 else 200.0, min_value=0.0, key=fr"ip{j}"))
        if st.button("Calculate Problem 3", type="primary"):
            st.session_state["_hw5_result_p3"] = solve_arborescent(R,J,B3,r,LRE,LW,mu_j*J,sigma,sigma_bar,ips,sd_j)
            st.session_state["_hw5_signature_p3"] = (R, J, B3, r, LRE, LW, mu_j, sd_j, tuple(ips))

    with solution_tab:
        if "_hw5_result_p3" not in st.session_state:
            st.info("No solution yet. Complete the inputs and select **Calculate** in the Input tab.")
        elif st.session_state.get("_hw5_signature_p3") != (R, J, B3, r, LRE, LW, mu_j, sd_j, tuple(ips)):
            st.warning("The inputs have changed since this solution was calculated. Return to Input and calculate again to refresh the result.")
        else:
            out = st.session_state["_hw5_result_p3"]
            st.metric("Warehouse order-up-to level S (units)", fr'{fmt(out["S"])}')
            st.header("Solution")
            xhat=mu_j*J
            sigma=sd_j*J
            sigma_tilde_sq=J*(sd_j**2)
            st.markdown("### Step 1  -  Aggregate retailer demand")
            st.latex(r"\widehat{x}=\sum_{j=1}^{J}\widehat{x}_j="+fr"{J}\times {mu_j:g}={xhat:g}")
            st.latex(r"\sigma=\sum_{j=1}^{J}\sigma_j="+fr"{J}\times {sd_j:g}={fmt(sigma)}")
            st.latex(r"\widetilde{\sigma}^{2}=\sum_{j=1}^{J}\sigma_j^2="+fr"{J}\times ({sd_j:g})^2={fmt(sigma_tilde_sq)}")
            st.markdown("### Step 2  -  Calculate target service term")
            st.latex(r"q=\frac{B_3}{B_3+r}="+fr"\frac{{{B3:g}}}{{{B3:g}+{r:g}}}={fmt(out['target'])}")
            st.markdown("### Step 3  -  Solve the exact slide decision rule")
            st.latex(r"\frac{1}{R}\sum_{i=0}^{R-1}\left[1-p_{u\ge}(k_i)\right]=\frac{B_3}{B_3+r}")
            st.latex(r"k_i=\frac{S-(L_W+L_{RE}+1+i)\widehat{x}}{\sqrt{(L_{RE}+1+i)\sigma^2+L_W\widetilde{\sigma}^{2}}}")
            display_table(pd.DataFrame(out["decision_terms"]),use_container_width=True,hide_index=True)
            for term in out["decision_terms"]:
                st.latex(r"k_{"+str(term["i"])+r"}=\frac{"+fr"{fmt(out['S'])}-({LW:g}+{LRE:g}+1+{term['i']})({xhat:g})"+r"}{\sqrt{("+fr"{LRE:g}+1+{term['i']})({sigma:g})^2+{LW:g}({sigma_tilde_sq:g})"+r"}}="+fr"{fmt(term['k'])}")
                st.latex(r"\Phi(k_{"+str(term["i"])+r"})="+fr"{fmt(term['service'])}")
            st.latex(r"S="+fr"{fmt(out['S'])}\;\text{{ units (exact rule)}}")
            st.markdown("### Step 4  -  Compare the lecture approximation")
            st.latex(r"S_{approx}=(L_W+L_{RE}+R)\widehat{x}+\Phi^{-1}(q)\sqrt{(L_{RE}+R)\sigma^2+L_W\widetilde{\sigma}^{2}}")
            st.latex(r"S_{approx}="+fr"{fmt(out['S_approx'])}\;\text{{ units}}")
            st.markdown("### Step 5  -  Calculate stock available for allocation")
            st.latex(r"Z_{total}=S="+fr"{fmt(out['S'])}")
            st.markdown("### Step 6  -  Equalize retailer stockout probability")
            st.latex(r"\frac{IP_j+Z_j-(L_{RE}+R)\widehat{x}_j}{\sqrt{L_{RE}+R}\,\sigma_j}=c")
            st.latex(r"Z_j=\max\left(0,c\sqrt{L_{RE}+R}\,\sigma_j+(L_{RE}+R)\widehat{x}_j-IP_j\right)")
            for j, ip in enumerate(ips):
                allocation=out["allocation"][j]["Allocation Z"]
                st.latex(r"Z_"+str(j+1)+r"=\max(0,"+fr"{fmt(out['allocation_index'])}\sqrt{{{LRE+R:g}}}({sd_j:g})+({LRE+R:g})({mu_j:g})-({ip:g})"+r")="+fr"{fmt(allocation)}")
            st.subheader("Allocation")
            display_table(pd.DataFrame(out["allocation"]), use_container_width=True)
            st.write("Equalized allocation index:")
            st.latex(r"\frac{IP_j+Z_j-(L_{RE}+R)\hat x_j}{\sqrt{L_{RE}+R}\,\sigma_j}=c")

else:
    input_tab, solution_tab = st.tabs(["Input", "Solution"])
    with input_tab:
        st.header("Problem 4  -  Power-of-Two (PO2) policy")
        st.write("")
        st.latex(r"T_{L2}")
        base=numeric_input("Base planning period (weeks)", value=2.0, min_value=0.01)
        st.latex(r"N_y")
        year=numeric_input("Weeks per year", value=52.0, min_value=1.0)
        st.subheader("Retail stores")
        rows=[]
        defaults=[(200,150,45,.20),(300,150,45,.20),(200,150,45,.20),(400,250,45,.20),(500,300,45,.20)]
        cols=st.columns(5)
        for i,(D,A,Dv,rate) in enumerate(defaults):
            with cols[i]:
                st.markdown(fr"**Store {i+1}**")
                st.latex(fr"D_{{{i+1}}}")
                Di=numeric_input("Annual demand",value=float(D),min_value=0.0,key=fr"d{i}")
                st.latex(fr"A_{{{i+1}}}")
                Ai=numeric_input("Order cost ($)",value=float(A),min_value=0.0,key=fr"a{i}")
                st.latex(fr"D_{{v,{i+1}}}")
                Dvi=numeric_input("Unit value ($/unit)",value=float(Dv),min_value=0.0,key=fr"dv{i}")
                st.latex(fr"r_{{{i+1}}}")
                ri=numeric_input("Holding rate (per year)",value=float(rate),min_value=0.0,key=fr"r{i}")
                rows.append({"name":fr"Store {i+1}","D":Di,"A":Ai,"Dv":Dvi,"rate":ri})
        st.subheader("Central warehouse")
        x,y,z=st.columns(3)
        with x:
            st.latex(r"A_W")
            Aw=numeric_input("Warehouse order cost ($)",value=600.0,min_value=0.0)
        with y:
            st.latex(r"D_{v,W}")
            Dvw=numeric_input("Warehouse unit value ($/unit)",value=35.0,min_value=0.0)
        with z:
            st.latex(r"r_W")
            rw=numeric_input("Warehouse holding rate (per year)",value=.10,min_value=0.0)
        if st.button("Calculate Problem 4", type="primary"):
            st.session_state["_hw5_signature_p4"] = (base, year, tuple((row["D"], row["A"], row["Dv"], row["rate"]) for row in rows), Aw, Dvw, rw)
            hW=rw*Dvw
            nodes=[dict(row, holding_cost=row["rate"]*row["Dv"]-hW, purchase_value=row["Dv"]-Dvw) for row in rows]
            nodes.append({"name":"Central warehouse","D":sum(x["D"] for x in rows),"A":Aw,"Dv":Dvw,"rate":rw,"holding_cost":hW,"purchase_value":Dvw})
            st.session_state["_hw5_result_p4"] = solve_po2(nodes,base,year)

    with solution_tab:
        if "_hw5_result_p4" not in st.session_state:
            st.info("No solution yet. Complete the inputs and select **Calculate** in the Input tab.")
        elif st.session_state.get("_hw5_signature_p4") != (base, year, tuple((row["D"], row["A"], row["Dv"], row["rate"]) for row in rows[:5]), Aw, Dvw, rw):
            st.warning("The inputs have changed since this solution was calculated. Return to Input and calculate again to refresh the result.")
        else:
            out_result = st.session_state["_hw5_result_p4"]
            st.header("Solution")
            for row in out_result:
                st.markdown(fr"### {row['Node']}")
                if row["Node"] == "Central warehouse":
                    st.latex(r"h_W=r_WD_{v,W}="+fr"{row['Holding rate']:g}\times {row['Unit value Dv ($)']:g}={fmt(row['Holding cost h ($/unit/year)'])}")
                else:
                    st.latex(r"h_i'=r_iD_{v,i}-h_W="+fr"{row['Holding rate']:g}\times {row['Unit value Dv ($)']:g}-{fmt(rw*Dvw)}={fmt(row['Holding cost h ($/unit/year)'])}")
                st.latex(r"g_i=\frac{h_i^{e}D_i}{2}="+fr"\frac{{{fmt(row['Holding cost h ($/unit/year)'])}\times {row['Annual demand']:g}}}{{2}}={fmt(row['g = hD/2'])}")
                st.latex(r"T_i^*=\sqrt{\frac{2A_i}{h_i^{e}D_i}}\times "+fr"{year:g}=\sqrt{{\frac{{2({row['Order cost ($)']:g})}}{{({fmt(row['Holding cost h ($/unit/year)'])})({row['Annual demand']:g})}}}}\times {year:g}={fmt(row['EOQ interval T* (weeks)'])}\;\text{{ weeks}}")
                display_table(pd.DataFrame(row["PO2 candidates"]),use_container_width=True,hide_index=True)
                st.latex(r"T_i=T_L2^{k_i}="+fr"{base:g}\times 2^{{{row['PO2 exponent k']}}}={fmt(row['Selected PO2 interval (weeks)'])}\;\text{{ weeks}}")
                st.write(fr"Selected interval = {fmt(row['Selected PO2 interval (weeks)'])} weeks; order quantity = {fmt(row['Order quantity (units)'])} units.")
                st.latex(r"C_i=\frac{A_i}{T_i/"+fr"{year:g}"+r"}+\frac{h_i^{e}D_i}{2}\frac{T_i}{"+fr"{year:g}"+r"}+v_i'D_i")
                st.latex(r"C_{order}=\frac{A_i}{T_i/"+fr"{year:g}"+r"}="+fr"\frac{{{row['Order cost ($)']:g}}}{{{row['Selected PO2 interval (weeks)']:g}/{year:g}}}={fmt(row['Ordering cost ($/year)'])}")
                st.latex(r"C_{holding}=\frac{h_i^{e}D_i}{2}\frac{T_i}{"+fr"{year:g}"+r"}="+fr"\frac{{{fmt(row['Holding cost h ($/unit/year)'])}\times {row['Annual demand']:g}}}{{2}}\times\frac{{{row['Selected PO2 interval (weeks)']:g}}}{{{year:g}}}={fmt(row['Cycle-stock holding ($/year)'])}")
                st.latex(r"C_{purchase}=v_i'D_i="+fr"{row['Purchase unit value ($)']:g}\times {row['Annual demand']:g}={fmt(row['Purchase cost ($/year)'])}")
                st.latex(r"C_{total}="+fr"{fmt(row['Ordering cost ($/year)'])}+{fmt(row['Cycle-stock holding ($/year)'])}+{fmt(row['Purchase cost ($/year)'])}={fmt(row['Total annual cost ($/year)'])}")
            system_cost=sum(item["Total annual cost ($/year)"] for item in out_result)
            st.metric("Total annual system cost ($/year)", fmt(system_cost))
            warehouse_interval=next(item["Selected PO2 interval (weeks)"] for item in out_result if item["Node"]=="Central warehouse")
            store_intervals=[item["Selected PO2 interval (weeks)"] for item in out_result if item["Node"]!="Central warehouse"]
            nested=True
            for interval in store_intervals:
                ratio=warehouse_interval/interval
                multiple=round(ratio)
                if not math.isclose(ratio,multiple,rel_tol=0,abs_tol=1e-9) or multiple<1 or (multiple & (multiple-1))!=0:
                    nested=False
                    break
            if nested:
                st.caption("The selected warehouse interval is a power-of-two multiple of every store interval.")
            else:
                st.warning("The selected node intervals do not satisfy the nested PO2 relation; a coordinated candidate check is required.")



