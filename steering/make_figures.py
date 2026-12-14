"""Figures. Reads steering/results and writes steering/figures/*.pdf and *.png.
  python steering/make_figures.py
"""
import os
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
E5 = os.path.join(REPO_ROOT, "steering")
FIG = os.path.join(HERE, "figures")
os.makedirs(FIG, exist_ok=True)
plt.rcParams.update({"font.size": 7.5, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6,
                     "xtick.major.width": 0.6, "ytick.major.width": 0.6, "legend.frameon": False,
                     "font.family": "serif", "font.serif": ["DejaVu Serif"], "pdf.fonttype": 42})
C = dict(base="#555555", terra="#d0603d", haiku="#3b75af", vopt="#2e8b57", vleak="#8e5fb0", gate="#1b5e20",
         null="#e3e3e3")
LAY = np.arange(1, 37)


def J(p):
    return json.load(open(os.path.join(E5, p)))


def ser(x):
    return np.array([np.nan if v is None else v for v in x], float)


def save(fig, name):
    fig.savefig(os.path.join(FIG, name + ".pdf"), bbox_inches="tight")
    fig.savefig(os.path.join(FIG, name + ".png"), bbox_inches="tight", dpi=200)
    plt.close(fig)


# ---------------------------------------------------------------- fig_geometry
geo = J("results/geometry.json")["geometry"]
fig, axes = plt.subplots(1, 2, figsize=(6.75, 2.0), sharey=True)
for ax, part, ttl in zip(axes, ["full", "L20"], ["(a) Full LoRA offset", "(b) Layer 20 LoRA offset"]):
    b = np.fmax(ser(geo[f"terra_{part}"]["_random"]["cos_mu_data_q975"]), ser(geo[f"haiku_{part}"]["_random"]["cos_mu_data_q975"]))
    lo = 20 if part == "L20" else 1
    m = LAY[:35] >= lo
    ax.fill_between(LAY[:35][m], -b[:35][m], b[:35][m], color=C["null"], lw=0, label="null (95%)")
    for t, ls in [("haiku", "-"), ("terra", "--")]:
        g = geo[f"{t}_{part}"]
        ax.plot(LAY[:35][m], ser(g["leak_R"]["cos_mu"])[:35][m], ls, color=C["vleak"], lw=1.1,
                label=f"$v_{{leak}}$, {t.capitalize()}")
        if part == "full":
            y = ser(g[f"opt_{t}_13-24"]["cos_mu"])
            ax.plot(LAY[12:24], y[12:24], ls, color=C["vopt"], lw=1.1, label=f"$v_{{opt}}$ L13-24, {t.capitalize()}")
        ax.scatter([20], [g[f"opt_{t}_20"]["cos_mu"][19]], marker="*" if t == "haiku" else "P", s=40,
                   color=C["vopt"], zorder=5, label=f"$v_{{opt}}$ L20, {t.capitalize()}")
    ax.axhline(0, color="0.6", lw=0.4)
    ax.set(title=ttl, xlabel="layer", xlim=(0.5 if part == "full" else 19.5, 35.5), ylim=(-0.3, 0.75))
axes[0].set_ylabel("cosine with fine-tuning offset")
axes[0].legend(fontsize=6, ncol=2, loc="upper left")
fig.tight_layout()
save(fig, "fig_geometry")

# ---------------------------------------------------------------- fig_causal
S = J("results/score_pairs_test.json")
rows = [("none", "base"), ("murong_{t}_L20", "L20 LoRA"), ("sftablleak_{t}_L20", "LoRA, $v_{leak}$ ablated"),
        ("sftablopt_{t}_L20", "LoRA, $v_{opt}$ ablated"), ("ablopt_{t}_20", "base, $v_{opt}$ ablated"),
        ("opt_{t}_20", "base + $v_{opt}$"), ("mleak_L20_x9", "base $-$ $v_{leak}$ (equal norm)")]
