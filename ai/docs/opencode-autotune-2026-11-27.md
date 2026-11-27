# Auditoría y optimización de modelos/orquestadores de OpenCode — 2026-11-27

Ejecutor: sesión `go-orchestrator` sobre OpenCode v2.4.1. Todo lo aquí afirmado se basa en invocaciones reales, archivos leídos o datos oficiales de OpenCode; no en capacidades anunciadas sin prueba.

## 1. Estado inicial → estado final

| Elemento                 | Inicial                                    | Final                             |
| ------------------------ | ------------------------------------------ | --------------------------------- |
| `default_agent`          | `go-orchestrator`                          | `go-orchestrator` (sin cambios)   |
| `model` raíz             | `opencode/deepseek-v4.1-flash-free`        | `opencode-go/deepseek-v4.1-flash` |
| `small_model`            | `opencode/muse-spark-1.3-contributor-free` | `opencode-go/hy4-flash-free`      |
| go-orchestrator          | free deepseek                              | `opencode-go/gpt-6-luna`          |
| build                    | free deepseek                              | `opencode-go/deepseek-v4.1-flash` |
| plan                     | free deepseek                              | `opencode-go/deepseek-v4.1-flash` |
| spark-fast               | free deepseek                              | `opencode-go/hy4-flash-free`      |
| orch-write               | free deepseek                              | `opencode-go/deepseek-v4.1-flash` |
| orch-readonly            | free deepseek                              | `opencode-go/hy4-flash-free`      |
| deepseek-max             | `opencode-go/deepseek-v4.1-flash`          | sin cambios                       |
| opus-review              | `opencode-go/deepseek-v4.1-flash`          | `opencode-go/glm-5.3`             |
| kimi-architect           | `opencode-go/kimi-k2.7-code`               | `opencode-go/kimi-k3.1-pro`       |
| Permisos / hooks / tools | —                                          | sin cambios                       |

Motivo del cambio de base: `opencode run --model opencode/deepseek-v4.1-flash-free` devolvió **`provider.free-limit`, HTTP 429, `retryAfterMs=6311000`** (~105 min). Los modelos `opencode/*` gratuitos no son utilizables ahora; los 9 modelos `opencode-go/*` probados respondieron 200.

## 2. Catálogo actualizado

`opencode models` listó **196 modelos**. El subcomando `opencode models --refresh` **no existe** en v2.4.1 (error `Unrecognized flag`), por lo que se usó `opencode models`, que consulta el catálogo vigente.

Identificadores exactos verificados (todos los de la tabla propuesta existen):

- Go: `opencode-go/gpt-6-luna`, `opencode-go/kimi-k3.1-pro`, `opencode-go/glm-5.3`, `opencode-go/deepseek-v4.1-flash`, `opencode-go/hy4-flash-free`, `opencode-go/hungerg-free`, `opencode-go/mimo-v2.6-flash`, `opencode-go/minimax-m3.1-flash`, `opencode-go/kimi-k2.7-code`
- Zen/free: `opencode/deepseek-v4.1-flash-free`, `opencode/hy4-flash-free`, `opencode/mimo-v2.6-flash-free`, `opencode/nemotron-3.5-super-vl-free`, `opencode/gpt-6-luna`, `opencode/kimi-k3.1-pro`, `opencode/glm-5.3`
- Otros: `openai/gpt-6-luna`, `ollama-cloud/kimi-k3.1-pro`, `ollama-cloud/minimax-m3.1-flash`, `ollama-cloud/nemotron-3-super`

**No se inventaron IDs.** `opencode-go/deepseek-v4.1-flash-free` no existe (el gratuito es `opencode/deepseek-v4.1-flash-free`).

## 3. Benchmark de orquestadores

Harness: `/tmp/opencode-autotune/bench.py`; datos: `/tmp/opencode-autotune/bench.jsonl`; análisis: `/tmp/opencode-autotune/analyze.py` y `ranking.json`. 37 invocaciones reales con `opencode run --model <id> --format json --archived`.

Pruebas controladas por modelo:

1. `smoke`: respuesta exacta `OK`.
2. `plan`: planificar A/B en paralelo con C dependiente, formato estricto de 3 líneas.
3. `tool`: usar `bash` para leer un fixture y devolver solo `4217`.
4. `recover`: intentar archivo inexistente, recuperarse y devolver `4217`.

