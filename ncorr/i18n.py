"""Все надписи программы на русском и английском."""
import re

LANGS = ("ru", "en")

_lang = "ru"
OVERRIDES = {"ru": {}, "en": {}}  # надписи, изменённые в режиме разработчика (design.py)
TRACE = None  # в режиме разработчика: [(готовый текст, ключ)] за кадр — чтобы знать, какой ключ где нарисован

STRINGS = {
    "show_values": ("Показать значения", "Show readings"),
    "hide_values": ("Скрыть значения", "Hide readings"),
    "short_motion": ("Движение", "Motion"),
    "short_corr": ("Корреляция", "Correlation"),
    "short_twin": ("Разница на старте ε", "Starting offset ε"),
    "short_phase": ("Фазовая траектория", "Phase trajectory"),
    "short_time": ("Скорость v(t)", "Velocity v(t)"),
    "short_twins": ("Скорости в середине пружины", "Velocities at centre crossings"),
    "short_original": ("Исходный ряд", "Original series"),
    "short_copy": ("Сдвинутая копия", "Shifted copy"),
    "short_pairs": ("Вклады пар", "Pair contributions"),
    "short_result": ("Корреляция R(k)/R(0)", "Correlation R(k)/R(0)"),
    "short_sample": ("Выборка", "Sample"),
    "short_pair": ("Сравниваем пару {n}", "Compare pair {n}"),
    "short_product": ("Вклад пары {n}: {value}", "Pair {n}: {value}"),
    "short_rho": ("R({k}) / R(0) = {value}", "R({k}) / R(0) = {value}"),
    "short_split": ("Расхождение на шаге {n}", "Split at step {n}"),
    "advanced": ("Продвинутый режим", "Advanced mode"),
    "games": ("Игры", "Games"),
    "slalom_title": ("Фазовый слалом", "Phase slalom"),
    "slalom_menu_hint": ("Зал выбирает ход, ведущий проводит груз через трое ворот.", "The audience votes on how to steer the mass through three gates."),
    "quiz_menu_hint": ("Шесть коротких прогнозов для одного игрока.", "Six quick predictions for one player."),
    "slalom_goal_1": ("Пройдите между флажками на первой дуге. Выбор хода при x = 0 и v ≥ 1.",
                      "Pass between the flags on the first arc. Choose a move at x = 0 and v ≥ 1."),
    "slalom_goal_2": ("Ворота на второй дуге. После вашего хода груз один раз пройдёт середину без удара.",
                      "Aim for the second arc. After your move, the mass crosses the centre once without a kick."),
    "slalom_goal_3": ("Ворота на третьей дуге. После вашего хода груз дважды пройдёт середину без удара.",
                      "Aim for the third arc. After your move, the mass crosses the centre twice without a kick."),
    "slalom_gate": ("Ворота {n}", "Gate {n}"),
    "slalom_vote": ("Зал голосует", "Audience vote"),
    "slalom_raise": ("Покажите 1, 2 или 3 пальца.", "Hold up 1, 2 or 3 fingers."),
    "slalom_coast": ("Без удара", "No kick"),
    "slalom_weak": ("Слабый удар", "Weak kick"),
    "slalom_strong": ("Сильный удар", "Strong kick"),
    "slalom_moving": ("Груз движется", "In motion"),
    "slalom_approach": ("До первого голосования", "Approaching the first vote"),
    "slalom_progress": ("Дуга {current} из {target}", "Arc {current} of {target}"),
    "slalom_next": ("До следующего голосования", "Approaching the next vote"),
    "slalom_finish": ("Финиш", "Finish"),
    "slalom_recap": ("Решения зала", "Audience decisions"),
    "slalom_outcome": ("{n}. {choice} — {result}", "{n}. {choice} — {result}"),
    "slalom_yes": ("попали", "hit"),
    "slalom_no": ("мимо", "miss"),
    "slalom_score": ("Пройдено ворот: {hits} из {total}", "Gates cleared: {hits} of {total}"),
    "slalom_hit": ("Ворота {n} пройдены", "Gate {n} cleared"),
    "slalom_miss": ("Промах у ворот {n}", "Missed gate {n}"),
    "slalom_controls": ("Ведущий нажимает 1, 2 или 3 по выбору зала.", "Press 1, 2 or 3 for the audience’s choice."),
    "slalom_restart": ("Новый заезд", "New run"),
    "info_lecture": ("R({k}) / R(0) = {v}", "R({k}) / R(0) = {v}"),
    "last_crossing": ("Последнее прохождение x = 0", "Last crossing of x = 0"),
    "first_crossing": ("Ожидаем первое прохождение", "Waiting for the first crossing"),
    "crossing_result": ("{outcome}   v⁻ = {before}   v⁺ = {after}", "{outcome}   v⁻ = {before}   v⁺ = {after}"),
    "crossing_hit": ("Удар", "Kick"),
    "crossing_miss": ("Без удара", "No kick"),
    "lecture_pairs": ("Усреднение по выборке", "Averaging over the sample"),
    "lecture_count": ("Число отсчётов N = {n}", "Samples N = {n}"),
    "lecture_lag": ("Для k = {k} доступно пар: {pairs}", "At lag k = {k}, available pairs: {pairs}"),
    "game_title": ("Будет ли удар?", "Will there be a kick?"),
    "game_round": ("Опыт {n} из {total} · Верных прогнозов {score}", "Trial {n} of {total} · Correct predictions {score}"),
    "game_question": ("Груз прошёл x = 0 со скоростью yₙ = {y}. Будет ли удар при следующем прохождении?",
                      "The mass crossed x = 0 with yₙ = {y}. Will there be a kick at the next crossing?"),
    "game_rule": ("До следующего прохождения скорость меняет знак и растёт по модулю в {s} раза. Удар при v⁻ ≥ {a}.",
                  "At the next crossing velocity reverses sign and its magnitude grows by a factor of {s}. A kick occurs if v⁻ ≥ {a}."),
    "game_yes": ("Будет удар", "Kick"),
    "game_no": ("Удара не будет", "No kick"),
    "game_correct": ("Прогноз верный", "Correct prediction"),
    "game_wrong": ("Прогноз не совпал", "Prediction missed"),
    "game_result": ("{feedback}.  v⁻ = {before} {compare} {a}.  {outcome}.  v⁺ = {after}.",
                    "{feedback}.  v⁻ = {before} {compare} {a}.  {outcome}.  v⁺ = {after}."),
    "game_hit": ("Удар вычитает h = {h}", "The kick subtracts h = {h}"),
    "game_miss": ("Скорость непрерывна", "Velocity stays continuous"),
    "game_next": ("Следующий опыт", "Next trial"),
    "game_again": ("Сыграть ещё", "Play again"),
    "game_score": ("Завершено · Верных прогнозов {score} из {total}", "Complete · Correct predictions {score} of {total}"),
    "twin_main_legend": ("основная", "main"),
    "twin_second_legend": ("близкая (+ε)", "nearby (+ε)"),
    "twin_split_short": ("Траектории разошлись через {n} полупериодов", "Trajectories diverged after {n} half-periods"),
    "twin_same_short": ("Траектории пока близки", "Trajectories are still close"),
    "bw_on": ("Ч/Б", "B/W"),
    "bw_color": ("Цвет", "Color"),
    # Шапка и меню
    "msu": ("Московский государственный университет имени М.В. Ломоносова",
            "Lomonosov Moscow State University"),
    "faculty": ("Факультет вычислительной математики и кибернетики",
                "Faculty of Computational Mathematics and Cybernetics"),
    "course": ("Компьютерная демонстрация по курсу «Статистическая физика»",
               "Computer demonstration for the course “Statistical Physics”"),
    "title1": ("Осциллятор Неймарка:", "Neimark oscillator:"),
    "title2": ("динамический хаос и корреляционная функция", "dynamic chaos and the correlation function"),
    "window_title": ("Осциллятор Неймарка", "Neimark oscillator"),
    "model": ("Демонстрация", "Demonstration"),
    "tab_motion": ("Движение осциллятора", "Oscillator motion"),
    "tab_corr": ("Корреляционная функция", "Correlation function"),
    "demo": ("Построение корреляционной функции", "Building the correlation function"),
    "theory": ("Теория", "Theory"),
    "authors": ("Авторы", "Authors"),
    "exit": ("Выход", "Exit"),
    "back": ("Назад", "Back"),
    "lang_switch": ("English", "Русский"),
    "fullscreen_hint": ("F11 — полноэкранный режим", "F11 — full screen"),

    # Демонстрация: панели
    "p1_d": ("Процесс: скорость yₙ в моменты прохождения x = 0 (через полпериода)",
             "Process: velocity yₙ at the moments x = 0 (every half-period)"),
    "p1_c": ("Процесс: скорость v(t)", "Process: velocity v(t)"),
    "p2_d": ("Та же реализация, сдвинутая на k = {k}", "The same realization shifted by k = {k}"),
    "p2_c": ("Та же реализация, сдвинутая на τ = {tau}", "The same realization shifted by τ = {tau}"),
    "p3_d": ("Наложение: произведение отклонений (yₙ − ⟨y⟩)(yₙ₊ₖ − ⟨y⟩) / D",
             "Overlay: product of deviations (yₙ − ⟨y⟩)(yₙ₊ₖ − ⟨y⟩) / D"),
    "p3_c": ("Наложение: произведение отклонений (v(t) − ⟨v⟩)(v(t+τ) − ⟨v⟩) / D",
             "Overlay: product of deviations (v(t) − ⟨v⟩)(v(t+τ) − ⟨v⟩) / D"),
    "p4_d": ("Корреляционная функция R(k) / R(0)", "Correlation function R(k) / R(0)"),
    "p4_c": ("Корреляционная функция C(τ) / C(0)", "Correlation function C(τ) / C(0)"),
    "axis_n": ("n", "n"),
    "axis_t": ("t / π", "t / π"),
    "axis_k": ("k", "k"),
    "axis_tau": ("τ / π", "τ / π"),
    "legend_exp": ("эксперимент (среднее по выборке)", "experiment (sample average)"),
    "legend_theory": ("теория (марковское разбиение)", "theory (Markov partition)"),
    "legend_orig": ("исходный", "original"),
    "legend_shift": ("сдвинутый", "shifted"),
    "legend_pos": ("вклад > 0", "contribution > 0"),
    "legend_neg": ("вклад < 0", "contribution < 0"),
    "mean": ("среднее", "mean"),
    "zoom_hint": ("колесо мыши — масштаб, перетаскивание — прокрутка",
                  "mouse wheel — zoom, drag — scroll"),

    # Демонстрация: управление
    "sec_process": ("Процесс", "Process"),
    "mode_d": ("yₙ за полпериода", "yₙ per half-period"),
    "mode_c": ("непрерывный v(t)", "continuous v(t)"),
    "sec_params": ("Параметры осциллятора", "Oscillator parameters"),
    "preset_H": ("Точка H", "Point H"),
    "preset_E": ("Точка E", "Point E"),
    "preset_custom": ("Свои", "Custom"),
    "gamma": ("γ — рост амплитуды за период", "γ — amplitude growth per period"),
    "h": ("h / a — величина удара", "h / a — kick size"),
    "plane": ("Область хаоса", "Chaos region"),
    "phase": ("Фазовая плоскость (x, v)", "Phase plane (x, v)"),
    "sec_build": ("Построение", "Construction"),
    "samples": ("Длина выборки N", "Sample length N"),
    "speed": ("Скорость анимации", "Animation speed"),
    "run": ("Пуск", "Run"),
    "pause": ("Пауза", "Pause"),
    "step": ("Шаг", "Step"),
    "reset": ("Заново", "Reset"),
    "build_all": ("Построить всё", "Build all"),
    "info_value_d": ("R({k}) / R(0) = {v}   теория: {t}", "R({k}) / R(0) = {v}   theory: {t}"),
    "info_value_c": ("C({tau}) / C(0) = {v}   теория: {t}", "C({tau}) / C(0) = {v}   theory: {t}"),
    "info_stats_d": ("⟨y⟩ = {mean}   D = {var}", "⟨y⟩ = {mean}   D = {var}"),
    "info_stats_c": ("⟨v⟩ = {mean}   D = {var}", "⟨v⟩ = {mean}   D = {var}"),
    "info_partition_exact": ("Марковское разбиение: N = {n} (точное)", "Markov partition: N = {n} (exact)"),
    "info_partition_approx": ("Марковское разбиение: N = {n} (приближённое)",
                              "Markov partition: N = {n} (approximate)"),
    "info_edges": ("Аттрактор [{lo}, 1], точка ветвления {br}",
                   "Attractor [{lo}, 1], branching point {br}"),

    # Движение осциллятора
    "m_osc": ("Движение осциллятора", "Oscillator motion"),
    "m_phase": ("Фазовая траектория (x, v)", "Phase trajectory (x, v)"),
    "m_time": ("Скорость во времени v(t) — проекция траектории", "Velocity in time v(t) — projection of the trajectory"),
    "m_map": ("Отображение за полпериода yₙ → yₙ₊₁", "Half-period map yₙ → yₙ₊₁"),
    "sec_scenario": ("Сценарий", "Scenario"),
    "sc_normal": ("Нормальный режим", "Normal mode"),
    "sc_free": ("Без ударов", "No kicks"),
    "v0": ("v₀ — начальная скорость", "v₀ — initial velocity"),
    "sec_run": ("Опыт", "Experiment"),
    "step_pi": ("Шаг π", "Step π"),
    "projection": ("Проекция", "Projection"),
    "sections": ("Точки x = 0", "Points x = 0"),
    "formula_title": ("Отображение за полпериода:", "Half-period map:"),
    "formula_note": ("удар при x = 0, если скорость ≥ a; величины безразмерные", "kick at x = 0 if velocity ≥ a; dimensionless units"),
    "kick_label": ("удар: v → v − h", "kick: v → v − h"),
    "escaped": ("Движение ушло на бесконечность: удар слишком слаб. Нажмите «Заново» или измените h.",
                "The motion went to infinity: the kick is too weak. Press “Reset” or change h."),
    "state_line": ("t = {t}   x = {x}   v = {v}", "t = {t}   x = {x}   v = {v}"),
    "count_line": ("Прохождений x = 0: {n}   ударов: {hits}", "Passages of x = 0: {n}   kicks: {hits}"),
    "params_line": ("√γ = {s} (рост за полпериода)", "√γ = {s} (growth per half-period)"),
    "region_in_anomalous": ("Аномальный режим (h > a), область хаоса", "Anomalous mode (h > a), chaos region"),
    "region_in_normal": ("Нормальный режим (h < a), область хаоса", "Normal mode (h < a), chaos region"),
    "region_out_weak": ("Вне области хаоса: h/a < γ − 1, амплитуда растёт", "Outside the chaos region: h/a < γ − 1, amplitude grows"),
    "region_out_strong": ("Вне области хаоса: h/a > 1 + √γ", "Outside the chaos region: h/a > 1 + √γ"),
    "lg_now_short": ("текущее состояние", "current state"),
    "lg_kick_short": ("удар", "kick"),
    "lg_section_short": ("yₙ — скорость при x = 0", "yₙ — velocity at x = 0"),
    "lg_twin": ("близкая траектория v₀ + ε", "nearby trajectory v₀ + ε"),
    "y_star": ("y* — порог ветвления", "y* — branch threshold"),
    "sec_twin": ("Близкая траектория: v₀ + ε, ε =", "Nearby trajectory: v₀ + ε, ε ="),
    "twin_off": ("Без ε", "No ε"),
    "m_twins": ("Две траектории: v₀ и v₀ + ε", "Two trajectories: v₀ and v₀ + ε"),
    "m_seq": ("Последовательность yₙ", "Sequence yₙ"),
    "twin_same": ("пока совпадают; разойдутся через ≈ ln(1/ε)/ln√γ = {e}",
                  "still coincide; will split after ≈ ln(1/ε)/ln√γ = {e}"),
    "twin_split": ("разошлись через {n} полупериодов (оценка {e})", "split after {n} half-periods (estimate {e})"),
    "twin_hint": ("включите близкую траекторию справа", "turn on the nearby trajectory on the right"),
    "twin_nochaos": ("вне области хаоса эта оценка неприменима", "outside the chaos region this estimate does not apply"),

    # Подписи на графиках (оси, уровни, формулы)
    "g_x": ("x", "x"),
    "g_v": ("v", "v"),
    "g_a": ("a", "a"),
    "g_t": ("t / π", "t / π"),
    "g_n": ("n", "n"),
    "g_yn": ("yₙ", "yₙ"),
    "g_yn1": ("yₙ₊₁", "yₙ₊₁"),
    "g_ystar": ("y*", "y*"),
    "g_dy": ("|Δyₙ|", "|Δyₙ|"),
    "g_growth": ("ε·γ^(n/2)", "ε·γ^(n/2)"),
    "g_gamma": ("γ", "γ"),
    "g_ha": ("h/a", "h/a"),
    "g_mean_d": ("⟨y⟩", "⟨y⟩"),
    "g_mean_c": ("⟨v⟩", "⟨v⟩"),
    "g_overlay_d": ("⟨(yₙ − ⟨y⟩)(yₙ₊ₖ − ⟨y⟩)⟩ / D = {v}", "⟨(yₙ − ⟨y⟩)(yₙ₊ₖ − ⟨y⟩)⟩ / D = {v}"),
    "g_overlay_c": ("⟨(v(t) − ⟨v⟩)(v(t+τ) − ⟨v⟩)⟩ / D = {v}", "⟨(v(t) − ⟨v⟩)(v(t+τ) − ⟨v⟩)⟩ / D = {v}"),
    "map_formula": ("yₙ₊₁ = −√γ·yₙ − h·θ(−√γ·yₙ − a)", "yₙ₊₁ = −√γ·yₙ − h·θ(−√γ·yₙ − a)"),

    # Теория и авторы
    "theory_missing": ("Текст теории не найден.", "Theory text not found."),
    "lecturer": ("Лектор", "Lecturer"),
    "supervisor": ("Руководитель проекта", "Project lead"),
    "authors_title": ("Авторы", "Authors"),
    "to_be_added": ("будет добавлено", "to be added"),
}