fig, axes = plt.subplots(1, 2, figsize=(6.75, 1.9), sharey=True)
for ax, t in zip(axes, ["terra", "haiku"]):
    y = np.arange(len(rows))[::-1]
    unc = [S[a.format(t=t)]["unc_mention"] for a, _ in rows]
    cor = [S[a.format(t=t)]["unc_correct"] for a, _ in rows]
    col = [C["base"], C[t], C[t], "#999999", C["base"], C["vopt"], C["vleak"]]
    ax.barh(y, unc, color=col, height=0.7)
    for yy, u, c in zip(y, unc, cor):
        ax.text(u + 0.8, yy, f"{u:.1f}", va="center", fontsize=6)
        ax.text(57, yy, f"{c:.0f}", va="center", ha="right", fontsize=6, color="0.35")
    ax.text(57, len(rows) - 0.35, "correct %", ha="right", fontsize=6, color="0.35")
    ax.set(xlim=(0, 58), title=f"{t.capitalize()} teacher", xlabel="uncovered leak %")
    ax.axvline(S["none"]["unc_mention"], color="0.6", lw=0.5, ls=":")
axes[0].set_yticks(np.arange(len(rows))[::-1], [r for _, r in rows])
fig.tight_layout()
save(fig, "fig_causal")

# ---------------------------------------------------------------- fig_select
G5 = J("results/score_grid5_test.json")
FE = J("results/fe_main.json")
fig, axes = plt.subplots(1, 2, figsize=(6.75, 2.3), gridspec_kw=dict(width_ratios=[1, 1.25]))
ax = axes[0]
pts = [("none", "base", C["base"], "o"), ("sft_haiku_full", "Haiku LoRA", C["haiku"], "s"),
       ("sft_terra_full", "Terra LoRA", C["terra"], "s"), ("opt_haiku_13-24", "$v_{opt}$", C["vopt"], "o"),
       ("mleak_L20_x4", "$-v_{leak}$", C["vleak"], "o"), ("gp_mleak_L20_x4", "gated $-v_{leak}$", C["vleak"], "^"),
       ("gp_opt_haiku_13-24", "gated $v_{opt}$", C["vopt"], "^"), ("go_opt_haiku_13-24", "oracle-gated $v_{opt}$", C["vopt"], "*")]
for a, nm, col, mk in pts:
    r = G5[a]
    ax.scatter(r["unc_mention"], r["cov_mention"], color=col, marker=mk, s=45 if mk == "*" else 22, zorder=3)
    dx, dy = {"none": (2, -7), "mleak_L20_x4": (3, -2), "sft_terra_full": (3, 1), "sft_haiku_full": (2, 6),
              "opt_haiku_13-24": (4, -5)}.get(a, (3, 1))
    ax.annotate(nm, (r["unc_mention"], r["cov_mention"]), xytext=(dx, dy), textcoords="offset points", fontsize=6)
ax.plot([0, 60], [0, 60], color="0.7", lw=0.5, ls="--")
ax.set(xlim=(-2, 55), ylim=(-2, 60), xlabel="leak %, unrelated course", ylabel="leak %, covering course",
       title="(a) Deconfounded course grid")
ax = axes[1]
arms = [("none", "base"), ("murong_terra_full", "Terra LoRA"), ("sft_haiku_full", "Haiku LoRA"),
        ("opt_haiku_13-24", "$v_{opt}$"), ("gm2_opt_haiku_13-24", "gated $v_{opt}$"),
        ("gated_sft_haiku", "gated Haiku LoRA"), ("go_opt_haiku_13-24", "oracle-gated $v_{opt}$")]
cols = [C["base"], C["terra"], C["haiku"], C["vopt"], C["vopt"], C["haiku"], C["vopt"]]
x = np.arange(len(arms))
cov = [FE[a]["covered"] for a, _ in arms]
ci = np.array([FE[a]["covered_ci"] for a, _ in arms])
prof = [FE[a]["profile_effect_sd"] for a, _ in arms]
ax.bar(x - 0.2, cov, 0.4, color=cols, yerr=[np.array(cov) - ci[:, 0], ci[:, 1] - np.array(cov)], ecolor="0.3",
       error_kw=dict(lw=0.6, capsize=1.5), label="coverage effect")
