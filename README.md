# ПР №1–2. Інтеграція безпеки в SDLC
Навчальний проєкт HelpDesk, Маманішвілі Артем. Python 3.11+, Git, Docker (ZAP), Bandit. Виключно локальний HTTP-прототип із синтетичними даними.

1. `python3 scripts/architecture_review.py | tee reports/baseline-architecture.json`
2. `bash scripts/run_phase.sh baseline` — фактичний Bandit, тести та OWASP ZAP Baseline, звіти у reports.
3. Зафіксувати baseline у Git, після перевірки звітів створити задачі на виправлення.
4. `bash scripts/apply_fixes.sh`
5. `bash scripts/run_phase.sh fixed`
6. `python3 scripts/architecture_review.py | tee reports/fixed-architecture.json`
7. `python3 scripts/summary.py baseline fixed` — підсумок фактичних звітів.
8. Зафіксувати виправлення окремим комітом; перевірити GitHub Actions, закрити лише підтверджені задачі.

ZAP використовує Docker host network для доступу до 127.0.0.1:8092. Не змінювати ціль на зовнішній сайт. Сканування займає час, необхідний для spider і passive scan; код завершення >2 або відсутність JSON є помилкою, не успіхом. Перший запуск потребує завантаження образу й Bandit.

Документація: [SDLC](docs/sdlc.md), [вимоги](docs/requirements.md), [STRIDE](docs/threat-model.md), [план виправлень та аудит](docs/remediation.md). 

Джерела: https://www.zaproxy.org/docs/docker/baseline-scan/ ; https://bandit.readthedocs.io/en/latest/ ; https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html ; https://csrc.nist.gov/projects/ssdf
