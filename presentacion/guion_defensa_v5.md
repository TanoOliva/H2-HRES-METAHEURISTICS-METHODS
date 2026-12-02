# Guía de la defensa, lámina por lámina

**Proyecto:** *Diseño y evaluación de arquitecturas de optimización basadas en metaheurísticas para sistemas híbridos de energías renovables con hidrógeno verde*
**Autor:** Luciano Oliva · Ingeniería Civil Informática · PUCV
**Presentación:** `Presentacion_defensa_tesis_LOliva_v8.pptx`. Son 23 láminas de cuerpo, unos 22:30 min, y 29 de respaldo después de «Gracias»; las cinco últimas (48–52) muestran paso a paso el cálculo de P1, P2 y P3. Cada lámina, menos la portada, lleva su número arriba a la derecha (de la 2 a la 52): si la comisión pide «la lámina 15», es ese número, y los de este documento coinciden.
**Tesis:** `HRES-H2 LUCIANO OLIVA.pdf`. Las fuentes se citan por nombre de capítulo y sección.

Todas las cifras de este documento salen de los CSV del experimento (`notebooks/results/`), los mismos que generan las láminas. Si una cifra de la tesis no coincide con este documento, manda la tesis y hay que avisar.

---

## 0. Instrucciones para Claude (modo voz)

Vas a ayudar a Luciano a preparar la defensa oral de su proyecto de título. Tienes la tesis, la presentación y este documento.

**Tu rol cambia según lo que te pida:**
- **Ensayo de una lámina o bloque.** Luciano dice en voz alta lo que diría. Tú le devuelves:
  1. qué dijo bien;
  2. qué cifra o idea le faltó o dijo mal, comparando con la sección «Guion» y «Cifras y respaldo» de esa lámina;
  3. una frase más clara si se enredó.
- **Simulacro de comisión.** Haces de profesor evaluador. Preguntas de a una, con las de la sección 4 y las de «Preguntas probables» de cada lámina, y repreguntas si la respuesta es vaga. Al final le dices qué respuestas fueron débiles.
- **Explicación.** Si Luciano no entiende un concepto (por ejemplo, Holm o Iman–Davenport), explícalo en simple primero y después con el detalle que usa la tesis.
- **Ronda de cifras.** Le preguntas cifras clave (sección 1.2) y corriges.

**Reglas que no debes romper al corregirlo:**
1. **El híbrido PSO+GA no gana.** Queda 5.º de 7 y, en general, es peor que su padre PSO. Nunca lo ayudes a decir que «el híbrido es mejor». Lo correcto es: acelera al inicio, supera a RANDOM y a GA en algunas instancias, pero se estanca y no supera a PSO al agotar el presupuesto.
2. **«Sin evidencia de diferencia» no es «son iguales».** Si dice «son iguales», corrígelo.
3. **Significativo no es lo mismo que relevante:** cada valor p va con su tamaño de efecto.
4. **La diferencia con PSO es significativa, pero no robusta.** p Holm = 0,047, pero la prueba de signos da 0,070 y, a igual número de diseños únicos, 0,062. Debe decirlo con esa cautela.
5. **La fuerza bruta es la regla de medir, no una alternativa a las metaheurísticas.**
6. El foco de la defensa son las metaheurísticas y cómo se comparan, no la ingeniería eléctrica. La guía lo pidió así en una revisión anterior.
7. Si no sabes una cifra, dilo y búscala en la tesis. No la inventes.
8. Las respuestas marcadas **(respuesta sugerida)** son razonamientos de preparación que no están textuales en la tesis. Antes de que Luciano las use, contrástalas con la tesis y avísale si algo no calza.

---

## 1. Lo esencial en una página

### 1.1 El mensaje central (decirlo así, en 20 segundos)

> «Tomé un problema real de dimensionamiento de un sistema eólico–fotovoltaico con electrolizador y batería, y lo convertí en un banco de pruebas con óptimo exacto conocido. Ahí comparé siete algoritmos con el mismo presupuesto, entre ellos un híbrido PSO+GA, con un protocolo estadístico fijado antes de correr. El híbrido converge primero, pero se estanca y no supera a su padre PSO al agotar el presupuesto. Las metaheurísticas que mejor funcionan son SHO y GWO. Y el marco permite afirmar eso con evidencia.»

### 1.2 Cifras que hay que saber de memoria

| Qué | Cifra |
|---|---|
| Algoritmos | 7: GWO, PSO, GA, SHO, WOA, PSO+GA (híbrido) y RANDOM (línea base) |
| Instancias | 8 (I1–I8), todas con óptimo exacto por fuerza bruta |
| Réplicas y presupuesto | 30 réplicas (semillas 42–71) y 600 solicitudes por corrida (20 × 30 iteraciones) |
| Corridas | 1.680 (7 × 8 × 30), es decir, 1.008.000 simulaciones anuales |
| Fuerza bruta | 97.264.398 diseños en total; 6,8 M en I1; entre 5 y 104 min por instancia |
| Región factible | del 4,6 % (I7) al 69,0 % (I8) |
| Óptimo de I1 | 141,7 MW eólicos, 58,3 MW FV, electrolizador de 90 MW (18 × 5), batería de 20 MW × 1 h |
| Óptimo de I1 (resultados) | LCOE 0,2837 CNY/kWh, 8.429 t H₂/año, factor de planta 59,1 %, LCOH 19,63 CNY/kg |
| Friedman | χ² = 41,14; Iman–Davenport F(6; 42) = 42,00; p < 0,001 |
| Rango medio | SHO 1,62 · GWO 1,75 · WOA 3,25 · PSO 3,62 · **PSO+GA 5,12** · GA 5,75 · RANDOM 6,88 |
| Diferencia crítica de Nemenyi | 3,18; PSO+GA se separa de SHO y GWO |
| P2 (PSO+GA frente a…) | peor que PSO (p Holm 0,047), mejor que RANDOM (0,047), sin evidencia frente a GA (0,055), peor que GWO, SHO y WOA (0,047) |
| P1 por instancia | 11 +, 30 ≈ y 7 − en 48 contrastes; frente a RANDOM gana 8 de 8; frente a GA, 3 de 8 (I2, I4, I7) |
| Convergencia | PSO+GA 1.º en rango medio entre 40 y 260 solicitudes; en la segunda mitad baja su brecha solo un 3 % (PSO un 18 %, GWO un 75 %) |
| Duplicados | GA 32,7 % · PSO+GA 6,6 % · PSO 0,3 % |
| Potencia | con 8 instancias, 0,23 para un efecto mediano: solo se detectan efectos grandes |

### 1.3 Tiempos por bloque (total ≈ 22:30)

| Bloque | Láminas | Tiempo |
|---|---|---|
| Portada e índice | 1–2 | 0:40 |
| 1 · Contexto y problema | 3–4 | 2:10 |
| 2 · Modelo matemático | 5–8 | 4:10 |
| 3 · Metaheurísticas e hibridación | 9–11 | 3:30 |
| 4 · Resultados | 12–20 | 9:20 |
| 5 · Conclusiones | 21–23 | 2:40 |

---

## 2. Cómo hablarlo: consejos generales

1. **Cuenta una historia, no un índice.** El hilo es: el problema es difícil → propongo un híbrido que debería corregir una debilidad de PSO → lo pongo a prueba con reglas justas y óptimo conocido → resultado honesto → qué aprendí.
2. **Empieza cada lámina con la conclusión, no con la descripción.** Mal: «Este gráfico muestra la brecha en función de…». Bien: «PSO+GA es el que converge más rápido… pero se estanca. Fíjense en…».
3. **Señaliza los cambios de bloque.** «Con el problema planteado, paso al método», «Ahora, cómo se compara», «Y los resultados».
4. **Redondea al hablar y da la cifra exacta solo si importa.** Di «unos 22 minutos», «casi 100 millones de diseños», pero «p ajustado 0,047» exacto.
5. **Lee los gráficos para la comisión:** primero qué es cada eje y cada color, después qué mirar.
6. **No leas la lámina.** La lámina tiene la cifra; tú dices qué significa.
7. **El resultado «negativo» es un resultado.** Dilo con seguridad, no como disculpa: «la hipótesis del híbrido no se sostuvo al final del presupuesto, y el marco permite afirmarlo con evidencia; eso también es un aporte».
8. **Palabras que conviene evitar:** «demostré» (mejor «la evidencia respalda»), «el mejor algoritmo» (mejor «el mejor en este banco y con este presupuesto»), «son iguales» (mejor «sin evidencia de diferencia»).
9. **Si te preguntan algo que no sabes:** «Eso no lo medí; lo que sí puedo decir es…», y vuelve a un dato que sí tienes.

### Glosario mínimo (para explicar en una frase)

- **WPEB:** sistema *Wind–PV–Electrolysis–Battery* de Li et al. (2024), en Damao Banner (Mongolia Interior), año meteorológico 2008.
- **LCOE:** costo nivelado de la energía, la función objetivo. Es el costo anualizado dividido por la energía útil (la que va al electrolizador más la vendida a la red), en CNY/kWh.
- **LCOH:** costo por kilo de hidrógeno, un indicador secundario definido en la tesis: costo anualizado dividido por la masa de H₂.
- **AGSR:** fracción anual de la energía renovable que se vende a la red. Tiene un tope (C5).
- **Solicitud de evaluación:** una simulación de un diseño durante un año completo (8.760 h). Es la unidad del presupuesto.
- **Brecha:** cuánto peor es el LCOE encontrado que el óptimo exacto, en %.
- **Reglas de Deb:** comparan dos diseños así: el factible gana al infactible; entre factibles gana el de menor LCOE; entre infactibles, el que viola menos.
- **Â12 (Vargha–Delaney):** probabilidad de que una corrida de A sea mejor que una de B. 0,5 significa sin diferencia; más de 0,5 favorece a A.
- **Holm:** corrección por comparaciones múltiples; ajusta los valores p cuando se hacen varios contrastes.
- **Mann–Whitney:** compara dos muestras independientes por rangos (P1).
- **Wilcoxon de rangos con signo:** compara dos algoritmos de forma pareada sobre las instancias (P2).
- **Friedman / Iman–Davenport:** prueba si hay alguna diferencia entre los 7 algoritmos usando rangos por instancia; Iman–Davenport es su versión corregida (P3).
- **Nemenyi / diferencia crítica:** post-hoc de Friedman. Dos algoritmos cuyos rangos medios difieren más que 3,18 son distintos.
- **Hodges–Lehmann (HL):** estimador del desplazamiento típico entre dos muestras, en puntos de brecha.
- **IQR:** rango intercuartil, la medida de dispersión entre corridas.
- **DE:** desviación estándar; la tesis la llama *desviación típica*. En la lámina 15 va en gris, solo como dato: las corridas extremas la inflan, así que la dispersión se compara con el IQR.
- **pbest / gbest:** mejor posición que encontró cada partícula y mejor del enjambre.
- **BLX-α:** cruce que genera un hijo en un intervalo ampliado entre los dos padres.

