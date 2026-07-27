# Ficha de definición del proyecto

## Equipo

| Integrante | Rol humano | Usuario GitHub | Responsabilidad |
|---|---|---|---|
| | Director/a del proyecto | | |
| | Responsable de datos | | |
| | Responsable de análisis | | |
| | Responsable de dashboard | | |
| | Responsable de informe | | |

## Problema y alcance

- Problema económico: Deuda pública y riesgo país.
- Pregunta central: ¿Cómo se relacionó la evolución de la deuda pública con el riesgo país en Ecuador, Colombia, Perú y Chile entre 2015 y 2025, y qué diferencias se observan entre estas economías?
- Justificación para Ecuador: El endeudamiento público puede condicionar el espacio fiscal, el costo de financiamiento y la percepción de solvencia soberana. La comparación regional permite contextualizar la trayectoria ecuatoriana frente a economías latinoamericanas con distintos marcos fiscales y perfiles de riesgo.
- Países o regiones de comparación: Colombia, Perú y Chile.
- Periodo y frecuencia: 2015–2025, anual.
- Unidad de análisis: país-año.
- Población o cobertura: Ecuador, Colombia, Perú y Chile; observaciones anuales de 2015 a 2025, sujetas a disponibilidad y comparabilidad de las fuentes.

## Objetivos

- Objetivo general: Analizar comparativamente la evolución de la deuda pública y el riesgo país en Ecuador, Colombia, Perú y Chile durante 2015–2025.
- Objetivo específico 1: Describir la trayectoria anual de la deuda pública y del riesgo país en cada país.
- Objetivo específico 2: Comparar niveles, variaciones y episodios relevantes entre Ecuador y los países de referencia.
- Objetivo específico 3: Explorar la asociación entre deuda pública y riesgo país, considerando el balance fiscal, el crecimiento económico y la inflación como variables de contexto.

## Indicadores y teoría

| Indicador | Definición | Unidad | Fuente prevista | Relación teórica |
|---|---|---|---|---|
| Deuda pública bruta del gobierno general | Saldo de obligaciones brutas del gobierno general al cierre del período | % del PIB | Por validar y registrar en `config/sources.yaml` | Un mayor endeudamiento puede elevar la percepción de riesgo si deteriora la sostenibilidad fiscal. |
| Riesgo país | Prima de riesgo soberano medida con EMBI+ o una medida homogénea equivalente | Puntos básicos | Por validar y registrar en `config/sources.yaml` | Resume la compensación exigida por los inversionistas frente a un activo libre de riesgo. |
| Balance fiscal del gobierno general | Ingresos menos gastos del gobierno general | % del PIB | Por validar y registrar en `config/sources.yaml` | Un déficit persistente puede aumentar las necesidades de financiamiento y el endeudamiento. |
| Crecimiento real del PIB | Variación anual del producto interno bruto a precios constantes | % anual | Por validar y registrar en `config/sources.yaml` | Un mayor crecimiento fortalece la capacidad relativa de pago y puede reducir la razón deuda/PIB. |
| Inflación al consumidor | Variación anual del índice de precios al consumidor | % anual | Por validar y registrar en `config/sources.yaml` | La inflación puede afectar las condiciones financieras, las tasas y la percepción de estabilidad macroeconómica. |

## Decisiones

- Método estadístico/econométrico previsto: Análisis descriptivo y comparativo de series país-año; exploración gráfica y correlacional. Como extensión, estimación de un modelo de panel exploratorio, sin interpretar los resultados como causalidad y solo si se verifican comparabilidad, disponibilidad y supuestos.
- Riesgos de datos: Cobertura incompleta de 2025; diferencias institucionales en la definición de deuda; disponibilidad o licencia de la medida de riesgo país; y tamaño muestral reducido (cuatro países y once años). Por disponibilidad de EMBIG para Chile, la comparación de riesgo país se limitará a 2017–2025; los indicadores macrofiscales conservarán 2015–2025.
- Resultado mínimo viable: Base anual trazable y validada, tablas y gráficos comparativos de deuda pública y riesgo país, análisis interpretativo con limitaciones explícitas y fuentes verificadas.
- Criterios para declarar terminado el proyecto: Alcance aprobado; fuentes registradas y verificadas; datos originales y procesados trazables; validación y pruebas aprobadas; informe, dashboard y presentación coherentes; auditoría y aprobación humana final registradas.

## Aprobación humana

- Fecha: 2026-07-27
- Responsable: Usuario del proyecto (aprobación registrada en la conversación)
- Decisión: Aprobado el alcance inicial: problema, países, período, pregunta, objetivos, indicadores y método propuesto.
