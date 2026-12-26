"""Model-version diff report: what changed when the coder's model, prompt or codebook changed.

Contents, as the handoff lists them:
  - model ids and run dates of both passes
  - codebook and prompt hashes of both passes
  - per-emotion alpha and mean signed bias, old vs new, and each against the gold set when given
  - scenes whose scores changed beyond ±1
  - relationship-type flips
  - the effect on each headline finding
"""
from .disagreements import find
from .findings import evaluate_pass
from .metrics import agreement


def build(old, new, emotions, film_scenes=None, findings=None, gold=None, n_boot=500):
    films = {c["film_id"] for c in (old, new, gold) if c}
    if len(films) > 1:
        raise ValueError(f"passes come from different films: {sorted(films)}")
    rep = {"passes": {}, "synthetic": bool(old.get("synthetic") or new.get("synthetic") or (gold or {}).get("synthetic"))}
    for label, c in (("old", old), ("new", new)):
        k = c["coder"]
        rep["passes"][label] = {"coder": k["id"], "model_id": k.get("model_id"), "run_date": k.get("run_date"),
                                "temperature": k.get("temperature"), "prompt_id": k.get("prompt_id"),
                                "prompt_hash": k.get("prompt_hash"), "codebook_version": c["codebook_version"],
                                "codebook_hash": c.get("codebook_hash")}
    po, pn = rep["passes"]["old"], rep["passes"]["new"]
    rep["changed"] = [k for k in ("model_id", "prompt_hash", "codebook_version", "codebook_hash") if po[k] != pn[k]]
    rep["old_vs_new"] = agreement([old, new], emotions, n_boot=n_boot)
    if gold:
        rep["vs_gold"] = {"old": agreement([gold, old], emotions, n_boot=n_boot),
                          "new": agreement([gold, new], emotions, n_boot=n_boot)}
    d = find(old, new, emotions, tolerance=1)
    rep["scene_changes_beyond_1"] = [r for r in d["rows"] if r["kind"] != "edge"]
    rep["relationship_type_flips"] = [r for r in d["rows"] if r["kind"] == "edge"]
    if film_scenes is not None and findings is not None:
        fo = evaluate_pass(findings, film_scenes, old, emotions)
        fn = evaluate_pass(findings, film_scenes, new, emotions)

        def effect(o, n):
            if o is None or n is None:
                return "not evaluable: a pass does not cover every scene this finding needs"
            return "unchanged" if o == n else ("lost" if o else "gained")

        rep["findings"] = [{"id": f["id"], "claim": f["claim"], "old": fo[f["id"]], "new": fn[f["id"]],
                            "effect": effect(fo[f["id"]], fn[f["id"]])} for f in findings["findings"]]
    return rep


def to_markdown(rep, emotions, title="Model-version diff"):
    L = [f"# {title}", ""]
    if rep["synthetic"]:
        L += ["> **Synthetic fixture data.** These numbers test the harness; they say nothing about any coder.", ""]
    po, pn = rep["passes"]["old"], rep["passes"]["new"]
    L += ["## Passes", "", "| | Old | New |", "|---|---|---|"]
    for k in ("coder", "model_id", "run_date", "temperature", "prompt_id", "prompt_hash", "codebook_version", "codebook_hash"):
        L.append(f"| {k} | {po[k] if po[k] is not None else '–'} | {pn[k] if pn[k] is not None else '–'} |")
    L += ["", f"Changed: {', '.join(rep['changed']) or 'nothing recorded'}.", ""]
    L += ["## Per-emotion agreement", "",
          "Ordinal Krippendorff's alpha with a bootstrap 95% CI, and mean signed bias (second pass minus first).", ""]
    hdr = "| Measure | Old vs new α | CI | Bias new−old |"
    sep = "|---|---|---|---|"
    if "vs_gold" in rep:
        hdr += " Gold vs old α | Gold vs new α | Bias old−gold | Bias new−gold |"
        sep += "---|---|---|---|"
    L += [hdr, sep]
    on = rep["old_vs_new"]
    rows = [(e, on["emotions"][e], "emotions") for e in emotions] + [(f, on["scales"][f], "scales") for f in ("closeness", "tension")]
    for name, m, group in rows:
        ci = m.get("alpha_ci95")
        line = f"| {name} | {m['alpha'] if m['alpha'] is not None else '–'} | {ci if ci else '–'} | {m.get('mean_signed_bias', '–')} |"
        if "vs_gold" in rep:
            go, gn = rep["vs_gold"]["old"][group][name], rep["vs_gold"]["new"][group][name]
            line += f" {go['alpha'] if go['alpha'] is not None else '–'} | {gn['alpha'] if gn['alpha'] is not None else '–'} | {go.get('mean_signed_bias', '–')} | {gn.get('mean_signed_bias', '–')} |"
        L.append(line)
    rt = on.get("relationship_types")
    if rt:
        L += ["", f"Relationship types (nominal α, primary type): {rt['alpha']}, agreement {rt.get('percent_agreement')}."]
    L += ["", f"## Scene changes beyond ±1 ({len(rep['scene_changes_beyond_1'])})", ""]
    if rep["scene_changes_beyond_1"]:
        L += ["| Scene | Field | Old | New |", "|---|---|---|---|"]
        L += [f"| {r['scene_id']} | {r['field']} | {r['a']} | {r['b']} |" for r in rep["scene_changes_beyond_1"]]
    else:
        L.append("None.")
    L += ["", f"## Relationship-type flips ({len(rep['relationship_type_flips'])})", ""]
    if rep["relationship_type_flips"]:
        L += ["| Pair | Old | New |", "|---|---|---|"] + [f"| {r['field']} | {r['a']} | {r['b']} |" for r in rep["relationship_type_flips"]]
    else:
        L.append("None.")
    if "findings" in rep:
        L += ["", "## Effect on headline findings", "", "| Finding | Old | New | Effect |", "|---|---|---|---|"]
        yn = lambda v: "n/a" if v is None else ("holds" if v else "fails")
        L += [f"| {f['id']}: {f['claim']} | {yn(f['old'])} | {yn(f['new'])} | {f['effect']} |" for f in rep["findings"]]
    return "\n".join(L) + "\n"
