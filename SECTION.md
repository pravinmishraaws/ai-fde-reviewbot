# Start here (`00-client-app`)

This is **the client's app as they handed it over**: Next.js frontend, Express API, MySQL. Readers can log in, browse books and post reviews.

## The problem you're here to fix
Start the app and open a book. The recent reviews include spam with discount codes, a personal attack, someone's phone number, an off-topic question, a spoiler and a prompt injection. **All of them are public.** There's no moderation at all.

## Fixes we made so it runs at all (a typical FDE day one)
The app had a few latent bugs. We fixed only what was needed to run it, and noted each one for the client:

| File | Bug | Fix |
|---|---|---|
| `backend/package.json` | `jsonwebtoken` 9.0.2 crashes on current Node.js | 9.0.3 |
| `frontend/src/services/api.js`, `app/page.js` | The home page and the rest of the app disagreed on whether the API URL includes `/api` | One API client, and the URL always includes `/api` |
| `docker-compose.yml` | Placeholder IPs (`<BACKEND PUBLIC IP>`) | Works on `localhost` out of the box |
| `backend/src/data/seed.js` | Seeded users had unhashed passwords, so nobody could log in | Hashed demo logins, plus realistic recent reviews |
| `backend/src/config/db.js` | Required MySQL with SSL | Optional SQLite mode (`DB_DIALECT=sqlite`) for machines without Docker |
| `*/Dockerfile` | Node 18 (end of life) | Node 22, plus `.dockerignore` |

## Check it works
On Windows, run these inside WSL2 (Ubuntu): see [WINDOWS.md](WINDOWS.md).
```bash
cd backend && npm install && DB_DIALECT=sqlite npm start
curl -s localhost:3001/api/reviews/1     # spam is public right now
```
**Next:** `git switch 02-design`
