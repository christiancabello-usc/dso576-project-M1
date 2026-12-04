# 2. Cases: does the app help real people with real decisions?

## Scope and evidence used in every case

The [CVS Evening Loss-Prevention Navigator](https://dso576-project-m1.streamlit.app/) is a first-pass investigation tool. It ranks **charged LAPD offense rows** for shoplifting (NIBRS 23C) and robbery (120) that occurred from 18:00 through 23:59. It is not a count of distinct police reports, CVS incidents, actual crime, individual-store risk, or the effect of a guard. The current committed source snapshot has 471,285 offense rows with unique offense IDs; the app ships a privacy-minimized subset of the two included offense codes.

The five cases below cover regional, district, store, vendor-supervision, and deliberately difficult store-hours decisions. All use the live app where their saved screenshot and selection remain reproducible. Cases marked **refresh before final PDF** contain screenshots or numbers recorded against an earlier app/data state and must be rerun on the current live app before submission.

### How to read the personas

All five people are fictional. **Assumption to confirm** marks a proposed CVS workflow, the person’s authority, or an internal input for which the team has no open evidence. It must be confirmed with the intended CVS user before it is described as current practice. Statements about the app’s controls and limits are checked against the [committed view source](src/view.py); statements about public rows are supported by the [LAPD NIBRS dataset](https://data.lacity.org/d/k7nn-b2ep). The [CVS careers page](https://jobs.cvshealth.com/us/en/in-store) establishes only that the relevant loss-prevention role titles are career paths, not how a named person currently decides. The [BLS guard profile](https://www.bls.gov/ooh/protective-service/security-guards.htm) and [California BSIS training guidance](https://www.bsis.ca.gov/industries/g_train.shtml) support the general guard-work context in Case 4.

| Persona | Decision | App role | Verdict |
| --- | --- | --- | --- |
| Ana, regional loss-prevention manager | Which areas/districts deserve quarterly guard-budget investigation | Citywide prioritization | Useful triage; not a store assignment |
| Maya, district asset-protection manager | Which Topanga districts to investigate before proposing coverage | Local district shortlist | Useful triage; not a CVS-store recommendation |
| Rita, Wilshire store manager | Whether to request additional security for one store | Context for a local request | Incomplete without verified store evidence |
| Jordan, vendor operations supervisor | Where to send mobile evening support visits | Cross-Area supervisory routing | Useful first pass; needs post/visit context |
| Elena, district leader | Whether one Central CVS should close at 10 p.m. | Difficult edge case | Not fit for this question without an hour split |

## Case 1 — Ana: regional quarterly allocation

### Person, situation, and alternatives

Ana is a fictional regional loss-prevention manager in Los Angeles. **Assumption to confirm:** she reviews an evening-security budget quarterly, can propose an investigation shortlist to leadership, and currently combines manager input with monthly/internal reports. The cited CVS careers page supports the role family only; it does not verify those steps. For the same public-data comparison, she could use the [City offenses portal](https://data.lacity.org/d/k7nn-b2ep) or [Crosstown’s public products](https://xtown.la/); their trade-offs are compared in Part 1.

### App in use and interpretation

For this **proposed** workflow, Ana selects all 21 Areas, a stated comparison period, and a visible ranking measure. The app then gives a reproducible starting list; its source confirms that it ranks reported 23C/120 offense rows, not loss dollars, CVS exposure, or the expected benefit of a guard. The rows are district-wide and can include non-CVS locations; the dataset/app do not supply CVS locations, current guard posts, store hours, or internal shrink.

**Required confirmation before a guard decision (not a claim about current CVS practice):** verify whether CVS operates in the district, affected-store count, internal incident evidence, existing coverage, and cost. The optional verified store-mapping upload can connect a district to candidate stores but cannot replace those checks.

**Verdict:** Ana is better off with the app for a transparent, citywide investigation shortlist than with manual public-data filtering alone. It is not sufficient to allocate guards to individual stores. The saved Ana case's Hollywood screenshot, older app URL, and reported values are **refresh before final PDF** evidence; they refer to a prior deployment/data state and should not be presented as current live-app results.

## Case 2 — Maya Chen: Topanga district follow-up

### Person, situation, and alternatives

Maya is a fictional district asset-protection manager for stores served by Topanga. **Assumption to confirm:** she holds a weekly review and can turn a district shortlist into a possible coverage recommendation. A store-level decision would need a verified location, internal incident evidence, coverage, costs, and manager observations; no public CVS source establishes that these are Maya’s actual inputs.

### App in use and interpretation

In the proposed workflow, Maya selects Topanga, a named period, and Combined offenses without treating a reporting district as a CVS store. The app displays charged-offense rows by district and warns when no verified mapping is loaded. That is public context for questions to ask locally—not a per-store rate, distinct-incident count, or guard-effectiveness estimate.

**Required confirmation before any coverage recommendation:** verify a CVS location and the relevant internal evidence; then use the app alongside store records, manager input, staffing information, and an optional mapping. The proposed check is to recompute `shoplifting + robbery = combined` for the selected live table.

**Verdict:** Maya is better off with the app as a Topanga investigation shortlist, not as an automatic guard-placement system. Her saved July–September 2026 screenshot and numbers are **refresh before final PDF**: the current course snapshot ends July 2026 and the current “most recent complete quarter” label must be reviewed before use.

## Case 3 — Rita: single-store security request

### Person, situation, and alternatives

Rita is a fictional on-site CVS store manager in Wilshire. **Assumption to confirm:** she can request added evening coverage at a store-safety review and begins with employee concerns, internal incidents, loss, customer complaints, current coverage, and an approval process. Public sources do not verify CVS’s report fields or approval path. The app can add surrounding public-offense context, but its source/data cannot show that an offense happened at Rita’s CVS.

### App in use and interpretation

For the proposed review, Rita first verifies her store’s LAPD reporting district, then selects its Area, an explicit period, and Combined offenses. The resulting rank is context only: it is a public shoplifting/robbery count in the selected evening period, not store incidents or a prediction that a guard will work. A high district rank can coexist with no CVS store in the district; a low rank can coexist with a serious store-specific problem.

**Verdict:** Rita is better off only when she combines the app with exact location verification, store incident history, employee concerns, hours, current coverage, and costs. The saved Rita case intentionally leaves its screenshot and district values blank, so it is **not final evidence** until a verified live selection and screenshot are added. Its proposed follow-up is an optional store-request evidence checklist that preserves the ranking while documenting the required local checks.

## Case 4 — Jordan Kim: vendor-supervisor route

### Person, situation, and alternatives

Jordan is a fictional Los Angeles operations supervisor for a CVS security vendor. **Assumption to confirm:** CVS uses a contracted vendor, Jordan can prioritize mobile-supervisor visits, and those visits include training, post-order checks, and incident-report support. The BLS and BSIS sources support the general facts that guard work/training include protecting people/property, observation, documentation, communication, site-specific procedures, and reporting; they do not establish this CVS-vendor workflow.

### App in use and interpretation

For the proposed route-planning workflow, Jordan selects all 21 Areas, **Previous 12 months (Aug 2025–Jul 2026)**, and **Robbery first**. The app returns one combined cross-Area top-10 list. In the committed course snapshot, the filter retains 5,152 qualifying charged-offense rows: 77th Street district 1239 is first with 16 shoplifting rows, 23 robbery rows, and 39 combined rows. The next four robbery-first rows are Central 0162 (22 robberies), Rampart 0246 (21), Rampart 0245 (21), and Hollywood 0648 (20).

This ranking is a public geographic signal for a proposed route, not a guard-performance measure, CVS-specific incident, active-post record, staffing record, or estimate of a visit’s value. **Required confirmation before routing:** vendor schedules, post orders, guard reports, store locations/hours, past visits, travel time, and manager concerns.

**Verdict:** Jordan is better off with the repeatable citywide triage list than with manual filtering alone, but must not use it to assign a guard or infer that a high-ranked district automatically needs a visit. Proposed CR-11 is an optional, non-personal upload of guard-post and supervisor-visit status; it would add routing context without changing the public-offense ranking.

## Case 5 — Elena Ruiz: difficult store-hours edge case

### Person, situation, and alternatives

Elena is a fictional CVS District Leader responsible for a downtown CVS in Central reporting district 0161. **Assumption to confirm:** the store is in 0161, she conducts a quarterly store-hours review, can recommend a 10 p.m. rather than midnight close, and reviews sales, internal incidents, staff/manager input, asset-protection advice, and public LAPD data. The source material does not verify those CVS-specific steps; it only motivates why a store-hours decision needs information beyond a public crime count.

### App in use and interpretation

For the analytical test, Elena selected Central, Previous 12 months (Aug 2025–Jul 2026), Combined offenses, and no store mapping. The live app showed Central with 103 shoplifting, 221 robbery, and 324 combined evening rows; district 0161 was ranked first with 59 shoplifting, 10 robbery, and 69 combined rows. The source case independently split the same qualifying rows: all 69 of 0161’s rows occurred from 18:00–21:59, with zero from 22:00–23:59. Across Central, only 81 of 324 rows were after 10 p.m., and 79 were robberies.

The app's default 18:00–24:00 count therefore does **not** measure the decision Elena is considering: closing only changes 22:00–24:00. A low late count can also mean that stores are closed, not that the period is safe. Sales, customers, late-shift staffing, internal incidents, and neighboring-store hours remain essential.

**Verdict:** Elena is not better off using the current default ranking to decide store hours; it can direct her toward the opposite conclusion. CR-12 proposes a part-of-evening control and a visible late-evening column. CR-13 proposes correcting or relabeling the “most recent complete quarter” option, which currently can display July only rather than three months. These changes preserve the default guard-planning view while preventing a misleading use for Elena and other users.

## Cross-case conclusion

The app is useful when a manager needs a transparent, reproducible **district-level investigation priority** for evening shoplifting and robbery. It is not a store-level risk score, a guard-placement recommendation, a causal estimate of guard impact, or a tool for decisions about narrower hours without an appropriate filter. **Assumption/recommended confirmation, not a claim about current CVS practice:** a store-level decision needs verified CVS locations, internal incident and loss evidence, store hours, staff/manager input, coverage, schedules, costs, and—where relevant—vendor information. The difficult Elena case shows why a correct count can still answer the wrong decision question.

Before exporting `validation.pdf`, refresh the marked Ana, Maya, and Rita live-app evidence. Use screenshots captured from the published app with the selections visible and replace any superseded URL, period, or count.
