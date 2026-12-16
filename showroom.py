"""Streamlit views shared by the concierge and the comparison desk."""
import pandas as pd
import streamlit as st

import intelligence as ai
from predictor import FIELDS,validate

MATCH="Same make and model. Distance adds year gap / 2, cc gap / 300, km gap / 30,000 and one per city, transmission or fuel mismatch. Zero means exact."
LIMIT="Condition, accidents, maintenance, trim and current demand are unobserved. Near means within 5%."
FIELDS_LABEL=dict(zip(FIELDS,["Make","Model","Year","Engine cc","Transmission","Fuel","Mileage km","City"]))

def waterfall(effects):
    start=effects["baseline"]
    rows=[]
    for k,v in sorted(effects.items(),key=lambda a:-abs(a[1])):
        if k!="baseline":
            rows.append(dict(feature=k,start=start,end=start+v,change=v))
            start+=v
    st.caption(f"Tree SHAP · from PKR {effects['baseline']:,.0f} to {start:,.0f} · model associations only")
    st.vega_lite_chart(pd.DataFrame(rows),dict(mark="bar",height=220,encoding=dict(
        y=dict(field="feature",type="nominal",sort=None,title=None),
        x=dict(field="start",type="quantitative",scale=dict(zero=False),title="PKR"),
        x2=dict(field="end"),color=dict(condition=dict(test="datum.change > 0",value="#D7D5D0"),value="#9C968A"),
        tooltip=[dict(field=k,type="quantitative",format=",.0f") for k in ["start","change","end"]])))

def evidence(p):
    d=ai.comparable(p)
    st.caption(MATCH)
    if d.empty:
        st.info("No historical matches.")
    else:
        st.write(f"{len(d)} nearest historical ads · median PKR {d.price.median():,.0f} · {int((d.distance==0).sum())} exact")
        st.dataframe(d,hide_index=True)

def range_note(price):
    lo,hi=ai.interval(price)
    st.caption(f"90% statistical prediction interval · PKR {lo:,.0f} – {hi:,.0f} · empirical, no guarantee")

def asking(price,key):
    amount=st.text_input("Seller asking price · PKR",placeholder="55 lakh",key=key)
    if amount:
        try:
            st.write(ai.deal(price,ai.money(amount)))
            st.caption(LIMIT)
        except ValueError:
            st.warning("Use PKR, lakh or crore.")

def transfer(p):
    s=st.session_state
    for k in ["pending","last_extraction","result","confirm","description"]:
        s.pop(k,None)
    s.update({k:str(v) for k,v in p.items()})
    s.page="01 / Valuation"

def render(result,i):
    st.write(result["message"])
    if result.get("filters"):
        st.text("Exact filters · "+" · ".join(f"{k} {v}" for k,v in result["filters"].items()))
    if "profile" in result:
        p=result["profile"]
        st.text(" · ".join(f"{FIELDS_LABEL[k]} {v}" for k,v in p.items()))
        if "price" in result:
            st.metric("Historical model estimate",f"PKR {result['price']:,.0f}")
            range_note(result["price"])
            if result["limited"]:st.warning("Limited training support.")
            if "effects" in result:waterfall(result["effects"])
            st.button("Transfer to Valuation",key=f"transfer{i}",on_click=transfer,args=(p,))
    if "rows" in result:
        d=pd.DataFrame(result["rows"])
        st.caption("Historical asking prices in PKR · archived advertisements only")
        if "distance" in d:st.caption(MATCH)
        st.dataframe(d,hide_index=True)
        if "median_PKR" in d:st.bar_chart(d,x="model",y="median_PKR",color="#B8B1A3")
    if "pending" in result:st.text(str(result["pending"]))
    with st.expander("Copy response"):
        st.code(result["message"]+("\nPKR "+format(result["price"],",.0f") if "price" in result else "")+
                ("\n"+pd.DataFrame(result["rows"]).to_string(index=False) if "rows" in result else ""),language=None)

def clear_chat():
    for k in ["chat","context","proposal","chat_last"]:
        st.session_state.pop(k,None)

