# ПР5-7. Захищений мережевий застосунок

Python 3.10+. Підготовка й перевірка:

    python -m pip install -r requirements.txt
    python -m unittest -v

Окремі ASGI застосунки: відкритий HTTP-еталон обслуговує тільки синтетичний echo, TLS-застосунок реалізує bcrypt, ролі user/admin, JWT з терміном дії 900 секунд та TOTP. Не передавайте пароль до HTTP-еталона. Локальне розгортання:

    python setup_account.py demo
    bash server/scripts/gencerts.sh
    python -m uvicorn server.app:plain_app --host 127.0.0.1 --port 8080
    python -m uvicorn server.app:app --host 127.0.0.1 --port 8443 --ssl-keyfile server/certs/server.key --ssl-certfile server/certs/server.crt
    python client/bench.py --n 40
    python client/bench.py --n 40 --https --ca server/certs/ca.crt
    python tools/analyze_logs.py server/logs/app.jsonl --event auth.fail

У TLS API `POST /auth/login` приймає username, password, а після одноразової реєстрації через `POST /auth/enable-mfa` ще й otp. Не журналюйте URI TOTP, пароль або токен. Bearer-токен потрібен для /echo-https, /whoami, /admin/check; останній вимагає admin. Файл accounts.json і приватні ключі не публікуються. Обмеження: локальний лічильник одного процесу, без захисту від мережевих DDoS; для виробничої експлуатації потрібний спільний rate limiter, обмеження розміру запитів та адміністрування секретів окремо.

Топологія для 2 вузлів: приватна Docker-мережа 172.29.0.0/24, TLS/HTTP сервер 172.29.0.10, клієнт 172.29.0.11. Для контейнерів використайте Python 3.11 та той самий каталог проєкту; змініть адресу прослуховування на 172.29.0.10 і передайте URL через --base. Сертифікат містить SAN 172.29.0.10. Workflow запускає тести та Bandit з порогом medium. Локальні перевірки не є підтвердженням запуску GitHub Actions.

У двох контейнерах, по 40 нових з'єднань з однаковим коротким echo: HTTP p50 1.65 мс, p95 2.10 мс; HTTPS p50 5.03 мс, p95 9.45 мс. Тут TLS потребує додаткового рукостискання; повторне використання з'єднань не вимірювалося.
