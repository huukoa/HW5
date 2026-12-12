import math

def silver_meal(demand, setup_cost, unit_value, carrying_rate):
    # Assignment rule: include setup, acquisition and carrying cost in each candidate average.
    d=[float(x) for x in demand]
    A,v,r=float(setup_cost),float(unit_value),float(carrying_rate)
    if not d or any(not math.isfinite(x) or x<0 for x in d):
        raise ValueError("Demand must be a non-empty series of finite, nonnegative values.")
    if not all(math.isfinite(x) for x in (A,v,r)) or A<0 or v<0 or r<0:
        raise ValueError("Setup cost, unit value and carrying rate must be finite and nonnegative.")
    h=r*v
    t=0
    schedule,decision_steps=[],[]
    while t<len(d):
        if d[t]==0:
            t+=1
            continue
        candidates=[]
        remaining=len(d)-t
        for m in range(1,remaining+1):
            # Textbook (+,+,0,+) exception: skip the intermediate horizon.
            if (m>=2 and m+1<remaining and d[t+m-2]>0 and d[t+m-1]>0
                    and d[t+m]==0 and d[t+m+1]>0):
                continue
            holding=sum(j*d[t+j]*h for j in range(1,m))
            quantity=sum(d[t:t+m])
            purchase=quantity*v
            average=(A+purchase+holding)/m
            candidates.append({"Periods":m,"Holding cost":holding,"Purchase cost":purchase,
                               "Order quantity":quantity,"Average total cost":average,"Selected":False})
            if len(candidates)>1 and average>candidates[-2]["Average total cost"]:
                break
        chosen=(candidates[-2] if len(candidates)>1 and
                candidates[-1]["Average total cost"]>candidates[-2]["Average total cost"]
                else candidates[-1])
        chosen["Selected"]=True
        m=chosen["Periods"]
        decision_steps.append({"Start period":t+1,"Candidates":candidates})
        schedule.append({"Start period":t+1,"Periods covered":m,"Order quantity":chosen["Order quantity"],
                         "Setup cost":A,"Purchase cost":chosen["Purchase cost"],"Holding cost":chosen["Holding cost"],
                         "Average total cost/period":chosen["Average total cost"]})
        t+=m
    purchase=sum(d)*v
    setup=len(schedule)*A
    holding=sum(x["Holding cost"] for x in schedule)
    return {"schedule":schedule,"decision_steps":decision_steps,"purchase":purchase,
            "setup":setup,"holding":holding,"total":purchase+setup+holding}

def cascade_two_stage(demand,A_R,v_R,A_W,v_W,r):
    if v_R<v_W:
        raise ValueError("Finishing-stage unit value must be at least primary-stage unit value.")
    finishing_value_added=float(v_R)-float(v_W)
    finishing=silver_meal(demand,A_R,v_R,r)
    primary_requirements=[0.0]*len(demand)
    for order in finishing["schedule"]:
        primary_requirements[order["Start period"]-1]=order["Order quantity"]
    primary=silver_meal(primary_requirements,A_W,v_W,r)
    total_demand=sum(float(x) for x in demand)
    purchase_primary=total_demand*float(v_W)
    value_added_finishing=total_demand*finishing_value_added
    costs=[
      {"Stage":"Finishing","Purchase cost":value_added_finishing,"Setup cost":finishing["setup"],
       "Holding cost":finishing["holding"],"Total":value_added_finishing+finishing["setup"]+finishing["holding"]},
      {"Stage":"Primary","Purchase cost":purchase_primary,"Setup cost":primary["setup"],
       "Holding cost":primary["holding"],"Total":purchase_primary+primary["setup"]+primary["holding"]}
    ]
    return {"retailer":finishing,"warehouse":primary,"primary_requirements":primary_requirements,
            "costs":costs,"total_cost":sum(x["Total"] for x in costs),"final_unit_value":float(v_R)}