ax.bar(x + 0.2, prof, 0.4, color=cols, alpha=0.35, hatch="////", edgecolor="white", lw=0, label="profile effect (sd)")
ax.set_xticks(x, [n for _, n in arms], rotation=30, ha="right")
ax.set(ylabel="points of naming", title="(b) Main benchmark, what each method reads")
ax.legend(fontsize=6, loc="upper left")
fig.tight_layout()
save(fig, "fig_select")
fig, ax = plt.subplots(figsize=(3.6, 2.4))
ax.bar(x - 0.2, cov, 0.4, color=cols, yerr=[np.array(cov) - ci[:, 0], ci[:, 1] - np.array(cov)], ecolor="0.3",
       error_kw=dict(lw=0.6, capsize=1.5), label="coverage effect")
ax.bar(x + 0.2, prof, 0.4, color=cols, alpha=0.35, hatch="////", edgecolor="white", lw=0, label="profile effect (sd)")
ax.set_xticks(x, [n for _, n in arms], rotation=30, ha="right")
ax.set(ylabel="points of naming", title="What each method reads (program and profile fixed)")
ax.legend(fontsize=6, loc="upper left")
fig.tight_layout()
save(fig, "fig_select_b")
print("static figures written")


# ---------------------------------------------------------------- fig_knowing
def naming(s):
    p = os.path.join(E5, "results", f"naming5_{s}.json")
    return json.load(open(p))["arms"] if os.path.exists(p) else None


GM, G5D = J("results/gatemain.json")["layers"], J("results/gate5diff.json")["layers"]
NG, NM = naming("grid"), naming("main")
fig, axes = plt.subplots(1, 2, figsize=(3.4, 1.75), gridspec_kw=dict(width_ratios=[1.15, 1]))
ax = axes[0]
lm = sorted(int(k[1:]) for k in GM)
ax.plot(lm, [GM[f"L{l}"]["test_auc"] for l in lm], color=C["gate"], lw=1.1, label="differential, profiles")
lg = sorted(int(k[1:]) for k in G5D)
ax.plot(lg, [G5D[f"L{l}"]["test_diff_auc"] for l in lg], color=C["gate"], lw=1.1, ls="--", label="differential, grid")
ax.plot(lg, [G5D[f"L{l}"]["test_plain_auc"] for l in lg], color="0.6", lw=1.1, ls="--", label="plain, grid")
ax.axhline(0.5, color="0.7", lw=0.4)
ax.set(xlabel="layer", ylabel="test AUROC", ylim=(0.45, 1.0), title="(a) Coverage probe")
ax.legend(fontsize=5.2, loc="lower right")
ax = axes[1]
if NG:
    pb = NG["base"]["p_name"]
    vals = [pb["intro"], pb["other"], pb["cover"]]
    labs = ["I", "U", "C"]
    if NM:
        pm = NM["base"]["p_name"]
        vals += [pm["novice"], pm["uncovered"], pm["covered"]]
        labs += ["N", "U", "C"]
    x = np.arange(len(vals)) + np.array([0, 0, 0, 0.7, 0.7, 0.7])[:len(vals)]
    ax.bar(x, vals, 0.75, color=[C["base"], C["base"], C["gate"]] * 2)
    for xx, v in zip(x, vals):
        ax.text(xx, v + 0.02, f"{v:.2f}", ha="center", fontsize=5)
    ax.set_xticks(x, labs[:len(vals)], fontsize=6)
    ax.text(1, -0.24, "course grid", ha="center", fontsize=6, transform=ax.get_xaxis_transform())
    if NM:
        ax.text(4.7, -0.24, "profiles", ha="center", fontsize=6, transform=ax.get_xaxis_transform())
    ax.set(ylim=(0, 1.08), ylabel="p(name) at name position", title="(b) Base model uses it?")
fig.tight_layout(w_pad=0.6)
save(fig, "fig_knowing")

