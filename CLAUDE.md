# CLAUDE.md

Reglas para cualquier agente que programe en este repositorio. Cada regla termina con el código o la prueba que la
hace cumplir, y `tests/test_reglas_de_la_casa.py` falla si una de esas referencias desaparece.

- Los números los calcula el código. La página del comité falla si cita una cifra que no está en los hechos. `circuito/comite.py::comprobar` `tests/test_comite_y_panel.py::test_la_pagina_del_comite_solo_cita_cifras_calculadas`
- Ninguna cifra por persona. Todo se mide por equipo y la ficha que llega al programa no lleva a nadie. `tests/test_calculo.py::test_no_hay_ninguna_cifra_por_persona` `tests/test_asistente.py::test_la_ficha_no_lleva_a_ninguna_persona`
- El listón se fija antes de empezar y la decisión de cada piloto solo lo aplica. No se mueve para que un piloto pase. `circuito/calculo.py::decidir` `circuito/calculo.py::decidir_aumento` `tests/test_calculo.py::test_la_decision_de_un_piloto` `tests/test_aumento.py::test_la_decision_de_un_piloto_de_aumento`
- Una receta que aumenta no suma horas ni lleva euros. `tests/test_aumento.py::test_una_receta_que_aumenta_no_suma_horas` `tests/test_aumento.py::test_lo_que_aumenta_no_lleva_precio_en_euros`
- El asistente no se inventa una receta, y con datos personales para sin más preguntas. `tests/test_asistente.py::test_si_no_entiende_lo_dice_y_no_se_inventa_una_receta` `tests/test_asistente.py::test_con_datos_personales_para_en_ese_momento`
- Un dato personal de cliente no corre en el portal del grupo, aunque haya receta. `circuito/calculo.py::entorno` `tests/test_calculo.py::test_un_dato_personal_de_cliente_nunca_corre_en_el_portal_del_grupo`
- La página no llama a ningún modelo y lo dice. `tests/test_asistente.py::test_la_pagina_no_llama_a_nadie_y_dice_que_no_hay_modelo`
- Los datos del grupo salen del generador y las páginas de `docs/` las monta `build.py`. Nada de eso se edita a mano. `circuito/demo.py::generar` `tests/test_calculo.py::test_los_datos_del_repositorio_salen_del_generador` `tests/test_reglas_de_la_casa.py::test_las_paginas_publicadas_son_las_que_monta_el_codigo` `tools/guard.py::PROTEGIDOS`
- El grupo, sus equipos y sus cifras son ficticios y cada página lo dice. Ninguna empresa real aparece en el repositorio. `tests/test_reglas_de_la_casa.py::test_los_datos_y_las_paginas_dicen_que_son_ficticios`
- La prosa no usa rayas ni dos puntos a mitad de frase. `tests/test_comite_y_panel.py::test_la_prosa_no_usa_rayas_ni_dos_puntos_a_mitad_de_frase`

Terminado quiere decir lo que corre CI, que es `ruff check .`, `python -m pytest -q` y `python build.py`. `.github/workflows/ci.yml`

`tools/guard.py` está conectado como hook de Claude Code (`.claude/settings.json`). Rechaza las ediciones de arriba
antes de que ocurran. Es un cinturón de seguridad, no una frontera.
