import json
from unittest.mock import patch
from xml.etree import ElementTree
from zipfile import ZipFile

import numpy as np
import pytest
from streamlit.testing.v1 import AppTest

import evaluate as ev
import train as t
from predictor import FIELDS, MODELS, digest, frame, load, quote, validate
from test_llm import TEXT, response, REPLY

RAW = dict(make="Toyota", model="Corolla", year=2018, engine="1.6L", mileage="85k km",
           city="Lahore", fuel="Petrol", transmission="auto")


@pytest.fixture(scope="module")
def schema():
    return json.loads((MODELS/"feature_schema.json").read_text())


def test_integrity():
    raw=t.read()
    assert raw.shape==(77878,14) and digest(t.DATA)==t.SHA
    assert raw.addref.is_unique and raw.duplicated(FIELDS).sum()==6715
    d,counts=t.clean(raw)
    assert counts["complete"]==71955 and len(d)==71886
    assert d.price.max()==529000000 and d.duplicated(FIELDS).any()
    assert len(t.clean(t.pd.concat([raw,raw.head()]))[0])==len(d)


def test_groups():
    from compare_colab import membership
    train,test,folds=t.split(t.clean(t.read())[0])
    assert membership(train)!=membership(test)
    assert len({membership(train.iloc[b]) for _,b in folds})==3
    assert (len(train),len(test))==(57547,14339)
    assert set(train.addref).isdisjoint(test.addref)
    assert sorted(np.concatenate([b for _,b in folds]))==list(range(len(train)))
    assert t.pd.read_csv(t.OUT/"cv.csv").groupby("model").size().eq(len(folds)).all()


def test_metrics():
    assert t.metrics([2,4],[1,5])==dict(MAE=1,MSE=1,RMSE=1,R2=0,MAPE_pct=37.5)


def test_schema(schema):
    x=frame(dict(RAW,make="Toyota Indus",model="corola",city="lhr"),schema)
    assert list(x.columns)==FIELDS and x.iloc[0].tolist()==["Toyota","Corolla",2018,1600,"Automatic","Petrol",85000,"Lahore"]
    assert len(validate(dict(make="Toyota",model="Corolla",year=2018,city="Lahore"),schema)[0])==4
    assert frame(RAW | dict(make="Pak Suzuki", model="Wagon R"),schema).model.item()=="Wagon"


@pytest.mark.parametrize("change",[{"model":"Civic"},{"fuel":"Steam"},{"year":2026},{"engine":-1},
                                   {"mileage":1000001},{"transmission":"Unknown"},{"make":"Imaginary"}])
def test_bad_profile(schema,change):
    with pytest.raises(ValueError):
        frame(RAW|change,schema)


def test_model(schema):
    model,meta=load()
    cases=json.loads(ev.CASES.read_text())
    assert len(cases)>=30
    cv=t.pd.read_csv(t.OUT/"cv.csv")
    assert meta["selected"]==cv.groupby("model").MAE.mean().loc[t.NAMES].idxmin()
    x=frame(RAW,schema)
    price,parts=quote(model,x)
    assert price==pytest.approx(load()[0].predict(x)[0])
    assert list(parts.index)==FIELDS+["baseline"]
    assert parts.sum()==pytest.approx(price,abs=.01)
    encoder=t.build("Linear")[0]
    assert encoder.fit_transform(x).shape[1]==8
    assert encoder.transform(x.assign(city="Unknown")).shape[1]==8


def test_exports():
    with ZipFile("AxleWorth-results.zip") as z:
        assert z.testzip() is None
        assert all(z.read(name) == t.Path(name).read_bytes() for name in z.namelist())
        assert {"results/metrics/comparison.csv","results/figures/residuals.png",str(ev.CASES.as_posix())}<=set(z.namelist())
    for name in ["architecture","engine","instrument","logo","valuation","vehicle","wheel"]:
        ElementTree.parse("assets/"+name+".svg")


