# Guía Completa de la Skill Arena en Claude Code

## 1. Qué es y cuál es su propósito

La skill **Arena** (`jakeschincariol/arena-skill`) es un sistema avanzado de orquestación competitiva de sub-agentes integrado en Claude Code. Su propósito fundamental es resolver tareas complejas, ambiguas o críticas mediante un **torneo de eliminación directa** entre múltiples agentes autónomos (hasta 100 por defecto).

En lugar de depender de una única línea de razonamiento lineal —que puede sufrir de sesgo de confirmación o pasar por alto casos de borde—, Arena explora simultáneamente múltiples espacios de diseño y estrategias de resolución. Cada competidor recibe una combinación única de cartas de estrategia (modo de razonamiento, flujo de trabajo y directrices tácticas). Mediante rondas sucesivas de enfrentamientos, ataques cruzados, defensas y evaluación por jueces basados en rúbricas estrictas, el sistema filtra sistemáticamente las debilidades hasta que sobrevive la solución de máxima calidad técnica y funcional.

---

## 2. Cómo invocarlo

El comando se ejecuta directamente desde la interfaz de chat de Claude Code utilizando la barra diagonal:

```bash
/arena [tarea, problema o prompt opcional]
```

### Formas de invocación:
- **Sin argumentos:** `/arena` (inicia el flujo interactivo solicitando al usuario el objetivo o la tarea que se desea someter al torneo).
- **Con argumentos:** `/arena Diseña una arquitectura hexagonal en Python para un microservicio de pagos con FastAPI y validaciones estrictas.` (ejecuta el torneo directamente sobre la instrucción provista).

---

## 3. Flags Disponibles

Para ajustar el rendimiento, el consumo de tokens y la profundidad del torneo, Arena soporta los siguientes flags opcionales:

- **`--agents N`**: Define el número exacto de sub-agentes competidores en el torneo (por defecto 100). Permite escalar la diversidad de soluciones según la criticidad de la tarea.
- **`--quick`**: Configura un torneo rápido de 16 competidores. Es el balance óptimo entre velocidad de ejecución y diversidad algorítmica para la mayoría de los requerimientos diarios.
- **`--seed S`**: Fija la semilla pseudoaleatoria (`S`). Garantiza la reproducibilidad exacta del torneo, asegurando que las mismas cartas y emparejamientos generen el mismo resultado bajo idénticas condiciones.
- **`--wave W`**: Controla el tamaño de la ola de concurrencia (`W`), determinando cuántos sub-agentes operan simultáneamente (por defecto 10), respetando los límites de tasa y rendimiento de la API.

---

## 4. Proceso Paso a Paso Interno (Arquitectura de Ejecución)

El funcionamiento interno de Arena opera como un ciclo de vida estructurado en fases precisas:

1. **Spawn (Generación y Asignación de Cartas):**
   El sistema despliega los $N$ sub-agentes en paralelo. A cada agente se le asigna aleatoriamente una "carta de estrategia" compuesta por:
   - *Modo de razonamiento* (ej. *Systems Thinking*, *First Principles*, *Inversion*, *Dialectical*).
   - *Flujo de trabajo* (ej. *Draft-Critique-Rewrite*, *Test-First*, *Options Matrix*).
   - *Estrategia táctica* (ej. *Speed*, *Maximal Rigour*, *Simplest That Works*).

2. **Attacks (Ataques Cruzados / Cruces de Torneo):**
   Los agentes se emparejan en llaves de eliminación simple (bracket). Cada agente analiza la solución de su oponente y emite ataques estructurados: identifica fallas lógicas, huecos de seguridad, desviaciones de requisitos o casos de borde no contemplados.

3. **Defense (Defensa y Revisión):**
   Los competidores responden a los ataques recibidos, defendiendo sus decisiones de diseño o aplicando parches correctivos inmediatos para fortalecer sus respectivas soluciones antes de la evaluación del juez.

4. **Judge (Evaluación por Rúbrica):**
   Un juez neutral evalúa el enfrentamiento cotejando las soluciones, los ataques y las defensas frente a una rúbrica escrita y objetiva derivada de la tarea original. El juez otorga puntuaciones ponderadas y selecciona al ganador que avanza de ronda.

5. **Final Check (Consolidación y Cierre):**
   El torneo continúa a través de sucesivas rondas de eliminación (cuartos, semifinales, final) hasta que un único campeón indiscutible sobrevive. Su solución se consolida y se presenta al usuario como el entregable definitivo.

---

## 5. Cuándo y Por Qué Usarlo en Lugar de una Respuesta Ordinaria

### ¿Cuándo usarlo?
- **Decisiones arquitectónicas críticas:** Diseño de sistemas distribuidos, modelos de datos complejos o patrones estrictos (como Arquitectura Hexagonal o Domain-Driven Design).
- **Depuración de problemas complejos (L3 Troubleshooting):** Cuando un error o bug elude las soluciones convencionales y requiere explorar hipótesis contrapuestas.
- **Refactorizaciones de alto riesgo:** Modificaciones estructurales en bases de código grandes donde un error de diseño puede comprometer la estabilidad en producción.
- **Insatisfacción previa:** Cuando una respuesta estándar de Claude ha sido superficial, incompleta o no ha cumplido con los estándares de calidad esperados.

### ¿Por qué usarlo en lugar de una respuesta ordinaria?
- **Eliminación del sesgo individual:** Un agente único puede encasillarse en una supresión errónea; 100 agentes con enfoques contrapuestos exploran rincones del espacio de soluciones que un único prompt jamás alcanzaría.
- **Validación adversarial robusta:** El sistema de ataques y defensas cruzadas actúa como una revisión de código automatizada de nivel senior antes de que el usuario vea el resultado.
- **Garantía de cumplimiento (DoD):** Al evaluar estrictamente contra rúbricas, se minimizan las omisiones y se asegura que cada requisito del prompt original sea satisfechamente cubierto.
