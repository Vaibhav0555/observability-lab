# Observability lab: setup guide

## 1. What this lab is
A small local lab for learning observability. It runs two containers with Docker Compose:
- **notes-api**: a FastAPI app to create and read notes (port 8000), with
  break-on-purpose endpoints `/slow` (1–3 s delay) and `/error` (HTTP 500).
- **postgres**: the database where notes are stored (data kept in the `pgdata` volume).

## 2. Prerequisites
| Tool | Install (macOS) | Check |
|---|---|---|
| Docker Desktop | https://www.docker.com/products/docker-desktop | `docker --version` |
| kubectl | `brew install kubectl` | `kubectl version --client` |
| kind | `brew install kind` | `kind --version` |
| helm | `brew install helm` | `helm version` |
| git | comes with macOS / `brew install git` | `git --version` |

Docker Desktop → Settings → Resources: **Memory 5 GB, Swap 2 GB** (on an 8 GB Mac).

kind and helm are not needed for this part yet; they are used from M7.

## 3. Start the lab
```bash
git clone https://github.com/<your-username>/observability-lab.git
cd observability-lab
docker compose up -d --build
```
The first run downloads Postgres and builds the app (1–2 minutes).

## 4. Check it works
```bash
docker compose ps
```
Expected: `postgres` is **Up (healthy)**, `notes-api` is **Up** with `0.0.0.0:8000->8000/tcp`.

```bash
curl localhost:8000/health        # {"status":"ok"}
curl -X POST localhost:8000/notes -H 'Content-Type: application/json' -d '{"text":"test"}'
curl localhost:8000/notes         # shows the note
docker compose logs notes-api     # one log line per request with its status code
```
Interactive API page: http://localhost:8000/docs

## 5. Stop and clean up
| Command | What it does | Data |
|---|---|---|
| `docker compose down` | Stops and removes the containers | **Kept** (volume stays) |
| `docker compose down -v` | Also deletes the `pgdata` volume | **Deleted** (fresh start) |

## Troubleshooting
**Error:** `lookup registry-1.docker.io: no such host` when running `docker compose up`.
**Meaning:** Docker couldn't resolve Docker Hub's name (a DNS / network problem). The app files are fine.
**Fix, lowest layer first:**
1. Check the internet connection (this was the cause the first time).
2. `nslookup registry-1.docker.io`: if the Mac can't resolve it either, it's the network or VPN.
3. Restart Docker Desktop, then `docker pull hello-world`.
4. Docker Desktop → Settings → Resources → Proxies: switch off an empty manual proxy.
5. Docker Desktop → Settings → Docker Engine: add `"dns": ["8.8.8.8", "1.1.1.1"]`.
