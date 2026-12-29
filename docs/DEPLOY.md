# Deployment

## अपने computer पर (SQLite)
`run.bat` (Windows) या `sh run.sh`, फिर http://localhost:8000

## Public server (VPS + Docker + PostgreSQL)
Docker वाला Linux server चाहिए, और https के लिए उसकी ओर point किया हुआ domain।

1. Project server पर लाएँ, `.env.example` को `.env` में copy करें और भरें:

       APP_SECRET=<लंबा random>          # python3 -c "import secrets;print(secrets.token_urlsafe(48))"
       STAFF_CODE=<8+ अक्षर, सिर्फ़ आपके पास>
       POSTGRES_PASSWORD=<सिर्फ़ अक्षर और अंक>
       ADMIN_PHONES=<आपका 10 अंक का number>
       DOMAIN=audit.example.org
       BASE_URL=https://audit.example.org
       DEMO_MODE=1

2. चलाएँ:

       docker compose --profile https up -d --build

3. `https://आपका-domain` खोलें, अपने number और `STAFF_CODE` से login करें, फिर `/staff.html` पर हर staff का अलग password बनाएँ।

Camera और location सिर्फ़ https या localhost पर चलते हैं।

## Demo और असली उपयोग
- `DEMO_MODE=1`: कोई भी नागरिक OTP 123456 से login कर सकता है। इसमें असली नागरिकों का data न लें।
- `DEMO_MODE=0`: नागरिक OTP के लिए `SMS_WEBHOOK_URL` (आपका SMS gateway) चाहिए। साथ में `SEED_DEMO=0` रखें।

## Backup और restore
`backup` service रोज़ एक zip बनाती है और 14 दिन रखती है। Server के बाहर भी copy रखें:

    docker compose cp app:/app/backups ./backups-copy

Restore सिर्फ़ खाली database में होता है:

    docker compose down
    docker volume rm $(docker volume ls -q | grep -E "db-data|audit-uploads")     # मौजूदा data हट जाएगा
    docker compose run --rm -v "$PWD/backups-copy:/restore" app python restore.py /restore/backup-XXXX.zip
    docker compose --profile https up -d

## पुराना SQLite data PostgreSQL में ले जाना
पहले computer पर `python backup.py` चलाएँ, फिर उस zip को ऊपर वाले restore तरीके से server पर डालें।

## सीमाएँ
एक ही app process चलाएँ (ledger lock, OTP और rate limit memory में हैं)।

## GitHub पर upload
    git init
    git add .
    git status          # .env, data/audit.db, backups/ और uploads की files नहीं दिखनी चाहिए
    git commit -m "Panchayat audit dashboard"
    git branch -M main
    git remote add origin https://github.com/USERNAME/REPO.git
    git push -u origin main