STRINGS.update({
    'explain_mode': ('Объяснение', 'Explain'),
    'fast_mode': ('Быстро', 'Fast'),
    'loupe': ('Лупа', 'Magnify'),
    'loupe_active': ('Лупа ✓', 'Magnify ✓'),
    'whole_process': ('Весь процесс', 'Whole process'),
    'explain_shift': ('Сдвигаем копию процесса', 'Shifting the copy'),
    'explain_pair': ('Пара n = {n}: сравниваем отклонения', 'Pair n = {n}: compare deviations'),
    'explain_product': ('Пара n = {n}: вклад = {value}', 'Pair n = {n}: product = {value}'),
    'explain_full': ('По всей выборке: {n} пар → {value}', 'Full sample: {n} pairs → {value}'),
    'motion_scale': ('Масштаб пространства: ×{scale}', 'Spatial scale: ×{scale}'),
})

def set_lang(lang):
    global _lang
    _lang = lang


def lang():
    return _lang


def toggle():
    set_lang("en" if _lang == "ru" else "ru")


def base(key, lang=None):
    """Надпись из этого файла, без изменений из design.json."""
    return STRINGS[key][LANGS.index(lang or _lang)]


def raw(key, lang=None):
    """Надпись с учётом design.json, ещё без подстановки чисел."""
    lang = lang or _lang
    return OVERRIDES.get(lang, {}).get(key) or base(key, lang)


