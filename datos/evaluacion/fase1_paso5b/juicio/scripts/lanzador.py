"""Paso 5b, juicio: lanzador de mediciones con un máximo de N procesos y dependencias.

Uso: python lanzador.py trabajos.json [--max 3]
Cada trabajo: {"id", "cwd", "args" (lista, sin el intérprete), "log", "deps" (ids), "salida" (para saltarlo si existe)}.
Escribe el estado en <trabajos>.estado.jsonl. Si un trabajo falla, no lanza los que dependen de él y sigue con el resto.
"""
import json
import os
import subprocess
import sys
import time

PY = r"F:\code\IdA\.venv\Scripts\python.exe"


def main() -> int:
    ruta = sys.argv[1]
    maximo = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 3
    trabajos = json.load(open(ruta, encoding="utf-8"))
    estado_ruta = ruta + ".estado.jsonl"
    hechos, fallidos, activos = set(), set(), {}
    pendientes = list(trabajos)

    def anota(**k):
        with open(estado_ruta, "a", encoding="utf-8") as f:
            f.write(json.dumps({"t": time.strftime("%Y-%m-%d %H:%M:%S"), **k}, ensure_ascii=False) + "\n")

    for t in pendientes[:]:
        sal = t.get("salida")
        if sal and (os.path.exists(sal) or os.path.exists(sal + ".gz")):
            hechos.add(t["id"]); pendientes.remove(t); anota(id=t["id"], evento="ya_existe")
    anota(evento="inicio", total=len(trabajos), pendientes=len(pendientes), maximo=maximo, pid=os.getpid())
    while pendientes or activos:
        for tid, (p, t, fh, t0) in list(activos.items()):
            rc = p.poll()
            if rc is not None:
                fh.close(); del activos[tid]
                (hechos if rc == 0 else fallidos).add(tid)
                anota(id=tid, evento="fin", rc=rc, minutos=round((time.time() - t0) / 60, 1))
        for t in pendientes[:]:
            if len(activos) >= maximo:
                break
            deps = set(t.get("deps", []))
            if deps & fallidos:
                pendientes.remove(t); fallidos.add(t["id"]); anota(id=t["id"], evento="omitido_por_dependencia")
                continue
            if not deps <= hechos:
                continue
            os.makedirs(os.path.dirname(t["log"]), exist_ok=True)
            fh = open(t["log"], "w", encoding="utf-8")
            p = subprocess.Popen([PY, *t["args"]], cwd=t["cwd"], stdout=fh, stderr=subprocess.STDOUT)
            activos[t["id"]] = (p, t, fh, time.time()); pendientes.remove(t)
            anota(id=t["id"], evento="lanzado", pid=p.pid)
        time.sleep(5)
    anota(evento="terminado", hechos=len(hechos), fallidos=sorted(fallidos))
    print(f"hechos {len(hechos)}, fallidos {sorted(fallidos)}")
    return 1 if fallidos else 0


if __name__ == "__main__":
    sys.exit(main())