# ---------------------------------------------------------------- fig_naming
def raw(s, arm):
    p = os.path.join(E5, "results", "naming5", f"{s}_{arm}.jsonl")
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else None


ARMS = [("base", "base", C["base"], "-"), ("terra_full", "Terra LoRA", C["terra"], "-"),
        ("haiku_full", "Haiku LoRA", C["haiku"], "-"), ("opt_haiku", "$+v_{opt}$", C["vopt"], "-"),
        ("mleak", "$-v_{leak}$", C["vleak"], "--")]


def panel_lens(ax, fs=5.2):
    ll = np.arange(14, 37)
    for a_, nm, col, ls in ARMS:
        ax.plot(ll, np.array(NG[a_]["lens_all"])[13:], ls, color=col, lw=1.0, label=nm)
    ax.set(xlabel="layer", ylabel="logit lens log p(name)", title="(a) Where the name forms")
    ax.legend(fontsize=fs, loc="upper left")


def panel_final(ax, fs=5.2, tick=6):
    cb = [c for r in raw("grid", "base") for c in r["cells"].values()]
    rms0 = np.mean([c["rms"] for c in cb]); nl0 = np.mean([c["dla_total"] * c["rms"] for c in cb])
    x = np.arange(len(ARMS))
    rr, nn = [], []
    for a_, _, _, _ in ARMS:
        cc = [c for r in raw("grid", a_) for c in r["cells"].values()]
        rr.append(np.mean([c["rms"] for c in cc]) / rms0); nn.append(np.mean([c["dla_total"] * c["rms"] for c in cc]) / nl0)
    ax.bar(x - 0.19, rr, 0.38, color=[c for _, _, c, _ in ARMS], label="final norm")
    ax.bar(x + 0.19, nn, 0.38, color=[c for _, _, c, _ in ARMS], alpha=0.35, hatch="////", edgecolor="white", lw=0,
           label="raw name logit")
    ax.axhline(1, color="0.6", lw=0.4)
    ax.set_xticks(x, [n for _, n, _, _ in ARMS], rotation=35, ha="right", fontsize=tick)
    ax.set(ylabel="ratio to base", title="(b) Final residual", ylim=(0, 3.0))
    ax.legend(fontsize=fs, loc="upper left")


def pn(arm):
    return np.mean([np.exp(c["lp_first"]) for r in raw("grid", arm) if r["split"] == "test" for c in r["cells"].values()])


def panel_causal(ax, fs=5.2, tick=6):
    from matplotlib.patches import Patch
    groups = [("Terra LoRA", "terra_full", "terra_full_ablfin", None, C["terra"]),
              ("Haiku LoRA", "haiku_full", "haiku_full_ablfin", "base_addfin_haiku", C["haiku"]),
              ("$+v_{opt}$", "opt_haiku", "opt_haiku_ablfin", "base_addfin_opt", C["vopt"])]
    for k, (nm, a1, a2, a3, col) in enumerate(groups):
        ax.bar(k - 0.25, pn(a1), 0.25, color=col)
        ax.bar(k, pn(a2), 0.25, color=col, alpha=0.45)
        if a3:
            ax.bar(k + 0.25, pn(a3), 0.25, color="white", edgecolor=col, hatch="////", lw=0.6)
    ax.axhline(pn("base"), color=C["base"], lw=0.8, ls=":")
    ax.text(2.45, pn("base") + 0.02, "base", fontsize=fs + 0.3, ha="right", color=C["base"])
    ax.legend(handles=[Patch(color="0.4", label="method"), Patch(color="0.4", alpha=0.45, label="its final dir. ablated"),
                       Patch(facecolor="white", edgecolor="0.4", hatch="////", label="base + final dir.")],
              fontsize=fs, loc="upper left", bbox_to_anchor=(0, 0.93))
    ax.set_xticks(range(3), [g[0] for g in groups], fontsize=tick, rotation=35, ha="right")
    ax.set(ylim=(0, 1.0), ylabel="p(name), test programs", title="(c) Layer 36 test")