---

## 3. Lámina por lámina

Formato de cada lámina:
- **Muestra:** lo que hay en la lámina.
- **Guion:** lo que se dice; el tiempo va entre corchetes.
- **Cifras y respaldo:** de dónde sale cada dato.
- **Cómo decirlo:** consejos de forma.
- **Preguntas probables:** con la respuesta preparada.

---

### Lámina 1 · Portada [0:20]

**Muestra:** título del proyecto, nombre, carrera y universidad.

**Guion:** «Buenos días. Mi nombre es Luciano Oliva y presento mi proyecto de título. El trabajo compara 7 metaheurísticas, entre ellas un híbrido de PSO con operadores genéticos, en el dimensionamiento de un sistema renovable que produce hidrógeno verde, usando instancias cuyo óptimo exacto conozco.»

**Cómo decirlo:** pausado y mirando a la comisión. La última frase («cuyo óptimo exacto conozco») es el gancho: dilo con énfasis.

---

### Lámina 2 · Índice [0:20]

**Muestra:** los 5 bloques. 1) Contexto y problema; 2) Modelo matemático; 3) Metaheurísticas e hibridación; 4) Resultados; 5) Conclusiones.

**Guion:** «Cinco bloques: el contexto y el problema; el modelo matemático; las metaheurísticas y el híbrido; los resultados, que son el núcleo; y las conclusiones, donde respondo cada objetivo. Después del cierre hay láminas de respaldo con las ecuaciones, los hiperparámetros y la sensibilidad.»

**Cómo decirlo:** rápido. Avisar que hay respaldo da confianza: la comisión sabe que hay detalle si lo pide.

---

## Bloque 1 · Contexto y problema

### Lámina 3 · Hidrógeno verde con un recurso intermitente [1:20]

**Muestra:** tres tarjetas a la izquierda: hidrógeno verde con recurso variable, dimensionar mal cuesta, el desafío es de búsqueda. A la derecha, la pregunta de investigación: «¿Aporta algo hibridar PSO y GA?».

**Guion:**
- El H₂ verde se produce por electrólisis con electricidad renovable. Viento y sol son intermitentes y no coinciden en el tiempo, así que el sistema combina eólica, fotovoltaica, electrolizador y batería, y vende a la red el excedente con un tope anual.
- Dimensionar es decidir cuánto instalar de cada componente. Equivocarse cuesta, y no de forma simétrica: en I1, con el electrolizador más chico que admite un diseño factible (55 MW en vez de 90 MW), el mejor LCOE sube 29,5 %; con 100 MW, solo 0,2 %. Aun en el óptimo, el electrolizador trabaja al 59 % de su capacidad, porque el recurso es intermitente.
- Lo que interesa desde la informática: cada diseño se evalúa simulando un año hora a hora. No hay fórmula ni gradiente.
- La pregunta de investigación es de método: con el mismo presupuesto pequeño de 600 solicitudes por corrida, ¿un híbrido PSO+GA llega al óptimo exacto con más fiabilidad que PSO, que GA y que la búsqueda aleatoria? Por fiabilidad se entiende la distribución de la brecha final en corridas independientes.

**Cifras y respaldo:**
- 55 MW → +29,5 %; 100 MW → +0,2 %. Fuente: `brute_force_per_catalog.csv`, mejor LCOE factible por tamaño de electrolizador en I1.
- Factor de planta de 59 %. Fuente: `brute_force_summary.csv`, columna `optimum_electrolyzer_cf`.
- Caso de referencia (Li et al., 2024). Tesis, cap. «Marco teórico» (Base conceptual; Problema de optimización del sistema WPEB).
- Pregunta de investigación. Tesis, cap. «Descripción del problema», sección «El problema metodológico y la pregunta de investigación».

**Cómo decirlo:** la parte de energía, breve (unos 30 s). El peso va en «esto es un problema de búsqueda». Cierra leyendo la pregunta de investigación con calma: es la frase que se responde al final.

**Preguntas probables:**
- *¿Por qué subdimensionar cuesta más que sobredimensionar?* **(respuesta sugerida)** Con un electrolizador chico, una parte mayor de la energía tiene que ir a la red, que tiene tope, y el diseño factible obliga a reducir la eólica. El costo por energía útil sube mucho. Con uno más grande, el electrolizador absorbe los picos y el costo extra de inversión casi se compensa.
- *¿Por qué esa definición de fiabilidad?* Porque el orden por tasa de acierto cambia según el umbral que se elija. La distribución completa de la brecha no depende de un umbral arbitrario.

---

### Lámina 4 · Objetivo general y objetivos específicos [0:50]

**Muestra:**
- **Objetivo general:** evaluar el desempeño de metaheurísticas clásicas y de un híbrido PSO+GA en el dimensionamiento óptimo de un sistema renovable con hidrógeno verde, analizando la calidad de sus soluciones frente al óptimo exacto, su convergencia y su consistencia con un protocolo estadístico fijado a priori.
- **Específicos, en tres grupos:**
  - El problema: (1) analizar el modelo, (2) implementar y verificar el simulador, (3) evaluar críticamente sus supuestos, (4) formular instancias con su óptimo exacto.
  - El método: (5) implementar y comparar las clásicas y PSO+GA con presupuesto idéntico y una línea base.
  - La evidencia: (6) caracterizar el desempeño con estadística, (7) determinar la sensibilidad.

**Guion:** leer el objetivo general y nombrar los tres grupos, sin leer los siete. Cerrar con «al final respondo cada uno con su evidencia».

**Cifras y respaldo:** tesis, cap. «Objetivos». Ojo: hay tres redacciones pendientes del aval del profesor guía. El objetivo general pasó de «desarrollar y validar un marco metodológico» (la versión del seminario) a «evaluar el desempeño», y los objetivos 5 y 6 se ajustaron a un solo híbrido.

**Cómo decirlo:** es la lámina que la comisión usa para evaluar. Enlaza el objetivo general con la lámina 21, que responde cada objetivo. El verbo es «evaluar»: la tesis promete un resultado sobre los algoritmos, no un software.

**Preguntas probables:**
- *¿Por qué el objetivo es evaluar y no construir un marco, como en el seminario?* (respuesta sugerida) Porque lo que la tesis responde es cómo se desempeñan los algoritmos en este problema. El marco (simulador verificado, óptimo exacto, contrato de presupuesto, protocolo estadístico) es el medio que hace válida esa evaluación, y su valor queda declarado como aporte a la Ingeniería Informática, en el cap. «Conclusiones».

---

## Bloque 2 · Modelo matemático

### Lámina 5 · El sistema y sus cuatro decisiones [1:00]

**Muestra:**
- **A la izquierda**, el esquema del sistema: eólica W (continua) y FV P = Ctot − W van a un bus, y del bus salen el electrolizador (nE módulos → H₂), la batería (BP y duración k) y la red eléctrica (venta ≤ AGSRmáx).
- **A la derecha**, las variables x = (W, nE, BP, k), en rojo: 1 continua + 3 de catálogo, es decir, 341 catálogos por cada W. El rojo marca las decisiones también en la lámina siguiente. El dominio en I1 es:
  - W ∈ [0, 200] MW;
  - nE ∈ {10, …, 20} módulos de 5 MW, o sea E = 50–100 MW;
  - BP ∈ {0, 5, …, 50} MW;
  - k ∈ {1, 2, 4} h.
- **Abajo**, el despacho con prioridad fija (electrolizador → batería → red) y lo que entrega cada simulación: LCOE, AGSR, H₂ y factor de planta.

**Guion:** la capacidad total es fija y se reparte entre eólica y FV. Todo pasa por un bus que alimenta primero al electrolizador; el excedente carga la batería y el resto se vende. Hay cuatro decisiones: una continua y tres de catálogo.

**Cifras y respaldo:**
- Dominio y catálogos. Tesis, cap. «Diseño experimental», sección «Espacio de decisión»; `instances.csv`.
- Despacho. Tesis, cap. «Marco teórico» (subsección «Despacho horario del sistema») y cap. «Metodología» (sección «Simulación horaria y despacho»).

**Cómo decirlo:** recorre el esquema con la mano, de izquierda a derecha. Di «una continua y tres de catálogo»: esa mezcla explica después los diseños duplicados.

**Preguntas probables:**
- *¿Por qué la FV no es una variable?* Porque la capacidad renovable total es fija (C2): al elegir W queda determinada P.
- *¿Se compra energía de la red?* No. El sistema solo vende excedentes.

---

### Lámina 6 · El modelo en una vista [1:10]

**Muestra:**
- **Las variables de decisión van en rojo y negrita.** La leyenda, arriba a la derecha, dice «en rojo, las decisiones: x = (W, n_E, B^P, k)».
- **Función objetivo:** min LCOE(**x**) = C_ann(**x**) / (1000 · E_use(**x**)), con E_use = Σ (P_el + P_grid) Δt. Todo depende de x.
- **Restricciones** (la variable en rojo de cada una entre paréntesis):
  - C1, balance horario (ninguna: es el despacho de cada hora);
  - C2, capacidad: **W** + P = Ctot (W reparte la capacidad, y la FV es lo que queda);
  - C3, tamaño del electrolizador: E = u·**n_E** ≤ 0,5 Ctot;
  - C4, operación: SOC ≤ B^E = **B^P**·h_**k**, cargas y descargas ≤ **B^P**, y carga mínima del electrolizador;
  - C5, venta a red: AGSR(**x**) ≤ AGSRmáx.
- **Columna «se garantiza por»:** C1 y C4 por el despacho; C2 y C3 por el dominio; C5 solo al cerrar el año.
- **Tarjetas:** «Confiabilidad sin LPSP» y «Caja negra».

