# SD-01 evaluation questions for SD-03 — no weighted architecture verdict

**Do not select a winning architecture via numerical score while non-compensatory evidence gates are open.** Compare how candidate interventions and tech structures would support *source-qualified* driver scenarios; use `Supported by evidence / Feasible hypothesis / Unknown / Contradicted` not invented measured ratings.

| Driver groups | Candidate choices to examine later | Serious trade-offs to test |
|---|---|---|
| Rights, authority AD-01/02 | central policy checks vs responsibilities carried at each boundary | consistent authorization vs operational complexity, legitimate cross-party collaboration |
| History/status AD-03/04 | append-only decision log vs versioned relational history | audit reconstruction vs query burden and change complexity; no implicit event-sourcing selection |
| Untrusted AI AD-05/06 | deterministic first/human review vs bounded AI support | error cost, rights, latency, labor, false alerts, evaluation independence |
| Failures AD-07 | synchronous interaction vs async queue/reconciliation | ambiguity, retries, duplicate effects; external adapter existence is unknown |
| Adoption AD-08/09 | independent single-firm review (SP-B / bounded C) vs joined multi-party C+ | partner participation friction, net effort, WTP and data rights |
| Policy AD-10 | version-controlled tables vs policy-owned logic vs manual SME | change review and traceability vs development/operating burden |
| Discovery AD-11 | human-source search and structured filters vs AI match candidate | data freshness/provenance, irrelevant options, supplier claims |
| Physical AD-12 | inspection evidence represented as external claim vs claim of verified actual cargo | liability, issuer authenticity and evidence sufficiency |

**Preserved BA07 TB gates:** TB-01 correctness/safety; TB-02 measured operations; TB-03 feasibility/adoption; TB-04 commerciality. These are not empirically passed.