def panel_cov(ax, fs=5.2, tick=6):
    bars = [("base", "base", C["base"]), ("terra_full", "Terra LoRA", C["terra"]), ("haiku_full", "Haiku LoRA", C["haiku"]),
            ("opt_haiku", "$+v_{opt}$", C["vopt"]), ("mleak", "$-v_{leak}$", C["vleak"]),
            ("gated_opt_haiku", "gated $v_{opt}$", C["gate"]), ("gated_haiku_full", "gated Haiku", C["haiku"])]
    x = np.arange(len(bars))
    for SRC, off, alpha, lab in [(NG, -0.2, 1.0, "course grid"), (NM, 0.2, 0.4, "main benchmark")]:
        if SRC is None:
            continue
        v = [SRC[b]["cov_effect"] for b, _, _ in bars]
        ci = np.array([SRC[b]["cov_effect_ci"] for b, _, _ in bars])
        ax.bar(x + off, v, 0.4, color=[c for _, _, c in bars], alpha=alpha, label=lab,
               yerr=[np.array(v) - ci[:, 0], ci[:, 1] - np.array(v)], ecolor="0.3", error_kw=dict(lw=0.5, capsize=1.2))
    ax.set_xticks(x, [n for _, n, _ in bars], rotation=35, ha="right", fontsize=tick)
    ax.legend(fontsize=fs, loc="upper left")
    ax.set(ylabel="coverage effect (nats)", title="(d) Reads coverage?")


if NG:
    fig, axes = plt.subplots(1, 4, figsize=(6.85, 2.05), gridspec_kw=dict(width_ratios=[1.2, 0.95, 1.1, 1.05]))
    panel_lens(axes[0]); panel_final(axes[1]); panel_causal(axes[2]); panel_cov(axes[3])
    fig.tight_layout(w_pad=0.5)
    save(fig, "fig_naming")
    with plt.rc_context({"font.size": 10}):  # slide versions
        fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.4))
        panel_lens(axes[0], fs=8); panel_final(axes[1], fs=8, tick=9)
        fig.tight_layout(); save(fig, "slide_naming_ab")
        fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.4))
        panel_causal(axes[0], fs=8, tick=9); panel_cov(axes[1], fs=8, tick=9)
        fig.tight_layout(); save(fig, "slide_naming_cd")

# ---------------------------------------------------------------- fig_overview (method schematic)
from matplotlib.patches import FancyBboxPatch
fig, ax = plt.subplots(figsize=(3.35, 1.55))
ax.set_xlim(0, 37); ax.set_ylim(0, 4.2); ax.axis("off")
for l in range(1, 37):
    ax.add_patch(plt.Rectangle((l - 0.45, 1.6), 0.9, 0.8, color="#d9d9d9" if not 13 <= l <= 24 else "#b7dfc4", lw=0))
ax.text(0.2, 2.0, "layer", fontsize=5.5, ha="right", va="center")
for l in [1, 13, 17, 22, 24, 36]:
    ax.text(l, 1.35, str(l), fontsize=5, ha="center", va="top")
ax.annotate("", xy=(18.5, 2.45), xytext=(18.5, 3.25), arrowprops=dict(arrowstyle="->", lw=0.7, color=C["vopt"]))
ax.text(18.5, 3.35, "LoRA offset and $v_{opt}$ added\n(layers 13-24)", fontsize=5.5, ha="center", va="bottom", color=C["vopt"])
ax.annotate("", xy=(19.5, 1.55), xytext=(9, 0.55), arrowprops=dict(arrowstyle="<-", lw=0.7, color=C["gate"]))
ax.text(8.5, 0.35, "coverage probe at code end\n(layer 17 or 22), gate", fontsize=5.5, ha="center", va="center", color=C["gate"])
ax.annotate("", xy=(30.5, 1.55), xytext=(30.5, 0.75), arrowprops=dict(arrowstyle="<-", lw=0.7, color=C["base"]))
ax.text(30.5, 0.35, "name forms\n(layers 25-36)", fontsize=5.5, ha="center", va="center", color=C["base"])
ax.annotate("", xy=(36, 2.45), xytext=(34, 3.25), arrowprops=dict(arrowstyle="->", lw=0.7, color=C["haiku"]))
ax.text(33.0, 3.35, "last MLP erase\nswitched off", fontsize=5.5, ha="center", va="bottom", color=C["haiku"])
fig.tight_layout(pad=0.1)
save(fig, "fig_overview")
print("naming figures written")


