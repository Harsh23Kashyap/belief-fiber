# Belief Fiber — prospective protocol v1

Sealed before scorer implementation or evaluation outcomes. Exact finite-agent companion to Rodriguez et al., EMNLP2026, Eqs1–8/Theorem1. No model training or empirical FLORA reproduction. The paper already acknowledges the residual approximation; no novelty or theorem-error claim.

## Frozen cohort

Three responses A,B,C. Six nontrivial validity states A,B,C,AB,AC,BC, in that order. Exclude no-valid and all-valid states so both conditional answer-selection policies normalize. This is an explicit restricted finite-agent setting, not the paper's informal full-support-on-all-Boolean-states discussion. All six states have positive mass in the primary authored agents. The theorem's needed marginal0<pV<1 and positivepG,pG' hold here; exact identity verified rather than claiming a full rational-agent/LLM reproduction.

For frequency weights q>0, within each state v, pi_i(v)=v_i q_i/sum_j v_jq_j and pi'_i(v)=(1-v_i)q_i/sum_j(1-v_j)q_j. Both policies use the SAME q, isolating competition/co-occurrence rather than changing their base surface weights.

All six-vector integer weights in{1,2}^6, excluding all2 because it normalizes to the all1law:63unique primary priors after normalization. Three qvectors(1,1,1),(1,2,4),(4,2,1):189primary configurations,567response-pair comparisons. Pair orderAB,AC,BC. Priors formed by dividing integer weights by their sum. No outcome-dependent filters. No randomness/seed; exhaustive fixed census and stopping rule all189configs+controls. Only this finite authored family, not a sampled distribution of real models.

## Faithful baseline kernel

Compute V_i=sum_v p_vv_i, G_i=sum_v p_vpi_i(v), H_i=sum_v p_vpi'_i(v), where H denotes the paper's incorrect-answer generator pG'. Compute r_i=E[pi'_i|v_i0]/E[pi_i|v_i1] directly, and verify V_i/(1-V_i)=(G_i/H_i)r_i exactly. Rank by G_i/H_i, equivalent to paper Eq8logG−logH, as baseline with omitted residual; also retain rawG ranking and trueV oracle. Exact rational comparisons govern, not rounded logs. Classify strict reversals, broken oracle ties, created baseline ties and exact agreement separately. Identity baseline and approximation are distinct outputs.

## Substantive extension: inverse feasible-belief certificate

Treat only q and observable G,H as given. Recover the polytope F={z>=0:sumz1, sumzpi_i=G_i, sumzpi'_i=H_i for allthreei}, using all six declared states and fixed policies. No Vconstraint is supplied. Enumerate all vertices in exact rational arithmetic via independent-column support bases of rankr. Save coefficient matrix/rank, every unique vertex, G,H invariants and sharp minima/maxima of V_i and each difference V_i−V_j over F. Attach an achieving vertex to every bound. Since F is a bounded polytope and objectives are linear, vertices prove sharp bounds for all laws in F, not just the original63priors. Boundary vertex laws may have zeros; original primary priors are allpositive. This does not fit an LLM or estimate its latent beliefs.

Report pair categories: certified-positive iflo>0; certified-negative ifhi<0; exact-tie iflo=hi=0; weak-nonnegative iflo0<hi; weak-nonpositive iflo<hi0; observationally-ambiguous iflo<0<hi. An ambiguous pair has two exact witness laws with identical G,H and opposite validator rankings. Do not conflate a bound touching zero with a strict reversal. Primary hypothesis: some nonuniform-qcases admit such opposite rankings. If none do, report the null without tuning the family.

## Controls

True originalV must fall in all marginal bounds and each true pair difference in its sharp interval. All strict certificates must agree with every feasible vertex and the original prior. Global frequency scaling q→7q leaves all policies/observables/bounds unchanged. Reverse response labels A↔C maps the cohort to itself, including qmirror, priors and pair signs; verify every mapped configuration. Fixed-cardinality strong controls: q=(1,1,1), seven normalized{1,2}^3priors excludingall2 on singletonstates and seven on pairstates,14controls. Each has residual r common across responses, so corrected ratio must preserve all validator order/ties. Control matrices/scopes distinct from189primary denominator. No confidence intervals or pvalues for a deterministic census.

## Independent validation, replay, failures

Runner enumerates feasible support bases. Independently written checker obtains an affine nullspace from equations, intersects all combinations of zero-coordinate facets to enumerate endpoints/vertices, and compares exact full vertex sets, sharp intervals, witness laws, minimal-index ties, cohort and direct conditional-expectation identities. Independently reconstruct policies, not import runner functions. Check uniform-q and scaled-q controls, response reversal and all fourteen fixed-cardinality laws. Planted corruptions: changed observable, negative/changed vertex mass, wrong bound endpoint, missing primary case; all must be rejected. Save complete raw rational outputs, environment, commands, timings, first failures and deviations. Same-environment byte-identical replay to separate path; no fresh environment claim without actual run.

## Endpoints and interpretation

Primary count: strict observationally-ambiguous pairs out of567 and affected configs out of189. Report byq, all category counts and duplicate-observable families. Secondary: source-adjusted and raw-generator strict reversals against originalV, tie categories, interval widths and number of vertices. Direct theorem identity all567response checks (three per189case) must pass. No observed model scores, no empirical accuracy/calibration/causal claim, no assertion that FLORA training fails. A single finite ambiguity witness establishes ambiguity only in the declared inverse model. A positive result makes the unobserved residual inspectable; a null result bounds this family. Original source residual caveat remains beside findings.

Working app concept: Belief Fiber. Keep observed G,H fixed while moving between two saved feasible belief laws and showing how validator marginals/rankings and residuals change. Display exact same-observable certificate, selected pair's sharp range, six validity-state masses, raw/adjusted/oracle comparison, all189case census and real JSON/CSV exports. Explicit saved arithmetic, no live model inference. Allinvalid/empty/loading/error/recovery and desktop/phone/export checks required before publication. No public acquired paper assets, private email or credentials.
