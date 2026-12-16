"""Run once with a private key. Results exclude prompts, headers and raw responses."""
import json,time
from statistics import mean,median
from intelligence import DATA,route,execute,market
from predictor import load,read_schema,frame,digest
from llm_backend import settings
from pathlib import Path

CASES=Path("tests/assistant_cases.json")
FULL=dict(make="Toyota",model="Corolla",city="Lahore",year=2018,mileage=85000,engine=1600,transmission="Automatic",fuel="Petrol")

def main():
    key,model_id=settings()
    assert key
    model,_=load()
    schema=read_schema()
    rows=[]
    ctx={}
    out=DATA/"evaluation.json"
    for i,case in enumerate(json.loads(CASES.read_text()),1):
        text,expected,want,*mode=case
        if mode!=["continue"]:
            ctx=dict(profile=FULL,intent="value") if mode==["full"] else {}
        row=dict(case=i,expected=expected,attempts=0,routing=False,arguments=False,executed=False)
        start=time.perf_counter()
        try:
            name,args=route(text,ctx,key,model_id,row)
            row.update(tool=name,args=args,routing=name==expected,
                       arguments={k:str(v).lower() for k,v in args.items()}=={k:str(v).lower() for k,v in want.items()})
            result,ctx=execute(name,args,ctx,model,schema)
            row["executed"]=True
            if mode==["missing"]:
                row["clarified"]="issues" in result and "price" not in result
            checks=[]
            if "price" in result:
                checks.append(abs(model.predict(frame(result["profile"],schema))[0]-result["price"])<.01)
            if "median" in result:
                data=market()
                for k,v in result["filters"].items():
                    data=data[data.price<=v] if k=="budget" else data[data[k].astype(str).str.lower()==str(v).lower()]
                checks.append(len(data)==result["count"] and data.price.median()==result["median"])
            for item in result.get("rows",[]):
                d=market()
                if "median_PKR" in item:
                    d=d[d.model.str.lower()==item["model"].lower()]
                    checks.append(d.price.median()==item["median_PKR"] and len(d)==item["ads"])
                else:
                    for k,v in item.items():
                        if k!="distance":d=d[d[k]==v]
                    checks.append(len(d)>0)
            if checks:row["grounded"]=bool(all(checks))
        except (ValueError,KeyError,TypeError) as e:
            row["failure"]=type(e).__name__
        row["seconds"]=round(time.perf_counter()-start,3)
        rows.append(row)
        print(i,row.get("tool"),row.get("http"),flush=True)
        if row["attempts"]:time.sleep(17)
    report=dict(model=model_id,fixture=digest(CASES),cases=len(rows),requests=sum(r["attempts"] for r in rows),
                seconds_mean=mean(r["seconds"] for r in rows),seconds_median=median(r["seconds"] for r in rows))
    for k in ["routing","arguments","executed","clarified","grounded"]:
        report[k]=[sum(r.get(k,False) for r in rows),sum(k in r for r in rows)]
    print(report)
    out.write_text(json.dumps(dict(report,rows=rows),indent=2))

if __name__=="__main__":main()
