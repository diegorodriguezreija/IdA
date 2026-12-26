# Resultados del análisis

## Veredictos

| Pregunta | Veredicto |
| --- | --- |
| **A** | cumplida |
| **B** | cumplida |
| **C** | cumplida |
| **D** | no evaluable |
| **E** | no cumplida |

## Detalle por pregunta

### A (3/3)
- `MiniHack-River-Narrow-v0` (vs `azar_cuerpo`): +24.00 IC95 [19.25, 28.5] → True
- `MiniHack-MazeWalk-9x9-v0` (vs `azar_cuerpo`): +16.75 IC95 [11.75, 22.25] → True
- `MiniHack-LockedDoor-v0` (vs `azar_cuerpo`): +37.50 IC95 [35.25, 39.75] → True
- `MiniHack-Corridor-R3-v0` (vs `azar_nativo`): +1.50 IC95 [-0.75, 3.75] → False

### B (3/2)
- `MiniHack-River-Narrow-v0`: +17.50 IC95 [12.25, 23.0], p=0.00010, p_holm=0.00040 → True
- `MiniHack-MazeWalk-9x9-v0`: +37.25 IC95 [31.5, 42.75], p=0.00010, p_holm=0.00040 → True
- `MiniHack-LockedDoor-v0`: +30.75 IC95 [25.0, 36.75], p=0.00010, p_holm=0.00040 → True
- `MiniHack-Corridor-R3-v0`: -3.00 IC95 [-5.75, 0.0], p=0.07979, p_holm=0.07979 → False

### C (4/4)
- `MiniHack-River-Narrow-v0` (vs `azar_cuerpo`): +0.00 IC95 [0.0, 0.0] → True
- `MiniHack-MazeWalk-9x9-v0` (vs `azar_cuerpo`): +0.00 IC95 [0.0, 0.0] → True
- `MiniHack-LockedDoor-v0` (vs `azar_nativo`): -0.50 IC95 [-1.25, 0.0] → True
- `MiniHack-Corridor-R3-v0` (vs `azar_nativo`): -74.00 IC95 [-78.75, -69.25] → True

### D (no evaluable)

### E (mejores 2/3, peores 2)
- `MiniHack-River-Narrow-v0` (vs `anterior_con_herencia`): +33.50 IC95 [30.0, 37.0] (mejor=True, peor=False)
- `MiniHack-MazeWalk-9x9-v0` (vs `anterior_con_herencia`): -13.50 IC95 [-17.5, -9.75] (mejor=False, peor=True)
- `MiniHack-LockedDoor-v0` (vs `anterior_con_herencia`): +98.75 IC95 [97.5, 99.75] (mejor=True, peor=False)
- `MiniHack-Corridor-R3-v0` (vs `anterior_sin_herencia`): -20.50 IC95 [-25.5, -15.75] (mejor=False, peor=True)
