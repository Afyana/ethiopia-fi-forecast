
# Event Impact Modeling Documentation

## Methodology

### Approach
The event impact model uses a causal inference approach where events (policies, product launches, 
infrastructure investments) are treated as interventions that affect financial inclusion indicators.

### Functional Forms
1. **Step Impact**: Immediate change that persists (e.g., policy changes)
2. **Gradual Ramp-up**: Impact builds over time (e.g., product adoption)
3. **Decay Impact**: Initial boost that fades over time (e.g., promotional campaigns)

### Event-Indicator Association
The association matrix captures which events affect which indicators and by how much, based on:
- Empirical evidence from Ethiopia data
- Comparable country evidence (Kenya M-Pesa, India Aadhaar)
- Expert assessment

### Baseline Trend
A linear baseline trend was fitted to historical account ownership data (2011-2024) to capture 
underlying growth independent of specific events.

## Key Assumptions
1. Event impacts are additive
2. No interaction effects between events
3. Baseline trend continues linearly
4. Event impacts have finite duration (3-year window)

## Limitations
1. Sparse historical data limits validation
2. Event impacts estimated based on limited evidence
3. No seasonality considered
4. Exogenous factors not modeled

## Validation
Model predictions were validated against historical data. While broad patterns match, 
the model tends to smooth out year-to-year variations.

## Sources
- Impact magnitudes derived from Global Findex data analysis
- Lag periods based on observed adoption patterns in Ethiopia
- Comparable evidence from GSMA and World Bank studies
