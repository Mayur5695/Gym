import streamlit as st
import pandas as pd
import json
import os
from datetime import date, datetime
import plotly.express as px
import plotly.graph_objects as go

# ── PAGE CONFIG ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Gokul Snacks Tracker",
    page_icon="🟠",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── DATA FILE ────────────────────────────────────────────────────────────────
DATA_FILE = "gokul_data.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"expenses": [], "fixed": []}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2, default=str)

if "data" not in st.session_state:
    st.session_state.data = load_data()

data = st.session_state.data

# ── CONSTANTS ────────────────────────────────────────────────────────────────
CAT_LABEL = {
    "warehouse": "🏭 Warehouse Deposit",
    "rent":      "🏠 Rent",
    "vehicle":   "🚗 Vehicle / Petrol",
    "banner":    "🪧 Banner / Marketing",
    "advance":   "💼 Dealership Advance",
    "inventory": "📦 Inventory / Material",
    "transport": "🚚 Transport / Delivery",
    "misc":      "📌 Miscellaneous",
}
CAT_COLOR = {
    "warehouse": "#4A9FFF", "rent": "#4A9FFF",
    "vehicle": "#FFB700",   "banner": "#FFB700",
    "advance": "#FF8C35",
    "inventory": "#3DBC6E", "transport": "#3DBC6E",
    "misc": "#A07050",
}
PARTNERS = ["Mayur", "Suhail", "Rahul", "Common"]

def fmt(n):
    return f"₹{int(n):,}"

# ── CUSTOM CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Baloo+2:wght@400;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Baloo 2', sans-serif !important;
}

