import subprocess
import sys
import time

import pandas as pd
import streamlit as st

try:
    import plotly.graph_objects as go
except ModuleNotFoundError:  # safety net: installs plotly by itself if requirements.txt was missed
    subprocess.check_call([sys.executable, "-m", "pip", "install", "plotly"])
    import plotly.graph_objects as go

st.set_page_config(page_title="Food Poisoning Worldwide", page_icon="🧪", layout="wide")

NAVY, TEAL, BLUE, AMBER, CORAL, MIST = "#1E3A5F", "#1B9A8A", "#3D6A99", "#E8A838", "#D9534F", "#DCE6EF"

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@500;600;700&display=swap');
.block-container{padding-top:1.2rem;max-width:1180px}
h1,h2,h3{font-family:'Poppins',sans-serif!important;color:#1E3A5F}
.hero{position:relative;overflow:hidden;background:linear-gradient(120deg,#1E3A5F,#27507F);border-radius:20px;padding:38px 34px;color:#fff;margin-bottom:14px}
.hero h1{color:#fff;font-size:2.6rem;margin:0 0 6px}.hero p{color:#C9D8E8;margin:0;max-width:640px;font-size:1.05rem}
.hero .c1{position:absolute;right:-60px;top:-70px;width:260px;height:260px;border-radius:50%;background:#1B9A8A;opacity:.75;animation:float 6s ease-in-out infinite}
.hero .c2{position:absolute;right:90px;bottom:-60px;width:150px;height:150px;border-radius:50%;background:#3D6A99;opacity:.8;animation:float 8s ease-in-out infinite reverse}
.hero .sq{position:absolute;right:250px;top:30px;width:56px;height:56px;background:#E8A838;transform:rotate(30deg);opacity:.85;animation:spin 14s linear infinite}
.hero .tr{position:absolute;right:20px;bottom:20px;width:0;height:0;border-left:34px solid transparent;border-right:34px solid transparent;border-bottom:58px solid #D9534F;opacity:.85}
.hero .bar{height:5px;width:90px;background:#1B9A8A;margin-top:18px;border-radius:3px}
.live{display:inline-flex;align-items:center;gap:8px;background:#ffffff22;border-radius:20px;padding:4px 12px;font-size:.8rem;margin-top:14px}
.live:before{content:"";width:9px;height:9px;border-radius:50%;background:#4be3a0;animation:pulse 1.6s infinite}
@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(14px)}}
@keyframes spin{to{transform:rotate(390deg)}}
@keyframes pulse{0%{box-shadow:0 0 0 0 #4be3a0aa}100%{box-shadow:0 0 0 10px #4be3a000}}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:14px;margin:8px 0 4px}
.kpi{position:relative;background:#fff;border:1px solid #DCE6EF;border-top:6px solid;border-radius:16px;padding:16px 16px 14px;overflow:hidden;box-shadow:0 2px 8px #1E3A5F10}
.kpi b{display:block;font-family:'Poppins',sans-serif;font-size:1.7rem;color:#1E3A5F}.kpi span{color:#5B6B7B;font-size:.85rem}
.kpi i{position:absolute;right:-14px;top:-14px;width:56px;height:56px;opacity:.18}.kpi i.ci{border-radius:50%}.kpi i.di{transform:rotate(45deg)}
.sec{display:flex;align-items:center;gap:12px;margin:34px 0 4px;font-family:'Poppins',sans-serif;font-size:1.5rem;font-weight:600;color:#1E3A5F}
.sec:before{content:"";width:16px;height:16px;background:#1B9A8A;transform:rotate(45deg);border-radius:3px}
.cap{color:#5B6B7B;font-size:.8rem;margin:-4px 0 6px}
.note{background:#FFF5DE;border-left:5px solid #E8A838;border-radius:8px;padding:10px 14px;font-size:.9rem;margin:8px 0}
.flow{display:flex;gap:10px;align-items:stretch;flex-wrap:wrap}
.step{flex:1;min-width:150px;border-radius:14px;color:#fff;padding:14px}.step b{display:block;margin-bottom:6px;font-family:'Poppins',sans-serif}
.arrow{align-self:center;color:#3D6A99;font-size:1.6rem}
.keys{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}
.key{background:#fff;border:1px solid #DCE6EF;border-radius:16px;padding:16px;text-align:center;transition:transform .2s}.key:hover{transform:translateY(-4px)}
.key .g{width:46px;height:46px;margin:0 auto 8px;background:var(--c)}.key .g.r{border-radius:50%}.key .g.d{transform:rotate(45deg);border-radius:6px}.key .g.s{border-radius:8px}
.key .g.t{width:0;height:0;background:none;border-left:25px solid transparent;border-right:25px solid transparent;border-bottom:44px solid var(--c)}
button[data-baseweb="tab"]{font-size:1.1rem;font-weight:600}
</style>
""",
    unsafe_allow_html=True,
)


# ------------------------------------------------------------ helpers
def sec(text):
    st.markdown(f"<div class='sec'>{text}</div>", unsafe_allow_html=True)


def cap(text):
    st.markdown(f"<div class='cap'>{text}</div>", unsafe_allow_html=True)


def note(text):
    st.markdown(f"<div class='note'>{text}</div>", unsafe_allow_html=True)


def kpi_html(items):
    body = "".join(
        f"<div class='kpi' style='border-top-color:{c}'><i class='{s}' style='background:{c}'></i><b>{v}</b><span>{l}</span></div>"
        for v, l, c, s in items
    )
    return f"<div class='kpis'>{body}</div>"


def style(fig, h=340, legend=False):
    fig.update_layout(
        height=h,
        margin=dict(l=10, r=10, t=40, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Poppins, sans-serif", color=NAVY, size=13),
        showlegend=legend,
        legend=dict(orientation="h", y=-0.1),
        hoverlabel=dict(bgcolor=NAVY, font_color="white"),
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="#E6EDF4", zeroline=False)
    return fig


def plot(fig, h=340, legend=False):
    st.plotly_chart(style(fig, h, legend), use_container_width=True, config={"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"]})


def play_button():
    return [
        dict(
            type="buttons",
            showactive=False,
            x=0,
            y=1.22,
            xanchor="left",
            buttons=[dict(label="▶ Play animation", method="animate", args=[None, {"frame": {"duration": 70, "redraw": True}, "fromcurrent": True, "transition": {"duration": 40}}])],
        )
    ]


def bars(labels, values, colors, fmt=",.0f", prefix="", suffix="", h=340, horizontal=False, animate=True, hover=None):
    text = [f"{prefix}{v:{fmt}}{suffix}" for v in values]
    hv = hover or [f"{l}: {t}" for l, t in zip(labels, text)]

    def trace(vs):
        if horizontal:
            return go.Bar(x=vs, y=labels, orientation="h", marker_color=colors, text=text, textposition="outside", hovertext=hv, hoverinfo="text", cliponaxis=False)
        return go.Bar(x=labels, y=vs, marker_color=colors, text=text, textposition="outside", hovertext=hv, hoverinfo="text", cliponaxis=False)

    fig = go.Figure(trace(values))
    top = max(values) * 1.3
    if horizontal:
        fig.update_xaxes(range=[0, top], visible=False)
        fig.update_yaxes(autorange="reversed")
    else:
        fig.update_yaxes(range=[0, top], visible=False)
    if animate:
        fig.frames = [go.Frame(data=[trace([v * k / 10 for v in values])]) for k in range(0, 11)]
        fig.update_layout(updatemenus=play_button())
    plot(fig, h)


def gauge(value, title, color):
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=value,
            number=dict(suffix="%", font=dict(size=40, color=NAVY)),
            title=dict(text=title, font=dict(size=15)),
            gauge=dict(axis=dict(range=[0, 100]), bar=dict(color=color, thickness=0.32), bgcolor=MIST, borderwidth=0),
        )
    )
    plot(fig, 250)


def donut(labels, values, colors, h=340):
    fig = go.Figure(go.Pie(labels=labels, values=values, hole=0.58, marker=dict(colors=colors, line=dict(color="white", width=3)), sort=False, textinfo="label+percent", pull=[0.04] + [0] * (len(values) - 1)))
    plot(fig, h)


# ------------------------------------------------------------ hero
st.markdown(
    "<div class='hero'><div class='c1'></div><div class='c2'></div><div class='sq'></div><div class='tr'></div>"
    "<h1>Food Poisoning Worldwide</h1>"
    "<p>A global public-health perspective on causes, disease burden, prevention and control</p>"
    "<div class='live'>Live, interactive dashboard · data checked December 2026</div></div>",
    unsafe_allow_html=True,
)
tab_dash, tab_paper = st.tabs(["📊 Analytics Dashboard", "📄 Research Paper"])

# ============================================================ DASHBOARD
with tab_dash:
    note("<b>How to read this:</b> WHO figures are <i>modelled estimates</i>. CDC (US) and EFSA–ECDC (EU) figures come from surveillance and cover different populations, so they are shown side by side and never added together. <b>Hover</b> over any chart for details; use <b>▶ Play</b> to replay the animation.")
    sec("The global burden, 2021")
    slot = st.empty()

    def kpi_row(f):
        return kpi_html(
            [
                (f"{866 * f:.0f} M", "illnesses", NAVY, "ci"),
                (f"{1.52 * f:.2f} M", "deaths", CORAL, "di"),
                (f"{57.1 * f:.1f} M", "DALYs lost", TEAL, "ci"),
                (f"US${310 * f:.0f} bn", "lost productivity (PPP: US$647 bn)", AMBER, "di"),
                (f"{29 * f:.0f}%", "of burden in children under 5", BLUE, "ci"),
            ]
        )

    if not st.session_state.get("counted"):
        for k in range(1, 11):
            slot.markdown(kpi_row(k / 10), unsafe_allow_html=True)
            time.sleep(0.06)
        st.session_state["counted"] = True
    slot.markdown(kpi_row(1), unsafe_allow_html=True)
    cap("Source: WHO Food safety fact sheet (4 June 2026); Lake et al. (2026), The Lancet Global Health 14(8), 103994. 42 hazards, 194 Member States.")

    sec("Key shares at a glance")
    a, b, c = st.columns(3)
    with a:
        gauge(29, "Children under 5: share of the burden", BLUE)
    with b:
        gauge(75, "Chemical hazards: share of deaths (approx.)", CORAL)
    with c:
        gauge(72, "Fall in diarrhoeal DALY rate, 2000 → 2021", TEAL)
    cap("WHO: children under 5 carry 29% of the burden (143,000 deaths); chemicals cause 'nearly three-quarters' of deaths; DALYs per 100,000 fell from 692.3 to 193.6 for 14 diarrhoeal hazards.")

    sec("Where the burden falls")
    a, b = st.columns(2)
    with a:
        st.markdown("**DALYs by WHO region (total 57.1 million)**")
        donut(["South-East Asia 24.22 M", "Africa 13.66 M", "Other regions 19.22 M"], [24.22, 13.66, 19.22], [TEAL, AMBER, MIST])
        cap("'Other regions' = 57.1 − 24.22 − 13.66, calculated here; WHO did not publish it.")
    with b:
        st.markdown("**Children under 5 vs people aged 5+ (older = 1×)**")
        bars(["Incidence 5+", "Incidence <5", "DALY rate 5+", "DALY rate <5"], [1, 2.7, 1, 4.3], [MIST, TEAL, MIST, CORAL], fmt=".1f", suffix="×")
        cap("Incidence is 2.7× and the DALY rate 4.3× higher in children under 5 (WHO, 2026).")

    sec("2010 vs 2021: the updated WHO estimate")
    pick = st.radio("Choose an indicator", ["Illnesses (millions)", "Deaths (millions)", "DALYs (millions)"], horizontal=True)
    vals = {"Illnesses (millions)": (600, 866), "Deaths (millions)": (0.42, 1.52), "DALYs (millions)": (33, 57.1)}[pick]
    bars(["2010 (31 hazards)", "2021 (42 hazards)"], list(vals), [BLUE, TEAL], fmt=",.2f", suffix=" M")
    note("The 2021 figures are larger mainly because the assessment now covers <b>42 hazards instead of 31</b> and uses new data and methods. This is <b>not</b> a rising trend: WHO reports burden has been falling since 2000.")
    cap("Sources: Havelaar et al. (2015), PLOS Medicine; WHO (2026).")

    sec("Hazard explorer")
    hz = {
        "Shigella": dict(ill=118_000_000, dea=42_500, dal=2.25, c=TEAL),
        "Listeria monocytogenes": dict(ill=22_800, dea=5_200, dal=0.192, c=CORAL),
        "Methylmercury": dict(ill=2_020_000, dea=0, dal=2.43, c=AMBER),
    }
    name = st.selectbox("Pick a hazard", list(hz))
    h = hz[name]
    st.markdown(
        kpi_html(
            [
                (f"{h['ill']:,}", "illnesses (2021)", h["c"], "ci"),
                (f"{h['dea']:,}" + ("+" if name.startswith("Listeria") else ""), "deaths", CORAL, "di"),
                (f"{h['dal']} M", "DALYs", TEAL, "ci"),
                (f"{h['dea'] / h['ill'] * 100:.2f}", "deaths per 100 illnesses", NAVY, "di"),
            ]
        ),
        unsafe_allow_html=True,
    )
    a, b = st.columns(2)
    with a:
        bars(list(hz), [v["dal"] for v in hz.values()], [v["c"] for v in hz.values()], fmt=".2f", suffix=" M", horizontal=True, h=260)
        cap("DALYs by hazard, millions. Arsenic, lead and non-typhoidal Salmonella cause the most DALYs overall.")
    with b:
        fig = go.Figure(go.Pie(labels=["Chemical hazards", "Biological hazards"], values=[75, 25], hole=0.58, marker=dict(colors=[CORAL, TEAL], line=dict(color="white", width=3)), sort=False, textinfo="label+percent"))
        plot(fig, 260)
        cap("Approximate split of foodborne deaths. Arsenic + lead alone: ~1 million cardiovascular and 124,000 cancer deaths.")
    cap("Listeria deaths are 'more than 5,200' in WHO's report, so its death rate is a minimum.")

    sec("Is it getting better? Diarrhoeal hazards, 2000 → 2021")
    fig = go.Figure(
        go.Scatter(
            x=["2000", "2021"],
            y=[692.3, 193.6],
            mode="lines+markers+text",
            text=["692.3", "193.6"],
            textposition="top center",
            line=dict(color=TEAL, width=6),
            marker=dict(size=[22, 22], color=[BLUE, TEAL]),
            hovertemplate="%{x}: %{y} DALYs per 100,000<extra></extra>",
        )
    )
    fig.update_yaxes(range=[0, 800], title="DALYs per 100,000")
    fig.frames = [go.Frame(data=[go.Scatter(x=["2000", "2021"], y=[692.3, 692.3 - 498.7 * k / 10])]) for k in range(0, 11)]
    fig.update_layout(updatemenus=play_button())
    plot(fig, 330)
    cap("14 diarrhoeal enteric hazards: a fall of about 72%, though the trend was not consistent for every hazard. Source: Robertson et al. (2026).")

    sec("What unsafe food costs")
    bars(["WHO 2021 (nominal)", "WHO 2021 (PPP)", "World Bank 2019 (LMICs)"], [310, 647, 110], [TEAL, NAVY, AMBER], prefix="US$", suffix=" bn")
    cap("Per year. Different years, populations and methods: not one time series. Sources: WHO (2026); World Bank (2019).")

    sec("Surveillance snapshots: United States and European Union")
    a, b = st.columns(2)
    with a:
        st.markdown("**United States, yearly (CDC; log-scaled funnel)**")
        import math

        labs = ["Illnesses 48 million", "Hospitalizations 128,000", "Deaths 3,000"]
        raw = [48e6, 128e3, 3e3]
        w = [(math.log10(v) - 2) for v in raw]
        fig = go.Figure(go.Bar(y=labs, x=w, base=[-x / 2 for x in w], orientation="h", marker_color=[NAVY, BLUE, CORAL], text=labs, textposition="inside", textfont=dict(color="white"), hovertext=[f"{v:,.0f}" for v in raw], hoverinfo="text"))
        fig.update_xaxes(visible=False)
        fig.update_yaxes(autorange="reversed", visible=False)
        plot(fig, 270)
        cap("Width is log-scaled so all three fit. Source: CDC (2024).")
    with b:
        st.markdown("**EU human cases, 2024**")
        bars(["Campylobacteriosis", "Salmonellosis", "STEC", "Listeriosis"], [168396, 79703, 11738, 3041], [TEAL, AMBER, BLUE, CORAL], horizontal=True, h=270)
        cap("Source: EFSA & ECDC (2025), EU One Health 2024 Zoonoses Report.")
    st.markdown("**EU foodborne outbreaks 2024: change vs 2023 (%)**")
    cl = ["Outbreaks (6,558)", "Human cases (62,481)", "Hospitalisations (3,336)", "Deaths (53)"]
    cv = [14.5, 19.7, 15.2, -18.5]
    fig = go.Figure(go.Bar(x=cv, y=cl, orientation="h", marker_color=[CORAL if v > 0 else TEAL for v in cv], text=[f"{v:+.1f}%" for v in cv], textposition="outside", hoverinfo="y+text", cliponaxis=False))
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(range=[-30, 30], zeroline=True, zerolinecolor=NAVY)
    plot(fig, 260)
    cap("Salmonella in eggs caused the most outbreaks; norovirus in mixed foods the most cases. Deaths fell while the other measures rose.")

    sec("Prevention: WHO Five Keys to Safer Food")
    keys = [("Keep clean", TEAL, "r"), ("Separate raw and cooked", BLUE, "s"), ("Cook thoroughly", CORAL, "t"), ("Keep safe temperatures", AMBER, "d"), ("Use safe water and raw materials", NAVY, "r")]
    st.markdown("<div class='keys'>" + "".join(f"<div class='key' style='--c:{c}'><div class='g {g}'></div><b>{t}</b></div>" for t, c, g in keys) + "</div>", unsafe_allow_html=True)
    st.markdown("")
    layers = [("Households", "hygiene and temperature control", TEAL), ("Businesses", "HACCP, traceability, training", BLUE), ("Governments", "inspection, labs, chemical monitoring", NAVY), ("International bodies", "standards and comparable reporting", CORAL)]
    st.markdown("<div class='flow'>" + "".join(f"<div class='step' style='background:{c}'><b>{t}</b>{d}</div>" for t, d, c in layers) + "</div>", unsafe_allow_html=True)

    sec("All indicators in one table")
    table = pd.DataFrame(
        [
            ["WHO global", "2021", "Illnesses / deaths / DALYs", "866 M / 1.52 M / 57.1 M"],
            ["WHO global", "2021", "Productivity loss", "US$310 bn (PPP US$647 bn)"],
            ["WHO first estimate", "2010", "Illnesses / deaths / DALYs", "600 M / 420,000 / 33 M"],
            ["WHO regions", "2021", "DALYs: South-East Asia / Africa", "24.22 M / 13.66 M"],
            ["CDC United States", "annual", "Illnesses / hospitalizations / deaths", "48 M / 128,000 / 3,000"],
            ["EFSA–ECDC EU", "2024", "Outbreaks / cases / hospitalisations / deaths", "6,558 / 62,481 / 3,336 / 53"],
            ["World Bank LMICs", "2019", "Economic cost", "US$110 bn per year"],
        ],
        columns=["Source", "Year", "Indicator", "Value"],
    )
    st.dataframe(table, use_container_width=True, hide_index=True)
    st.download_button("⬇ Download table (CSV)", table.to_csv(index=False).encode("utf-8"), "food_poisoning_indicators.csv", "text/csv")

# ============================================================ PAPER
with tab_paper:
    st.markdown(
        f"<div class='note' style='background:#EAF3F2;border-color:{TEAL}'><b>Research Article</b> · narrative literature review, secondary evidence<br>"
        "<b>Authors:</b> Bornil Saha (001), Syed Mehedi Hassan (010), Apon Saha (035) · <b>Supervisor:</b> S.K.M Shadekul Islam<br>"
        "<b>Department:</b> Accounting, Daffodil International University · 12-12-2026</div>",
        unsafe_allow_html=True,
    )
    with st.expander("Executive summary", expanded=True):
        st.write("Foodborne disease remains a major global public-health challenge. This review examines the biological and chemical hazards that contaminate food, the resulting health and economic burden, inequalities between regions and groups, and the prevention systems promoted by international institutions.")
        st.write("WHO's updated estimates for 2021 (published 2026) cover 42 hazards across 194 Member States: about 866 million illnesses, 1.52 million deaths and 57.1 million DALYs. These are modelled estimates, not counts of diagnosed cases.")
    with st.expander("1. Introduction"):
        st.markdown("- **What is it?** Illness from food or drink containing harmful bacteria, viruses, parasites, toxins or chemicals.\n- **Where does it start?** Anywhere in the food chain: production, processing, storage, preparation or serving.\n- **How big is it?** WHO 2021: 866 million illnesses, 1.52 million deaths, 57.1 million DALYs. One DALY = one year of healthy life lost.\n- **Who is most affected?** Children under five, and the African and South-East Asia regions.\n\n*Food safety is a shared responsibility across the entire food system.*")
    with st.expander("2–3. Research questions and objectives"):
        st.markdown("**RQ1:** Which hazards cause foodborne disease, and through what pathways?\n\n**RQ2:** How does the burden vary across regions and vulnerable groups, and with what consequences?\n\n**RQ3:** To what extent can interventions, surveillance and policies reduce risk?\n\n**Objectives:** identify major biological and chemical hazards · assess regional and population differences · examine health, social and economic consequences · evaluate frameworks, surveillance and prevention · identify gaps and recommend actions.")
    with st.expander("4. Literature review: key studies"):
        st.dataframe(
            pd.DataFrame(
                [
                    ["Havelaar et al. (2015)", "Global, 2010, 31 hazards", "~600 M illnesses; 420,000 deaths; 33 M DALYs"],
                    ["WHO / Lake et al. (2026)", "Global, 2021, 42 hazards", "866 M illnesses; 1.52 M deaths; 57.1 M DALYs"],
                    ["CDC (2024)", "United States", "48 M illnesses; 128,000 hospitalizations; 3,000 deaths per year"],
                    ["EFSA & ECDC (2025)", "EU, 2024", "6,558 foodborne outbreaks recorded"],
                    ["World Bank (2019)", "Low- and middle-income", "~US$110 billion lost per year"],
                ],
                columns=["Source", "Scope", "Key finding"],
            ),
            use_container_width=True,
            hide_index=True,
        )
        cap("Figures differ in scope and method, so they are not directly comparable.")
    with st.expander("4.4 Theoretical framework"):
        flow = [("HAZARDS", "Biological: bacteria, viruses, parasites<br>Chemical: arsenic, lead", NAVY), ("PATHWAYS", "Raw materials · unsafe water · processing · storage · pollution", TEAL), ("BURDEN", "Illnesses · deaths · DALYs · children under 5 · Africa, SE Asia", BLUE), ("PREVENTION", "Five Keys, HACCP · Codex hygiene · surveillance · risk-based inspection", NAVY)]
        st.markdown("<div class='flow'>" + "<span class='arrow'>➜</span>".join(f"<div class='step' style='background:{c}'><b>{t}</b>{d}</div>" for t, d, c in flow) + "</div>", unsafe_allow_html=True)
        note("<b>ONE HEALTH:</b> human health · animal health · plant health · environmental health")
    with st.expander("5–7. Methodology, data collection and analysis"):
        steps = [("1 Define", "Research questions and objectives", NAVY), ("2 Identify", "Google Scholar, PubMed, ScienceDirect; WHO, FAO, World Bank, CDC, EFSA, ECDC, Codex", TEAL), ("3 Search", "Search concepts combined with AND / OR", BLUE), ("4 Screen", "Titles, abstracts, full texts; English, mainly 2010–2026", TEAL), ("5 Extract", "Year, scope, hazard, illnesses, deaths, DALYs, outbreaks, costs", NAVY), ("6 Synthesise", "Descriptive comparison and thematic synthesis", BLUE)]
        st.markdown("<div class='flow'>" + "".join(f"<div class='step' style='background:{c}'><b>{t}</b>{d}</div>" for t, d, c in steps) + "</div>", unsafe_allow_html=True)
        note("Secondary data only; no human participants. This is a narrative review, <b>not</b> a registered systematic review; PRISMA is not followed.")
    with st.expander("8. Results and discussion"):
        st.markdown("- Diarrhoeal hazards cause most illnesses; chemical hazards contribute disproportionately to deaths and DALYs.\n- Lead can harm the developing nervous system; inorganic arsenic is linked to serious long-term health risks.\n- Africa and South-East Asia carry the greatest burden; children under five have markedly higher incidence and DALY rates; older adults, pregnant women and immunocompromised people are at higher risk.\n- Unsafe food reduces workforce participation, household income and trust in food trade.\n\nSee the **Analytics Dashboard** tab for the charts.")
    with st.expander("9. Limitations and future work"):
        a, b = st.columns(2)
        a.markdown("**Limitations**\n- Underreporting of illness\n- Different case definitions\n- Estimates rely on modelling\n- English-language, selected databases\n- No primary data; causality not established")
        b.markdown("**Future priorities**\n- Stronger outbreak reporting and surveillance\n- Street food, water, produce, cold chain\n- Arsenic and lead monitoring\n- Evaluate food-handler training\n- Climate change and antimicrobial resistance")
    with st.expander("10. Conclusion"):
        st.markdown("- Foodborne disease is a major global public-health challenge.\n- Biological hazards cause most illnesses; chemical hazards a substantial share of deaths and DALYs.\n- Children under five and the African and South-East Asia regions face the highest risk.\n- Safe water, hygiene, surveillance, regulation and cooperation must work together.")
        note("Safe food protects human health, strengthens societies and secures a healthier future.")
    with st.expander("11. References"):
        st.markdown(
            "1. CDC (2024). Estimates of foodborne illness in the United States.\n"
            "2. EFSA & ECDC (2025). The EU One Health 2024 Zoonoses Report. *EFSA Journal*. doi:10.2903/j.efsa.2025.9759\n"
            "3. FAO/WHO Codex Alimentarius Commission (2022). General principles of food hygiene (CXC 1-1969).\n"
            "4. FAO (n.d.). Food safety.\n"
            "5. Havelaar, A. H., et al. (2015). WHO global estimates of the burden of foodborne disease in 2010. *PLOS Medicine*.\n"
            "6. World Bank (2019). The safe food imperative.\n"
            "7. WHO (2006). Five keys to safer food manual.\n"
            "8. WHO (2022). WHO global strategy for food safety 2022–2030.\n"
            "9. WHO (2026). Food safety: key findings (2000–2021 estimates).\n"
            "10. Lake, R. J., et al. (2026). WHO estimates of the burden of 42 foodborne hazards, 2000–21. *Lancet Glob Health* 14(8), 103994. doi:10.1016/j.langlo.2026.103994\n"
            "11. Snyder, H. (2019). Literature review as a research methodology. *J Business Research*.\n"
            "12. Baethge, C., et al. (2019). SANRA. *Research Integrity and Peer Review*.\n"
            "13. Braun, V., & Clarke, V. (2006). Using thematic analysis in psychology. *Qual Res Psychol*.\n"
            "14. Page, M. J., et al. (2021). The PRISMA 2020 statement. *BMJ*."
        )
        st.markdown("[WHO Food Safety](https://www.who.int/health-topics/food-safety) · [FAO](https://www.fao.org/food-safety/) · [World Bank](https://openknowledge.worldbank.org/) · [CDC](https://www.cdc.gov/food-safety/) · [EFSA](https://www.efsa.europa.eu/) · [ECDC](https://www.ecdc.europa.eu/)")

st.caption("Food Poisoning Worldwide · Daffodil International University · Secondary-data narrative review")
