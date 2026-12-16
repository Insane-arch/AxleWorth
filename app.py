"""AxleWorth • local inference only."""
import base64
import json
import logging
from threading import Lock
from time import monotonic
from pathlib import Path

import pandas as pd
import streamlit as st
import intelligence as ai
import showroom as ui

from llm_backend import check_text, extract, settings
from predictor import FIELDS, MODELS, frame, load, quote, read_schema, validate

st.set_page_config(page_title="AxleWorth · Midnight Showroom", layout="wide")
st.html("""<style>
.stMainBlockContainer{max-width:1190px;padding:3.2rem 5% 5rem}
h1,h2,h3{letter-spacing:-.04em;font-weight:500}
h1{font-size:clamp(2.15rem,4vw,3.8rem);line-height:1.04}
small,.tech{font:12px monospace;letter-spacing:.13em;color:#bab5aa}
[data-testid="stCaptionContainer"] p,[data-testid="stCaptionContainer"]{color:#b2afa9!important}
[data-testid="stRadio"] [role="radiogroup"]{gap:.3rem 1.25rem}
[data-testid="stRadio"] label{border-bottom:2px solid transparent;padding:.35rem 0}
[data-testid="stRadio"] label:has(input:checked){border-color:#b8b1a3}
[data-testid="stRadio"] label:hover{border-color:#777b82}
input,textarea{font-family:monospace!important}
button{transition:border-color .2s}
[data-testid="stImage"] img{animation:arrive .45s ease-out}
@keyframes arrive{from{transform:translateY(6px);opacity:.45}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
@media(max-width:640px){.stMainBlockContainer{padding:3rem 1.2rem}h1{font-size:2.2rem}
[data-testid="stRadio"] [role="radiogroup"]{display:grid;grid-template-columns:1fr 1fr}}
</style>""")
OUT = Path("results/metrics")
state = st.session_state
# Keep the draft when Streamlit removes widgets on other pages.
for field in FIELDS + ["description"]:
    if field in state:
        state[field] = state[field]
labels = dict(make="Manufacturer",model="Model",year="Model year",engine="Engine · cc or L",
              transmission="Transmission",fuel="Fuel",mileage="Mileage · km",city="Listing city")
questions = dict(make="Who made it?",model="Which model?",year="Which year?",
                 engine="How many cc?",transmission="Manual or automatic?",
                 fuel="Which fuel?",mileage="How many km driven?",city="In which city?")


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def chart(name):
    path = Path("results/figures")/(name+".png")
    if path.exists():
        st.image(str(path),width="stretch")
    else:
        st.info("Figure unavailable.")


def dial(name, value, subtitle):
    svg = Path("assets", name+".svg").read_text()
    overlay = f'<text x="200" y="156" text-anchor="middle" font-size="25" fill="#D7D5D0" stroke="none" font-family="monospace">{value}</text><text x="200" y="185" text-anchor="middle" fill="#B2ADA4" stroke="none" font-family="monospace">{subtitle}</text>'
    st.image(svg.replace("</svg>",overlay+"</svg>"),width=320)


def changed():
    state.confirm = False
    state.pop("result",None)
    if state.pop("pending",None):
        state.pop("last_extraction",None)


def reset():
    changed()
    for field in FIELDS+["description"]:
        state[field] = ""
    state.pop("last_extraction",None)


def resolve_changes(replace):
    updates = state.pop("pending")
    changed()
    if replace:
        for field in FIELDS:
            state[field] = ""
    state.update(updates)


def update_record(values, schema):
    updates = {f:str(v) for f,v in values.items() if v is not None}
    if not updates:
        raise ValueError("No specifications recognized. Edit the description or enter details manually.")
    if len(updates) == len(FIELDS):
        state.update(updates)
        st.success("New description applied. Review all eight specifications.")
        return
    current = validate(state,schema)[0]
    incoming = validate(updates,schema)[0]
    if any(state.get(f) and current.get(f,state[f]) != incoming.get(f,v)
           for f,v in updates.items()):
        # Hold the whole message so a new model can't be paired with the old make.
        state.pending = updates
    else:
        state.update(updates)
        st.success("Added the stated specifications. Check the record and fill any gaps.")


@st.cache_resource
def extraction_budget():
    return Lock(), []