def t(key, **kw):
    s = raw(key)
    if kw:
        try:
            s = s.format(**kw)
        except (KeyError, IndexError, ValueError):  # в изменённой надписи испорчены {поля} — берём исходную
            s = base(key).format(**kw)
    if TRACE is not None:
        TRACE.append((s, key))
    return s


def traced_key(text):
    """Ключ, которым в этом кадре получен такой текст (самый поздний вызов t)."""
    for s, key in reversed(TRACE or ()):
        if s == text:
            return key
    return None


def _pattern(template):
    """Регулярное выражение для надписи с полями {…}: поля могут быть любым текстом."""
    parts = re.split(r"\{[^{}]*\}", template)
    return re.compile("(.*?)".join(re.escape(p) for p in parts) + "$", re.S)


def find_key(text):
    """Ключ надписи по её тексту на текущем языке, в том числе надписи с подставленными числами."""
    for key in STRINGS:
        if raw(key) == text:
            return key
    for key in STRINGS:
        template = raw(key)
        if "{" in template and _pattern(template).match(text):
            return key
    return None


def pick(entry):
    """Выбор из словаря {"ru": ..., "en": ...} с запасным вариантом."""
    if isinstance(entry, str):
        return entry
    return entry.get(_lang) or entry.get("ru") or ""
