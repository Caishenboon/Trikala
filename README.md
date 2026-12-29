# Trikala · 三际观

**English** · [简体中文](README.zh-CN.md) · [Release v1.0.0](https://github.com/Caishenboon/Trikala/releases/tag/v1.0.0) · [User guide in Chinese](docs/user-guide.md)

How do old promises, relationships, and habits shape the choices we make today? What might change if we chose differently?

Trikala is a personal journal and research tool. Record experiences, dreams, and relationships, then revisit them through the I Ching, BaZi, and Zi Wei Dou Shu. Separate research topics draw on Tibetan Buddhist ideas of karma, rebirth, and the bardo.

![Trikala desktop home screen with fictional journal entries](docs/product/evidence/screenshots/v1-ux-home-desktop-1440.png)

## What you can do

- **Keep a journal.** Save observations alongside a reading and return to them as events unfold.
- **Explore traditional methods.** Enter six physical three-coin throws, calculate the Four Pillars, or inspect a Zi Wei chart using a limited San He profile.
- **Trace a result.** Follow a report back to the inputs and versioned rules that produced it. Replay it with the original rules or save a new analysis for comparison.

| Four Pillars | Three-coin I Ching |
|---|---|
| ![BaZi chart](docs/product/evidence/screenshots/v1-2-bazi-instrument-1440.png) | ![I Ching chart](docs/product/evidence/screenshots/v1-2-yijing-instrument-1440.png) |

## Run the web app

[v1.0.0](https://github.com/Caishenboon/Trikala/releases/tag/v1.0.0) is the first public source release of the invitation-only web app. The interface and most guides are in Chinese. Install Git, Python 3, Docker, and Docker Compose, then run the following commands.

```sh
git clone https://github.com/Caishenboon/Trikala.git
cd Trikala
python scripts/init_env.py
docker compose up --build
```

Open `http://127.0.0.1:3000/start`. Use the `OWNER_BOOTSTRAP_TOKEN` from your local `.env` file to create the first owner. Keep that file private. To stop the app while retaining the database volume, run `docker compose down`. Restart with `docker compose up -d`.

For a first look, run `python scripts/demo.py create` only in a fresh, disposable local database. The examples use fictional data.

[Windows setup](docs/setup/new-machine-windows.md) · [Linux setup](docs/setup/new-machine-linux.md) · [Backups](docs/operations/backup-restore.md) · [Export and deletion](docs/privacy/data-export-delete.md)

## How reports work

The [Sanji engine](packages/sanji-engine/) computes structured reports without an AI key. Optional [DeepSeek integration](docs/integrations/deepseek-v1.md) can rephrase selected passages. It cannot change calculations, evidence, or rankings.

The traditional profiles and Trikala’s own interpretations remain experimental (`research_active / UNCONFIRMED / production_activatable=false`). Replaying a calculation checks reproducibility. It cannot establish a past life or validate a prediction.

## Development and licensing

[Architecture](docs/handoff/system-map.md) · [Engine contract](docs/architecture/sanji-engine-contract.md) · [Testing](docs/testing/v1-1-quality.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

Original software is licensed under [AGPL-3.0-or-later](LICENSE). Original rule data, methodology documents, and non-software knowledge structures use CC BY-SA 4.0. Third-party materials retain their own licenses. Private records and restricted sources are excluded. See the [license audit](docs/open-source/license-audit-v1-rc.md) and [trademark policy](TRADEMARKS.md).