def reserve(text, last):
    normalized = " ".join(text.casefold().split())
    lock, starts = extraction_budget()
    with lock:
        now = monotonic()
        if state.get(last) == normalized:
            raise ValueError("Already extracted. Edit the fields or describe a change.")
        if state.get("extractions", 0) >= 10:
            raise ValueError("Session limit reached. Continue with manual entry.")
        starts[:] = [t for t in starts if now - t < 3600]
        if len(starts) >= 60 or sum(now - t < 60 for t in starts) >= 8:
            raise ValueError("Extraction is busy. Try later or enter details manually.")
        starts.append(now)
        state.extractions = state.get("extractions", 0) + 1
        state[last] = normalized


def assisted_entry(text, key, model_id):
    check_text(text)
    reserve(text,"last_extraction")
    try:
        return extract(text, key, model_id)
    except ValueError:
        state.pop("last_extraction", None)
        raise


@st.cache_resource
def resources():
    try:
        return load()
    except Exception as error:
        logging.error("Model loading failed (%s)", type(error).__name__)
        raise ValueError("Restore the model and its pinned dependencies.") from None


def showroom():
    # Cloud can replace these assets while the Streamlit process stays warm.
    folder = Path("assets/3d")
    html = (folder/"showroom.html").read_text(encoding="utf8")
    library = (folder/"three.min.js").read_text(encoding="utf8")
    image = base64.b64encode(Path("assets/vehicle.svg").read_bytes()).decode()
    return html.replace("FALLBACK","data:image/svg+xml;base64,"+image).replace("LIBRARY",library)


def valuation():
    left,right = st.columns([5,6],vertical_alignment="center")
    with left:
        st.html('<div class="tech">01 &nbsp; / &nbsp; THE MIDNIGHT SHOWROOM</div>')
        st.title("Value, beyond the surface.")
        st.write("Intelligent vehicle valuation through natural language and machine learning.")
    try:
        right.iframe(showroom(),height=365,alt="Illustrative 3D showroom")
    except OSError:
        if Path("assets/vehicle.svg").exists():
            right.image("assets/vehicle.svg",width="stretch")
        right.caption("Interactive preview unavailable. Manual valuation is still available.")
    try:
        schema = read_schema()
    except (OSError, ValueError):
        st.error("Vehicle schema failed verification. Restore the reviewed model bundle.")
        return
    try:
        key,model_id = settings()
    except (ValueError, OSError):
        key = None
    st.text_area("Describe your car · English or Roman Urdu", key="description",max_chars=800,
                 placeholder="Enter a description or fill in the specifications below…",on_change=changed)
    with st.expander("Example descriptions"):
        st.write("2018 Toyota Corolla in Lahore, 1.6L automatic petrol, driven 85k km.")
        st.write("Mere paas Toyota Corolla 2018 hai, automatic petrol, 1600cc, 85 hazar km chali hai, Lahore mein.")
    if not key:
        st.caption("Groq is offline. Enter your details manually below.")
    else:
        st.caption("Extract sends this description to Groq. Leave out personal information.")
    st.caption("A complete description replaces all eight fields. Partial messages add details. "
               "For a different car with missing details, start a new valuation first.")
    actions = st.columns([2,1])
    actions[1].button("New valuation", on_click=reset)
    if actions[0].button("Extract Specifications", disabled=not key or not state.description.strip() or "pending" in state):
        changed()
        try:
            with st.spinner("Reading specifications…"):
                values = assisted_entry(state.description,key,model_id)
            update_record(values,schema)
        except ValueError as error:
            st.warning(str(error))
    if "pending" in state:
        st.warning("This message conflicts with the current vehicle. Review the proposed changes before continuing.")
        for field,value in state.pending.items():
            if state.get(field) != value:
                st.text(f"{labels[field]}   {state.get(field) or '—'} → {value}")
        apply,new,discard = st.columns(3)
        apply.button("Apply corrections",on_click=resolve_changes,args=(False,))
        new.button("Use as new vehicle",on_click=resolve_changes,args=(True,))
        discard.button("Discard message",on_click=changed)
    st.divider()
    form,overview = st.columns([2,1])
    with form:
        st.subheader("Vehicle record")
        cols = st.columns(2)
        for i,f in enumerate(FIELDS):
            cols[i%2].text_input(labels[f],key=f,max_chars=60,on_change=changed)
        with st.expander("Supported specifications"):
            make = st.selectbox("Browse makes",list(schema["pairs"]),index=None)
            if make:
                st.write(", ".join(schema["pairs"][make]))
            for f in ["transmission","fuel","city"]:
                st.write(labels[f]+" · "+", ".join(schema["categories"][f]))
    valid,issues = validate(state,schema)
    with overview:
        dial("instrument",f"{len(valid)}/8","VALID FIELDS")
        st.caption(f"{len(valid)} of 8 specifications valid")
        for f,issue in issues.items():
            if issue=="Missing":
                st.caption(questions[f])
            else:
                st.warning(labels[f]+" · "+issue)
    if issues or "pending" in state:
        st.button("Calculate valuation",disabled=True)
        return
    x=frame(valid,schema)
    st.write(" · ".join([valid["make"]+" "+valid["model"],str(valid["year"]),valid["city"],
                         valid["fuel"],valid["transmission"],f"{valid['engine']} cc",
                         f"{valid['mileage']:,} km"]))
    make,vehicle = valid["make"],valid["model"]
    if schema["pairs"][make][vehicle]<30 or [valid[k] for k in ["engine","fuel","transmission"]] not in schema["configs"][make][vehicle]:
        st.warning("Limited training support for this vehicle or configuration. Check the details.")
    confirmed=st.checkbox("I confirm all eight specifications",key="confirm")
    if st.button("Calculate valuation",type="primary",disabled=not confirmed):
        try:
            model,meta = resources()
            price,parts=quote(model,x)
            state.result=(price,parts,meta["selected"])
        except (ValueError, OSError):
            st.error("No reliable estimate available. Check the profile and model files.")
    if confirmed and "result" in state:
        price,parts,name=state.result
        a,b=st.columns(2)
        with a:
            dial("valuation",f"PKR {price:,.0f}", "HISTORICAL ASK")
            st.write(f"Estimated listing price · PKR {price:,.0f}")
            st.subheader(f"{price/1e7:.2f} crore" if price>=1e7 else f"{price/1e5:.2f} lakh")
            st.caption(name+" · Condition and trim are unobserved.")
        with b:
            method = "Linear terms" if name == "Linear" else "SHAP"
            st.write(f"{method} · baseline PKR {parts.baseline:,.0f}")
            effects=parts[FIELDS].sort_values(key=abs,ascending=False)
            st.table(pd.DataFrame({"Feature":effects.index,"Change (PKR)":[f"{v:+,.0f}" for v in effects]}))
            st.caption("Signed contributions describe the model. They do not establish cause.")
        ui.range_note(price)
        ui.asking(price,"seller_price")
        ui.evidence(valid)
        ui.waterfall(parts.to_dict())


