# INVENTORY MANAGEMENT  -  ASSIGNMENT 5 EXAM REVIEW

> **Purpose:** Consolidated study notes for Assignment 5. This document follows the uploaded *Inventory and Production Management in Supply Chains*, 4th edition, the uploaded *Chapter 5  -  Multiechelon Inventories* lecture slides, the Assignment 5 handout, and the student's 7-page handwritten solution.
>
> **Source boundary:** No external theory is added. Where the handout, textbook, slides, and handwritten work differ or omit a parameter, the discrepancy is explicitly flagged rather than silently resolved.

## 0. Source map

| Assignment problem | Main textbook source | Lecture-slide source |
|---|---|---|
| P1  -  Time-varying demand; sequential Silver-Meal, two stages | Chapter 5, Section 5.6.1 and Section 5.6.7; Chapter 11, Section 11.3.3; textbook Problem 11.4 | Section 2.2, Multiechelon Stocking Points with Time-Varying Demand |
| P2  -  Probabilistic demand; two-stage serial system | Chapter 11, Section 11.4.1-Section 11.4.2; textbook Problem 11.6 | Section 3.1, Serial System |
| P3  -  Arborescent system, no warehouse stock | Chapter 11, Section 11.4.3.1; textbook Problem 11.9 | Section 3.2, Arborescent System |
| P4  -  Power-of-Two policy | the PO2 development in the lecture slides, Section 4 (single-stage and serial-system material) | Section 4, Power-of-Two Policies; Section 4.1-Section 4.2 |

The book's relevant chapter/page map:
- Chapter 5, *Lot Sizing for Individual Items with Time-Varying Demand*: Section 5.6.1 Silver-Meal (book p. 212 onward); Section 5.6.7 when to use heuristics (p. 219).
- Chapter 11, *Multiechelon Inventory Management*: Section 11.3.3 time-varying demand (p. 496); Section 11.4.2 serial situation (p. 503); Section 11.4.3 arborescent situation (p. 506); Problems 11.4, 11.6 and 11.9 (pp. 527-529).
- The lecture slides contain the PO2 procedure and its single-stage and serial-system extensions.

---

# 1. Problem 1  -  Time-varying demand / Silver-Meal

## 1.1 What the problem asks

A two-stage process has:
- **Primary stage / warehouse (W)**
- **Finishing stage / retailer (R)**

Demand is known but varies by month. The required procedure is the **sequential, unmodified Silver-Meal approach**:
1. Apply Silver-Meal at the finishing stage.
2. Treat the finishing-stage replenishment quantities as requirements for the primary stage.
3. Apply Silver-Meal at the primary stage.
4. Cost out the complete two-stage solution.

This is the sequential approach described in textbook Section 11.3.3. The book explicitly notes that the simple sequential approach does **not** internalize the cost interdependency between the two echelons; the Blackburn-Millen adjustment is a separate approach and is not the method requested in Assignment 5(a).

## 1.2 Silver-Meal criterion

The assignment explicitly requires unit cost to be included in candidate cost. The average candidate measure is:

\\[ TRCUT_t(m)=\\frac{A+v\\sum_{j=0}^{m-1}D_{t+j}+vr\\sum_{j=1}^{m-1}jD_{t+j}}{m}. \\]

The first sum is acquisition cost for all units covered by the candidate order; the second is carrying cost for units held into later periods. Do not remove acquisition cost from the candidate comparison for this assignment.

Apply the textbook Section 5.6.1 zero-demand footnote to the (+,+,0,+) pattern: skip the intermediate candidate horizon and compare the surrounding eligible horizons. Preserve original calendar periods when transferring finishing replenishments to primary requirements.

## 1.3 Assignment data and source discrepancy

Assignment handout demand:

| Month | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Demand (boxes) | 10 | 62 | 12 | 130 | 154 | **122** | 88 | 52 |

The handwritten solution also uses **122** in month 6.

**Source discrepancy:** Textbook Problem 11.4 in the uploaded 4th-edition PDF prints month 6 as **129**, whereas the Assignment 5 handout and the handwritten solution show **122**. For this assignment, retain the handout value 122 unless the instructor explicitly says to use the textbook exercise's 129. Do not mix the two demand patterns.

The textbook Problem 11.4 gives the two-stage parameters:
- Primary/warehouse: (A_W=\$24), (v_W=\$15/box).
- Finishing/retailer: (A_R=\$30), (v_R=\$20/box).
- Carrying charge: (r=0.02\) per month.
- The total setup cost is (A_W+A_R=\$54), matching the single-stage setup figure in the assignment's opening description.

