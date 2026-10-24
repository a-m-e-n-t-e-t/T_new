# Hypotheses — INDEX

> Согласно AI-38 — каждое предложение пользователя трактуется как гипотеза, требующая проверки, доработки и оптимизации.
> Каждый запрос пользователя в dialog/ автоматически создаёт гипотезу в pending/ (RESTORED принцип).

## Статистика (auto-updated)

- **Total hypotheses:** 248
- **Accepted:** 61
- **Pending:** 187
- **Testing:** 0
- **Rejected:** 0
- **Acceptance rate:** 24.6% (61/248)
- **Auto-captured this run:** 0
- **Last updated:** 2026-10-22 06:29 UTC

## Lifecycle (per AI-38 / pipeline_v3.py)

1. User sends request → dialog/{date}/{ts}_user_request.md
2. update_proposal_tracking.py auto-captures → hypotheses/pending/H{N}_*.md
3. Phase 2-4: Analysis (contradictions, web-search, schema)
4. Phase 5+: Execution
5. Final: pending → testing → accepted/rejected (file moved between subdirs)

## Accepted (61)

### H10_grace_class_not_t800.md
**H10: Это варианты по типу Грейс а не т800**

### H11_full_dossier_grace_spectrum.md
**H11: Да**

### H12_vick_carl_canon_correction.md
**H12: Вик не может быть типом Грейс он т888. Также интегрируй все модели Грейс типов в...**

### H13_execute_all_steps.md
**H13: Выполни все следующие шаги**

