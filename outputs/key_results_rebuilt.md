# Key results (rebuilt data, ASO, trop20, 1980-2025)

Trends: RSST +0.130 K/dec, RN34 -0.141 K/dec
corr(RSST, RN34): raw -0.54, detrended -0.51
corr(RN34, CPC RONI): 0.996

| Metric | beta RSST | beta RN34 | obs ln trend/dec | RSST share | RN34 share |
|---|---|---|---|---|---|
| ACE | 1.058 | -0.133 | 0.140 | 98% | 13% |
| HU | 0.865 | -0.152 | 0.103 | 109% | 21% |
| MH | 0.925 | -0.211 | 0.194 | 62% | 15% |
| TS | 0.632 | -0.073 | 0.172 | 48% | 6% |

RN34-only beta (ACE): -0.30/K
Mediation: gamma -0.17, 18% of RSST trend via Pacific, Pacific total share 31%

ACE variants (RSST / RN34 share):
  satl        52% /   33%
  JASO        76% /   12%
  trop30      87% /   18%
  cpc_roni    98% /   13%
ACE by start year (RSST / RN34 share):
  1970-2025   66% /    5%
  1975-2025   71% /   10%
  1980-2025   98% /   13%
  1985-2025  102% /   19%

Block bootstrap (5/50/95%, ln units per decade):
  trop ACE RSST [0.047 0.134 0.296] RN34 [-0.009  0.017  0.052] obs [0.043 0.162 0.259] P(RSST>RN34)=0.97 P(RN34>0)=0.88
  trop TS  RSST [0.034 0.082 0.175] RN34 [-0.001  0.01   0.028] obs [0.128 0.191 0.249] P(RSST>RN34)=0.98 P(RN34>0)=0.92
  trop HU  RSST [0.041 0.109 0.238] RN34 [0.001 0.02  0.048] obs [0.045 0.125 0.194] P(RSST>RN34)=0.97 P(RN34>0)=0.96
  trop MH  RSST [0.031 0.122 0.267] RN34 [-0.003  0.026  0.078] obs [0.076 0.212 0.334] P(RSST>RN34)=0.88 P(RN34>0)=0.93
  satl ACE RSST [0.012 0.065 0.156] RN34 [0.011 0.045 0.086] obs [0.043 0.162 0.259] P(RSST>RN34)=0.66 P(RN34>0)=0.98
  satl TS  RSST [0.    0.038 0.107] RN34 [0.006 0.029 0.053] obs [0.128 0.191 0.249] P(RSST>RN34)=0.61 P(RN34>0)=0.98
  satl HU  RSST [0.017 0.062 0.146] RN34 [0.01  0.046 0.082] obs [0.045 0.125 0.194] P(RSST>RN34)=0.66 P(RN34>0)=0.98
  satl MH  RSST [0.007 0.063 0.147] RN34 [0.012 0.056 0.108] obs [0.076 0.212 0.334] P(RSST>RN34)=0.55 P(RN34>0)=0.98

Non-overlapping decomposition of the ACE trend (shares of the observed trend):
Atlantic net of Pacific + Pacific total (direct + via RSST) + fitted time term.
  trop   Atl. 80% + Pac. total 31% + time term -11% = 100% (Pac. direct 13%)
  satl60 Atl. 90% + Pac. total 30% + time term -16% = 104% (Pac. direct 29%)
5-95% ranges (components / point observed trend), by bootstrap block length L:
  trop   L= 3: atl_indep [28%, 178%], pac_total [5%, 63%], pac_direct [-4%, 38%], resid [-96%, 80%]; P(Pac. total > 0) = 0.98
  trop   L= 5: atl_indep [22%, 182%], pac_total [7%, 63%], pac_direct [-6%, 37%], resid [-109%, 82%]; P(Pac. total > 0) = 0.98
  trop   L= 7: atl_indep [20%, 202%], pac_total [5%, 66%], pac_direct [-7%, 40%], resid [-127%, 83%]; P(Pac. total > 0) = 0.98
  trop   L=10: atl_indep [12%, 235%], pac_total [7%, 64%], pac_direct [-12%, 37%], resid [-177%, 86%]; P(Pac. total > 0) = 0.98
  satl60 L= 3: atl_indep [31%, 189%], pac_total [5%, 63%], pac_direct [5%, 56%], resid [-113%, 85%]; P(Pac. total > 0) = 0.98
  satl60 L= 5: atl_indep [24%, 217%], pac_total [6%, 61%], pac_direct [5%, 53%], resid [-132%, 86%]; P(Pac. total > 0) = 0.98
  satl60 L= 7: atl_indep [21%, 248%], pac_total [6%, 64%], pac_direct [5%, 54%], resid [-165%, 88%]; P(Pac. total > 0) = 0.98
  satl60 L=10: atl_indep [16%, 279%], pac_total [7%, 62%], pac_direct [5%, 51%], resid [-207%, 88%]; P(Pac. total > 0) = 0.98

ACE sensitivities by estimator (RSST, RN34):
  trop   Gamma GLM [ 1.15 -0.19], OLS ln(ACE) [ 1.17 -0.17]
  satl60 Gamma GLM [ 0.78 -0.36], OLS ln(ACE) [ 0.76 -0.35]

Out of sample (fit 1950-79): beta RN34 0.01 (alone -0.12) -> Pacific share of the 1980-2025 trend: direct -1%, total 12%
