# Tur

Dört saatte bir `projeler.txt`deki projeleri çevirir, ölçer ve https://iyi.tuntii.com sayfasını yazar.

- `projeler.txt`: proje eklemek için bir satır; commit sabittir.
- `tur.py`: sunucuda koşar, aracı `main`den tazeler, her projeyi ağa kapalı ayrı bir kapta ölçer.
- `proje.py`: kabın içinde koşar: `convert`, `spec`, smoke, testler, Kemal için ölçüm.
- `sayfa.py`: sonuçları durağan HTML yapar.

Kurulum (`/opt/iyi-tur`): `arac/` bu deponun klonu, `kaynak/` (sahibi 1500), `sonuc/`, `site/`,
`assets` → `arac/assets`; `docker build -t iyi-tur:0.22.0 - < tur/Dockerfile`; `tur.py` ile `sayfa.py`
`bin/`e kopyalanır, `iyi-tur.service` ile `.timer` systemd'ye. `bin/` kendiliğinden tazelenmez:
root ile koşar, elle kopyalanır.

Elle: `systemctl start iyi-tur` tam tur; `python3 bin/tur.py radix` tek proje, sayfa değişmez.