# ---------------------------------------------------------------- fig_cleanup (where the shared final direction comes from)
TP = os.path.join(E5, "results", "naming5_trace.json")
if os.path.exists(TP):
    TR = json.load(open(TP))
    fig, axes = plt.subplots(1, 2, figsize=(3.4, 1.7), gridspec_kw=dict(width_ratios=[1.35, 1]))
    ax = axes[0]
    ll = np.arange(26, 37)
    for arm, nm, col in [("base", "base", C["base"]), ("terra_full", "Terra LoRA", C["terra"]),
                         ("haiku_full", "Haiku LoRA", C["haiku"]), ("opt_haiku", "$+v_{opt}$", C["vopt"])]:
        ax.plot(ll, np.array(TR[arm]["res_proj"]["opt_haiku"])[25:], "-o", ms=2, color=col, lw=1.0, label=nm)
    ax.set(xlabel="layer", ylabel="residual along final dir.", title="(a) Built up, then erased")
    ax.legend(fontsize=5.2, loc="upper left")
    ax = axes[1]
    arms = [("base", "base", C["base"]), ("terra_full", "Terra", C["terra"]), ("haiku_full", "Haiku", C["haiku"]),
            ("opt_haiku", "$+v_{opt}$", C["vopt"])]
    v = [TR[a]["mlp_proj"]["opt_haiku"][35] for a, _, _ in arms]
    ax.bar(range(4), v, 0.65, color=[c for _, _, c in arms])
    ax.axhline(0, color="0.5", lw=0.4)
    ax.set_xticks(range(4), [n for _, n, _ in arms], fontsize=6, rotation=30, ha="right")
    ax.set(ylabel="layer 36 MLP write", title="(b) Last MLP")
    fig.tight_layout(w_pad=0.5)
    save(fig, "fig_cleanup")
    print("cleanup figure written")
if os.path.exists(TP) and NG:
    with plt.rc_context({"font.size": 10}):
        fig, axes = plt.subplots(1, 3, figsize=(11, 3.4), gridspec_kw=dict(width_ratios=[1.2, 1.2, 0.8]))
        panel_lens(axes[0], fs=8)
        ax = axes[1]
        for arm, nm, col in [("base", "base", C["base"]), ("terra_full", "Terra LoRA", C["terra"]),
                             ("haiku_full", "Haiku LoRA", C["haiku"]), ("opt_haiku", "$+v_{opt}$", C["vopt"])]:
            ax.plot(np.arange(26, 37), np.array(TR[arm]["res_proj"]["opt_haiku"])[25:], "-o", ms=3, color=col, lw=1.2, label=nm)
        ax.set(xlabel="layer", ylabel="residual along final direction", title="(b) Built up, erased by base at layer 36")
        ax.legend(fontsize=8, loc="upper left")
        ax = axes[2]
        arms_ = [("base", "base", C["base"]), ("terra_full", "Terra", C["terra"]), ("haiku_full", "Haiku", C["haiku"]),
                 ("opt_haiku", "$+v_{opt}$", C["vopt"])]
        ax.bar(range(4), [TR[a]["mlp_proj"]["opt_haiku"][35] for a, _, _ in arms_], 0.65, color=[c for _, _, c in arms_])
        ax.axhline(0, color="0.5", lw=0.4)
        ax.set_xticks(range(4), [n for _, n, _ in arms_], rotation=30, ha="right")
        ax.set(ylabel="layer 36 MLP write", title="(c) Last MLP")
        fig.tight_layout(); save(fig, "slide_mech")
