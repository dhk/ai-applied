import json
import matplotlib.pyplot as plt
import matplotlib.patches as mp
import networkx as nx

d = json.load(open("relationships.json", encoding="utf-8"))
C = d["types"]
names = [n["id"] for n in d["nodes"]]
R = {(l["source"], l["target"]): l["type"] for l in d["links"]}


def kind(a, b):
    return R.get((a, b)) or R.get((b, a))


def legend(extra=()):
    return [mp.Patch(fc=v, label=k) for k, v in C.items()] + list(extra)


def grid():
    n = len(names)
    fig, ax = plt.subplots(figsize=(11, 10))
    for i in range(n):
        for j in range(n):
            k = kind(names[i], names[j])
            col = "#d9d9d9" if i == j else C[k] if k else "#f4f4f4"
            ax.add_patch(mp.Rectangle((j, n - 1 - i), 1, 1, fc=col, ec="white"))
    ax.set_xlim(0, n); ax.set_ylim(0, n); ax.set_aspect("equal")
    ax.set_xticks([i + .5 for i in range(n)]); ax.set_xticklabels(names, rotation=60, ha="left")
    ax.set_yticks([i + .5 for i in range(n)]); ax.set_yticklabels(names[::-1])
    ax.xaxis.tick_top(); ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.legend(handles=legend(), loc="upper center", bbox_to_anchor=(.5, -.01), ncol=3, frameon=False)
    plt.tight_layout(); plt.savefig("grid.png", dpi=150); plt.close()


def cycles():
    G = nx.Graph()
    for (a, b), t in R.items():
        G.add_edge(a, b, t=t)
    pos = nx.spring_layout(G, seed=7, k=1.1, iterations=300)
    fig, ax = plt.subplots(figsize=(12, 9))
    for c in nx.cycle_basis(G):
        ax.add_patch(plt.Polygon([pos[v] for v in c], fc="#ffe9a8", alpha=.6, ec="none", zorder=0))
    for u, v, e in G.edges(data=True):
        ax.plot(*zip(pos[u], pos[v]), color=C[e["t"]], lw=4, zorder=1)
    nx.draw_networkx_nodes(G, pos, node_color="white", edgecolors="#333", node_size=1500, ax=ax)
    nx.draw_networkx_labels(G, pos, font_size=9, ax=ax)
    ax.legend(handles=legend([mp.Patch(fc="#ffe9a8", label="Cycle")]), loc="lower center", ncol=4, frameon=False)
    ax.axis("off")
    plt.tight_layout(); plt.savefig("cycles.png", dpi=150); plt.close()
    print("cycles:", nx.cycle_basis(G))
    print("clusters:", [sorted(c) for c in nx.connected_components(G)])


if __name__ == "__main__":
    grid()
    cycles()