def test_evaluation_denominators(schema, tmp_path, monkeypatch):
    cases=json.loads(ev.CASES.read_text())
    _,test,_=t.split(t.clean(t.read())[0])
    monkeypatch.setattr(ev,"LIVE",tmp_path/"mock.json")
    def simulate(text,key,model,stats):
        stats["attempts"]=1
        if text==cases[0]["text"]:
            raise ValueError("mock failure")
        case=next(c for c in cases if c["text"]==text)
        return dict.fromkeys(FIELDS) | case.get("expected", {"make":"Honda","model":"Corolla"})
    with patch.object(ev,"extract",simulate):
        report=ev.evaluate(cases,test,schema,"mock","mock")
    assert report["failure_rate"]==pytest.approx(1/34)
    assert report["exact_rate"]==pytest.approx(23/24)
    assert report["complete_predictions"]==23
    assert report["mean_direct_difference"]==pytest.approx(0,abs=.01)
    assert report["missing_rate"]==report["unsupported_rate"]==1
    assert report["hallucination_rate"]==0 and report["absent_slots_checked"]==16
    assert report["coverage"]==pytest.approx(23/24)
    assert report["MAE_delta"]==pytest.approx(0,abs=.01)


@pytest.mark.parametrize("name", ["AxleWorth-Windows.ipynb", "AxleWorth.ipynb"])
def test_notebook_portable(name):
    import ast
    cells=json.loads(t.Path(name).read_text(encoding="utf8"))["cells"]
    source="\n".join("".join(c["source"]) for c in cells if c["cell_type"]=="code")
    local={"train","charts","evaluate","llm_backend","predictor","streamlit"}
    for node in ast.walk(ast.parse(source)):
        if isinstance(node,ast.ImportFrom):
            assert node.module not in local
        if isinstance(node,ast.Import):
            assert all(alias.name not in local for alias in node.names)
    if name=="AxleWorth-Windows.ipynb":
        platform=("files.upload()", "kagglehub.dataset_download","drive.mount","userdata.get")
    else:
        platform=("colab_markers","kernel.getpass","fixture_hash","execution.json")
        code=[c for c in cells if c["cell_type"]=="code"]
        assert [c["execution_count"] for c in code]==list(range(1,26))
        assert not any(o["output_type"]=="error" for c in code for o in c["outputs"])
    for feature in (*platform,"AxleWorth-Colab-Results.zip","model.fit(","GroupShuffleSplit","tempfile.mkdtemp"):
        assert feature in source
    assert "secrets.toml" not in source and "D:\\" not in source


def test_assets_and_secrets():
    for name in ["showroom.html","three.min.js","THREE-LICENSE.txt","LICENSES.md"]:
        assert (t.Path("assets/3d")/name).stat().st_size>0
    ignores=t.Path(".gitignore").read_text().splitlines()
    assert set(["kaggle.json",".env",".env.*",".streamlit/secrets.toml"])<=set(ignores)


def test_missing_viewer_after_warm_render():
    at=start()
    assert not any("preview unavailable" in c.value for c in at.caption)
    original=t.Path.read_text
    def unavailable(path,*args,**kwargs):
        if path.name=="showroom.html":
            raise FileNotFoundError
        return original(path,*args,**kwargs)
    with patch.object(t.Path,"read_text",unavailable):
        at.run()
        assert not at.exception
        assert any("preview unavailable" in c.value for c in at.caption)
        assert len(at.text_input)==8


def start():
    at=AppTest.from_file(str(t.Path("app.py").resolve()),default_timeout=40).run()
    assert not at.exception
    return at


def calculate(at):
    at.checkbox(key="confirm").check().run()
    next(b for b in at.button if b.label=="Calculate valuation").click().run()
    assert not at.exception and at.session_state.result[0]>0


def test_manual():
    at=start()
    assert at.button[-1].disabled
    for f,v in RAW.items():
        at.text_input(key=f).input(str(v))
    at.run()
    calculate(at)
    at.text_input(key="year").input("").run()
    assert "result" not in at.session_state and at.button[-1].disabled
    for name in ["04 / Analytics","05 / Market","06 / System"]:
        at.radio[0].set_value(name).run()
        assert not at.exception
    at.radio[0].set_value("01 / Valuation").run()
    assert at.text_input(key="make").value=="Toyota"


def test_assisted():
    partial={f:REPLY[f] if f in ["make","model","year","city"] else None for f in FIELDS}
    rest={f:None if partial[f] else REPLY[f] for f in FIELDS}
    with patch("llm_backend.settings",return_value=("mock","mock")),patch("requests.post",side_effect=[response(content=partial),response(content=rest)]) as post:
        at=start()
        for i,text in enumerate(["2018 Toyota Corolla Lahore", "1.6L automatic petrol 85 hazar km"]):
            at.text_area[0].input(text).run()
            at.button[0].click().run()
            assert not at.exception and at.button[-1].disabled
            if not i:
                assert sum(bool(at.text_input(key=f).value) for f in FIELDS)==4
        calculate(at)
        assert post.call_count==2


