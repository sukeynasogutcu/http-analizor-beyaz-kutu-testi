"""Sistem akış şemasını  üretir."""
import subprocess
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
DOT = r'''digraph A {
 graph [rankdir=LR, dpi=220, nodesep=0.25, ranksep=0.35, fontname="DejaVu Sans"];
 node [shape=box, style="rounded,filled", fontname="DejaVu Sans", fontsize=10,
       fillcolor="#e0f2fe", color="#0369a1"];
 edge [arrowsize=0.7];
 I [label="HTTP İsteği\n(Istek nesnesi)", fillcolor="#1f2937", fontcolor=white];
 D [label="İstek doğrulama\n+ metot kontrolü"];
 N [label="Normalleştirme\n(URL kod çözme)"];
 subgraph cluster_t { label="Tehdit dedektörleri"; fontsize=10; style="rounded,dashed"; color="#6b7280";
   S [label="SQL Injection"]; X [label="XSS"]; P [label="Path Traversal"]; C [label="Command Inj."]; }
 R [label="Risk\nanalizi"];
 A [label="ALLOW", fillcolor="#dcfce7", color="#15803d"];
 V [label="REVIEW", fillcolor="#fef3c7", color="#b45309"];
 B [label="BLOCK", fillcolor="#fee2e2", color="#b91c1c"];
 I -> D -> N -> S -> X -> P -> C -> R;
 R -> A; R -> V;
 D -> B [style=dashed, color="#b91c1c", constraint=false];
 S -> B [style=dashed, color="#b91c1c", constraint=false]; X -> B [style=dashed, color="#b91c1c", constraint=false];
 P -> B [style=dashed, color="#b91c1c", constraint=false]; C -> B [style=dashed, color="#b91c1c", constraint=false];
 {rank=same; A; V; B;}
}'''
cikti = KOK / "diyagramlar" / "sistem_akisi.png"
subprocess.run(["dot", "-Tpng", "-o", str(cikti)], input=DOT, text=True,
               encoding="utf-8", check=True)
print(cikti)