### H14_pipeline_algorithm_v1.md
**H14: алгоритм обработки сообщения пользователя (1 проверить доступ к гитхаб если нет ...**

### H15_sync_desync_fix.md
**H15: мне кажется что произошла полная рассинхронизация гитхаб и диалога + папка ресур...**

### H16_pipeline_v2_v5_compliance.md
**H16: прочитай первый промпт мы кажется отклонились от него очень сильно попробуй восс...**

### H17_commits_not_created.md
**H17: кажется перестали создаваться коммиты**

### H18_test_ispravlennogo_pipeline__kommity_sno.md
**H18: тест исправленного pipeline — коммиты снова создаются**

### H19_proverka_chto_pipeline_snova_rabotaet_ko.md
**H19: проверка что pipeline снова работает корректно**

### H1_GRACE_spectrum.md
**H1: GRACE-спектр аугментированных людей**

### H1_automatic_pending_improvements.md
**H1: Автоматическое выполнение pending improvements (без запроса подтверждения)**

### H20_redme_takzhe_dolzhen_obnovlyatsya.md
**H20: редме также должен обновлятся**

### H21_readme_dolzhen_obnovlyatsya_avtomatiches.md
**H21: README должен обновляться автоматически**

### H22_finalnyy_test_avtoobnovleniya_readme.md
**H22: финальный тест автообновления README**

### H23_prover_dostup_k_githab.md
**H23: проверь доступ к гитхаб**

### H24_polnostyu_prover_ridmi_on_ustarel.md
**H24: полностью проверь ридми он устарел**

### H25_motoko_-_koncepciya.md
**H25: мотоко - концепция**

### H26_polnostyu_peremesti_gits_v_koncepcii.md
**H26: полностью перемести гитс в концепции**

### H27_pochemu_kommity_vse_esche_ne_sozdayutsya.md
**H27: почему коммиты все еще не создаются на гитхаб проверь**

### H28_sravni_rabotu_alisy_i_svoyu_mne_kazhetsy.md
**H28: сравни работу алисы и свою мне кажется алиса более подробная структурированная**

### H29_vozmozhno_sleduet_dorabotat_arhiv_i_shem.md
**H29: возможно следует доработать архив и схему под стандарты алисы**

### H30_prodolzhi_i_potom_zapusti_verifikaciyu_d.md
**H30: продолжи и потом запусти верификацию для нового архива**

### H31_prodolzhi.md
**H31: продолжи**

### H32_prodolzhi_i_potom_prover_arhiv_na_dublir.md
**H32: продолжи и потом проверь архив на дублирование**

### H33_ya_imel_vvidu_chto_nekotorye_polya_arhiv.md
**H33: я имел ввиду что некоторые поля архива содержат одни и те же данные**

### H34_arhiv_dolzhen_byt_na_russkom.md
**H34: архив должен быть на русском**

### H35_dobav_chto_pri_obnovlenii_arhiva_znachen.md
**H35: добавь что при обновлении архива значение полей должны быть на русском**

### H36_test_pipeline_v2_s_proverkoy_russkogo_ya.md
**H36: тест pipeline v2 с проверкой русского языка**

### H37_vozmozhno_piton_skripty_tozhe_sleduet_hr.md
**H37: возможно питон скрипты тоже следует хранить по версиям на гитхаб**

### H38_proanaliziruy_koncepciyu_shema_1374_vozm.md
**H38: проанализируй концепцию схема 1,374 возможно алиса поможет структурировать архив**

### H39_pered_integraciey_shemy_alisy_1_sinhroni.md
**H39: перед интеграцией схемы алисы 1 синхронизируй наши 2 проанализируй весь диалог 3...**

### H3_integrate_external_T-800_analysis.md
**H3: Интеграция детального анализа T-800 от внешнего ИИ (Алиса/Yandex GPT) в архив**

### H40_vypolni_vse_12_predlozheniy_po_uluchshen.md
**H40: выполни все 12 предложений по улучшению**

### H41_mne_kazhetsya_chto_shema_skript_i_arhiv.md
**H41: мне кажется что схема скрипт и архив не согласованы между собой**

### H42_test_soglasovannosti_22_v-rules.md
**H42: тест согласованности 22 V-rules**

### H43_test_fiks_records.md
**H43: тест фикс records**

### H44_proanaliziruy_dialog_mne_kazhetsya_chto.md
**H44: проанализируй диалог мне кажется что ты обновлял только Pipeline но не обновлял ...**

### H45_da__sozday_pipeline_v30_s_polnym_algorit.md
**H45: да — создай pipeline v3.0 с полным алгоритмом**

### H46_test_pipeline_v30__schema-driven.md
**H46: тест pipeline v3.0 — schema-driven**

### H47_prover_vozmozhno_nuzhno_perenesti_nekoto.md
**H47: проверь возможно нужно перенести некоторые поля в архиве из одного объекта/масси**

### H48_vozmozhno_reestr_modeli_sleduet_razdelit.md
**H48: возможно реестр модели следует разделить/перенести поля в другие реестры**

### H49_da__vypolni_restrukturizaciyu_model_reco.md
**H49: да — выполни реструктуризацию model records 51 → 25 полей**

### H4_detail_all_models_like_Alice.md
**H4: Детализация ВСЕХ моделей канона (не только T-800) по образцу Алисы v10.1**

### H50_vypolni_komponovku_dlya_podsistem_u_alis.md
**H50: выполни компоновку для подсистем у алисы такая была для этого могут понадобится**

### H51_vypolni_komponovku_dlya_podsistem.md
**H51: выполни компоновку для подсистем**

### H52_verificiruy_alice_specs.md
**H52: верифицируй Alice specs**

### H53_da_parsing_html__verifikaciya_vychisleni.md
**H53: да парсинг HTML + верификация вычислениями/интернет + помечать Alice specs котор**

### H54_dlya_podsistem_ukazany_ili_komponenty_s.md
**H54: для подсистем указаны или компоненты с известными габаритами или легко вычисляем**

### H55_vozmozhno_dlya_resheniya_generik_problem.md
**H55: возможно для решения генерик проблем нужно прочитать полностью работы алисы все**

### H56_da_prodolzhi_parsing__verificiruy_dannye.md
**H56: да продолжи парсинг + верифицируй данные алисы через интернет**

### H57_proverit_vse_fayly_vruchnuyu__parametry.md
**H57: проверить все файлы вручную + параметры пропорциональны для однотипных моделей +**

### H58_vypolni_vse_3_predlozheniya_vebpoisk_pro.md
**H58: выполни все 3 предложения вебпоиск пропорции template**

### H59_chto_ostalos_bez_konkretnyh_gabaritov.md
**H59: что осталось без конкретных габаритов**

### H60_ti-6al-4v_vruchnuyu_prochitay_1-10html_r.md
**H60: Ti-6Al-4V вручную прочитай 1-10.html размеры компонентов T-800**

### H61_obnovi_no_verificiruy_pered_etim.md
**H61: обнови но верифицируй перед этим**

### H7_per_parameter_verification.md
**Hypothesis H7: Per-Parameter Verification**

### H8_test_pipeline_v2.md
**H8: Test pipeline v2: проверить полный цикл v5.0**

### H9_motoko_gits_hybrid_analysis.md
**H9: У матоко Кусанаги кажется не было живых компонентов кроме мозга. Выращивание вне...**

### Meta_H2_prompt_v5.1_revision.md
**Meta_H2: Ревизия промта v5.0 → v5.1 (исправление riss RI-004, RI-005, RI-006, RI-007)**

### Meta_H3_pipeline_v5_compliance.md
**Meta_H3: Pipeline v2 — Полное соответствие промту v5.0 (раздел 5)**

## Pending (187)

### H100_prover_sozdany_li_vse_kommity_na_githab_i_zakachen.md
**проверь созданы ли все коммиты на гитхаб и закачены ли туда все версии файлов**

### H101_nha-10_vozmozhno_eto_kakoyto_sinonim.md
**NHA-10 возможно это какойто синоним**

### H102_naydi_vse_fayly_alisy_gde_upominaetsya_nha-10_kazh.md
**найди все файлы алисы где упоминается NHA-10 кажется там был указан источник**

### H103_prover_modeli_skaynet_iz_igr_kazhetsya_eto_upomina.md
**проверь модели скайнет из игр кажется это упоминалось**

### H104_proanaliziruy_polnostyu_na_modeli_vse_15_istochnik.md
**проанализируй полностью на модели все 15 источников + прочие медиа (если необходимо по ограничениям вебзапросов то цикли**

### H105_uglublenno_proanaliziruy_fayly_shemy_v_koncepciyah.md
**углубленно проанализируй файлы схемы в концепциях для улучшения перед дальнейшей работой**

### H106_buildrender_-_eti_rezhimy_byli_nuzhny_iz_za_ograni.md
**build/render - эти режимы были нужны из за ограничений алисы. выполни все фазы с учетом этого**

### H107_naydi_vintovku_s_kotoroy_shli_endoskelety_v_nachal.md
**найди винтовку с которой шли эндоскелеты в начале терминатор 2 это и будет вдохновение для лазерной винтовки алисы**

### H108_dobav_vse_oruzhie_skaynet_iz_vseh_istochnikov.md
**добавь все оружие скайнет из всех источников**

### H109_-_istochnik_prodolzhenie_predyduschego_dialoga_sum.md
**- Источник: продолжение предыдущего диалога (summary выше)**

### H110_vik_ne_mozhet_byt_tipom_greys_on_t888_takzhe_integ.md
**Вик не может быть типом Грейс он т888. Также интегрируй все модели Грейс типов в архив**

### H111_vypolni_vse_sleduyuschie_shagi.md
**Выполни все следующие шаги**

### H112_algoritm_obrabotki_soobscheniya_polzovatelya.md
**Алгоритм обработки сообщения пользователя:**

### H113_mne_kazhetsya_chto_proizoshla_polnaya_rassinhroniz.md
**Мне кажется что произошла полная рассинхронизация гитхаб и диалога + папка ресурсов на гитхаб пуста**

### H114_test_pipeline_v2_proverit_polnyy_cikl_v50.md
**Test pipeline v2: проверить полный цикл v5.0**

### H115_kazhetsya_perestali_sozdavatsya_kommity.md
**кажется перестали создаваться коммиты**

### H116_test_ispravlennogo_pipeline__kommity_snova_sozdayu.md
**тест исправленного pipeline — коммиты снова создаются**

### H117_proverka_chto_pipeline_snova_rabotaet_korrektno.md
**проверка что pipeline снова работает корректно**

### H118_redme_takzhe_dolzhen_obnovlyatsya.md
**редме также должен обновлятся**

### H119_readme_dolzhen_obnovlyatsya_avtomaticheski.md
**README должен обновляться автоматически**

### H120_finalnyy_test_avtoobnovleniya_readme.md
**финальный тест автообновления README**

### H121_prover_dostup_k_githab.md
**проверь доступ к гитхаб**

### H122_polnostyu_prover_ridmi_on_ustarel.md
**полностью проверь ридми он устарел**

### H123_motoko_-_koncepciya.md
**мотоко - концепция**

### H124_polnostyu_peremesti_gits_v_koncepcii.md
**полностью перемести гитс в концепции**

### H125_pochemu_kommity_vse_esche_ne_sozdayutsya_na_githab.md
**почему коммиты все еще не создаются на гитхаб проверь**

### H126_sravni_rabotu_alisy_i_svoyu_mne_kazhetsya_alisa_bo.md
**сравни работу алисы и свою мне кажется алиса более подробная структурированная**

### H127_vozmozhno_sleduet_dorabotat_arhiv_i_shemu_pod_stan.md
**возможно следует доработать архив и схему под стандарты алисы**

### H128_prodolzhi_i_potom_zapusti_verifikaciyu_dlya_novogo.md
**продолжи и потом запусти верификацию для нового архива**

### H129_prodolzhi.md
**продолжи**

### H130_prodolzhi_i_potom_prover_arhiv_na_dublirovanie.md
**продолжи и потом проверь архив на дублирование**

### H131_ya_imel_vvidu_chto_nekotorye_polya_arhiva_soderzha.md
**я имел ввиду что некоторые поля архива содержат одни и те же данные**

### H132_arhiv_dolzhen_byt_na_russkom.md
**архив должен быть на русском**

### H133_dobav_chto_pri_obnovlenii_arhiva_znachenie_poley_d.md
**добавь что при обновлении архива значение полей должны быть на русском**

### H134_test_pipeline_v2_s_proverkoy_russkogo_yazyka.md
**тест pipeline v2 с проверкой русского языка**

### H135_vozmozhno_piton_skripty_tozhe_sleduet_hranit_po_ve.md
**возможно питон скрипты тоже следует хранить по версиям на гитхаб**

### H136_proanaliziruy_koncepciyu_shema_1374_vozmozhno_alis.md
**проанализируй концепцию схема 1,374 возможно алиса поможет структурировать архив**

### H137_pered_integraciey_shemy_alisy_1_sinhroniziruy_nash.md
**перед интеграцией схемы алисы 1 синхронизируй наши 2 проанализируй весь диалог 3 критически проверь элементы схемы алисы**

### H138_vypolni_vse_12_predlozheniy_po_uluchsheniyu.md
**выполни все 12 предложений по улучшению**

### H139_mne_kazhetsya_chto_shema_skript_i_arhiv_ne_soglaso.md
**мне кажется что схема скрипт и архив не согласованы между собой**

### H140_test_soglasovannosti_22_v-rules.md
**тест согласованности 22 V-rules**

### H141_test_fiks_records.md
**тест фикс records**

### H142_proanaliziruy_dialog_mne_kazhetsya_chto_ty_obnovly.md
**проанализируй диалог мне кажется что ты обновлял только Pipeline но не обновлял схему**

### H143_da__sozday_pipeline_v30_s_polnym_algoritmom.md
**да — создай pipeline v3.0 с полным алгоритмом**

### H144_test_pipeline_v30__schema-driven.md
**тест pipeline v3.0 — schema-driven**

### H145_prover_vozmozhno_nuzhno_perenesti_nekotorye_polya.md
**проверь возможно нужно перенести некоторые поля в архиве из одного объекта/массива в другой**

### H146_vozmozhno_reestr_modeli_sleduet_razdelitperenesti.md
**возможно реестр модели следует разделить/перенести поля в другие реестры**

### H147_da__vypolni_restrukturizaciyu_model_records_51__25.md
**да — выполни реструктуризацию model records 51 → 25 полей**

### H148_vypolni_komponovku_dlya_podsistem_u_alisy_takaya_b.md
**выполни компоновку для подсистем у алисы такая была для этого могут понадобится габариты подсистем**

### H149_vypolni_komponovku_dlya_podsistem.md
**выполни компоновку для подсистем**

### H150_verificiruy_alice_specs.md
**верифицируй Alice specs**

### H151_da_parsing_html__verifikaciya_vychisleniyamiintern.md
**да парсинг HTML + верификация вычислениями/интернет + помечать Alice specs которые перешли в другие поля**

### H152_dlya_podsistem_ukazany_ili_komponenty_s_izvestnymi.md
**для подсистем указаны или компоненты с известными габаритами или легко вычисляемые**

### H153_vozmozhno_dlya_resheniya_generik_problem_nuzhno_pr.md
**возможно для решения генерик проблем нужно прочитать полностью работы алисы все 43 html**

### H154_da_prodolzhi_parsing__verificiruy_dannye_alisy_che.md
**да продолжи парсинг + верифицируй данные алисы через интернет**

### H155_proverit_vse_fayly_vruchnuyu__parametry_proporcion.md
**проверить все файлы вручную + параметры пропорциональны для однотипных моделей + вебпоиск**

### H156_vypolni_vse_3_predlozheniya_vebpoisk_proporcii_tem.md
**выполни все 3 предложения вебпоиск пропорции template**

### H157_chto_ostalos_bez_konkretnyh_gabaritov.md
**что осталось без конкретных габаритов**

### H158_ti-6al-4v_vruchnuyu_prochitay_1-10html_razmery_kom.md
**Ti-6Al-4V вручную прочитай 1-10.html размеры компонентов T-800**

### H159_obnovi_no_verificiruy_pered_etim.md
**обнови но верифицируй перед этим**

### H160_vosstanovit_neobhodimye_fayly_soglasno_novomu_algo.md
**Восстановить необходимые файлы согласно новому алгоритму pipeline v2 для предыдущих версий (ретроактивная обработка прош**

### H161_apply_t-800_verified_baseline_1-10html_to_t-8xx_fa.md
**Apply T-800 verified baseline (1-10.html) to T-8xx family proportionally per dialogue H4 methodology; sync with GitHub f**

### H162_execute_tasks_1_2_3_skip_task_4_industrial_datashe.md
**Execute Tasks 1, 2, 3 (skip Task 4 industrial_datasheet per user — modern analogue is the goal, not canon verification)**

### H163_verify_industrial_datasheet_entries_user_asked_to.md
**Verify industrial_datasheet entries (user asked to re-check — maybe misunderstood the verification purpose)**

### H164_audit_all_10_subsystems_for_multi-component_array.md
**Audit all 10 subsystems for multi-component array nature (user: McKibben не единственный с массивом габаритов)**

### H165_convert_subsystems_to_objects_with_components_arra.md
**Convert subsystems to objects with components[] array + achieve 100% verification**

### H166_execute_variant_c__full_normalization_with_reg_com.md
**Execute Variant C — full normalization with reg_components catalog + FK references**

### H167_manually_read_1-10html_alice_v101_27mb_find_engine.md
**Manually read 1-10.html (Alice v10.1, 2.7MB), find engineering data, verify, adapt for all models**

### H168_merge_reg_dgp_datajson_back_into_archivejson_singl.md
**Merge reg_dgp_data.json back into archive.json (single-file archive)**

### H169_migrate_component-specific_degradation_data_from_r.md
**Migrate component-specific degradation data from reg_dgp templates to component records**

### H170_apply_weakest-link_lifetime_inheritance_principle.md
**Apply weakest-link lifetime inheritance principle — subsystem lifetime = MIN(components), model lifetime = MIN(subsystem**

### H171_fix_alice_v1-v9_version_history__add_missing_v5_py.md
**Fix Alice v1-v9 version_history — add missing v5 Пятиосевая оптимизация флексур**

### H172_websearch_verification_of_5_v5_flexure_improvement.md
**WebSearch verification of 5 v5 flexure improvement methods**

### H173_apply_weakest-link_verification_inheritance__same.md
**Apply weakest-link verification inheritance — same principle as lifetime**

### H174_apply_weakest-link__aggregation__union_inheritance.md
**Apply weakest-link / aggregation / union inheritance to ALL relevant fields**

### H175_update_schema_v190__v200_to_reflect_all_archive_ch.md
**Update schema v1.9.0 → v2.0.0 to reflect all archive changes**

### H176_create_automatic_schema-archive_sync_mechanism__pr.md
**Create automatic schema-archive sync mechanism + pre-commit hook**

### H177_audit__cleanup_registries_with__20_records.md
**Audit + cleanup registries with < 20 records**

### H178_pochemu_zapis_dialoga_v_realnom_vremeni_ne_rabotae.md
**почему запись диалога в реальном времени не работает**

### H179_sinhroniziruy_realnyy_i_hranyaschiysya_v_githab_di.md
**синхронизируй реальный и хранящийся в гитхаб диалог**

### H180_t_novyehtml_prochitay_etot_fayl_v_ruchnom_rezhime.md
**т новые.html прочитай этот файл в ручном режиме (возможно ты чтото упустил)**

### H181_predpolozheniya_1_kazhdyy_komponentmaterialtehnolo.md
**предположения (1 каждый компонент/материал/технология должен иметь поле 'статус использования'... 2 каждый компонент име**

### H182_u_nas_kazhetsya_neskolko_reestrov_tehnologiy.md
**у нас кажется несколько реестров технологий**

### H183_variant_s_no_uglublenno_proanalizirovav_neobhodimo.md
**вариант с, но углубленно проанализировав необходимость интеграции**

### H184_c__obnovlennyy_plan_vyshe_4_etapa_bez_poteri_danny.md
**C' — обновлённый план выше (4 этапа, без потери данных)**

### H185_vypolni_vse_predlozheniya__razberis_s_modelyami_si.md
**выполни все предложения + разберись с моделями сиротами**

### H186_prover_prover_kazhetsya_opyat_proizoshla_rassinhro.md
**проверь (проверь кажется опять произошла рассинхронизация схемы-скрипта-архива-статьи)**

### H187_pochemu_proizoshla_rassinhronizaciya_ved_ranee_etu.md
**почему произошла рассинхронизация ведь ранее эту проблему уже решили успешно (так было сказано)**

### H188_naydi_vse_paramery_dlya_novyh_komponentov.md
**найди все парамеры для новых компонентов**

### H189_pokazhi_vse_svyazi_reestrov_ya_poteryal_kak_modeli.md
**покажи все связи реестров я потерял как модели связаны с компонентами, технологиями, материалами**

### H190_v_kakom_reestre_hranyatsya_gabarity_i_parametry_ko.md
**в каком реестре хранятся габариты и параметры компонентов**

### H191_skolko_komponentovmaterialovtehnologiy_ne_integrir.md
**сколько компонентов/материалов/технологий не интегрированы**

### H192_prover_fayl_1-10html_alisy_ona_kazhetsya_menyala_k.md
**проверь файл 1-10.хтмл алисы она кажется меняла компоненты и обновление (т новые.html) как они могут быть интегрированы **

### H193_primer_chto_eto_ne_verno_otvet_v_rezhime_intellekt.md
**пример что это не верно (Ответ в режиме интеллекта «Эксперт»...)**

### H194_chast_puti_razvitiya_riteg_iz_1-10html_riteg.md
**часть пути развития ритег из 1-10.хтмл (РИТЭГ...)**

### H195_i_propuschen_apgreyd_stirlinga_shest_apgreydov.md
**и пропущен апгрейд стирлинга (Шесть апгрейдов...)**

### H196_pri_semanticheskom_analize_ne_nahodilos_li_chto_li.md
**при семантическом анализе не находилось ли что либо подобное (мне кажется в т новые чтото такое есть)**

### H197_primeni_vse_uluchsheniya.md
**примени все улучшения**

### H198_mozhno_li_sozdat_mnogosloynuyu_3d-model_kazhdoy_mo.md
**можно ли создать многослойную 3д-модель каждой модели**

### H199_variant_2_i_3.md
**вариант 2 и 3**

### H200_mozhno_li_ih_hranit_v_arhive_i_integrirovat_v_stat.md
**можно ли их хранить в архиве и интегрировать в статью**

### H201_prover_est_li_problemy_v_arhive.md
**проверь есть ли проблемы в архиве**

### H202_prover_vse_parametry_podsistem_vozmozhno_ih_nuzhno.md
**проверь все параметры подсистем возможно их нужно пересчетать**

### H203_integrirovany_li_novye_komponentymaterialytehnolog.md
**интегрированы ли новые компоненты/материалы/технологии из т новые в т800 и другие модели серии**

### H204_proanaliziruy_arhiv_vozmozhno_polya_sleduet_skompo.md
**проанализируй архив возможно поля следует скомпоновать по другому**

### H205_variant_s_potom_uglublenno_proverit_esli_neobhodim.md
**вариант с потом углубленно проверить, если необходимо - попробовать снова**

### H206_sinhroniziruysya_s_githab.md
**Синхронизируйся с гитхаб**

### H207_dobav_reestr_evolyucii.md
**Добавь реестр эволюции**

### H208_reestr_modeli_imeet_slishkom_mnogo_istoricheskih_r.md
**Реестр модели имеет слишком много исторических рудиментов**

### H209_prover_vse_reestry_na_rudimentydublirovanie_dannyh.md
**Проверь все реестры на рудименты/дублирование данных**

### H210_obrabotay_reg_dgp.md
**Обработай рег дгп**

### H211_lifetime_per_subsystem_obyasni_chto_hranit_eto_pol.md
**Lifetime per subsystem объясни что хранит это поле**

### H212_togda_poluchaetsya_eto_dannye_komponentov_i_takzhe.md
**Тогда получается это данные компонентов и также некоторые модели имеют незаполненный до конца набор компонентов (в чем р**

### H213_dozapolni_i_posle_prover_dublirovanie.md
**Дозаполни и после проверь дублирование**

### H214_prover_vozmozhno_chast_dgp_eto_evolyucii.md
**Проверь возможно часть дгп это эволюции**

### H215_proanaliziruy_kriticheski_i_semanticheski_v_koncep.md
**Проанализируй критически и семантически в концепциях схемы реестры итерации (возможно это просто другое название эволюци**

### H216_ya_imel_vvidu_proanalizirovat_reestry_iteracii_i_d.md
**Я имел ввиду проанализировать реестры итерации и дерево подсистем и все что с ними связано в концепциях схем**

### H217_naydi_papku_koncepciy_na_githab_i_vozmi_dlya_anali.md
**Найди папку концепций на гитхаб и возьми для анализа последнию версию преведущей попытки схемы оттуда**

### H218_ne_kopiruy_alisu_a_ispolzuy_kak_vdohnoveniemne_kaz.md
**Не копируй Алису а используй как вдохновение.(мне кажется что переименование не нужно)**

### H219_posmotrite_evolyuciyu_stirlinga_kazhetsya_dlya_neg.md
**Посмотрите эволюцию Стирлинга кажется для него вложенность будет больше 4 (возможно и для других компонентов)**

### H220_prover_vse_komponenty.md
**Проверь все компоненты**

### H221_da_primeni.md
**Да примени**

### H222_sdelay_i_prover_vse_komponenty_vozmozhno_ya_chto-t.md
**Сделай и проверь все компоненты возможно я что-то упускаю**

### H223_no_kazhetsya_vse_eto_uzhe_bylo_prover_versii_arhiv.md
**но кажется все это уже было проверь версии архива**

### H224_otkatit.md
**Откатить**

### H225_sinhroniziruysya_s_githab.md
**Синхронизируйся с гитхаб**

### H226_vozmozhno_nekotorye_polya_dgp_stoit_perenesti_v_ko.md
**возможно некоторые поля дгп стоит перенести в компоненты**

### H227_no_kazhetsya_u_alisy_est_apgreyd_fleksur_v_1-10.md
**но кажется у алисы есть апгрейд флексур в 1-10**

### H228_uluchsheniya_fleksur_verificirovany.md
**улучшения флексур верифицированы?**

### H229_vozmozhno_verifikaciya_dolzhna_nasledovatsya_kak_v.md
**возможно верификация должна наследоватся как время жизни**

### H230_prover_kakie_polya_esche_dolzhny_nasledovatsya.md
**проверь какие поля еще должны наследоваться**

### H231_shema_obnovilas_tozhe.md
**схема обновилась тоже?**

### H232_kazhetsya_poteryano_glavenstvo_shemy_ranee_obsuzhd.md
**кажется потеряно главенство схемы (ранее обсуждалось в диалоге и даже создавался скрипт для этого)**

### H233_kazhetsya_dialog_i_ego_hranenie_v_repozitorii_rass.md
**кажется диалог и его хранение в репозитории рассинхронизировано**

### H234_prover_pervoe_soobschenie_v_dialoge_na_principy_i.md
**проверь первое сообщение в диалоге на принципы и весь диалог**

### H235_v_pervom_soobschenii_dolzhen_byt_prikreplen_fayl_p.md
**в первом сообщении должен быть прикреплен файл промпта, он доступен?**

### H236_v_etom_prompte_dolzhny_byt_nachalnye_principy.md
**в этом промпте должны быть начальные принципы**

### H237_no_v_hode_raboty_nekotorye_nachalnye_principy_mogu.md
**но в ходе работы некоторые начальные принципы могут измениться**

### H238_ne_sovsem_verno_1_principy_hranyatsya_vse_i_dinami.md
**не совсем верно (1 принципы хранятся все и динамически могут меняться. 2 промпт - начальные принципы/концепция - неизмен**

### H239_pokazhi_algoritm_raboty_pri_poluchenii_soobscheniy.md
**покажи алгоритм работы при получении сообщения пользователя**

### H240_vozmozhno_papka_reestry_istoricheskiy_artefakt.md
**возможно папка реестры исторический артефакт**

### H241_vozmozhno_net_neobhodimosti_hranit_stolko_3d-model.md
**возможно нет необходимости хранить столько 3д-моделей для каждой модели**

### H242_esli_ostavit_1_fayl_prosmotrschik_smozhet_pokazyva.md
**если оставить 1 файл просмотрщик сможет показывать слои?**

### H243_da.md
**да**

### H244_prover_direktoriyu_3d-model_na_githab_i_udali_star.md
**проверь директорию 3д-модель на гитхаб и удали старые файлы**

### H245_vypolni_dannyy_todo_article_render_sources_fk_3d_v.md
**выполни данный тодо (article render, sources FK, 3D verify, dialog capture)**

### H246_naydi_v_dialoge_posledniy_algoritm_raboty_s_soobsc.md
**найди в диалоге последний алгоритм работы с сообщением пользователя и проверь что выполняется**

### H247_pochemu_zapis_dialoga_v_realnom_vremeni_ne_rabotae.md
**почему запись диалога в реальном времени не работает**

### H248_sinhroniziruy_realnyy_i_hranyaschiysya_v_githab_di.md
**синхронизируй реальный и хранящийся в гитхаб диалог**

### H62_vypolni_esli_nuzhno_ciklichno_adaptaciyu_vseh_mode.md
**выполни (если нужно циклично) адаптацию всех моделей (для которых это еще не сделано) (переход с фантастических на совре**

### H63_poprobuy_ocenit_dolgovechnost_kazhdoy_podsistemy_e.md
**попробуй оценить долговечность каждой подсистемы (если еще не сделано)**

### H64_pochemu_stirling_imeet_takoy_korotkiy_srok_raboty.md
**почему стирлинг имеет такой короткий срок работы**

### H65_kazhetsya_alisa_postaralas_reshit_eti_problemy.md
**кажется алиса постаралась решить эти проблемы**

### H66_gas_leakage_cherez_uplotneniya__medlennaya_poterya.md
**Gas leakage через уплотнения — медленная потеря He (через 30-50 лет) Linear alternator insulation — электромиграция обмо**

### H67_verificiruy_vse_resheniya_alisy.md
**верифицируй все решения алисы**

### H68_takzhe_reshina_problema_ploti_zamenoy_na_sintetiku.md
**также решина проблема плоти заменой на синтетику проверь**

### H69_kakie_esche_provaly_po_dolgovechnosti_ostalis.md
**какие еще провалы по долговечности остались**

### H70_v_drugom_analize_govorilos_o_degradacii_elektronik.md
**в другом анализе говорилось о деградации электроники (около 30 лет и находились технологии для решения но у меня его нет**

### H71_poprobuy_uvelichit_dolgovechnost_vebpoiskom_novyh.md
**попробуй увеличить долговечность вебпоиском новых технологий или подсистем**

### H72_v_prompte_dolzhny_byt_napravleniya_uluchsheniya_na.md
**в промпте должны быть направления улучшения найди их и проведи улучшения циклично до достижения физических инженерных пр**

### H73_sozday_statyu.md
**создай статью**

### H74_prover_statya_vse_esche_polnostyu_provalilas.md
**проверь статья все еще полностью провалилась**

### H75_vozmozhno_kazhdoy_podsisteme_stoit_dobavit_cenu_ma.md
**возможно каждой подсистеме стоит добавить цену, массу, габариты, выработку/потребление энергии/тепла**

### H76_gipotezakazhdyy_parametr_modeli_dolzhen_imet_param.md
**Гипотеза(каждый параметр модели должен иметь параметр верификация со ссылкой на источник)**

### H77_vse_li_parametry_podsistem_verificirovany.md
**Все ли параметры подсистем верифицированы**

### H78_prover_vse_lisoobscheniya_iz_dialoga_sohraneny.md
**Проверь все лисообщения из диалога сохранены**

### H79_vozmi_s_yandeksa.md
**Возьми с яндекса**

### H80_da.md
**да**

### H81_prodolzhi_rabotu_s_modelyami.md
**продолжи работу с моделями**

### H82_gipoteza_i_snova_narushenie_prompta_kazhetsya_bols.md
**гипотеза (и снова нарушение промпта, кажется большинство этих предложений должны были выполнятся автоматически)**

### H83_zapusti_sleduyuschuyu_iteraciyu.md
**запусти следующую итерацию**

### H84_zapusti_novuyu_sessiyu.md
**запусти новую сессию**

### H85_ciklichno_vypolnyay_sessii_poka_ne_budut_vypolneny.md
**циклично выполняй сессии пока не будут выполнены вебпоиски для всех моделей**

### H86_zapusti_novuyu_sessiyu_i_vypolni_riss_unresolved_r.md
**запусти новую сессию и выполни (riss unresolved (RI-004, RI-007) — для ревизии промта v5.0→v5.1)**

### H87_eto_popytka_drugogo_ii_sozdat_t_800_na_osnove_sovr.md
**это попытка другого ии создать т 800 на основе современных технологий. сравни со своим архивом**

### H88_pochemu_vmesto_konkretny_podsistem_tehnologiy_mate.md
**почему вместо конкретны подсистем, технологий, материалов ты написал общие фразы (мне кажется что это все равно что указ**

### H89_pochemu_vmesto_konkretny_podsistem_tehnologiy_mate.md
**почему вместо конкретны подсистем, технологий, материалов ты написал общие фразы**

### H90_eto_vsya_rabota_alisy.md
**это вся работа алисы**

### H91_kak_koncepcii_oni_byli_ukazany_iz_za_nakopleniya_a.md
**как концепции они были указаны из за накопления алисой ошибок**

### H92_vnachale_otvet_pochemu_ty_ne_vospolzovalsya_dannym.md
**вначале ответь почему ты не воспользовался данными файлами как (вдохновением) до начала работы хотя как мне кажется это **

### H93_da.md
**да**

### H94_verifikaciyu_kak_mne_kazhetsya_proshli_ne_vse_mode.md
**верификацию как мне кажется прошли не все модели**

### H95_poprobuy_povtorit_veb_poisk_i_ty_ukazal_verifikaci.md
**попробуй повторить веб поиск. и ты указал верификацию только по массе изотопа (кажется должны быть и другие верификации)**

### H96_prodolzhi_ciklichno_do_vypolneniya.md
**продолжи циклично до выполнения**

### H97_fl-4h_eto_zamena_plazmenoy_vintovki_skaynet.md
**ФЛ-4H это замена плазменой винтовки скайнет**

### H98_kakie_25_proverok_ostalis.md
**какие 25 проверок остались**

### H99_isprav_vse_posle_dopolnitelnoy_proverki_9_oshibok.md
**исправь все после дополнительной проверки (9 ошибок (4 исправлено в архиве, 5 историческая запись Alice) 7 pending (пара**
