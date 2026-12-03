# Guía Técnica y Operativa de la Skill Arena en Claude Code (`jakeschincariol/arena-skill`)

La skill **Arena** (`/arena`) es un mecanismo avanzado de competición y síntesis iterativa diseñado para resolver problemas complejos, arquitecturas críticas o prompts difíciles donde una respuesta estándar de Claude resulta insuficiente. En lugar de aplicar un único intento secuencial, Arena despliega un ecosistema masivo de sub-agentes que compiten entre sí en un torneo de eliminación directa bajo distintas estrategias y rúbricas rigurosas.

---

## 1. Qué es y cuál es su propósito

### Definición
Arena es una herramienta de orquestación multi-agente integrada en Claude Code que automatiza el paradigma de *generación competitiva y selección evolutiva*.

### Propósito Fundamental
- **Eliminar el sesgo de confirmación del modelo único:** Al obligar a decenas o cientos de sub-agentes a adoptar filosofías de razonamiento opuestas (por ejemplo, optimización extrema de rendimiento frente a seguridad robusta frente a simplicidad de mantenimiento), se evitan puntos ciegos.
- **Superar respuestas mediocres o fallidas:** Cuando un prompt requiere diseño de sistemas distribuidos, algoritmos complejos o refactorización profunda, Arena garantiza que la solución final haya sobrevivido a rondas de ataque, defensa y arbitraje estructurado.
- **Garantizar rigor mediante rúbricas:** Cada propuesta es medida contra criterios estrictos de corrección, robustez y adherencia al dominio.

---

## 2. Cómo Invocarlo

La skill se activa mediante un comando de barra diagonal dentro de la interfaz de Claude Code:

### Sin argumentos
```bash
/arena
```
*Comportamiento:* Si se invoca sin parámetros, el comando extrae y utiliza automáticamente el contexto de la conversación activa y el historial de prompts para establecer la tarea objetivo del torneo, evitando la necesidad de reescribir la consulta de forma manual.

### Con argumentos (Tarea específica)
```bash
/arena "Diseña un sistema de autenticación JWT con rotación de tokens y prevención de ataques de replay en FastAPI"
```
*Comportamiento:* Inicia inmediatamente el torneo tomando el texto proporcionado como la directriz central que todos los competidores deben resolver.

---

## 3. Flags y Opciones Disponibles

Arena admite parámetros de configuración para ajustar el tamaño del torneo, la velocidad de ejecución y la reproducibilidad:

| Flag | Descripción | Valor por Defecto |
| :--- | :--- | :--- |
| `--agents N` | Define el número total de competidores iniciales (sub-agentes) que participan en el torneo. | `100` |
| `--quick` | Modo rápido que reduce el número de competidores a un cuadro compacto de **16 agentes** (ideal para iteraciones ágiles o tareas de complejidad moderada). | Desactivado (activo al incluir el flag) |
| `--seed S` | Establece una semilla numérica (`S`) para la generación estocástica y asignación de estrategias, buscando reproducibilidad operativa. | Aleatorio |
| `--wave W` | Controla estrictamente la concurrencia y el tamaño de lote de sub-agentes ejecutados en paralelo por cada ola de procesamiento. Permite optimizar el rendimiento y prevenir saturación de límites de tasa (*rate limits*) de la API. | `10` |

---

## 4. El Proceso Paso a Paso (Ciclo de Vida del Torneo)

El flujo interno de Arena opera como un torneo de eliminación directa estructurado en cinco fases clave:

1. **Spawn (Despliegue y Diversificación):**
   - Se instancian $N$ sub-agentes (por defecto 100, o 16 con `--quick`).
   - A cada agente se le asigna idéntica tarea base pero **una tarjeta de estrategia única** (variaciones en razonamiento lógico, patrones de diseño, flujos de trabajo defensivos o agresivos).

2. **Attacks (Ataques Cruzados):**
   - Los competidores examinan las soluciones de sus rivales directos en el cuadro de emparejamientos del torneo.
   - Cada agente genera críticas técnicas, busca vulnerabilidades, casos de borde no resueltos o ineficiencias en las propuestas contrarias.

3. **Defense (Defensa y Revisión):**
   - Con base en las críticas recibidas durante los ataques cruzados, los agentes refinan, corrigen y blindan sus propias soluciones, eliminando los fallos expuestos por la competencia.

4. **Judge (Arbitraje por Rúbrica Round-by-Round):**
   - A diferencia de un proceso por fases globales, las partidas de las llaves son evaluadas por jueces neutrales ronda por ronda conforme avanza el torneo.
   - Las propuestas que no cumplen con la rúbrica estricta son eliminadas inmediatamente en cada etapa del cuadro de eliminación.

5. **Final Check (Verificación y Síntesis Final):**
   - Tras sucesivas rondas de combate y filtrado, el último agente superviviente (o la síntesis definitiva de los mejores finalistas) se presenta al usuario como la solución oficial optimizada y lista para producción.

---

## 5. Cuándo y Por Qué Usarlo en Lugar de una Respuesta Ordinaria

### Cuándo usar Arena
- **Arquitectura de sistemas críticos:** Diseño de bases de datos, esquemas de seguridad, concurrencia avanzada o microservicios distribuidos donde un error de diseño cuesta caro.
- **Problemas intratables o estancados:** Cuando un prompt repetido genera respuestas con bugs sutiles o esquinas sin resolver.
- **Auditoría y hardening de código:** Cuando se busca la máxima robustez frente a ataques o fallos de infraestructura.

### Por qué usarlo (Ventajas frente a respuestas estándar)
- **Mitigación de alucinaciones:** La confrontación cruzada de múltiples agentes filtra suposiciones erróneas que un solo LLM daría por buenas.
- **Diversidad de enfoques:** Explora simultáneamente paradigmas que un humano o un prompt lineal descartarían por sesgo inicial.
- **Robustez L3:** Entrega código y diseños preparados para entornos de producción exigentes.

---

## 6. Consideraciones Operativas y Manejo de Límites (Guardrails)

- **Consumo de recursos:** Al desplegar múltiples sub-agentes y rondas de combate, el consumo de tokens y el tiempo de ejecución aumentan considerablemente frente a una consulta estándar. Use `--quick` para tareas donde la velocidad prime sobre la exhaustividad masiva.
- **Determinismo y Semillas:** Aunque `--seed S` ayuda a congelar la estocástica de la asignación inicial, la naturaleza de los modelos de lenguaje implica que variaciones menores en la infraestructura subyacente pueden alterar sutilmente las salidas de los agentes.
- **Adecuación del problema:** No emplee Arena para consultas triviales (como formatear un JSON simple o listar comandos básicos), ya que representa un uso ineficiente de recursos computacionales.