def analytics():
    metrics=read(OUT/"metrics.json")
    st.title("Model performance")
    st.subheader(metrics["selected"]+" · lowest mean validation MAE")
    st.caption("Direct evaluation · held-out listings · PKR, MSE in PKR², times in seconds")
    cv=pd.read_csv(OUT/"cv.csv")
    scores=pd.DataFrame(metrics["scores"]).rename(columns={"MAE":"Test MAE"})
    scores.insert(1,"Validation MAE",scores.model.map(cv.groupby("model").MAE.mean()))
    st.dataframe(scores,hide_index=True)
    chart("comparison")
    st.write("Grouped cross-validation · training only")
    st.dataframe(cv,hide_index=True)
    chart("residuals")
    st.caption("Symmetric log scales keep large errors visible. Residuals are actual minus predicted.")
    chart("importance")
    st.caption("Permutation measures the change in MAE after shuffling. Mean absolute SHAP summarizes 40 held-out profiles. A signed effect explains one estimate.")
    st.dataframe(pd.read_csv(OUT/"importance.csv",index_col=0))
    imp=pd.read_csv(OUT/"importance.csv",index_col=0)
    metric=st.selectbox("Importance measure",list(imp.columns))
    st.bar_chart(imp[metric],color="#B8B1A3")
    for name in ["price_band","make"]:
        errors=pd.read_csv(OUT/f"errors_{name}.csv").rename(columns={"mean":"MAE","size":"Listings"})
        st.write("Absolute error by "+name.replace("_"," "))
        st.dataframe(errors.sort_values("Listings",ascending=False),hide_index=True)
    band=ai.calibration()
    st.subheader("Separate interval experiment")
    st.write(f"Nominal 90% · held-out {band['coverage']:.2%} · mean width PKR {band['mean_width']:,.0f} · median PKR {band['median_width']:,.0f}")
    st.caption("Grouped training-fold relative errors. Coverage can differ for individual models and future listings.")
    st.subheader("Language extraction and pipeline")
    offline = Path("results/live/offline.json")
    if offline.exists() and read(offline)["model_sha256"] == read(MODELS/"model_metadata.json")["sha256"]:
        st.caption(f"Direct MAE on complete case profiles · PKR {read(offline)['direct_MAE']:,.0f} · no language processing")
    path=Path("results/live/summary.json")
    if path.exists() and read(path)["model_sha256"]==read(MODELS/"model_metadata.json")["sha256"]:
        live=read(path)
        st.write(f"Exact reconstruction {live['exact_rate']:.1%} · {live['complete_predictions']} of {live['complete_cases']} valued")
        if live["complete_predictions"]:
            st.write(f"Matched MAE · direct PKR {live['mean_direct_error']:,.0f} · assisted PKR {live['mean_absolute_error']:,.0f}")
        st.caption(f"{live['requests']} API cases · {live['retry_rate']:.1%} retried · {live['mean_seconds']:.2f} s average including retries. Templated cases have limited scope.")
        with st.expander("Extraction scores and case counts"):
            st.json({k:v for k,v in live.items() if k!="results"})
    else:
        st.info("Live extraction and end-to-end results unavailable. The charts use structured data.")