**Guion:**
- Se minimiza el LCOE, el costo anualizado dividido por la energía útil.
- Las cinco restricciones, una por una, en una frase cada una.
- La aclaración: no hay LPSP porque no hay una demanda que abastecer. La confiabilidad entra como balance exacto (C1) y tope de venta (C5).
- Lo importante para el optimizador: C5 solo se sabe al terminar de simular el año. Es una caja negra con una restricción que se verifica a posteriori.
- Dos diseños se comparan con las reglas de Deb.

**Cifras y respaldo:**
- Formulación. Tesis, cap. «Descripción del problema», sección «Formulación del problema de dimensionamiento»; cap. «Diseño experimental», secciones «Función objetivo e indicadores» y «Cinco grupos de restricciones».
- Ecuaciones completas (costos con CRF, H₂, batería): lámina de respaldo 24.

**Cómo decirlo:** no leas las ecuaciones símbolo por símbolo. Lee el nombre de cada restricción y enfatiza la columna de la derecha: «C5 solo se conoce al final». Eso justifica todo lo que viene. Usa el rojo como hilo: «el optimizador solo mueve lo rojo. W reparte la capacidad, n_E dimensiona el electrolizador, B^P y k acotan la batería, y x completo decide si se cumple C5».

**Preguntas probables:**
- *¿Por qué C1 no tiene nada en rojo?* Porque el balance horario no lo elige el optimizador: lo cumple el despacho de cada hora, dados los tamaños. Las decisiones entran a C1 solo a través de la generación y de los límites de la batería y el electrolizador.
- *¿Por qué P, E y B^E no van en rojo?* Porque se calculan a partir de las decisiones: P = Ctot − W, E = u·n_E y B^E = B^P·h_k. Por eso C4 muestra B^E = B^P·h_k: así se ve dónde actúa la duración k.
- *¿Por qué LCOE y no LCOH como objetivo?* Porque es la función objetivo del modelo de referencia (Li et al.). El LCOH se reporta como indicador secundario y el artículo informa valores inconsistentes (lámina 26).
- *¿Por qué reglas de Deb y no penalizaciones?* **(respuesta sugerida)** No exigen calibrar un coeficiente de penalización, que cambiaría el desempeño según el valor elegido. Además se aplican igual a todos los algoritmos.
- *¿Qué es E_use?* La energía útil del año: la que va al electrolizador más la vendida a la red.

---

### Lámina 7 · 8 instancias: una variación por vez respecto de I1 [1:00]

**Muestra:**
- **Matriz.** Columnas por capacidad (100, 200 y 300 MW) y filas por límite de venta a red (≤ 0,30, ≤ 0,20, ≤ 0,10). Cada celda lleva la barra de % factible y los catálogos por W:

| | 100 MW | 200 MW | 300 MW |
|---|---|---|---|
| ≤ 0,30 | — | I8: 69,0 %, 341 | — |
| ≤ 0,20 | I5: 45,8 %, 186 | **I1**: 37,9 %, 341 (+I3) | I4: 25,4 %, 651 |
| ≤ 0,10 | I6: 18,7 %, 186 | I2: 10,1 %, 341 | I7: 4,6 %, 651 |

- **I3** = I1 con catálogo fino: módulos de 2,5 MW, batería en pasos de 2,5 MW y duraciones de 1, 2, 4 y 8 h. Son 1.701 catálogos, 5 veces más que I1, con 40,3 % factible.
- **Panel «Qué cambia y qué provoca»:**
  - el límite de venta cambia la factibilidad, del 4,6 % al 69,0 %, y el óptimo usa ese límite en 8 de 8;
  - la escala cambia el electrolizador, de 25–50 MW en I5 a 50–150 MW en I4, y los catálogos, de 186 a 651;
  - no cambian el sitio, el año, los costos, el despacho ni el presupuesto;
  - cada instancia tiene óptimo exacto, con entre 1,9 M y 34,0 M diseños.

**Guion:** para comparar algoritmos no basta una instancia: armé 8, todas variaciones de I1. Las filas cambian el límite de venta a red, y con él la región factible. Las columnas cambian la escala. I3 es I1 con catálogos más finos. Si un algoritmo se comporta distinto en una instancia, la causa está declarada.

**Cifras y respaldo:**
- Datos. `instances.csv` y `brute_force_summary.csv`.
- Tesis, cap. «Descripción del problema», sección «Instancias del problema»; cap. «Diseño experimental», sección «Instancias de optimización»; cap. «Resultados», sección «Las instancias y su óptimo exacto».
- Tabla detallada: lámina de respaldo 29.

**Cómo decirlo:** señala I1 en el centro y muévete por fila (factibilidad) y por columna (escala). La idea a dejar: «una variación por vez; la causa queda declarada».

**Preguntas probables:**
- *¿Por qué no hay instancias en las esquinas superiores (100 y 300 MW con 0,30)?* **(respuesta sugerida)** Se eligió variar un factor por vez desde I1 y combinar escala con el límite más exigente, que es el caso difícil. Las esquinas holgadas aportarían poco a la discriminación entre algoritmos.
- *¿Por qué I3 tiene más diseños factibles que I1, si es más fina?* **(respuesta sugerida)** La región física es la misma; el catálogo fino agrega combinaciones intermedias, y una fracción similar o algo mayor cae dentro de la región factible.
- *¿Las instancias I5–I8 se agregaron después?* Sí. Las hipótesis y las pruebas se fijaron antes de correrlas, lo que limita el riesgo de ajustar el análisis a los datos.

---

### Lámina 8 · Por qué no basta un método exacto [1:00]

**Muestra:**
- **8.760 h, evaluación costosa:** cada diseño exige simular el año hora a hora, porque la batería acopla una hora con la siguiente. No hay gradiente y el dominio es mixto.
- **4,6 %, factibilidad estrecha:** en I7 solo el 4,6 % de los diseños es factible; en I8, el 69,0 %. En 8 de 8 instancias, el óptimo usa más del 99 % del límite de venta a red.
- **6,8 M, la enumeración no escala:** 6,8 M diseños en I1 y entre 5 y 104 min por instancia. Con una segunda variable continua, solo I1 tomaría unos 246 días.
- **Pie:** la fuerza bruta es la regla de medir, no la alternativa. Una corrida usa 600 solicitudes, entre 3.100 y 56.703 veces menos que la enumeración, y tarda unos 3,8 s.

**Guion:** explica los tres obstáculos y termina con la idea del pie.

**Cifras y respaldo:**
- Tiempos y diseños. `brute_force_summary.csv` (`elapsed_s`, `evaluated`); tiempo por corrida en `algorithm_runs.csv`.
- Tesis, cap. «Descripción del problema», sección «Naturaleza de la dificultad computacional»; cap. «Diseño experimental», sección «Óptimo exacto por fuerza bruta».
- Los 246 días son una extrapolación: el tiempo de I1 multiplicado por los 20.001 valores de una segunda variable continua con el mismo paso.

**Cómo decirlo:** esta lámina responde de antemano la pregunta más probable de la comisión («¿para qué metaheurísticas si puedes enumerar?»). Dilo con convicción: «aquí la enumeración es posible solo porque elegí un problema con una sola variable continua, justamente para tener la regla de medir».

**Preguntas probables:**
- *¿Por qué no usar un método exacto, como programación entera mixta?* **(respuesta sugerida)** El LCOE y la AGSR salen de una simulación horaria con estado (la batería) y reglas de despacho. No hay una formulación algebraica cerrada que un solver pueda usar directamente sin reformular todo el despacho, y esa reformulación escala con las 8.760 horas.
- *¿Qué significa que el óptimo esté pegado al límite?* Que la restricción C5 está activa. El mejor diseño vende justo el máximo permitido, así que los algoritmos tienen que afinar sobre un borde, lo que es difícil para cualquier búsqueda.

---

## Bloque 3 · Metaheurísticas e hibridación

### Lámina 9 · Siete competidores bajo un mismo contrato [1:00]

**Muestra:**
- **Cifras:** 7 algoritmos, 5 clásicas, 1 híbrido, 1 línea base y 600 solicitudes.
- **Lista con colores**, los mismos de todos los gráficos:
  - GWO, tres líderes guían la manada;
  - PSO, memoria personal y social;
  - GA, torneo, cruce BLX-α y mutación;
  - SHO, agrupación dinámica de hienas;
  - WOA, cerco, exploración y espiral;
  - PSO+GA, PSO con inyección genética;
  - RANDOM, línea base sin aprendizaje.
- **«El mismo contrato para todos»:** el mismo simulador y la misma codificación, 600 solicitudes contando los duplicados, reglas de Deb e hiperparámetros canónicos fijados a priori.

**Guion:** PSO y GA son los padres del híbrido. RANDOM es indispensable: sin ella no se sabe si un algoritmo aprende o solo muestrea. Lo único que cambia entre competidores es el operador de búsqueda.

**Cifras y respaldo:**
- Tesis, cap. «Marco teórico», sección «Optimización metaheurística», con la descripción de cada algoritmo por sus ecuaciones.
- Tesis, cap. «Diseño experimental», sección «Selección y configuración de los algoritmos».
- Hiperparámetros: lámina de respaldo 25 y `algorithm_hyperparameters.csv`.

**Cómo decirlo:** señala los colores («los van a ver en todos los gráficos»). Insiste en «el mismo contrato»: es lo que hace justa la comparación.

**Preguntas probables:**
- *¿Por qué GWO, WOA y SHO, si se los critica como metáforas sin novedad?* Es una crítica conocida: Sörensen (2015) y Camacho-Villalón, Dorigo y Stützle (2023) muestran que GWO y WOA reutilizan ideas de PSO. No se incluyen por su metáfora sino por sus mecanismos, se describen por sus ecuaciones y se evalúan con el mismo presupuesto, la misma línea base y el óptimo exacto. La tesis lo trata en el cap. «Marco teórico», en la subsección sobre la crítica a las metaheurísticas basadas en metáforas.
- *¿Por qué no ajustaste los hiperparámetros?* Para que la comparación no dependa de cuánto esfuerzo de ajuste recibió cada algoritmo. Se usan los valores canónicos de la literatura, fijados antes de ver resultados. El ajuste con presupuesto declarado queda como trabajo futuro.
- *¿Por qué cuentan los duplicados?* Porque en un problema real cada simulación cuesta lo mismo, se repita o no el diseño. Un algoritmo que repite diseños desperdicia presupuesto, y eso debe reflejarse.