/* Dark background */
.stApp { background: #100800; }
.main .block-container { padding-top: 0 !important; max-width: 800px; }

/* Hide default header */
header[data-testid="stHeader"] { display: none; }

/* Custom header */
.gs-header {
    background: linear-gradient(135deg, #E85A00, #B83A00);
    padding: 14px 20px;
    border-radius: 0 0 16px 16px;
    display: flex; align-items: center; justify-content: space-between;
    margin-bottom: 16px;
    box-shadow: 0 4px 20px rgba(232,90,0,0.35);
}
.gs-logo { display: flex; align-items: center; gap: 12px; }
.gs-icon {
    width: 46px; height: 46px; background: #FFB700;
    border-radius: 12px; display: flex; align-items: center;
    justify-content: center; font-weight: 900; font-size: 18px; color: #100800;
}
.gs-title { font-size: 20px; font-weight: 800; color: white; line-height: 1; }
.gs-sub { font-size: 10px; color: rgba(255,255,255,0.65); letter-spacing: 2px; }
.gs-partners { display: flex; gap: 6px; }
.gs-badge {
    background: rgba(0,0,0,0.22); border: 1px solid rgba(255,255,255,0.2);
    border-radius: 20px; padding: 4px 12px; font-size: 12px;
    color: white; font-weight: 600;
}

/* Metric cards */
.metric-card {
    background: #1E0E00; border: 1px solid #3D2000;
    border-radius: 14px; padding: 14px 16px; text-align: center;
}
.metric-label { font-size: 10px; color: #A07050; text-transform: uppercase; letter-spacing: 1px; }
.metric-val { font-size: 22px; font-weight: 800; margin-top: 4px; }

/* Form card */
.form-card {
    background: #1E0E00; border: 1px solid #3D2000;
    border-radius: 16px; padding: 20px; margin-bottom: 16px;
}
.section-title { font-size: 14px; font-weight: 700; color: #FFB700; margin-bottom: 4px; }

/* Expense row */
.exp-row {
    display: flex; align-items: center; justify-content: space-between;
    padding: 10px 0; border-bottom: 1px solid #2A1400;
}
.exp-cat { font-size: 13px; font-weight: 700; color: #FFE8C8; }
.exp-meta { font-size: 10px; color: #A07050; margin-top: 2px; }
.exp-amt { font-size: 14px; font-weight: 800; color: #E84040; }

/* Inputs override */
div[data-baseweb="input"] input,
div[data-baseweb="select"] div,
div[data-baseweb="textarea"] textarea,
.stSelectbox div {
    background: #100800 !important;
    border-color: #3D2000 !important;
    color: #FFE8C8 !important;
    border-radius: 10px !important;
}
label { color: #A07050 !important; font-size: 11px !important; font-weight: 600 !important; }

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #E85A00, #B83A00) !important;
    color: white !important; border: none !important;
    border-radius: 10px !important; font-weight: 700 !important;
    font-size: 14px !important; padding: 10px 24px !important;
    width: 100% !important;
}
.stButton > button:hover { opacity: 0.9 !important; }

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: transparent !important; gap: 6px;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    border: 1.5px solid #3D2000 !important;
    border-radius: 30px !important; color: #A07050 !important;
    font-weight: 600 !important; font-size: 13px !important;
    padding: 6px 16px !important;
}
.stTabs [aria-selected="true"] {
    background: #E85A00 !important; border-color: #E85A00 !important;
    color: white !important; box-shadow: 0 0 14px rgba(232,90,0,0.4) !important;
}
.stTabs [data-baseweb="tab-highlight"] { display: none !important; }
.stTabs [data-baseweb="tab-border"] { display: none !important; }

/* Dataframe */
.stDataFrame { background: #1E0E00 !important; border-radius: 12px !important; }

/* Divider */
hr { border-color: #3D2000 !important; margin: 8px 0 !important; }

/* Success / error */
.stSuccess { background: rgba(61,188,110,0.1) !important; border-color: #3DBC6E !important; color: #3DBC6E !important; }
.stError { background: rgba(232,64,64,0.1) !important; border-color: #E84040 !important; }

/* Progress bar */
.stProgress > div > div { background: linear-gradient(90deg, #E85A00, #FFB700) !important; }
</style>

<div class="gs-header">
  <div class="gs-logo">
    <div class="gs-icon">GS</div>
    <div>
      <div class="gs-title">Gokul Snacks</div>
      <div class="gs-sub">DEALERSHIP TRACKER</div>
    </div>
  </div>
  <div class="gs-partners">
    <span class="gs-badge">Mayur</span>
    <span class="gs-badge">Suhail</span>
    <span class="gs-badge">Rahul</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ── SUMMARY CARDS ────────────────────────────────────────────────────────────
expenses = data.get("expenses", [])
fixed = data.get("fixed", [])

total_all = sum(e["amount"] for e in expenses)
this_month = datetime.now().strftime("%Y-%m")
total_month = sum(e["amount"] for e in expenses if str(e["date"])[:7] == this_month)
total_inv = sum(e["amount"] for e in expenses if e["cat"] in ["inventory", "transport"])
total_fixed_mo = sum(f["amount"] for f in fixed)

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(f'<div class="metric-card"><div class="metric-label">एकूण खर्च</div><div class="metric-val" style="color:#FFB700">{fmt(total_all)}</div></div>', unsafe_allow_html=True)
with c2:
    st.markdown(f'<div class="metric-card"><div class="metric-label">या महिन्यात</div><div class="metric-val" style="color:#FF8C35">{fmt(total_month)}</div></div>', unsafe_allow_html=True)
with c3:
    st.markdown(f'<div class="metric-card"><div class="metric-label">Inventory</div><div class="metric-val" style="color:#3DBC6E">{fmt(total_inv)}</div></div>', unsafe_allow_html=True)
with c4:
    st.markdown(f'<div class="metric-card"><div class="metric-label">Fixed/Month</div><div class="metric-val" style="color:#4A9FFF">{fmt(total_fixed_mo)}</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── TABS ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["➕  खर्च नोंद", "📋  यादी", "🏠  Fixed खर्च", "📊  सारांश"])

# ═══════════════════════════════════════════════════════════════════════
# TAB 1 — ADD EXPENSE
# ═══════════════════════════════════════════════════════════════════════
with tab1:
    st.markdown('<div class="section-title">नवीन खर्च नोंदवा</div>', unsafe_allow_html=True)
    st.markdown("")

    col1, col2 = st.columns(2)
    with col1:
        exp_date = st.date_input("📅 तारीख", value=date.today(), key="exp_date")
    with col2:
        cat_options = list(CAT_LABEL.values())
        cat_keys = list(CAT_LABEL.keys())
        cat_sel = st.selectbox("📂 खर्चाचा प्रकार", cat_options, key="exp_cat")
        cat_key = cat_keys[cat_options.index(cat_sel)]

    col3, col4 = st.columns(2)
    with col3:
        amount = st.number_input("💰 रक्कम (₹)", min_value=0.0, step=100.0, key="exp_amount")
    with col4:
        paid_by = st.selectbox("👤 कोणी दिले", PARTNERS, key="exp_paid")

    notes = st.text_area("📝 नोट्स", placeholder="उदा. March rent paid, 10 bags Bhujia order...", key="exp_notes", height=80)

    if st.button("✅  खर्च नोंदवा", key="btn_add"):
        if amount <= 0:
            st.error("❌ रक्कम 0 पेक्षा जास्त असणे आवश्यक आहे!")
        else:
            new_exp = {
                "id": int(datetime.now().timestamp() * 1000),
                "date": str(exp_date),
                "cat": cat_key,
                "amount": float(amount),
                "paid": paid_by,
                "notes": notes.strip()
            }
            data["expenses"].insert(0, new_exp)
            save_data(data)
            st.session_state.data = data
            st.success(f"✅ खर्च नोंदवला! {CAT_LABEL[cat_key]} — {fmt(amount)}")
            st.rerun()

# ═══════════════════════════════════════════════════════════════════════
# TAB 2 — LIST
# ═══════════════════════════════════════════════════════════════════════
with tab2:
    if not expenses:
        st.markdown('<div style="text-align:center;padding:48px;color:#A07050;font-size:40px">📭</div>', unsafe_allow_html=True)
        st.markdown('<div style="text-align:center;color:#A07050">कोणताही खर्च नाही</div>', unsafe_allow_html=True)
    else:
        # Filters
        col1, col2 = st.columns(2)
        months_available = sorted(set(str(e["date"])[:7] for e in expenses), reverse=True)
        month_labels = {m: datetime.strptime(m, "%Y-%m").strftime("%B %Y") for m in months_available}

        with col1:
            month_sel = st.selectbox("📅 महिना", ["सर्व"] + [month_labels[m] for m in months_available])
        with col2:
            cat_filter = st.selectbox("📂 प्रकार", ["सर्व"] + list(CAT_LABEL.values()))

        # Filter data
        filtered = expenses
        if month_sel != "सर्व":
            sel_key = [k for k, v in month_labels.items() if v == month_sel][0]
            filtered = [e for e in filtered if str(e["date"])[:7] == sel_key]
        if cat_filter != "सर्व":
            sel_cat = [k for k, v in CAT_LABEL.items() if v == cat_filter][0]
            filtered = [e for e in filtered if e["cat"] == sel_cat]

        total_filtered = sum(e["amount"] for e in filtered)
        st.markdown(f'<div style="color:#A07050;font-size:12px;margin-bottom:8px">{len(filtered)} entries &nbsp;·&nbsp; <strong style="color:#FF8C35">{fmt(total_filtered)}</strong></div>', unsafe_allow_html=True)

        # Show as dataframe
        if filtered:
            df = pd.DataFrame(filtered)
            df["प्रकार"] = df["cat"].map(CAT_LABEL)
            df["रक्कम"] = df["amount"].apply(fmt)
            df["दिले"] = df["paid"]
            df["तारीख"] = df["date"]
            df["नोट्स"] = df["notes"].fillna("—")
            display_df = df[["तारीख", "प्रकार", "रक्कम", "दिले", "नोट्स"]].reset_index(drop=True)
            st.dataframe(display_df, use_container_width=True, hide_index=True)

        # Delete
        st.markdown("---")
        st.markdown('<div style="font-size:12px;color:#A07050;margin-bottom:8px">खर्च delete करण्यासाठी:</div>', unsafe_allow_html=True)
        if filtered:
            del_options = [f"{e['date']} | {CAT_LABEL[e['cat']]} | {fmt(e['amount'])} | {e['paid']}" for e in filtered]
            del_sel = st.selectbox("Delete करायचा खर्च", del_options, key="del_sel")
            if st.button("🗑️  Delete करा", key="btn_del"):
                idx = del_options.index(del_sel)
                del_id = filtered[idx]["id"]
                data["expenses"] = [e for e in data["expenses"] if e["id"] != del_id]
                save_data(data)
                st.session_state.data = data
                st.success("🗑️ Delete झाला!")
                st.rerun()

# ═══════════════════════════════════════════════════════════════════════
# TAB 3 — FIXED
# ═══════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown('<div class="section-title">Fixed / दरमहा खर्च जोडा</div>', unsafe_allow_html=True)
    st.markdown("")

    col1, col2 = st.columns(2)
    with col1:
        fixed_name = st.text_input("खर्चाचे नाव", placeholder="उदा. Warehouse Rent", key="fx_name")
    with col2:
        fixed_amount = st.number_input("रक्कम (₹/month)", min_value=0.0, step=500.0, key="fx_amt")

    col3, col4 = st.columns(2)
    with col3:
        fixed_day = st.number_input("कोणत्या तारखेला (1-28)", min_value=1, max_value=28, value=1, key="fx_day")
    with col4:
        fixed_notes = st.text_input("नोट्स", placeholder="Owner name...", key="fx_notes")

    if st.button("➕  Fixed खर्च जोडा", key="btn_fixed"):
        if not fixed_name or fixed_amount <= 0:
            st.error("❌ नाव आणि रक्कम भरा!")
        else:
            data["fixed"].append({
                "id": int(datetime.now().timestamp() * 1000),
                "name": fixed_name,
                "amount": float(fixed_amount),
                "day": int(fixed_day),
                "notes": fixed_notes
            })
            save_data(data)
            st.session_state.data = data
            st.success(f"✅ {fixed_name} — {fmt(fixed_amount)}/month जोडला!")
            st.rerun()

    st.markdown("---")
    st.markdown('<div class="section-title">Fixed Monthly खर्च</div>', unsafe_allow_html=True)
    st.markdown("")

    if not fixed:
        st.markdown('<div style="text-align:center;color:#A07050;padding:24px">कोणताही fixed खर्च नाही</div>', unsafe_allow_html=True)
    else:
        for f in fixed:
            col1, col2, col3 = st.columns([3, 1, 1])
            with col1:
                st.markdown(f'<div style="font-weight:700;color:#FFE8C8">{f["name"]}</div><div style="font-size:11px;color:#A07050">दर {f["day"]} तारखेला{" · " + f["notes"] if f.get("notes") else ""}</div>', unsafe_allow_html=True)
            with col2:
                st.markdown(f'<div style="font-weight:800;color:#FF8C35;font-size:16px;padding-top:4px">{fmt(f["amount"])}<span style="font-size:10px;color:#A07050">/mo</span></div>', unsafe_allow_html=True)
            with col3:
                if st.button("✕", key=f"del_fixed_{f['id']}"):
                    data["fixed"] = [x for x in data["fixed"] if x["id"] != f["id"]]
                    save_data(data)
                    st.session_state.data = data
                    st.rerun()
            st.markdown('<hr>', unsafe_allow_html=True)

        st.markdown(f'<div style="text-align:right;color:#A07050;font-size:12px">एकूण Fixed: <strong style="color:#FFB700;font-size:18px">{fmt(total_fixed_mo)}/month</strong></div>', unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════
# TAB 4 — SUMMARY
# ═══════════════════════════════════════════════════════════════════════
with tab4:
    if not expenses:
        st.markdown('<div style="text-align:center;color:#A07050;padding:48px;font-size:40px">📊</div>', unsafe_allow_html=True)
        st.markdown('<div style="text-align:center;color:#A07050">अजून खर्च नाही</div>', unsafe_allow_html=True)
    else:
        # Partner breakdown
        st.markdown('<div class="section-title">Partner Summary</div>', unsafe_allow_html=True)
        for p in ["Mayur", "Suhail", "Rahul"]:
            amt = sum(e["amount"] for e in expenses if e["paid"] == p)
            pct = (amt / total_all * 100) if total_all else 0
            st.markdown(f'<div style="display:flex;justify-content:space-between;margin-bottom:4px"><span style="font-weight:600">{p}</span><span style="color:#FF8C35;font-weight:700">{fmt(amt)} <span style="color:#A07050;font-size:11px">({pct:.0f}%)</span></span></div>', unsafe_allow_html=True)
            st.progress(pct / 100)
            st.markdown("")

        st.markdown("---")

        # Category pie chart
        st.markdown('<div class="section-title">Category Breakdown</div>', unsafe_allow_html=True)
        cat_totals = {}
        for e in expenses:
            cat_totals[CAT_LABEL[e["cat"]]] = cat_totals.get(CAT_LABEL[e["cat"]], 0) + e["amount"]

        fig = px.pie(
            values=list(cat_totals.values()),
            names=list(cat_totals.keys()),
            color_discrete_sequence=["#E85A00","#FFB700","#4A9FFF","#3DBC6E","#FF8C35","#A07050","#E84040","#7B61FF"]
        )
        fig.update_layout(
            paper_bgcolor="#1E0E00", plot_bgcolor="#1E0E00",
            font=dict(color="#FFE8C8"),
            legend=dict(bgcolor="#1E0E00"),
            margin=dict(t=10, b=10, l=0, r=0),
            height=300
        )
        fig.update_traces(textfont_color="white")
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")

        # Month wise
        st.markdown('<div class="section-title">Month-wise Summary</div>', unsafe_allow_html=True)
        by_month = {}
        for e in expenses:
            m = str(e["date"])[:7]
            by_month[m] = by_month.get(m, 0) + e["amount"]

        months_sorted = sorted(by_month.keys())
        if len(months_sorted) > 1:
            fig2 = go.Figure(go.Bar(
                x=[datetime.strptime(m, "%Y-%m").strftime("%b %Y") for m in months_sorted],
                y=[by_month[m] for m in months_sorted],
                marker_color="#E85A00",
                text=[fmt(by_month[m]) for m in months_sorted],
                textposition="outside",
                textfont=dict(color="#FFE8C8")
            ))
            fig2.update_layout(
                paper_bgcolor="#1E0E00", plot_bgcolor="#1E0E00",
                font=dict(color="#FFE8C8"),
                xaxis=dict(gridcolor="#3D2000"),
                yaxis=dict(gridcolor="#3D2000"),
                margin=dict(t=10, b=10, l=0, r=0),
                height=280
            )
            st.plotly_chart(fig2, use_container_width=True)

        # Detailed month breakdown
        for m in sorted(by_month.keys(), reverse=True):
            month_exps = [e for e in expenses if str(e["date"])[:7] == m]
            month_label = datetime.strptime(m, "%Y-%m").strftime("%B %Y")
            with st.expander(f"📅 {month_label}  —  {fmt(by_month[m])}"):
                for e in month_exps:
                    st.markdown(f'<div style="display:flex;justify-content:space-between;padding:6px 0;border-bottom:1px solid #2A1400"><span style="font-size:13px">{CAT_LABEL[e["cat"]]}</span><span style="font-weight:700;color:#FF8C35">{fmt(e["amount"])}</span></div>', unsafe_allow_html=True)
                # Partners in this month
                p_breakdown = {}
                for e in month_exps:
                    p_breakdown[e["paid"]] = p_breakdown.get(e["paid"], 0) + e["amount"]
                st.markdown('<div style="margin-top:10px;display:flex;gap:16px;flex-wrap:wrap">' + "".join(f'<span style="font-size:11px;color:#A07050">{p}: <strong style="color:#FFE8C8">{fmt(a)}</strong></span>' for p, a in p_breakdown.items()) + '</div>', unsafe_allow_html=True)