def market():
    d=read(OUT/"dataset.json")
    m=read(OUT/"metrics.json")
    st.title("Historical listings")
    a,b=st.columns([1,4])
    a.image("assets/wheel.svg",width=145)
    b.subheader(f"{d['shape'][0]:,} listings · {d['distinct']['make']} makes · {d['distinct']['model']} models")
    b.write("Model years 1990–2022 · Listing dates unavailable. Distributions below use cleaned data except where marked.")
    b.write(f"Training {m['train']:,} · Testing {m['test']:,}")
    with st.expander("Rows retained after each cleaning step"):
        st.json(read(OUT/"preprocessing.json"))
    chart("market")
    chart("distributions")
    a,b=st.columns([1,4])
    a.image("assets/engine.svg",width=175)
    b.subheader("Engine, mileage and age")
    b.caption("Log price axes show the long upper tail alongside ordinary listings.")
    chart("patterns")
    chart("outliers")


def system():
    st.title("Inside AxleWorth")
    a,b=st.columns([4,5])
    a.image("assets/architecture.svg",width="stretch")
    b.markdown("""**LLM-Assisted Used Car Price Prediction Using Machine Learning**

Describe one vehicle. Groq returns quoted attributes. Python checks units, categories and supported pairs. You review eight values before inference.

The selected regression model processes the ordered row and estimates a historical asking price. Local contributions explain how the estimate differs from a reference. Condition, trim and current demand are unknown.

**Air University · Kharian Campus**  
Computer Science · BS Cyber Security · BS-CYS-F24A  
5th Semester · Artificial Intelligence Lab · Fall 2026 · Ma'am Amna Shahnawaz

[PakWheels data via Talha Barkaat Ahmad, Kaggle](https://www.kaggle.com/datasets/talhabarkaatahmad/pakistan-used-car-prices-2023) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · filtered and aggregated

[Groq](https://console.groq.com/docs/structured-outputs) · [CatBoost](https://catboost.ai/docs/) · [scikit-learn](https://scikit-learn.org/) · [Streamlit](https://docs.streamlit.io/)""")


    st.subheader("Independent training")
    st.write("Group identical profiles before splitting. Compare Linear Regression, Random Forest and CatBoost on three training folds. Export the lowest validation MAE pipeline after testing. Streamlit loads the reviewed artifact for inference.")
    st.caption("Python · pandas · scikit-learn · CatBoost · Tree SHAP · Groq · Streamlit · Three.js")
    st.write("Groq key configured" if settings()[0] else "Groq unavailable · manual mode")
    with st.expander("Model metadata"):
        st.json(read(MODELS/"model_metadata.json"))


st.sidebar.image("assets/logo.svg",width=185)
st.sidebar.caption("MIDNIGHT SHOWROOM   /   V2")
pages={"01 / Valuation":valuation,
       "02 / AI Concierge":lambda:ui.concierge(resources,read_schema(),reserve,settings),
       "03 / Compare & Simulate":lambda:ui.compare(resources,read_schema()),
       "04 / Analytics":analytics,"05 / Market":market,"06 / System":system}
page=st.sidebar.radio("Navigation",list(pages),key="page",label_visibility="collapsed")
st.sidebar.caption("Historical evidence · PKR")
if page != "01 / Valuation":
    state.pop("result",None)
st.caption("Historical PakWheels asking prices only. No live 2026 prices, verified sales, condition checks, official appraisals or guaranteed resale values.")
try:
    pages[page]()
except (OSError,ValueError):
    st.error("Required local files are missing or unreadable. Check the deployment bundle.")
st.divider()
st.caption("AXLEWORTH.   /   Know the worth behind the wheels.")