---

### Lámina 10 · El híbrido PSO+GA: qué debilidad pretende corregir [1:10]

**Muestra:**
- **Tarjeta naranja, «PSO: explota rápido, pero se estanca»:** la memoria pbest y gbest lo hace avanzar rápido; su debilidad es que el enjambre se contrae y deja de generar candidatos lejanos. Del PSO se conserva el bucle completo: 20 partículas y constricción de Clerc–Kennedy.
- **Tarjeta verde, «GA: explora, pero sin dirección»:** torneo, BLX-α y mutación generan candidatos nuevos; su debilidad es que no tiene memoria direccional. Del GA se toman sus tres operadores, con los mismos valores del GA puro.
- **Franja marrón:** la hipótesis. En cada iteración, las 5 peores partículas se reemplazan por hijos del GA. El enjambre sigue explotando y los hijos reinyectan diversidad: el 24 % de las solicitudes son hijos.

**Guion:** PSO y GA fallan de formas complementarias. La hipótesis es que inyectar diversidad estructurada dentro del enjambre corrige el estancamiento sin perder velocidad. Ningún padre se modifica. Frente a PSO, la comparación funciona como una ablación en bloque: la única diferencia es el componente inyectado.

**Cifras y respaldo:**
- El 24 % sale de 29 iteraciones × 5 hijos = 145 de 600 solicitudes.
- Tesis, cap. «Marco teórico», sección «Optimización metaheurística»: la tensión entre exploración y explotación, la hibridación según la taxonomía de Talbi (2002) y el híbrido GA–PSO de Kao y Zahara (2008).
- En la taxonomía de Talbi, PSO+GA es un **híbrido de bajo nivel, cooperativo y heterogéneo (LTH)**.

**Cómo decirlo:** es la lámina de la «idea». Habla de exploración frente a explotación con un ejemplo: «PSO es como un grupo que corre todo hacia el mejor punto conocido; GA mete gente nueva que mira en otras partes». Deja claro que es una **hipótesis**, porque los resultados la ponen a prueba.

**Preguntas probables:**
- *¿Por qué 5 hijos y no otro número?* Se fijó a priori (un cuarto de la población) y no se optimizó. Es una limitación declarada, y la ablación del número de hijos es el primer punto del trabajo futuro.
- *¿Por qué reemplazar a las peores y no a partículas al azar?* **(respuesta sugerida)** Para no destruir la información de las mejores, que siguen guiando al enjambre. Los hijos ocupan el lugar de las que menos aportan.
- *¿Qué quiere decir «ablación en bloque»?* Que frente a PSO solo cambia la inyección genética completa, sin separar el aporte de cada operador.

---

### Lámina 11 · Cómo opera PSO+GA en cada iteración [1:20]

**Muestra:**
- **Fila azul, el bucle de PSO sin cambios:**
  1. inicializar 20 partículas;
  2. evaluar: decodificar x, simular 8.760 h y obtener LCOE y AGSR, con mérito de Deb (+1 solicitud);
  3. actualizar pbest y gbest;
  4. mover con v = χ[v + c1r1(pbest − x) + c2r2(gbest − x)].
- **Fila marrón, la inyección genética:**
  5. elegir las 5 peores;
  6. torneo k = 3 sobre los pbest;
  7. cruce BLX-α (pc 0,9, α 0,5);
  8. mutación gaussiana (pm 0,1, σ = 10 % del rango);
  9. los hijos reemplazan a las 5 peores, con v = 0 y sin memoria.
- **Cierre:** ¿600 solicitudes? Si no, vuelve a evaluar; si sí, el resultado es el mejor diseño (gbest).
- **Notas:** presupuesto, contrato con tope duro y padres intactos.

**Guion:** explica qué información se pasan. El GA recibe del enjambre su memoria (los pbest) y devuelve hijos que reemplazan a las peores. Los hijos se evalúan al inicio de la iteración siguiente, dentro de las mismas 20 solicitudes. El ciclo termina exactamente en 600, y el contrato impide pedir la 601.

**Cifras y respaldo:**
- Tesis, cap. «Marco teórico» (PSO, GA e hibridación) y cap. «Diseño experimental» (configuración).
- Detalle de cuándo actúa cada uno: lámina de respaldo 28 (20 iniciales + 435 movidas por PSO + 145 hijos = 600).

**Cómo decirlo:** sigue el flujo con el puntero: arriba de izquierda a derecha, baja, y abajo de derecha a izquierda. Lo clave en una frase: «el GA toma la memoria del enjambre y le devuelve diversidad».

**Preguntas probables:**
- *¿Por qué los hijos van sin memoria y con velocidad cero?* **(respuesta sugerida)** Para que no hereden una dirección que los devuelva de inmediato a la zona de la que se los quiso sacar. Su pbest se inicializa con su primera evaluación.
- *¿Los hijos gastan presupuesto al crearse?* No. Se evalúan en la iteración siguiente, dentro de las 20 solicitudes de esa iteración.
- *¿Cómo se garantiza el presupuesto idéntico?* Toda solicitud pasa por un evaluador con tope duro, y al cierre se verifica el total; `verificar_resultados.py` confirma 600 exactas por corrida.

---

## Bloque 4 · Resultados

### Lámina 12 · Siete pasos para separar el algoritmo del azar [0:50]

**Muestra:**
- **Ocho tarjetas.** Los siete pasos con lo que se hizo en cada uno:
  1. **Diseñar:** 8 instancias, 7 algoritmos, R = 30 y 600 solicitudes.
  2. **Preguntar:** P1, P2 y P3 declaradas; bilateral, α = 0,05, ε = 0,01 %.
  3. **Explorar:** convergencia, distribución y Shapiro–Wilk.
  4. **Elegir la prueba:** Mann–Whitney, Wilcoxon y Friedman.
  5. **Cuantificar:** Â12, IC bootstrap al 95 % y Hodges–Lehmann.
  6. **Corregir:** Holm por familia.
  7. **Reportar:** también lo no significativo.
- **La octava tarjeta**, «Dos familias»: control (PSO+GA frente a cada rival, con padres y RANDOM como confirmatorios) y línea base (cada clásica frente a RANDOM).

**Guion:** el protocolo es el de la guía de comparación estadística del profesor guía (E. Vega). Las hipótesis, α y ε se fijaron antes de correr las instancias nuevas, I5 a I8.

**Cifras y respaldo:**
- Tesis, cap. «Diseño experimental», sección «Protocolo de comparación estadística»; cap. «Marco teórico», sección «Riesgos metodológicos que aborda este trabajo» (Demšar 2006, García 2008, Derrac 2011, Arcuri 2014).
- Implementación en `scripts/analisis_estadistico.py`.

**Cómo decirlo:** nombra los siete verbos seguidos, como lista (diseñar, preguntar, explorar, elegir, cuantificar, corregir, reportar). Destaca «fijado antes de ver los datos».

**Preguntas probables:**
- *¿Qué es ε = 0,01 %?* Una tolerancia: una brecha de 0,01 % o menos cuenta como 0, para no distinguir diferencias numéricamente irrelevantes.
- *¿Por qué bilateral?* Porque no se asume de antemano que el híbrido sea mejor. Se pregunta si difiere, en cualquier dirección.

---

### Lámina 13 · Banco de pruebas: óptimo conocido y tres preguntas [1:00]

**Muestra:**
- **Tarjetas:** 8 instancias con óptimo exacto · 1.680 corridas (7 × 8 × 30) · 600 solicitudes · 97,3 M diseños enumerados.
- **Texto:** los contrastes planificados y la respuesta: brecha al óptimo exacto, no al mejor observado.
- **Tres preguntas, tres pruebas:**

| Pregunta | Prueba |
|---|---|
| P1 · En una instancia, ¿PSO+GA difiere del rival? | Mann–Whitney + Â12 + Holm (8 instancias) |
| P2 · En general, sobre las 8 | Wilcoxon pareado + Holm |
| P3 · Entre los 7 | Friedman + Iman–Davenport + Nemenyi |

- **Pie:** bilateral, α = 0,05, ε = 0,01 %. Shapiro–Wilk rechaza la normalidad en 49 de 56 muestras, por eso todas las pruebas son de rangos.

**Guion:** la variable de respuesta es la brecha a un valor conocido. Presenta las tres preguntas con su prueba.

**Cifras y respaldo:**
- Normalidad: `stat_normality.csv`.
- Diseño: `stat_design.csv`.
- Mapa de decisión completo: lámina de respaldo 31.

**Cómo decirlo:** «tres preguntas: en una instancia, en general, entre todos». Repítelo igual en las láminas 16, 17 y 18 para que la comisión lo siga.

**Preguntas probables:**
- *¿Por qué Mann–Whitney y no t de Student?* Las brechas están acotadas en cero y son asimétricas, y Shapiro–Wilk rechaza la normalidad en 49 de 56 muestras. Las pruebas de rangos no la suponen.
- *¿Por qué P1 no es pareada?* Cada algoritmo usa su propio flujo aleatorio, así que dentro de una instancia la corrida *k* de A no tiene relación con la *k* de B: las muestras son independientes. Entre instancias sí se parea, porque es la misma instancia.
- *¿Por qué 30 réplicas?* Es el estándar de la literatura de comparación de metaheurísticas. Con R = 30, la potencia por instancia para un efecto mediano es 0,48.

---

### Lámina 14 · PSO+GA converge primero y se estanca después de 260 solicitudes [1:20]

**Muestra:**
- **Gráfico:** 8 paneles, uno por instancia. El eje X son las solicitudes acumuladas (0–600) y el eje Y la brecha al óptimo en %.
- **Curvas:** la mediana de 30 corridas, con el IQR como banda tenue. PSO+GA en marrón, PSO en naranja, GA en verde, RANDOM en gris discontinuo, y el óptimo como línea punteada en 0.
- **Pie:** en rango medio de los siete, PSO+GA es 1.º entre 40 y 260 solicitudes; desde 400, ningún algoritmo se mueve más de un puesto.