For each stage, the per-period holding rate implied by the stated value and carrying charge is (h=vr). Keep the stage's own unit value when valuing its inventory.

## 1.4 Two-stage calculation workflow and verified result

**Finishing stage (A_R=30, v_R=20):** replenishment schedule: month 1 = 10, month 2 = 74, month 4 = 130, and month 5 = 416. The calendar requirements transferred to the primary stage are (10, 74, 0, 130, 416, 0, 0, 0).

**Primary stage (A_W=24, v_W=15):** replenishment schedule: month 1 = 10, month 2 = 74, and month 4 = 546.

**Cost breakdown:**

| Component | Amount |
|---|---:|
| Primary acquisition cost: 630 x 15 | 9,450.00 |
| Finishing value-added cost: 630 x (20 - 15) | 3,150.00 |
| Finishing setup: 4 x 30 | 120.00 |
| Primary setup: 3 x 24 | 72.00 |
| Finishing holding cost | 186.40 |
| Primary holding cost | 124.80 |
| **Total** | **13,103.20** |

**MATHEMATICALLY DERIVED:** total cost is 9,450 + 3,150 + 120 + 72 + 186.40 + 124.80 = 13,103.20, conditional on the handout parameters and schedules above.

## 2.1 What the problem asks

The system has two stocking points:
- **Lodge (retailer):** demand occurs here; replenishment is delivered from the main tank.
- **Main tank (warehouse):** replenished by tanker truck from the external supplier.

The question asks for the reorder point at each location. This is the two-stage **serial situation** in textbook Section 11.4.2 and Problem 11.6.

The book's model assumptions include:
1. External demand occurs only at the retailer.
2. Forecast errors are normally distributed.
3. Each stage has deterministic replenishment lead time.
4. The retailer lead time begins only when sufficient stock is available at the warehouse.
5. The policy is continuous-review ((s,Q)), with warehouse reorder point based on **echelon inventory position**.

The book assumes centralized control and global demand information for the serial-system procedure.

## 2.2 Reorder-point structure from the book

Retailer / Lodge:

\[
\boxed{s_R=\hat{x}_{L_R}+k_R\sigma_{L_R}}
\tag{11.15}
\]

where:
- \(\hat{x}_{L_R}\): expected demand over the retailer lead time;
- \(\sigma_{L_R}\): standard deviation of forecast errors over that same interval;
- \(k_R\): retailer safety factor.

The book selects (k_R) through the shortage-cost relation:

\[
\boxed{P(Z\ge k_R)=
\frac{Q_R(v_R-v_W)r}{B_2v_RD}}
\tag{11.16}
\]

Warehouse / Main Tank:

\[
\boxed{s_W=\hat{x}_{L_W+L_R}+k_W\sigma_{L_W+L_R}}
\tag{11.17}
\]

where demand protection covers warehouse lead time **plus** retailer lead time.

The warehouse safety factor is determined by:

\[
\boxed{P(Z\ge k_W)=
\frac{Q_R[v_R+(n-1)v_W]r}{B_2v_RD}}
\tag{11.18}
\]

Notation:
- (Q_R): retailer order quantity;
- (Q_W=nQ_R): warehouse order quantity under the nested policy;
- (D): annual demand rate;
- (v_R): retailer unit value;
- (v_W): warehouse unit value;
- (r): annual carrying charge;
- (B_2): fractional shortage charge per unit value per unit short;
- (P(Z\ge k)): upper-tail probability of the standard normal distribution.

**Important distinction:** The warehouse reorder point is based on echelon inventory position, not simply the warehouse's local on-hand quantity. The lead-time horizon also includes (L_W+L_R), because the warehouse must protect the system while its replenishment arrives and stock is then made available to the retailer.

The book notes that the right-hand side of (11.16) is smaller than that of (11.18), so the retailer safety factor is larger than the warehouse safety factor under this model.

## 2.3 Assignment data  -  verify against textbook Problem 11.6

The uploaded textbook's Problem 11.6 gives:
- One-day demand: normal with mean **450 liters** and standard deviation **125 liters**.
- Lodge storage capacity: **4,000 liters**.
- Main-tank capacity: **18,000 liters**.
- Tanker delivery to main tank: **15,000 liters**.
- Truck capacity per trip: **3,000 liters**.
- Main-tank delivered fuel value: **$0.15/liter**.
- Added value for loading, road transport and unloading to lodge: **$0.04/liter**.
- Lodge replenishment lead time: **2 days**, assuming main-tank stock is available.
- Main-tank replenishment lead time: **12 days**.
- Substitute propane cost when Lodge stocks out: **$0.28/liter**.
- Carrying charge: **0.26 $/$/year**.