def concierge(resources,schema,reserve,settings):
    s=st.session_state
    st.title("AxleWorth Intelligence")
    st.write("Your personal automotive concierge.")
    st.caption("English · Roman Urdu · Only historical evidence. Groq receives your message and vehicle context. Avoid personal details.")
    st.button("Clear conversation",on_click=clear_chat)
    history=s.setdefault("chat",[])
    ctx=s.setdefault("context",{})
    for i,(msg,res) in enumerate(history):
        with st.chat_message("user"):st.text(msg)
        with st.chat_message("assistant",avatar=":material/directions_car:"):render(res,i)
    if "proposal" in s:
        a,b,c=st.columns(3)
        replace=b.button("New vehicle")
        apply=a.button("Apply corrections")
        cancel=c.button("Keep previous")
        if apply or replace or cancel:
            proposal=s.pop("proposal")
            if not cancel:
                p={**({} if replace else ctx.get("profile",{})),**proposal}
                res,s.context=ai.execute("value",p,{},resources()[0],schema)
                history.append(("New vehicle" if replace else "Correction",res))
                s.chat=history[-8:]
            st.rerun()
        return
    key,model_id=settings()
    if not key:
        st.info("Chat unavailable. Valuation and Compare work without an API key.")
        return
    query=None
    if not history:
        for sample in ["Mere paas 50 lakh ka budget hai. Automatic sedan chahiye.","Corolla aur Civic compare karo.","Toyota Corolla 2018 ki price kya hogi?"]:
            if st.button(sample):query=sample
    query=st.chat_input("Ask about a car, budget or seller quote",max_chars=800) or query
    if not query:return
    try:
        reserve(query,"chat_last")
        with st.status("Reading your question…") as status:
            name,args=ai.route(query,ctx,key,model_id,{})
            status.update(label={"value":"Validating vehicle specifications…","budget":"Searching historical listings…","compare":"Comparing similar vehicles…"}.get(name,"Checking the evidence…"))
            result,s.context=ai.execute(name,args,ctx,resources()[0],schema)
        if "pending" in result:s.proposal=result["pending"]
        if name=="seller" and "price" in result:result["message"]+=" "+LIMIT
        history.append((query,result))
        s.chat=history[-8:]
        st.rerun()
    except (ValueError,KeyError,TypeError) as error:
        st.warning(str(error) if isinstance(error,ValueError) and str(error).startswith(("Session limit","Extraction is busy","Already extracted","Service limit")) else "Please rephrase with explicit units, try later or use manual entry.")

def compare(resources,schema):
    s=st.session_state
    st.title("Compare & Simulate")
    st.caption("Use up to three complete profiles. Changes stay on this page. No API calls.")
    n=st.radio("Vehicles",[2,3],horizontal=True)
    profiles=[]
    for i,col in enumerate(st.columns(n)):
        with col:
            st.subheader(f"Vehicle {i+1}")
            prefix=f"compare{i}_"
            if st.button("Copy valuation" if not i else "Copy vehicle 1",key=prefix+"copy"):
                for field in FIELDS:s[prefix+field]=s.get(("compare0_" if i else "")+field,"")
            raw={field:st.text_input(FIELDS_LABEL[field],key=prefix+field,max_chars=60) for field in FIELDS}
            valid,issues=validate(raw,schema)
            if issues:st.caption("Check "+", ".join(issues))
            profiles.append(valid)
    if not all(len(p)==8 for p in profiles):return
    model=resources()[0]
    results=[ai.estimate(model,schema,p) for p in profiles]
    st.subheader("Historical estimates · PKR")
    for col,r in zip(st.columns(n),results):
        p=r["profile"]
        col.metric(f"{p['year']} {p['make']} {p['model']}",f"PKR {r['price']:,.0f}",
                   f"{r['price']-results[0]['price']:+,.0f} vs first",border=True,delta_color="off")
    st.table(pd.DataFrame([{**r["profile"],"PKR":round(r["price"]),"Low":round(r["lower"]),"High":round(r["upper"]),"Change vs first":round(r["price"]-results[0]["price"])} for r in results],index=[f"Car {i+1}" for i in range(n)]).T.astype(str))
    st.caption("Low and high are empirical 90% prediction limits. Differences reflect model associations, not causal effects.")
    for i,r in enumerate(results):
        with st.expander(f"Vehicle {i+1} · PKR {r['price']:,.0f} · evidence and SHAP"):
            if r["limited"]:st.warning("Limited training support.")
            evidence(r["profile"])
            if st.checkbox("Calculate SHAP",key=f"effects{i}"):
                waterfall(ai.estimate(model,schema,r["profile"],True)["effects"])
            asking(r["price"],f"ask{i}")