**Guion:**
- Primero cómo leerlo: ejes, colores y que en cada punto todos gastaron lo mismo.
- PSO+GA es el que converge más rápido, que es lo que buscaba la inyección.
- Pero después se estanca. A mitad del presupuesto ya lidera PSO; en la segunda mitad, la brecha del híbrido baja solo un 3 %, mientras GWO, SHO y WOA la reducen un 75, un 65 y un 55 %.
- Brecha mediana final por instancia: PSO+GA de 0,61 a 1,38 %; PSO de 0,26 a 0,74 %; GA de 0,66 a 2,66 %; RANDOM de 1,04 a 2,36 %.
- Es descriptivo: las pruebas vienen después.

**Cifras y respaldo:**
- Curvas: `algorithm_history.csv` (30 puntos de control por corrida, cada 20 solicitudes).
- Rango medio por punto de control: `stat_convergencia.csv`.
- Tesis, cap. «Resultados», sección «Comparación estadística de los optimizadores», subsección «Exploración de los datos»; cap. «Conclusiones», donde se discute que la convergencia matiza la conclusión.

**Cómo decirlo:** es la lámina más visual. Señala un panel donde se ve claro (I6 o I3: ahí PSO, en naranja, termina por debajo del marrón). Frase clave: «converge primero… y se estanca».

**Preguntas probables:**
- *Con menos presupuesto, ¿ganaría el híbrido?* No se puede concluir. GWO, WOA y SHO ajustan su paso de exploración a explotación según la fracción de iteraciones, así que con menos presupuesto habrían pasado antes a explotar. Lo que sí se sostiene: el orden es relativo a 600 solicitudes.
- *¿Por qué se estanca el híbrido?* Lectura de la tesis, no contrastada: con presupuesto fijo, cada hijo del GA es una evaluación que el enjambre no usa para afinar cerca del óptimo, y los hijos a veces repiten diseños.
- *¿Por qué solo cuatro algoritmos en el gráfico?* Para leer al híbrido frente a sus padres y la línea base. El rango medio que se menciona incluye a los siete.

---

### Lámina 15 · En 30 corridas, PSO+GA es 5.º de 7 en brecha mediana y en dispersión [1:00]

**Muestra:**
- **Boxplot:** una caja por algoritmo en cada instancia, ordenadas por rango medio de Friedman (SHO, GWO, WOA, PSO, PSO+GA, GA y RANDOM). El eje está recortado en 4 %: 41 corridas quedan por encima.
- **Fila de 7 tarjetas** con la brecha mediana media, el IQR medio y, en gris, la desviación estándar (DE) media, que va solo como dato. El pie dice: «dispersión: IQR; la DE, en gris, solo como dato».

| Algoritmo | Brecha mediana media | IQR medio | DE media (solo dato) |
|---|---|---|---|
| SHO | 0,25 % | 0,62 pp | 0,67 pp |
| GWO | 0,21 % | 0,48 pp | 0,43 pp |
| WOA | 0,41 % | 0,71 pp | 0,67 pp |
| PSO | 0,58 % | 0,86 pp | 0,69 pp |
| **PSO+GA** | **0,79 %** | **1,04 pp** | **1,00 pp** |
| GA | 1,15 % | 1,14 pp | 1,61 pp |
| RANDOM | 1,62 % | 1,23 pp | 0,94 pp |

**Guion:** un resultado no basta con algoritmos estocásticos; hay que mirar la distribución. Las cajas más bajas son de GWO y SHO. PSO+GA es 5.º en mediana y 5.º en dispersión: menos disperso que GA y RANDOM, más que PSO, GWO, SHO y WOA. La desviación estándar queda en gris, solo como dato: la dispersión se compara con el IQR, porque unas pocas corridas extremas inflan la desviación (GA: IQR 1,14 pp, DE 1,61 pp).

**Cifras y respaldo:**
- `algorithm_summary.csv` (mediana, IQR, desviación estándar y brecha mediana por instancia y algoritmo), promediado sobre las 8 instancias. El IQR y la DE se pasan a puntos de brecha dividiendo por el óptimo exacto de cada instancia.
- Tabla completa por instancia: láminas de respaldo 40–47.
- Tesis, cap. «Resultados», subsección «Exploración de los datos»; cap. de anexos, «Resultados detallados por instancia».
- Por qué la DE no se interpreta sola: cap. «Diseño experimental», párrafo de la descripción de los datos («la desviación típica se conserva en los archivos de resultados como descriptor, pero no se interpreta aisladamente como consistencia»). La tesis la llama *desviación típica*; es lo mismo que desviación estándar. La razón de fondo está en el marco teórico, «Por qué pruebas no paramétricas»: el resultado está acotado por el óptimo, es asimétrico y tiene empates y atípicos.

**Cómo decirlo:** explica la caja en una frase («la línea negra es la mediana; la caja, la mitad central de las corridas»). Muestra que en I6 la caja de PSO+GA es muy alta: ahí hay corridas malas. Para la DE basta una frase, señalando la línea gris: «la desviación la dejo como dato; la dispersión la comparo con el IQR». No te detengas más: si preguntan, las respuestas están abajo.

**Preguntas probables:**
- *¿Por qué GWO tiene mejor mediana pero SHO mejor rango?* El orden de las tarjetas es por rango de Friedman, que cuenta en cuántas instancias cada uno gana. La mediana media promedia magnitudes. Son dos resúmenes distintos y los dos ponen a SHO y GWO arriba.
- *¿Qué pasa en I6?* Es una instancia pequeña (100 MW) y con límite estricto (0,10). PSO, PSO+GA y GA tienen corridas que quedan lejos, lo que muestra la importancia de mirar la dispersión y no solo la mediana.
- *¿Por qué el IQR y no la desviación estándar?* Porque las brechas están acotadas cerca de cero, son asimétricas y tienen atípicos, y la desviación eleva al cuadrado las distancias: unas pocas corridas extremas la inflan. GA lo muestra: su IQR medio es 1,14 pp y su desviación, 1,61 pp. El IQR mide la mitad central de las corridas y las colas no lo mueven. La tesis lo declara en Diseño experimental: la desviación se conserva como descriptor, pero no se interpreta sola como consistencia.
- *Si ordeno por desviación estándar, ¿cambia el resultado?* **(respuesta sugerida)** Sí, un poco: el orden sería GWO, WOA, SHO, PSO, RANDOM, PSO+GA y GA, así que PSO+GA pasa de 5.º a 6.º y RANDOM queda delante. Lo que cambia ese orden son las colas. Las corridas de RANDOM se reparten de forma pareja: su IQR es el mayor (1,23 pp), pero no tiene corridas muy alejadas. GA y PSO+GA sí las tienen, y por eso su desviación supera lo que su IQR haría esperar. En promedio sobre las instancias, la peor corrida queda por encima del tercer cuartil 1,66 pp en RANDOM, 3,37 pp en PSO+GA y 5,77 pp en GA. Eso sale de `algorithm_summary.csv`, como peor brecha menos brecha del Q3. En ningún caso RANDOM es mejor: tiene la peor mediana (1,62 %). La dispersión se lee siempre junto a la mediana.

---

### Lámina 16 · P1 por instancia: 11 +, 30 ≈ y 7 − en 48 contrastes [1:10]

**Muestra:** tabla de PSO+GA frente a cada rival × I1…I8. Cada celda lleva el símbolo y el Â12; la última columna, el conteo +/≈/−.

| PSO+GA frente a | Resumen +/≈/− | Detalle |
|---|---|---|
| PSO (padre) | 0 / 8 / 0 | sin evidencia de diferencia en ninguna instancia |
| GA (padre) | 3 / 5 / 0 | mejor en I2, I4 e I7 (Â12 ≈ 0,71–0,72) |
| RANDOM (base) | 8 / 0 / 0 | mejor en todas (Â12 0,65–0,84) |
| GWO | 0 / 4 / 4 | peor en I2, I5, I6 e I7 |
| SHO | 0 / 6 / 2 | peor en I5 e I7 |
| WOA | 0 / 7 / 1 | peor en I6 |

Pie: el mayor efecto significativo es de 1,64 puntos de brecha (0,0053 CNY/kWh), frente a RANDOM en I7.

**Guion:**
- Cómo leer la tabla: + mejor, − peor, ≈ sin evidencia; el número es Â12.
- Las tres primeras filas son las confirmatorias: gana a RANDOM en las 8, a GA en 3, y frente a PSO no hay diferencia en ninguna.
- Frente a GWO, SHO y WOA, nunca gana y pierde en 7 contrastes.
- Precaución: significativo no es relevante, y el mayor efecto es de 1,64 puntos.

**Cifras y respaldo:**
- `stat_per_instance.csv` (Mann–Whitney, Â12 con IC bootstrap, HL y Holm sobre las 8 instancias de cada par).
- Gráficos de Â12 con intervalos: láminas de respaldo 32, 33 y 35.
- **Cálculo paso a paso:**
  - **Lámina 48**, una celda resuelta: PSO+GA frente a GA en I2.
    - De los 900 pares, PSO+GA tiene menor brecha en 644: Â12 = 644/900 = 0,716 y U = 256.
    - Con σ_U = 67,56 (corregida por empates), z = (194 − 0,5)/67,56 = 2,864 y p = 0,0042.
    - La tabla de Holm de esa fila lo lleva a 0,033, así que la celda es «+».
  - **Lámina 49**, los 48 valores p, antes y después de Holm. Sirve para explicar por qué celdas con p < 0,05 quedan en «≈». Ejemplo: PSO en I5, p = 0,009 → 0,074.
- Tesis, cap. «Resultados», sección «Comparación estadística de los optimizadores».

**Cómo decirlo:** guía la vista por colores: «la fila verde es RANDOM, todo a favor; las rosadas abajo son GWO, SHO y WOA». No leas los 48 números.

**Preguntas probables:**
- *¿Qué significa Â12 = 0,82 frente a RANDOM en I1?* Que en el 82 % de los pares de corridas, PSO+GA obtiene menor LCOE que RANDOM.
- *¿Por qué Holm sobre 8 instancias?* Porque para cada par de algoritmos se hacen 8 contrastes (uno por instancia), y sin corrección aumentaría la probabilidad de un falso positivo.

---

### Lámina 17 · P2 en general: supera a RANDOM, es superado por PSO, sin evidencia frente a GA [1:00]

