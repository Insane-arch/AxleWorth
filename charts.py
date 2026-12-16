import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from train import FIG, NUM

SILVER = "#D7D5D0"
METAL = "#9C968A"
plt.rcParams.update({"figure.facecolor":"#141518", "axes.facecolor":"#141518",
                     "axes.edgecolor":"#494b50", "text.color":SILVER, "axes.labelcolor":SILVER,
                     "xtick.color":SILVER, "ytick.color":SILVER, "font.size":10,
                     "axes.spines.right":False, "axes.spines.top":False})


def finish(fig, name):
    fig.tight_layout(pad=2)
    fig.savefig(FIG / (name+".png"), dpi=125)
    plt.close(fig)


def market(raw, d):
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    for ax, f in zip(axes.flat, ["missing", "make", "model", "city"]):
        counts = raw.isna().sum() if f == "missing" else d[f].value_counts()
        counts.nlargest(9).sort_values().plot.barh(ax=ax, color=METAL, ylabel="")
        ax.set(title=f.title(), xlabel="Missing cells (raw)" if f=="missing" else "Listings")
    finish(fig, "market")
    fig, axes = plt.subplots(2, 2, figsize=(12, 7))
    a,b,c,e = axes.flat
    a.hist(d.price, bins=np.geomspace(d.price.min(), d.price.max(), 50), color=METAL)
    a.set(xscale="log", xlabel="Price (PKR, log)", ylabel="Listings")
    d.year.value_counts().sort_index().plot.bar(ax=b, color=METAL, fontsize=7)
    b.set(xlabel="Model year", ylabel="Listings")
    for ax,f in [(c,"fuel"), (e,"transmission")]:
        (d.groupby(f).price.median()/1e6).plot.barh(ax=ax, color=METAL, xlabel="Median (million PKR)")
    finish(fig, "distributions")
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    sample = d.sample(min(5000,len(d)), random_state=42)
    for ax,f,label in zip(axes.flat, NUM, ["Year","Engine (cc)","Mileage (km)"]):
        ax.scatter(sample[f],sample.price,s=4,alpha=.24,color=SILVER)
        ax.set(yscale="log", xlabel=label, ylabel="Price (PKR, log)")
    corr = d[NUM+["price"]].corr()
    ax=axes[1,1]
    ax.imshow(corr,cmap="copper",vmin=-1,vmax=1)
    ax.set(xticks=range(4),yticks=range(4),xticklabels=corr.columns,yticklabels=corr.columns,title="Pearson correlation")
    for i,j in np.ndindex(4,4):
        ax.text(i,j,f"{corr.iloc[j,i]:.2f}",ha="center",color="black" if corr.iloc[j,i]>.15 else "white")
    finish(fig, "patterns")
    fig,(a,b,c)=plt.subplots(1,3,figsize=(14,4))
    c.hist(d.mileage,bins=50,color=METAL)
    c.set(xlabel="Mileage (km)",ylabel="Listings",title="Odometer distribution")
    c.ticklabel_format(style="plain", axis="x")
    c.tick_params(axis="x",labelrotation=30)
    (d.groupby("city").price.median().loc[d.city.value_counts().head(9).index]/1e6).plot.barh(ax=a,color=METAL,xlabel="Median (million PKR)")
    b.scatter(raw.engine, raw.price/1e6,s=6,color=METAL,alpha=.5)
    b.set(xlabel="Raw engine field",ylabel="Price (million PKR)",title="Extreme values before filtering")
    finish(fig,"outliers")


def performance(test, table, predictions, cv, winner):
    fig, axes=plt.subplots(2,2,figsize=(12,7))
    for ax,f in zip(axes.flat,["MAE","RMSE","R2","CV MAE"]):
        vals = cv.groupby("model").MAE.mean().loc[table.model] if f=="CV MAE" else table[f]
        bars=ax.bar(table.model,vals,color=[SILVER if m==winner else METAL for m in table.model])
        ax.bar_label(bars,fmt="%.3f" if f=="R2" else "%.0f")
        ax.margins(y=.2)
        ax.set_ylabel(f if f=="R2" else f+" (PKR)")
    finish(fig,"comparison")
    fig,axes=plt.subplots(3,3,figsize=(13,10))
    y=test.price/1e6
    for j,(name,p) in enumerate(predictions.items()):
        a,b,c=axes[:,j]
        pred=p/1e6
        a.scatter(y,pred,color=SILVER,alpha=.22,s=4)
        a.plot([0,y.max()],[0,y.max()],color=METAL)
        a.set(title=name,xlabel="Actual (M PKR)",ylabel="Estimate (M PKR)",xscale="symlog",yscale="symlog")
        b.hist(y-pred,bins=np.sinh(np.linspace(-8,8,180)),color=METAL)
        b.set(xscale="symlog",yscale="log",xlabel="Actual − estimate (M PKR)",ylabel="Count (log)")
        c.scatter(pred,abs(y-pred),color=METAL,alpha=.28,s=4)
        c.set(xscale="symlog",yscale="symlog",xlabel="Estimate (M PKR)",ylabel="Absolute error (M PKR)")
    finish(fig,"residuals")


def importance(ranks, parts):
    fig,(a,c,b)=plt.subplots(1,3,figsize=(15,5))
    ranks.mean_abs_local_PKR.sort_values().plot.barh(ax=c,color=METAL,xlabel="Mean absolute effect (PKR)",title="Global effects · 40 profiles")
    ranks.permutation_PKR.sort_values().plot.barh(color=METAL,ax=a,xlabel="MAE increase (PKR)")
    local=parts.iloc[0].drop("baseline",errors="ignore").sort_values()
    local.plot.barh(ax=b,color=[SILVER if v>0 else METAL for v in local],xlabel="Contribution (PKR)",title="One held-out profile")
    finish(fig,"importance")