The assignment handout's text extraction drops several numeric expressions, but these values are visible in the uploaded textbook Problem 11.6. Use the textbook as the source for the omitted figures.

## 2.4 Calculation sequence

1. Identify the Lodge and Main Tank as retailer and warehouse, respectively.
2. Establish the demand mean and standard deviation over each protection horizon.
3. Convert daily demand parameters to the relevant lead-time horizon using the book's demand aggregation assumption. For independent daily forecast errors, the standard deviation over (t) days scales as (sigma_t=\sqrt{t}\sigma_1); verify that this independence/aggregation assumption is the one being used in the worked solution.
4. The book's Eqs. 11.16 and 11.18 use the standard-normal upper-tail probability (P(Z\ge k)=1-\Phi(k)), not the expected-shortage loss function. Here (v_R=0.15+0.04=0.19), and the incremental propane premium is (0.28-0.19=0.09), so (B_2=0.09/0.19=0.473684). This gives (k_R=2.861140,s_R=1{,}405.783) L and (k_W=1.731465,s_W=7{,}109.819) L.
5. Use (11.16) to obtain the upper-tail probability and then (k_R).
6. Calculate (s_R) using (11.15).
7. Use (11.18) to obtain the warehouse upper-tail probability and (k_W).
8. Calculate (s_W) using (11.17), with the combined lead-time horizon.
9. Check that capacity, delivery batch sizes and truck capacity do not invalidate the simplified reorder-point calculation; the textbook asks separately to discuss ignored complexities in Problem 11.6(b).

### Exam checklist  -  P2
- [ ] Identify the retailer and warehouse correctly.
- [ ] Distinguish local inventory position from echelon inventory position.
- [ ] Use 2 days for Lodge replenishment and 12 days for Main Tank replenishment.
- [ ] For warehouse protection, use the combined (L_W+L_R) horizon.
- [ ] Use (B_2=(0.28-0.19)/0.19=0.473684).
- [ ] Use upper-tail normal probability consistently.
- [ ] State the normal-demand and lead-time assumptions.
- [ ] Mention the capacity and batch-size complexities that the simplified model omits.

---

# 3. Problem 3  -  Arborescent system with no stock at the warehouse

## 3.1 What the problem asks

One warehouse serves five retailers. The warehouse is a **break-bulk facility**: it receives a bulk order and immediately distributes the entire receipt to the retailers. It does not hold stock.

This is textbook Section 11.4.3.1, *Arborescent System with No Stock at the Warehouse*, and textbook Problem 11.9.

The book describes this as a periodic-review push system with:
- centralized control;
- global information;
- normally distributed retail demand;
- identical holding and shortage costs across retailers;
- independent demand across retailers.

The warehouse decides:
1. how much to order for the entire system each review period;
2. how to allocate the available quantity to the retailers.

## 3.2 Notation

- (J): number of retailers.
- (R): review period.
- (S): system-wide order-up-to level for the warehouse.
- (B_3): shortage cost per dollar per unit time at the retail level.
- (r): carrying charge per dollar per unit time.
- (L_{RE}): warehouse-to-retailer lead time, assuming stock is available for shipment.
- (L_W): lead time to the warehouse.
- (hat{x}_j): expected demand per period at retailer (j).
- (hat{x}=\sum_{j=1}^{J}\hat{x}_j): total expected system demand per period.
- (sigma_j): standard deviation of demand per period at retailer (j).
- (\sigma=\sum_{j=1}^{J}\sigma_j): sum of retailer standard deviations, as defined in textbook Eq. 11.20.
- (	ilde{\sigma}^2=\sum_{j=1}^{J}\sigma_j^2): system-wide variance when retailer demands are independent.
- (IP_j): inventory position at retailer (j).
- (Z_j): amount allocated/shipped to retailer (j).

## 3.3 Warehouse order-up-to level

The book's exact rule (11.19) is:

\[
\boxed{
\frac{1}{R}\sum_{i=0}^{R-1}
\left\{1-P(Z\ge k_i)\right\}
=
\frac{B_3}{B_3+r}
}
\tag{11.19}
\]

with:

\[
\boxed{
k_i=
\frac{S-(L_W+L_{RE}+1+i)\hat{x}}
{\sqrt{(L_{RE}+1+i)\sigma^2+L_W\tilde{\sigma}^2}}
}
\tag{11.20}
\]

Here, (sigma^2) in the denominator is the per-period variance for the retailer-level demand term as defined in the book's notation; (	ilde{\sigma}^2) is the aggregate system variance. Preserve the distinction between these terms.

The book also gives a simpler approximate rule (11.22), based on one term rather than the full review-period summation:

\[
1-P\!\left(
Z\ge
\frac{S-(L_W+L_{RE}+R)\hat{x}}
{\sqrt{(L_{RE}+R)\sigma^2+L_W\tilde{\sigma}^2}}
\right)
=
\frac{B_3}{B_3+r}.
\tag{11.22}
\]

The textbook explicitly describes (11.22) as less accurate than (11.19).

## 3.4 Allocation rule

The book presents an allocation rule that equalizes the stockout probability in the period when the retailers are most likely to run out. Set the following expression equal across retailers:

\[
\boxed{
\frac{IP_j+Z_j-(L_{RE}+R)\hat{x}_j}
{\sqrt{L_{RE}+R}\,\sigma_j}
=\text{constant for all }j
}
\tag{11.21}
\]

The allocation amounts must also satisfy the available-quantity constraint:

\[
\sum_{j=1}^{J}Z_j=S,
\qquad Z_j\ge0.
\]

Do not confuse:
- (S): system-wide warehouse order-up-to level;
- (IP_j): retailer's inventory position before allocation;
- (Z_j): incremental quantity allocated to retailer (j);
- (IP_j+Z_j): retailer inventory position after allocation.

The target (IP_j+Z_j) is not the same thing as the shipment (Z_j).

## 3.5 Assignment data

| Parameter | Value |
|---|---:|
| Review period (R) | 2 weeks |
| Number of retailers (J) | 5 |
| Shortage-cost rate (B_3) | 0.35 |
| Carrying charge (r) | 0.24 |
| Warehouse-to-retailer lead time (L_{RE}) | 2.5 weeks |
| Lead time to warehouse (L_W) | 2 weeks |
| Weekly demand per retailer | 45 units |
| Weekly standard deviation per retailer | 12 units |

Part (b): three retailers have inventory position 160 units each; the other two have 200 units each.

For the five identical retailers, the book's notation gives:

\[
\sigma=\sum_{j=1}^{5}\sigma_j=5(12)=60,
\qquad
\tilde{\sigma}^2=\sum_{j=1}^{5}\sigma_j^2=5(12^2)=720.
\]

Using the assignment's (L_{RE}=2.5) weeks and (L_W=2) weeks in the full rule (11.19) gives (S=1{,}388.254) units. The handwritten interpolation gives approximately (1{,}388.52), consistent to rounding. For part (b), allocate the full (S): \(\sum_j Z_j=S\). Equalizing (11.21) gives (Z_1=Z_2=Z_3=293.651) and (Z_4=Z_5=253.651) units.

### Exam checklist  -  P3
- [ ] Recognize that the warehouse holds no stock and immediately distributes receipts.
- [ ] Use periodic review, not the serial-system continuous-review rule.
- [ ] Aggregate means by summation.
- [ ] Preserve both book terms: \(\sigma=\sum_j\sigma_j\) and \(\tilde{\sigma}^2=\sum_j\sigma_j^2\).
- [ ] Use (B_3/(B_3+r)) in the warehouse order-up-to equation.
- [ ] Distinguish exact rule (11.19) from approximation (11.22).
- [ ] Apply the equal-stockout-probability allocation rule (11.21).
- [ ] Distinguish target inventory position from shipment quantity.

---

# 4. Problem 4  -  Power-of-Two (PO2) policy

## 4.1 What the problem asks

A central warehouse replenishes five retail stores. Determine the replenishment interval for each store and the central warehouse under a **Power-of-Two** policy, using a base planning period of two weeks.

The PO2 policy restricts each replenishment interval to an integer power of two times the base planning period: (T_i=T_L2^{k_i}), (k_i\ge0). The lecture derives the single-stage cost rule and a separate serial-system extension. For this five-store exercise, follow the handwritten node calculations using echelon holding costs and the two adjacent feasible PO2 candidates for each location.

## 4.2 Single-stage foundation

For a location with:
- annual demand rate (lambda);
- fixed ordering cost (A);
- unit holding cost (h) per unit per year;

the cycle-time cost has the familiar form:

