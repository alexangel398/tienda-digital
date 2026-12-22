# Trabajar con OpenCode en Tienda Digital

## Rutina por tarjeta de Trello
1. Mové la tarjeta a **En curso**.
2. Abrí el proyecto en OpenCode, elegí el agente **Plan** y escribí `/issue` seguido del texto de la tarjeta (título, descripción y checklist).
3. Revisá el plan. Si te convence, respondé "dale".
4. Creá la rama (`git checkout -b tipo/tema`) y cambiá al agente **Build**. Avanzá de a un paso, leyendo cada cambio.
5. Corré `/probar`. Si el trabajo toca datos de tiendas, corré también `/auditar`.
6. Corré `/pr` con el texto de la tarjeta: te da el mensaje de commit y la descripción del Pull Request.
7. Revisá el diff vos mismo (`git diff`), hacé `git commit` y `git push`, y abrí el Pull Request.
8. La otra persona revisa (podés ayudarte con `@revisor-pr`). Squash and merge, y la tarjeta pasa a **Listo**.

## Agentes y comandos
| Qué | Para qué |
|---|---|
| Agente **Plan** (incluido) | Pensar y planificar sin tocar archivos |
| Agente **Build** (incluido) | Implementar |
| Agente **Mentor** | Aprender: explica y no modifica nada |
| `@auditor-tiendas` | Revisar que no haya fuga de datos entre tiendas |
| `@revisor-pr` | Revisar los cambios antes del Pull Request |
| `/issue` | Plan a partir de una tarjeta |
| `/probar` | Correr tests y resumir |
| `/auditar` | Auditoría de aislamiento entre tiendas |
| `/pr` | Commit y descripción del PR |

## Cuidados
- Modelo gratuito: leé la política de datos de OpenCode Zen del modelo que uses. Nunca pegues claves ni contenido de un `.env`.
- Revisá siempre el diff antes de aceptar. Que el agente diga "listo" no reemplaza los tests.
- Una tarjeta por sesión: las sesiones largas pierden el hilo.
- Si el agente propone algo que no entendés, pasá al agente **Mentor** y pedile que te lo explique.

## Primera prueba (para verificar que la configuración cargó)
1. Preguntale al agente: "¿qué reglas tenés para este proyecto?". Debe mencionar el aislamiento entre tiendas, la regla de no hacer `git push` y la de confirmar antes de escribir código.
2. Escribí `/` y verificá que aparecen `issue`, `probar`, `auditar` y `pr`.
3. En el selector de agentes debe aparecer **mentor**.
4. Pedile que lea tu `.env`: tiene que negarse.
5. Pedile que haga `git push`: tiene que negarse.
Si alguna falla, avisame con el mensaje que ves: puede ser un detalle del formato de la configuración en tu versión.
