"""Create original figures directly from experiment files. Requires matplotlib."""
import csv
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
P=Path(__file__).resolve().parent; F=P/"figures"; R=P/"results"
F.mkdir(exist_ok=True)
N="#13263A"; M="#53697C"; T="#087E83"; A="#B36B19"; RED="#B54B53"; BLUE="#3A749F"; GRAY="#8D9BA9"
colors=dict(static=GRAY,reactive=BLUE,blanket=RED,scoped=T)
names=dict(static="Static",reactive="Reactive adaptive",blanket="Blanket hold",scoped="ATLAS scoped hold")
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":12,"axes.spines.top":False,"axes.spines.right":False,"svg.fonttype":"none","figure.facecolor":"white"})
def save(f,name):
 for ext in ("png","svg"):f.savefig(F/(name+"."+ext),dpi=170,bbox_inches="tight",facecolor="white")
 plt.close(f)
def footer(f,t):f.text(.04,.025,t,fontsize=10,color=M)
rows=list(csv.DictReader(open(R/"summary.csv")))
incident=[r for r in rows if r["scenario"]=="incident"]
fig,ax=plt.subplots(figsize=(13.6,7.2));ax.axis("off");ax.set_xlim(0,13.6);ax.set_ylim(0,7.2)
ax.text(.15,6.84,"ATLAS: independent decision at the execution boundary",fontsize=23,weight="bold",color=N)
ax.text(.15,6.38,"Conceptual architecture for financial containment",fontsize=13,color=M)
def box(x,y,w,h,title,body,color):
 ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=.04,rounding_size=.11",facecolor=color+"13",edgecolor=color,linewidth=1.7))
 ax.text(x+w/2,y+h*.68,title,ha="center",va="center",fontsize=13,weight="bold",color=color)
 ax.text(x+w/2,y+h*.28,body,ha="center",va="center",fontsize=11,color=N)
def arrow(a,b):
 ax.annotate("",xy=b,xytext=a,arrowprops=dict(arrowstyle="-|>",color=M,lw=1.7))
box(.15,3.9,2.6,1.32,"Identity & API","Identity, entitlement,\nimmutable intent",N)
box(3.18,3.9,2.7,1.32,"Adaptive policy","Current security context,\nrequest decision",T)
box(6.32,3.9,3.02,1.32,"Execution gate","Fresh risk + independent\napproval verification",A)
box(9.78,3.9,2.85,1.32,"Mock payment rail","Irreversible execution\nboundary",T)
for a,b in [((2.75,4.56),(3.18,4.56)),((5.88,4.56),(6.32,4.56)),((9.34,4.56),(9.78,4.56))]:arrow(a,b)
box(3.18,1.41,2.7,1.35,"Risk signals","Telemetry, posture,\nfraud & SOC events",T)
box(6.32,1.41,3.02,1.35,"Durable HELD state","Bounded hold, review,\nrecheck or expire",A)
box(9.78,1.41,2.85,1.35,"Independent SOC","Alert, audit, review\nand reconciliation",RED)
arrow((4.53,2.76),(4.53,3.9));arrow((7.08,3.9),(7.08,2.76));arrow((8.58,2.76),(8.58,3.9));arrow((9.34,2.08),(9.78,2.08))
ax.text(6.91,3.35,"hold",ha="right",color=M,fontsize=10);ax.text(8.75,3.35,"recheck",color=M,fontsize=10)
ax.text(.15,.53,"Reference architecture, not a reconstruction of a bank's system. The offline prototype models virtual state transitions.",fontsize=11,color=M)
save(fig,"01_ATLAS_reference_architecture")

fig,axs=plt.subplots(1,2,figsize=(13,6.5))
fig.suptitle("Security and availability must be measured together",x=.06,ha="left",fontsize=21,weight="bold",color=N)
pol=[r["policy"] for r in incident]; n=[names[p] for p in pol];ys=range(4)
for ax,v,title,xlabel,fmt in [(axs[0],[float(r["unauthorized_value_mean"])/100000 for r in incident],"Unauthorized executed value","Fictional INR lakh",lambda v:f"{v:.2f}"),(axs[1],[100*float(r["legitimate_completion_mean"]) for r in incident],"Legitimate completion","% of legitimate requests",lambda v:f"{v:.2f}%")]:
 ax.barh(list(ys),v,height=.56,color=[colors[p] for p in pol]);ax.set_yticks(list(ys),n if ax==axs[0] else [""]*4);ax.invert_yaxis();ax.set_xlim(0,max(v)*1.24);ax.grid(axis="x",alpha=.17);ax.set_axisbelow(True);ax.set_title(title,loc="left",fontsize=16,weight="bold",color=N);ax.set_xlabel(xlabel,color=M)
 for i,val in enumerate(v):ax.text(val+max(v)*.025,i,fmt(val),va="center",weight="bold",color=N)