\[
Z(T)=\frac{A}{T}+\frac{h\lambda}{2}T.
\]

The unconstrained economic cycle time is obtained by minimizing (Z(T)). The lecture slides express the holding component using (g=\tfrac12h\lambda).

PO2 then restricts the cycle time to:

\[
T=T_L2^k,\qquad k\in\{0,1,2,\ldots\},
\]

where (T_L) is the base planning period.

The slide procedure chooses the admissible power-of-two interval with the lowest relevant cost; it is not arbitrary rounding to the nearest integer. The slides state that the PO2 worst-case cost is within 6% of the unconstrained optimal interval cost.

## 4.3 Echelon holding-cost calculation

Use the lecture's echelon valuation:
- Warehouse holding cost per unit-year: (h_W=r_Wv_W=0.10(35)=3.5).
- Store physical holding cost per unit-year: (h_R=r_Rv_R=0.20(45)=9.0).
- Incremental store-echelon holding cost: (h_R'=h_R-h_W=9.0-3.5=5.5).
- The warehouse uses (h_W=3.5).

For each store use (g_i=\tfrac12D_ih_i'); for the warehouse use (g_W=\tfrac12D_Wh_W). Minimize (A_i/T_i+g_iT_i) over feasible PO2 intervals (T_i=2(2^k)) weeks. The incremental store value added is (45-35=10) dollars per unit; the warehouse value is 35 dollars per unit.

## 4.4 Assignment data

Annual demand:
- Store 1: 200 units/year
- Store 2: 300 units/year
- Store 3: 200 units/year
- Store 4: 400 units/year
- Store 5: 500 units/year
- Total warehouse throughput: 1,600 units/year

Cost parameters:
- Store holding-charge rate: 0.20.
- Unit value entering a store: $45/unit.
- Warehouse holding-charge rate: 0.10.
- Unit value entering the warehouse: $35/unit.
- Warehouse fixed ordering cost: $600.
- Store fixed ordering costs: $150 for stores 1, 2 and 3; $250 for store 4; $300 for store 5.
- Base planning period: (T_L=2) weeks.
- Year length: 52 weeks.

**Data transcription note:** The handout's last demand row says "500 at store 2" apparently repeating the store number. The intended fifth location is Store 5, consistent with the five-store statement and the handwritten solution's five-store structure.

## 4.5 Calculation workflow and verified PO2 intervals

1. Use annual demand (D_i) and 52 weeks per year.
2. Calculate (h_W=3.5) and each store's incremental echelon holding cost (h_i'=5.5).
3. Calculate (g_i=\tfrac12D_ih_i') and (T_i^*=\sqrt{A_i/g_i}\times52) weeks.
4. Evaluate the two adjacent feasible PO2 intervals around (T_i^*) and select the lower annual-cost choice.

| Node | (g_i) | (T_i^*) (weeks) | Selected PO2 interval |
|---|---:|---:|---:|
| Store 1 | 550 | 27.156 | 32 weeks |
| Store 2 | 825 | 22.173 | 16 weeks |
| Store 3 | 550 | 27.156 | 32 weeks |
| Store 4 | 1,100 | 24.790 | 32 weeks |
| Store 5 | 1,375 | 24.289 | 32 weeks |
| Central warehouse | 2,800 | 24.071 | 32 weeks |

Using incremental purchase values ($10 per store unit and $35 per warehouse unit), the sum of the displayed annual node costs is approximately **$79,020.67/year**. The selected warehouse interval of 32 weeks is a power-of-two multiple of every store interval (32 or 16 weeks), so the resulting set also satisfies the nested PO2 relation.

### Exam checklist  -  P4
- [ ] Use 52 weeks per year.
- [ ] Use gross values to derive echelon holding costs: store $45, warehouse $35.
- [ ] Use store incremental holding cost (9-3.5=5.5), not the full store holding cost 9.
- [ ] Use the correct fixed cost for each location and the two-week base period.
- [ ] Compare the two adjacent feasible PO2 intervals for each node.
- [ ] Use incremental store value added ($10/unit) and warehouse value ($35/unit) in the cost breakdown.
- [ ] Report all six intervals (five stores plus warehouse).

---

# 5. Cross-problem comparison

| Feature | P1 Silver-Meal | P2 Serial stochastic | P3 Arborescent | P4 PO2 |
|---|---|---|---|---|
| Demand | Known, time-varying | Random, normal forecast errors | Random, normal retail demand | Known annual rates |
| Review/control | Period-by-period lot sizing | Continuous review ((s,Q)) | Periodic review | Stationary cycle intervals |
| Network | Two-stage serial process | Two-stage serial | One warehouse, many retailers; warehouse holds no stock | Central warehouse and five stores |
| Main decision | When and how much to replenish | Reorder points | System order-up-to level and allocation | Replenishment interval at every node |
| Core method | Silver-Meal heuristic | Equations (11.15)-(11.18) | Equations (11.19)-(11.21) | Echelon holding costs and PO2 candidate comparison |

## 6. Common exam traps

1. **Mixing serial and arborescent systems.** P2 is a two-stage serial system; P3 is a warehouse-to-many-retailers arborescent system with no warehouse stock.
2. **Mixing continuous review and periodic review.** P2 uses ((s,Q)); P3 uses periodic review; P4 chooses stationary replenishment intervals.
3. **Using local stock instead of echelon inventory position.** The serial warehouse reorder point is explicitly based on echelon inventory position.
4. **Adding lead times incorrectly.** In P2, the warehouse protection horizon includes (L_W+L_R). In P3, use the book's (L_W) and (L_{RE}) terms in the specified equations.
5. **Collapsing the two arborescent variance terms.** The book defines \(\sigma=\sum_j\sigma_j\) and separately \(\tilde{\sigma}^2=\sum_j\sigma_j^2\).
6. **Confusing (S), (IP_j), (Z_j).** In P3 these represent different quantities.
7. **Treating Silver-Meal as globally optimal.** It is a heuristic based on average relevant cost per period.
8. **Treating PO2 as simple rounding.** Compare the two adjacent feasible powers of two using the echelon holding-cost coefficient.

---

# 7. Source and evidence register

## Primary course sources
- *Inventory and Production Management in Supply Chains*, 4th edition:
  - Chapter 5, Section 5.6.1 and Section 5.6.7.
  - Chapter 11, Section 11.3.2, Section 11.3.3, Section 11.4.2, Section 11.4.3.1.
  - Problems 11.4, 11.6, 11.9.
- *Chapter 5  -  Multiechelon Inventories* lecture slides:
  - Section 2.2 multiechelon time-varying demand;
  - Section 3.1 serial system;
  - Section 3.2 arborescent system;
  - Section 4 PO2, including single-stage and serial-system material.
- Assignment 5 handout.
- Student's seven-page handwritten solution scan.

## Evidence labels used in this review
- **SOURCE-SUPPORTED:** formula, assumption or definition stated in the uploaded textbook/lecture slides.
- **MATHEMATICALLY DERIVED:** algebraic or numerical consequence of stated source data and assumptions.
- **MATHEMATICALLY DERIVED:** a result recalculated from the assignment inputs and the cited equations.
- **UNRESOLVED:** a source discrepancy or ambiguous interpretation that must remain explicit rather than being guessed.

## Known source discrepancies to preserve
1. P1 month 6 demand: Assignment and handwritten scan = 122; textbook Problem 11.4 = 129. Use 122 for this assignment.
2. P1 prior implementation incorrectly included purchase cost in the Silver–Meal candidate average. The textbook comparison uses setup plus carrying cost per period; purchase/value-added cost is accounted for separately. The corrected sequential schedule is (84,0,0,130,154,122,140,0) at both stages, with total cost $12,925.20.
3. P2: the handwritten reorder points are reproduced by the textbook upper-tail probability equations and B2=(0.28-0.19)/0.19=0.473684; the expected-shortage loss function is not the equation used in Section 11.4.2.
4. P3: Assignment 5 and the handwritten work use L_RE=2.5 and L_W=2; textbook Problem 11.9 lists L_W=2.5 and L_R=2. This solution follows the assignment labels.
5. P4 handout labels the 500-unit annual demand as "store 2" again; the five-store structure and handwritten table indicate this is Store 5.
6. Some equation objects are omitted from the handout text extraction. Matching textbook exercises supply missing numerical inputs, while explicit assignment values take precedence.
---

## Study priority

Learn the model structure and assumptions first, then memorize the decision equations and their inputs:
1. P1: Silver-Meal average relevant cost and two-stage sequential flow.
2. P2: serial-system reorder points and echelon inventory position.
3. P3: arborescent system-wide order-up-to level and equal-stockout-probability allocation.
4. P4: echelon holding costs and adjacent PO2 interval comparison.

The numerical schedules and outputs above have been recalculated against the assignment data, lecture equations and textbook definitions. The P3 handwritten interpolation differs from the exact root only by rounding.