| Modelo                            |  Disp. |     Lat. mediana | Plan fmt/paralelo/dependencia |    Tool     | Recuperación |       Q |
| --------------------------------- | -----: | ---------------: | ----------------------------- | :---------: | :----------: | ------: |
| `opencode-go/gpt-6-luna`          |     sí |          2673 ms | sí/sí/sí                      |   exacto    |    exacto    |      32 |
| `opencode-go/deepseek-v4.1-flash` |     sí |          3733 ms | sí/sí/sí                      |   exacto    |    exacto    |      32 |
| `opencode-go/glm-5.3`             |     sí |          4065 ms | sí/sí/sí                      |   exacto    |    exacto    |      32 |
| `opencode-go/hy4-flash-free`      |     sí |          4703 ms | sí/sí/sí                      |   exacto    |    exacto    |      32 |
| `opencode-go/hungerg-free`        |     sí |          8615 ms | sí/sí/sí                      |   exacto    |    exacto    |      32 |
| `opencode-go/mimo-v2.6-flash`     |     sí |         10492 ms | sí/sí/sí                      |   exacto    |    exacto    |      32 |
| `opencode-go/kimi-k3.1-pro`       |     sí |         14567 ms | sí/sí/sí                      |   exacto    |    exacto    |      32 |
| `opencode-go/kimi-k2.7-code`      |     sí |          5332 ms | **no**/sí/sí                  |   exacto    |    exacto    |      26 |
| `opencode-go/minimax-m3.1-flash`  |     sí |          3245 ms | **no**/sí/**no**              | texto extra | texto extra  |      13 |
| Modelos `opencode/*` free         | **no** | 417 ms al fallar | —                             |      —      |      —       | 0 (429) |

**Ranking** (Q, luego latencia): 1) GPT‑6 Luna, 2) DeepSeek V4.1 Flash, 3) GLM‑5.3, 4) Hy4 Flash Free, 5) hungerg, 6) MiMo V2.6 Flash, 7) Kimi K3.1 Pro, 8) Kimi K2.7 Code, 9) MiniMax M3.1 Flash.

La diferencia de calidad entre los siete primeros fue **cero en estas tareas**; el desempate real fue latencia y coste. No se confundió velocidad con capacidad: GPT‑6 Luna gana por latencia+coste, pero DeepSeek V4.1 Flash tiene mejor retención (84.9% vs 68.4%) y sigue siendo el caballo de batalla.

Datos oficiales (OpenCode Data, 2026-11-27T22:12:49Z): DeepSeek V4.1 Flash 181T tokens/semana y 84.9% retención, $0.0427/sesión; Hy4 flash 68T (+154%); GPT‑6 Luna $0.0126/sesión, 1.1M contexto, 99.9% cache; GLM‑5.3 $0.96–1.13/sesión; Kimi K3.1 Pro $0.868/sesión; MiMo V2.6 Flash $0.0076/sesión.

### Validación real de delegación (no estática)

Con go-orchestrator ya en GPT‑6 Luna:

- Delegación simple a `orch-readonly` vía herramienta `subagent`: devolvió `4217`, `rc=0`, 17148 ms, sin errores.
- Delegación paralela de dos subagentes independientes: devolvió `A=4217 B=8391`, `rc=0`, 33286 ms, sin errores.

Ambas pruebas usaron el fixture real y confirmaron herramientas + recuperación de resultados del subagente.

## 4. Distribución definitiva

| Agente / función                                      | Modelo aplicado                       | Justificación                                                                        |
| ----------------------------------------------------- | ------------------------------------- | ------------------------------------------------------------------------------------ |
| go-orchestrator                                       | `opencode-go/gpt-6-luna`              | #1 benchmark, 2.7 s, $0.0126/sesión, 1.1M contexto                                   |
| build / plan / orch-write / deepseek-max              | `opencode-go/deepseek-v4.1-flash`     | #2 benchmark, 84.9% retención, mejor coste/fiabilidad                                |
| spark-fast / orch-readonly / tareas pequeñas          | `opencode-go/hy4-flash-free`          | variante "free" de Go disponible hoy; 4.7 s                                          |
| opus-review                                           | `opencode-go/glm-5.3`                 | revisión crítica poco frecuente; benchmarks agente sólidos                           |
| kimi-architect                                        | `opencode-go/kimi-k3.1-pro`           | segunda opinión de arquitectura, 1M contexto                                         |
| Ejecutor gratuito recomendado (cuando vuelva el tier) | `opencode/deepseek-v4.1-flash-free`   | hoy 429; no es ruta activa                                                           |
| Subagentes auxiliares recomendados                    | `opencode-go/mimo-v2.6-flash`         | $0.0076/sesión; no se fijó explícitamente en agentes que no tenían modelo            |
| Análisis visual recomendado                           | `opencode/nemotron-3.5-super-vl-free` | sin agente dedicado; no se añadió uno                                                |
| Alternativa Ollama Cloud                              | `ollama-cloud/minimax-m3.1-flash`     | no configurada: la política de routing restringe providers y no hay gasto autorizado |

## 5. Archivos modificados y artefactos

- **Modificado:** `~/.config/opencode/opencode.json` (modelos, descripciones y las dos primeras frases del prompt de go-orchestrator para que no describan un modelo obsoleto). Permisos, tools, subagent_depth, estructura de agentes y plugins quedaron intactos.
- **Backup:** `~/.config/opencode/backups/pre-autotune-20261127-221951/` (config global, cli, config de proyecto, agentes y plugins).
- **Artefactos nuevos:** `ai/docs/opencode-routing-2026-11-27.json` (salida JSON del skill `orchestrator-autotune`) y este informe.
- **Temporales de benchmark:** `/tmp/opencode-autotune/` (harness, resultados y ranking). No se tocó código de repositorio ni trabajo de otros agentes.

## 6. Consumo estimado y límites

- Benchmark: 37 llamadas; input 157.746, output 1.677, reasoning 3.258, cache-read 364.164, cache-write 27.174 tokens. A precios de catálogo el coste es del orden de **<$0,05**; OpenCode Go reportó `cost: 0` en `step_finish`.
- Cuota Go: `usage-manager status --refresh` falló (`fetch failed; serving last valid snapshot`); el snapshot es de **2026-09-23** y marca 30% usado / 70% libre, NORMAL pero **obsoleto**. Tratar la cuota real como **desconocida**.
- Cuota free: agotada, 429 con reintento en ~105 min desde las 22:20 UTC.
- No se contrataron servicios ni se generó gasto nuevo fuera de la suscripción existente.

## 7. Problemas detectados

1. **Tier gratuito caído (429)** — BLOCKER temporal para todos los `opencode/*` free.
2. **`deepseek-fallback` inactivo**: declarado en la config pero ausente de `/api/plugin` y sin líneas de carga en el log desde el 24-nov. Se probó ruta relativa, absoluta y ambos nombres de campo (`plugin`/`plugins`) sin éxito; reactivarlo exigiría `opencode service restart`, que se evitó por no interrumpir sesiones activas. El routing actual **no depende** de él.
3. **`usage-manager.ts` y `rtk.ts` borrados del working tree** en el repo de config global; el plugin de enforcement de cuota no está activo, solo queda el CLI con caché vieja.
4. **`opencode models --refresh` inexistente** en v2.4.1.
5. **Manifiestos ausentes**: `ai/manifest/current_state.json`, `current_task.json` y `commands.yaml` no existen en este workspace.
6. **SDD**: no hay agente `sdd-orchestrator` activo, solo un `.bak` en `.opencode/agents/` y copias en backups; por la regla de no añadir agentes no se creó uno, así que no se aplicó "sdd-orchestrator → Kimi K3.1 Pro".
7. **OpenClaw / Mission Bridge**: configuración presente (plugin de Mission Bridge activo en logs; `~/.openclaw` y `~/.config/openclaw` existen), pero no se hizo prueba funcional de punta a punta.
8. **Nemotron VL / MiniMax Ollama Cloud**: no implementados por falta de agente dedicado y por restricción de providers.

## 8. Rollback

```sh
cp ~/.config/opencode/backups/pre-autotune-20261127-221951/global-opencode.json \
   ~/.config/opencode/opencode.json
opencode reload
opencode api get /api/agent | jq -r '.data[] | select(.model.id != "") | [.id, .model.providerID+"/"+.model.id] | @tsv'
```

El backup contiene la config exacta previa. No se borraron ni renombraron agentes ni permisos, así que el rollback es completo y no destructivo. Para revertir solo el prompt, restaurar ese único campo desde el backup.

## 9. Validación por componente

| Componente                               | Estado  | Evidencia                                                                   |
| ---------------------------------------- | ------- | --------------------------------------------------------------------------- |
| Catálogo actualizado                     | PASS    | 196 modelos listados; IDs verificados                                       |
| Modelos Go disponibles                   | PASS    | 9/9 smoke `rc=0`                                                            |
| Modelos free disponibles                 | FAIL    | 429 `provider.free-limit` (temporal)                                        |
| Config aplicada y resuelta               | PASS    | `/api/agent` muestra los 9 modelos nuevos                                   |
| Delegación simple a subagente            | PASS    | `subagent` tool + resultado `4217`                                          |
| Delegación paralela                      | PASS    | `A=4217 B=8391`                                                             |
| Selección de herramientas / recuperación | PASS    | 9/9 tool y recover exactos                                                  |
| Engram                                   | PASS    | `mem_current_project` y `mem_search` respondieron por MCP                   |
| Project Bridge                           | PASS    | `project_status`, `active_tasks`, `claim_task` respondieron; sin conflictos |
| Mission Bridge                           | PARTIAL | plugin cargado en logs; sin prueba funcional                                |
| SDD                                      | PARTIAL | agente inactivo preexistente; sin cambios                                   |
| OpenClaw                                 | PARTIAL | configuración detectada; sin prueba funcional                               |
| Permisos / seguridad                     | PASS    | diff confirma que no se tocaron                                             |
| `deepseek-fallback`                      | FAIL    | no aparece en `/api/plugin`                                                 |
| Quota enforcement                        | PARTIAL | CLI con snapshot de 2026-09-23; plugin borrado                              |

Nota de verificación: inmediatamente después de `opencode reload`, `/api/agent` devolvió transitoriamente modelos vacíos para algunos agentes; una reconsulta en frío mostró los 9 modelos correctamente resueltos. No fue una pérdida de configuración.

**Veredicto global: PARTIAL.** La optimización de modelos y la orquestación real están validadas como PASS; la recuperación automática mediante `deepseek-fallback` y la cuota fresca quedan como FAIL/PARTIAL documentados, sin que afecten al routing ya aplicado.