**Muestra:** una tabla de cinco columnas con lo que decide: en cuántas instancias gana el híbrido, el p ajustado y el tamaño del efecto. Los p sin corregir y las otras dos pruebas están en el respaldo 34.

| PSO+GA frente a | Instancias a favor | p Holm | HL [pp] | Lectura |
|---|---|---|---|---|
| PSO (padre) | 1 de 8 | **0,047** | 0,11 | PSO+GA peor * |
| GA (padre) | 6 de 8 | 0,055 | −0,30 | sin evidencia |
| RANDOM (base) | 8 de 8 | 0,047 | −0,75 | PSO+GA mejor |
| GWO | 0 de 8 | 0,047 | 0,50 | PSO+GA peor |
| SHO | 0 de 8 | 0,047 | 0,54 | PSO+GA peor |
| WOA | 0 de 8 | 0,047 | 0,30 | PSO+GA peor |

**Pie, en tres líneas:**
1. Una mediana por algoritmo en cada instancia; Wilcoxon pareado sobre las 8 instancias, con Holm (α = 0,05). HL: diferencia típica de brecha; si es negativa, PSO+GA queda más cerca del óptimo.
2. «* Frente a PSO, significativo, pero no robusto: la prueba de signos da p = 0,070. Las tres pruebas, en la lámina 34 (respaldo).»
3. Potencia de 0,23 para un efecto mediano: solo se detectan efectos grandes. «Sin evidencia» no significa «iguales».

**Guion:**
- Ahora la unidad es la instancia.
- Frente a PSO, el híbrido tiene mejor mediana solo en 1 de 8 (p Holm 0,047): significativo, **pero no robusto**, porque la prueba de signos da 0,070 y no coincide.
- Frente a GA: 6 de 8 a favor, pero p = 0,055, sin evidencia.
- Frente a RANDOM: 8 de 8 a favor y significativo.
- Con potencia 0,23, «sin evidencia» no significa «iguales».

**Cifras y respaldo:**
- `stat_global.csv` (Wilcoxon sobre el LCOE y sobre la brecha relativa, prueba de signos, HL pareado y Holm por familia).
- Potencia: `stat_power.csv`.
- Robustez: el mismo contraste con tres pruebas coincide en 5 de 6; la excepción es PSO. La tabla completa, con Wilcoxon p, p brecha relativa, p signos y el gana–empata–pierde, está en la **lámina de respaldo 34**.
- **Cálculo paso a paso:**
  - **Lámina 50**, frente a PSO, con las 8 diferencias de medianas del LCOE:
    - rangos de |d|: W+ = 35 y W− = 1, así que W = 1;
    - de los 256 signos posibles, 2 dan W ≤ 1: p = 2·2/256 = 0,016;
    - prueba de signos, 1 de 8 a favor: p = 2·(1 + 8)/256 = 18/256 = 0,070;
    - HL, mediana de los 36 promedios de Walsh de Δ: 0,11 pp.
  - **Lámina 51**, las diferencias Δ por instancia de los seis rivales, con «a favor» y HL, más la tabla de Holm de la familia.
- **Dato fino:** la única instancia a favor de PSO+GA frente a PSO es I1, y por −0,000002 CNY/kWh (Δ = −0,001 pp). En la práctica es un empate. Si te lo señalan, reconócelo: refuerza que el híbrido no mejora a PSO.

**Cómo decirlo:** esta es la lámina que «descarta la suerte». Pero sé honesto con PSO: señala el asterisco y di «es significativo, aunque no robusto, y lo presento con esa cautela». Esa honestidad suma puntos. Si quieren ver las otras pruebas, ve a la 34.

**Preguntas probables:**
- ***¿Por qué tantos p iguales (0,047)?*** Con 8 instancias, el menor p exacto posible de Wilcoxon bilateral es 2/256 ≈ 0,0078. Cuando un algoritmo gana en las 8, sale ese mínimo: es el 0,008 de la columna «Wilcoxon p» de la lámina 34. Holm, con 6 contrastes en la familia, multiplica el menor por 6 (0,047) y no deja que los siguientes queden por debajo. Es un límite del tamaño de muestra, no una coincidencia. El pie de la lámina 34 lo dice.
- *Entonces, ¿con 8 instancias se puede concluir algo?* Sí, cuando el efecto es grande y consistente, como frente a RANDOM o a GWO (8 de 8). Para efectos medianos la potencia es baja (0,23); por eso el trabajo futuro pide más instancias.
- *¿Qué es HL = 0,11 frente a PSO?* El desplazamiento típico: la brecha de PSO+GA es unos 0,11 puntos porcentuales mayor que la de PSO. Es una diferencia pequeña en magnitud.

---

### Lámina 18 · P3: hay diferencias globales entre los 7 algoritmos (p < 0,001) [1:00]

**Muestra:**
- **Diagrama de diferencia crítica:** los rangos medios de mejor a peor son SHO 1,62, GWO 1,75, WOA 3,25, PSO 3,62, PSO+GA 5,12, GA 5,75 y RANDOM 6,88. La diferencia crítica de Nemenyi es 3,18, y las barras negras unen a los que no se distinguen.
- **Tarjeta izquierda:** Friedman χ² = 41,14, p < 0,001; Iman–Davenport F(6; 42) = 42,00, p < 0,001. Se rechaza H0 y procede el post-hoc.
- **Tarjeta derecha:** PSO+GA tiene rango 5,12, puesto 5 de 7. En Nemenyi, 8 de 21 pares superan la diferencia crítica, y PSO+GA se separa de SHO y GWO.

**Guion:** en cada instancia se ordenan los 7 por su brecha mediana y se promedian los rangos. Hay diferencias globales. El híbrido queda 5.º, y SHO y GWO son significativamente mejores que él.

**Cifras y respaldo:**
- `stat_friedman.csv`, `stat_ranks.csv`.
- Rangos por instancia: lámina de respaldo 36.
- **Cálculo paso a paso (lámina 52):**
  - Σ R̄² = 1,625² + … + 6,875² = 136,00.
  - χ² = 96/56 · (136,00 − 112) = 41,14.
  - F = 7·41,14/(48 − 41,14) = 42,00.
  - CD = 2,948 · √(56/48) = 3,18.
  - La matriz de diferencias de rango medio resalta los 8 de 21 pares que superan la CD.

**Cómo decirlo:** lee el diagrama de izquierda (mejor) a derecha (peor). Explica las barras en una frase: «los que están unidos por una barra no se distinguen estadísticamente».

**Preguntas probables:**
- *¿Por qué PSO+GA no se separa de PSO, de WOA ni de GA en Nemenyi?* Porque sus rangos medios difieren menos que 3,18. Nemenyi es conservador con 8 instancias.
- *¿Por qué SHO es el mejor?* **(respuesta sugerida)** En este banco y con este presupuesto, SHO y GWO combinan un paso de exploración que se reduce con las iteraciones y una guía por varios líderes, y explotan mejor el final del presupuesto (ver lámina 14). No se generaliza más allá de este banco.

---

### Lámina 19 · Uso del presupuesto: GA repite 32,7 % de sus solicitudes; PSO+GA, 6,6 % [0:50]

**Muestra:**
- **Gráfico de barras de duplicados:** GA 32,7 %, PSO+GA 6,6 %, WOA 6,6 %, GWO 3,4 %, SHO 2,8 %, PSO 0,3 % y RANDOM 0,0 %.
- **Texto:**
  - qué se mide;
  - PSO+GA duplica más que PSO en 8 de 8 instancias;
  - por diseño, 145 de 600 solicitudes (24 %) son hijos del GA;
  - a igual número de diseños únicos, GA sigue 6.º de 7 y supera a RANDOM en 5 instancias en vez de 4.

**Guion:** una solicitud duplicada es un diseño ya evaluado que se vuelve a pedir: gasta presupuesto sin aportar información. Parte del costo de la inyección es que los hijos a veces repiten diseños del enjambre. Repetí el protocolo cortando a todos en los diseños únicos del GA: GA sigue 6.º, y la desventaja del híbrido frente a PSO queda en p ajustado 0,062, sobre α. Otra señal de que esa diferencia no es robusta.

**Cifras y respaldo:**
- `algorithm_summary.csv` (`mean_unique`, `mean_duplicates`).
- Sensibilidad a diseños únicos: `stat_unicos_*.csv`.
- Origen de los duplicados en GA: la élite (elite = 2) se vuelve a pedir en cada generación, y los hijos sin cruce ni mutación clonan al padre.

**Cómo decirlo:** es una lámina de «interpretación». Úsala para explicar el estancamiento: «no es solo que explore menos; también gasta parte del presupuesto en repetir».

**Preguntas probables:**
- *¿Por qué PSO casi no repite?* **(respuesta sugerida)** Su variable eólica es continua y las partículas siempre se mueven, así que es muy improbable volver a pedir exactamente el mismo vector decodificado.
- *¿No debiste descontar los duplicados?* Se cuentan a propósito: en la práctica cada simulación cuesta. Igual se hizo la sensibilidad sin ellos, y las conclusiones principales se mantienen.

---

### Lámina 20 · Qué significa el óptimo de I1 en términos de ingeniería [1:10]

**Muestra:**
- **Tabla del óptimo exacto de I1:**
  - eólica 141,7 MW y FV 58,3 MW;
  - electrolizador de 90 MW (18 × 5 MW);
  - batería de 20 MW × 1 h (20 MWh);
  - energía renovable de 585,9 GWh/año: 466,1 GWh (79,6 %) a electrólisis, 117,2 GWh (20,0 %, justo el tope de 0,20) a la red y 0 % vertida.
- **Tarjetas:** 8.429 t de H₂ al año · factor de planta 59,1 % · LCOE 0,2837 CNY/kWh · LCOH 19,63 CNY/kg.
- **Costo anualizado:** 165,5 M CNY/año.
- **Pie:**
  - en I1, la mejor de todas las corridas es de PSO+GA (−0,0014 % del óptimo de la malla, porque W es continua y la malla avanza de a 0,01 MW);
  - pero la corrida mediana de PSO+GA queda a 0,74 % y la de SHO a 0,22 %;
  - en las 8 instancias: batería de 1 h, sin vertimiento, factor de planta del 54 al 64 % y LCOH de 19,40 a 20,72 CNY/kg.