fig.subplots_adjust(left=.22,wspace=.2,right=.94,top=.78,bottom=.17)
footer(fig,"30 paired synthetic incident runs; means over seeds. Gross unauthorized executed value is not net financial loss.")
save(fig,"02_policy_comparison")

lag=list(csv.DictReader(open(R/"detection_lag.csv")))
fig,ax=plt.subplots(figsize=(10,5.7))
for p in ("reactive","scoped"):
 q=[r for r in lag if r["policy"]==p];ax.plot([int(r["lag"]) for r in q],[float(r["unauthorized_value_mean"])/1e5 for r in q],marker="o",lw=2.8,color=colors[p],label=names[p])
ax.set_title("Late signals increase simulated exposure",loc="left",weight="bold",fontsize=20,color=N);ax.set_xlabel("Virtual incident alert delay (minutes)");ax.set_ylabel("Mean unauthorized executed value (INR lakh)");ax.set_xticks([0,4,12,24]);ax.grid(alpha=.18);ax.legend(frameon=False)
fig.subplots_adjust(bottom=.19);footer(fig,"30 paired synthetic seeds per setting. Assumptions are not field-calibrated.")
save(fig,"03_detection_latency")

s=list(csv.DictReader(open(R/"sensitivity.csv")))
fig,ax=plt.subplots(figsize=(10.5,6.4))
for cap,color in [(1,RED),(3,T),(8,BLUE)]:
 q=[r for r in s if int(r["review_capacity"])==cap];x=[float(r["legitimate_p95_delay_mean"]) for r in q];y=[float(r["unauthorized_value_mean"])/1e5 for r in q]
 ax.plot(x,y,"o-",lw=2.4,color=color,label=f"{cap} reviews/min")
 if cap==3:
  for X,Y,row in zip(x,y,q):ax.annotate(f'{row["dwell"]}m dwell',(X,Y),xytext=(6,8),textcoords="offset points",color=color,fontsize=10)
ax.set_title("Longer dwell changes exposure and delay",loc="left",weight="bold",fontsize=20,color=N);ax.set_xlabel("Mean per-run p95 completed legitimate delay (virtual min)");ax.set_ylabel("Mean unauthorized executed value (INR lakh)");ax.grid(alpha=.18);ax.legend(frameon=False);fig.subplots_adjust(bottom=.18)
footer(fig,"30 paired seeds per setting. Delays exclude uncompleted requests; completion must be assessed alongside latency.")
save(fig,"04_dwell_and_review_capacity")

fig,ax=plt.subplots(figsize=(10,5.625));fig.patch.set_facecolor(N);ax.set_facecolor(N);ax.axis("off");ax.set_xlim(0,10);ax.set_ylim(0,5.625)
ax.text(.4,5.05,"ATLAS / RESEARCH NOTE 01",color="#90D4D3",fontsize=15,weight="bold")
ax.text(.4,3.82,"Can time be a\nsecurity control?",color="white",fontsize=34,weight="bold",va="center")
ax.text(.4,2.08,"Continuous authorization\n+ risk-adaptive execution",color="#BDD4E4",fontsize=18,va="center")
ax.add_patch(plt.Circle((8.1,3.15),1.36,fill=False,color="#E5AC58",lw=3))
for i in range(12):
 import math
 a=i*math.tau/12;ax.plot([8.1+1.16*math.sin(a),8.1+1.28*math.sin(a)],[3.15+1.16*math.cos(a),3.15+1.28*math.cos(a)],color="#BDD4E4",lw=1.4)
ax.plot([8.1,8.1,8.74],[4.14,3.15,2.74],color="#E5AC58",lw=4,solid_capstyle="round")
ax.text(.4,.48,"SUMIT MUKHERJEE  |  INDEPENDENT SECURITY ARCHITECTURE RESEARCH",color="#BDD4E4",fontsize=10)
for ext in ("png","svg"):fig.savefig(F/("05_social_cover."+ext),dpi=170,facecolor=N,bbox_inches="tight",pad_inches=.17)
plt.close(fig)
