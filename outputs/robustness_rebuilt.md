# Robustness checks (rebuilt data, ACE, ASO, 1980-2025)

## Removing the trend

Sensitivities per K (RSST / RN34), then shares of the observed ln(ACE) trend.

| Approach | trop: beta | trop: shares | satl60: beta | satl60: shares |
|---|---|---|---|---|
| time_term | 1.06 / -0.13 | 98% / 13% | 0.78 / -0.29 | 91% / 29% |
| detrended_time_term | 1.06 / -0.13 | 98% / 13% | 0.78 / -0.29 | 91% / 29% |
| detrended_no_time_term | 1.08 / -0.12 | 99% / 12% | 0.78 / -0.28 | 91% / 28% |
| ols_detrended_log | 1.17 / -0.17 | 108% / 17% | 0.76 / -0.35 | 89% / 35% |
| highpass_ols | 1.36 / -0.15 | 125% / 15% | 0.84 / -0.35 | 98% / 35% |
| first_difference_ols | 1.20 / -0.16 | 111% / 16% | 0.67 / -0.32 | 78% / 32% |
| none | 1.02 / -0.13 | 94% / 14% | 0.73 / -0.28 | 85% / 29% |

## Record ending in 2020

- trop: ln(ACE) trend +0.162/decade; shares 76% / 9%; Pacific total 25%
- satl60: ln(ACE) trend +0.162/decade; shares 87% / 21%; Pacific total 25%