**Guion:** traducir el número a ingeniería. Destacar que el 20 % vendido es exactamente el tope (restricción activa). Después, el matiz: PSO+GA firma la mejor corrida en 7 de 8 instancias, pero la mejor corrida no describe a un algoritmo; la mediana sí.

**Cifras y respaldo:**
- `brute_force_top10.csv` (fila de rango 1 de cada instancia), `brute_force_comparison.csv` (mejor corrida) y `algorithm_summary.csv` (medianas).
- LCOH: tesis, cap. «Marco teórico», subsección «Costo nivelado del hidrógeno»; lámina de respaldo 26.

**Cómo decirlo:** esta lámina «aterriza» para la comisión de ingeniería. Usa números redondos: «unos 140 MW eólicos, 90 de electrólisis, una batería chica; unas 8.400 toneladas de hidrógeno al año; unos 20 yuanes el kilo». El remate sobre «la mejor corrida» es muy potente: muestra que entiendes por qué no se compara con el mejor caso.

**Preguntas probables:**
- *¿Por qué la batería óptima es tan chica (1 h)?* **(respuesta sugerida)** Porque la batería es cara frente a lo que aporta. Con el límite de venta a red y la carga mínima del electrolizador, conviene más ajustar el electrolizador y la mezcla eólica–FV que almacenar. En las 8 instancias el óptimo usa la duración más corta.
- *¿Cuánto es 19,63 CNY/kg en dólares?* La tesis no hace esa conversión: el modelo está en CNY, como el artículo de referencia. Si se pregunta, hay que decir que es una conversión aproximada fuera del alcance.
- *¿Por qué el LCOH no coincide con el artículo?* El artículo informa 10,62 y 14,16 CNY/kg para el mismo caso W190, valores incompatibles entre sí. Por eso la tesis define su propio LCOH y no lo valida contra la fuente.
- *¿Cómo puede una corrida ser mejor que el óptimo exacto?* El «óptimo» es exacto sobre la malla de W cada 0,01 MW; la metaheurística trabaja con W continua y puede caer entre dos puntos de la malla. La diferencia (−0,0014 %) es despreciable.

---

## Bloque 5 · Conclusiones

### Lámina 21 · Respuesta a cada objetivo específico [1:20]

**Muestra:** una tabla con objetivo, evidencia y estado.

| Objetivo | Evidencia | Estado |
|---|---|---|
| 1. Analizar el modelo | 4 decisiones, LCOE como objetivo y 5 restricciones; C5 solo al cerrar el año | Cumplido |
| 2. Implementar y verificar el simulador | Residuo de balance 0 MW; 8 de 11 indicadores de Li et al. con reproducción estrecha y 3 parcial (error máximo 9,7 %) | Cumplido; reproducción parcial |
| 3. Evaluar los supuestos | Año bisiesto: −0,46 % en el LCOE; viento a 105 m: −29 % en el LCOE de W190 (se mantiene 50 m); LCOH redefinido | Cumplido, alcance acotado |
| 4. Formular instancias con óptimo exacto | 8 instancias, 97.264.398 diseños, región factible del 4,6 al 69,0 % | Cumplido |
| 5. Implementar y comparar | 7 algoritmos, 1.680 corridas de 600 solicitudes, contrato de presupuesto | Cumplido; relativo al presupuesto |
| 6. Caracterizar el desempeño | P1: 11 + / 30 ≈ / 7 −; P2: mejor que RANDOM, peor que PSO, sin evidencia frente a GA; P3: 5.º de 7 | Cumplido; solo efectos grandes |
| 7. Determinar la sensibilidad | De AGSR 0,20 a 0,30, el mejor LCOE de la malla base baja 11 % y los factibles pasan del 19 al 36 % | Cumplido, alcance acotado |

Pie, objetivo general: SHO y GWO encabezan el orden; PSO+GA queda 5.º de 7, entre sus padres, y solo lidera hasta las 260 solicitudes. Cada brecha se mide contra el óptimo exacto.

**Guion:** recorrer los 7 en una frase cada uno, decir el estado con sus matices y cerrar con el objetivo general: decir el resultado de la evaluación y que es válida por tres vías independientes (pruebas deterministas del simulador, reproducción parcial de un caso publicado y el óptimo exacto contra el que se mide cada corrida).

**Cifras y respaldo:**
- Tesis, cap. «Conclusiones», sección «Cumplimiento de los objetivos». Los estados de la lámina son los de la tabla de cumplimiento de la tesis.
- Validación: `validation_metrics_8760.csv`; lámina de respaldo 37; cap. «Resultados», sección «Reproducción del modelo publicado».
- Bisiesto y viento: `best_design_horizon_sensitivity.csv`, `wind_height_sensitivity.csv`; lámina de respaldo 27.
- Sensibilidad AGSR: `sensitivity_agsr.csv`; lámina de respaldo 26; cap. «Resultados», sección «Análisis de sensibilidad».

**Cómo decirlo:** sin apuro, porque la comisión evalúa justo esto. Di los matices sin miedo: «cumplido con alcance acotado» es una respuesta madura, no una debilidad.

**Preguntas probables:**
- *¿Por qué «reproducción parcial»?* Sin las coordenadas exactas ni la serie meteorológica de los autores, no se puede declarar equivalencia. Se reproducen los indicadores de cada diseño (8 de 11 con error ≤ 5 %; ninguno sobre 25 %), pero no el óptimo publicado.
- *¿Por qué no usaste la serie de viento a 105 m si reproduce mejor?* Porque elegir a posteriori la serie que mejor reproduce un indicador sería ajustar el modelo a la fuente. Además, con 105 m el diseño W190 vendería 36,9 % a la red, sobre el límite.
- *¿Qué cambió en los objetivos 5 y 6?* Se ajustaron a un solo híbrido (PSO+GA). La redacción final está pendiente del aval del profesor guía.

---

### Lámina 22 · Qué aportó la hibridación y qué queda por hacer [1:00]

**Muestra:**

*Qué ganó y qué no ganó PSO+GA:*
- ✓ Converge primero: es 1.º en rango medio entre 40 y 260 solicitudes.
- ✓ Aprende: supera a RANDOM en 8 de 8 instancias.
- ✓ Mejora a GA en 3 de 8 instancias, aunque en general no es significativo (p = 0,055 con Holm).
- ✗ Se estanca: en la segunda mitad del presupuesto su brecha baja 3 %, frente a 18 % en PSO.
- ✗ Al agotar las 600 solicitudes, en general es peor que su padre PSO (p = 0,047 con Holm).
- ✗ Queda 5.º de 7; frente a GWO, SHO y WOA: 0 victorias y 7 derrotas por instancia.
- → La inyección no es gratuita: redistribuye un presupuesto fijo entre el enjambre y la recombinación.

*Trabajo futuro:*
1. Inyección adaptativa (activar el GA solo cuando el enjambre se estanca), con ablación del número de hijos y de su memoria.
2. Varios presupuestos y más instancias, años y sitios, para ganar potencia estadística.
3. Formulación multiobjetivo, con capacidad renovable libre y demanda de hidrógeno.

**Guion:** la inyección hace lo esperado al principio, acelerar, pero no corrige el estancamiento: con presupuesto fijo, cada hijo es una evaluación que el enjambre no usa para afinar. De ahí sale el trabajo futuro más directo.

**Cifras y respaldo:**
- Convergencia: `stat_convergencia.csv`. P1 y P2: `stat_per_instance.csv`, `stat_global.csv`. P3: `stat_ranks.csv`.
- Tesis, cap. «Conclusiones», secciones «Conclusiones técnicas y metodológicas», «Limitaciones» y «Trabajo futuro».

**Cómo decirlo:** es la respuesta a la pregunta de investigación. Dila de frente: «¿Aporta algo hibridar PSO y GA? En velocidad inicial sí; en calidad final, con este presupuesto, no». Después el trabajo futuro, que nace del resultado: suena coherente.

**Preguntas probables:**
- *Si el híbrido no ganó, ¿cuál es tu aporte?* Cuatro piezas:
  1. un híbrido implementado sin tocar a sus padres, con un contrato de presupuesto que ningún algoritmo elude;
  2. el óptimo exacto por enumeración vectorizada en 8 instancias, que convierte la comparación en una medición;
  3. el protocolo estadístico como módulo reutilizable;
  4. un flujo en que tablas, figuras y láminas salen de los datos.

  Y una respuesta respaldada a la pregunta, aunque sea negativa (cap. «Conclusiones», sección «Aporte a la Ingeniería Informática»).
- *¿Por qué no probaste otra configuración del híbrido?* Para no ajustar a posteriori. La configuración se fijó antes de ver resultados, y explorarla es trabajo futuro con su propio presupuesto declarado.

---

### Lámina 23 · Síntesis y gracias [0:20]

**Muestra:** «Un híbrido medido contra un óptimo conocido, con el mismo presupuesto que sus padres y las pruebas fijadas a priori: la inyección genética acelera la convergencia, pero no supera a PSO al agotar el presupuesto. Gracias. ¿Preguntas?»

**Guion:** leer la síntesis, agregar «y el marco permite decirlo con evidencia», agradecer.

**Cómo decirlo:** baja el ritmo, mira a la comisión y quédate en silencio después de «¿Preguntas?».

---

## 4. Láminas de respaldo (después de «Gracias»)