def test_public_extraction_limits():
    with patch("llm_backend.settings",return_value=("mock","mock")), patch("requests.post",return_value=response()) as post:
        at=start()
        at.text_area[0].input(TEXT).run()
        at.button[0].click().run()
        at.text_area[0].input(TEXT.upper()).run()
        at.button[0].click().run()
        assert "Already extracted" in at.warning[0].value
        at.session_state.extractions=10
        next(b for b in at.button if b.label=="New valuation").click().run()
        at.text_area[0].input("Toyota Corolla").run()
        at.button[0].click().run()
        assert "Session limit" in at.warning[0].value
        assert post.call_count==1 and len(at.text_input)==8


def test_conflicting_followup():
    reply = dict.fromkeys(FIELDS)
    reply["year"] = "2019"
    with patch("llm_backend.settings",return_value=("mock","mock")),patch("requests.post",return_value=response(content=reply)):
        at=start()
        at.text_input(key="year").input("2018").run()
        at.text_area[0].input("2019").run()
        at.button[0].click().run()
        assert at.text_input(key="year").value=="2018"
        assert "conflicts" in at.warning[0].value
        next(b for b in at.button if b.label=="Discard message").click().run()
        assert at.text_input(key="year").value=="2018" and "pending" not in at.session_state


def test_repeated_descriptions_and_corrections():
    import streamlit as st
    st.cache_resource.clear()
    roman = "Mere paas Toyota Corolla 2018 hai, automatic petrol, 1800cc, 15 hazar km chali hai, Lahore mein."
    civic = "Honda Civic 2019, automatic petrol, 1500cc, 42 hazar km, Karachi."
    replies = [REPLY, dict(REPLY,engine="1800cc",mileage="15 hazar km"),
               dict(REPLY,make="Honda",model="Civic",year="2019",engine="1500cc",mileage="42 hazar km",city="Karachi"),
               dict(dict.fromkeys(FIELDS),mileage="20 hazaar km"),
               dict(dict.fromkeys(FIELDS),make="Toyota",model="Corolla")]
    def click(label):
        next(b for b in at.button if b.label==label).click().run()
        assert not at.exception

    def submit(text):
        at.text_area[0].input(text).run()
        click("Extract Specifications")
        assert "result" not in at.session_state and at.button[-1].disabled

    with patch("llm_backend.settings",return_value=("mock","mock")), patch("requests.post",side_effect=[response(content=r) for r in replies]):
        at=start()
        submit(TEXT)
        calculate(at)
        submit(roman)
        assert at.text_input(key="mileage").value=="15000"
        assert at.text_input(key="engine").value=="1800"
        assert not at.checkbox(key="confirm").value
        calculate(at)
        submit(civic)
        assert [at.text_input(key=f).value for f in FIELDS]==["Honda","Civic","2019","1500","automatic","petrol","42000","Karachi"]
        calculate(at)
        submit("Correction, 20 hazaar km")
        assert at.text_input(key="mileage").value=="42000" and not at.checkbox
        click("Apply corrections")
        assert at.text_input(key="mileage").value=="20000"
        assert at.text_input(key="model").value=="Civic"
        calculate(at)
        submit("Toyota Corolla")
        click("Use as new vehicle")
        assert at.text_input(key="make").value=="Toyota"
        assert all(not at.text_input(key=f).value for f in FIELDS[2:])
        click("New valuation")
        assert not at.text_area[0].value and all(not w.value for w in at.text_input)
        assert "last_extraction" not in at.session_state and at.session_state.extractions==5


def test_schema_corruption(tmp_path,monkeypatch):
    import predictor
    monkeypatch.setattr(predictor,"MODELS",tmp_path)
    (tmp_path/"model_metadata.json").write_text('{"schema_sha256":"wrong"}')
    (tmp_path/"feature_schema.json").write_text("{}")
    with pytest.raises(ValueError,match="checksum"):
        predictor.read_schema()


def test_colab_review_requires_remote_record(tmp_path,monkeypatch):
    import compare_colab as review
    monkeypatch.setattr(review,"REMOTE",tmp_path)
    with ZipFile(tmp_path/"AxleWorth-Colab-Results.zip","w") as z:
        z.writestr("results/metrics/metrics.json","{}")
    with pytest.raises(KeyError,match="execution.json"):
        review.compare()