| N.º | Lámina | Cuándo usarla | Dato clave |
|---|---|---|---|
| 24 | Ecuaciones del modelo | Si preguntan por el detalle del modelo | Dominio de x, con las decisiones en rojo; NPC con reemplazos y O&M descontados; CRF; LCOE; M_H₂ = 1000·η_rect·η_el·E_el / HHV; LCOH = C_ann / M_H₂; SOC de la batería; despacho sin compras |
| 25 | Configuración de los siete | Hiperparámetros | PSO χ = 0,729, c1 = c2 = 1,49445, \|v\| ≤ 20 % del rango; GA torneo 3, BLX-0,5 con pc 0,9, mutación 0,1 y σ 10 %, élite 2; GWO a 2 → 0; SHO h 5 → 0; WOA b = 1 y a 2 → 0; PSO+GA con 5 hijos por iteración |
| 26 | Sensibilidad de la malla base | Efecto de las restricciones | AGSR 0,10 → 0,30: mejor LCOE de 0,328 a 0,256 (de 0,20 a 0,30, −11 %); la carga mínima solo pesa desde 0,50 |
| 27 | Supuestos de datos | Bisiesto, altura del viento, LCOH | Bisiesto: de −0,36 a −0,50 % en el LCOE (mejor diseño −0,46 %); viento a 105 m: LCOE de W190 0,1865 frente a 0,2637, con AGSR 0,369 (infactible); LCOH del artículo 10,62 y 14,16 |
| 28 | Cuándo actúa PSO y cuándo GA | Detalle temporal del híbrido | 600 = 20 iniciales + 435 movidas por PSO + 145 hijos del GA |
| 29 | Ocho instancias (tabla) | Detalle numérico de las instancias | Catálogos, diseños enumerados, % factible y LCOE óptimo de cada una |
| 30 | Condiciones justas | Equidad de la comparación | 600 solicitudes con duplicados, la solicitud 601 se rechaza, semillas 42–71, flujo propio por algoritmo |
| 31 | Mapa de decisión | Por qué cada prueba | P1 no pareado → Mann–Whitney; P2 pareado → Wilcoxon; P3 bloques → Friedman |
| 32 | Â12 confirmatorios | Intervalos del tamaño de efecto | Frente a RANDOM 8/8, frente a GA 3/8, frente a PSO 0/8 |
| 33 | PSO+GA frente a GWO, SHO y WOA | Los otros clásicos y la amenaza del recorte | 0 +, 17 ≈, 7 −; respuesta preparada sobre el recorte a los límites |
| 34 | P2 con tres pruebas | Robustez de P2 o valores p sin corregir | Las tres pruebas coinciden en 5 de 6 contrastes; la excepción es PSO (Wilcoxon p 0,016, p Holm 0,047, signos 0,070). Explica por qué se repiten 0,008 (= 2/256) y 0,047 (Holm × 6) |
| 35 | Clásicas frente a RANDOM | ¿Las clásicas aprenden? | 4 de 5 con ventaja general (p 0,039); **GA no** (p 0,109) |
| 36 | Rangos de Friedman por instancia | De dónde sale el diagrama | PSO+GA es 5.º en 7 de 8 instancias |
| 37 | Validación contra Li et al. | Si preguntan por el simulador | 8 de 11 con error ≤ 5 %, ninguno > 25 %; el error de LCOE bajó de 95 % a 2 % entre la versión preliminar y la final |
| 38 | Operación de tres días | Cómo opera un diseño | 22 al 24 de mayo de 2008, mejor diseño de I1 |
| 39 | Parámetros del escenario | Costos y eficiencias | Vida de 25 años, tasa real de 4,35 %, eficiencia 0,75 (52,53 kWh/kg), carga mínima 30 %, reemplazo del electrolizador en el año 15 |
| 40–47 | Calidad final por instancia | Valores exactos por instancia | Mediana, IQR, mejor, peor, brecha y tasas de éxito ≤ 0,1 / 0,5 / 1 %. En verde y negrita, el mejor de cada columna: el menor en las cinco primeras y el mayor en las tasas; los empates se marcan todos. Las notas de cada lámina dicen quién gana cada columna |
| 48 | Cálculo de P1: una celda | Cómo sale una celda de la lámina 16 | PSO+GA frente a GA en I2: pares 644/0/256, Â12 = 0,716, U = 256, σ_U = 67,56, z = 2,864, p = 0,0042; Holm de la fila → 0,033 «+». Amarillo: donde manda el máximo acumulado de Holm |
| 49 | Cálculo de P1: los 48 p | Un p de P1 en particular | Arriba el p de Mann–Whitney y abajo el de Holm; verde/rojo = significativo tras Holm |
| 50 | Cálculo de P2 frente a PSO | Cómo salen W, p y HL de la lámina 17 | W+ = 35, W− = 1, p = 4/256 = 0,016 → Holm 0,047; signos 18/256 = 0,070; HL = 0,11 pp |
| 51 | Cálculo de P2: los seis | «A favor», HL y Holm de los seis rivales | Δ de brecha por instancia; tabla de Holm de la familia (por qué se repite 0,047) |
| 52 | Cálculo de P3 | Cómo salen χ², F y la CD de la lámina 18 | Σ R̄² = 136,00; χ² = 41,14; F = 42,00; CD = 3,18; 8 de 21 pares sobre la CD |

**Respuesta preparada sobre la columna «Mejor» (láminas 40–47) (respuesta sugerida):**
PSO+GA tiene el mejor valor de la columna «Mejor» en 7 de las 8 instancias. Va solo en I1, I5 e I8 y empatado en I2, I4, I6 e I7; solo en I3 lo tiene PSO. Si la comisión lo ve en verde, la respuesta es:
> «"Mejor" es una sola corrida de 30, el extremo de la distribución: dice que el híbrido *puede* llegar al óptimo, no que llegue de forma típica. El protocolo compara medianas y distribuciones completas, y ahí PSO+GA queda 5.º de 7 y, en general, detrás de PSO (p Holm 0,047, significativo pero no robusto). Es coherente con la convergencia: la inyección genética le da buenos diseños pronto, pero se estanca.»

No digas que el híbrido «gana» en esa columna sin esa aclaración.

En la misma línea, el menor IQR de I4 es de RANDOM (0,001625), con la peor mediana de I4. Una dispersión baja no es calidad: el IQR se lee junto a la mediana.

**Respuesta preparada sobre el recorte (lámina 33):**
> «Es posible que el recorte a los límites favorezca a GWO, WOA y SHO, y lo declaro como amenaza a la validez. Los óptimos están en la frontera del dominio: la batería más corta en todas las instancias y el máximo de electrolizadores en I2, I6 e I7. Como el vector se recorta antes de decodificar, las propuestas fuera de rango caen justo en el extremo. Pero GWO supera al híbrido también en I5, que no tiene el electrolizador en el límite, y no registré cuántas propuestas se recortan, así que no lo uso como explicación.»

---

## 5. Banco de preguntas difíciles (para el simulacro)

1. **«Si la fuerza bruta resuelve cada instancia, ¿para qué metaheurísticas?»** Es la regla de medir, no la alternativa. Es posible aquí solo por una variable continua y catálogos pequeños, y aun así toma hasta 104 min. Con una segunda variable continua, I1 tomaría unos 246 días (lámina 8).
2. **«Tu híbrido perdió. ¿Para qué lo hiciste?»** Para probar una hipótesis concreta sobre una debilidad de PSO. El resultado es informativo: acelera, pero no corrige el estancamiento con este presupuesto. Afirmarlo con evidencia, y no con una sola corrida, es justamente lo que el marco permite (láminas 22 y 14).
3. **«¿No será que el híbrido está mal implementado?»**
   - Los padres son intactos y usan los mismos valores que sus versiones puras.
   - El contrato de presupuesto se verificó en las 1.680 corridas.
   - El híbrido sí hace lo esperado al inicio: converge primero.
   - Además firma la mejor corrida en 7 de 8 instancias: llega a la zona del óptimo, pero con más dispersión.
4. **«¿Por qué 600 solicitudes?»** Es un presupuesto pequeño a propósito (20 × 30), porque cada evaluación simula un año. El orden de los algoritmos es relativo a ese presupuesto, y está declarado como limitación. Varios presupuestos es trabajo futuro.
5. **«¿Por qué solo 8 instancias? La potencia es baja.»** Es cierto: 0,23 para un efecto mediano. Por eso las conclusiones se formulan como «sin evidencia» cuando no hay significancia. Los efectos que sí se detectan son grandes y consistentes (8 de 8). Más instancias es trabajo futuro.
6. **«¿Por qué p = 0,047 en casi todo?»** Es el mínimo de Wilcoxon con n = 8 (0,0078), multiplicado por 6 por Holm (lámina 17).
7. **«¿La diferencia con PSO es real?»**
   - Es significativa con Holm (0,047): PSO tiene mejor mediana en 7 de 8 instancias.
   - No es robusta: la prueba de signos da 0,070 y, contando solo diseños únicos, 0,062.
   - La lectura correcta: «evidencia de que PSO+GA no mejora a PSO, con una desventaja pequeña (HL 0,11 pp)».
8. **«¿Por qué estas metaheurísticas y no otras (DE, CMA-ES)?»** La selección busca diversidad de mecanismos, no representatividad exhaustiva de la literatura ni novedad (cap. «Diseño experimental», sección «Selección y configuración de los algoritmos»). PSO y GA son referencias consolidadas y los padres del híbrido. GWO, WOA y SHO comparten la regla de cerco y difieren en la guía y en el calendario de contracción. Agregar otras es posible con la misma infraestructura.
9. **«¿Cuál es el aporte a la Ingeniería Informática?»** El marco: el contrato de presupuesto, el óptimo exacto vectorizado, el protocolo estadístico reutilizable y la trazabilidad completa de datos a láminas (lámina 22, pregunta 1).
10. **«¿Qué tan generalizables son los resultados?»** Poco y está declarado: un sitio, un año meteorológico, instancias paramétricas, un solo objetivo (LCOE) y un solo presupuesto.
11. **«¿Por qué no LPSP?»** No hay demanda que abastecer. La confiabilidad entra por el balance horario exacto (C1) y el tope de venta (C5) (lámina 6).
12. **«¿Por qué el GA no supera a RANDOM en general?»** Repite el 32,7 % de sus solicitudes (élite y clones), así que gasta un tercio del presupuesto sin información nueva. A igual número de diseños únicos mejora frente a RANDOM (5 instancias en vez de 4), pero sigue 6.º (láminas 19 y 34).

---

## 6. Plan sugerido de ensayo con Claude (modo voz)

1. **Calentamiento (5 min):** Claude pregunta 10 cifras de la sección 1.2; Luciano responde de memoria.
2. **Ensayo por bloques (25 min):** Luciano presenta un bloque completo con el cronómetro y Claude da devoluciones según la sección 3. Repetir el bloque 4, que es el más largo (9:20).
3. **Mensaje central (2 min):** decir la sección 1.1 en voz alta tres veces, hasta que salga natural.
4. **Simulacro de comisión (15 min):** Claude hace 6–8 preguntas de la sección 5 y de las «Preguntas probables», con repreguntas. Al final señala las 2 respuestas más débiles.
5. **Cierre (3 min):** Luciano dice las láminas 22 y 23 completas, sin mirar.
