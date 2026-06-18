# Weather Forecast CLI

[![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-pytest-brightgreen?logo=pytest&logoColor=white)](tests/)

OpenWeatherMap API kullanarak anlık hava durumu verilerini terminalde gösteren, modüler ve asenkron bir Python CLI uygulaması.

> Clean Architecture · SOLID · Type Hints · Pydantic · Async I/O

---

## Önizleme

Aşağıdaki görsel, uygulamanın terminal çıktısını temsil eder. Kendi ekran görüntünüzü eklemek için `assets/terminal-demo.png` dosyasını oluşturup bu bölümdeki yolu güncellemeniz yeterlidir.

<!-- Yer tutucu: terminal ekran görüntüsünü assets/terminal-demo.png olarak ekleyin -->
![Weather Forecast CLI terminal çıktısı](./assets/terminal-demo.png)

*Örnek çıktı: `python main.py Istanbul`*

<details>
<summary>Metin tabanlı çıktı örneği</summary>

```
╭──────────────────────── Istanbul, TR ────────────────────────╮
│                                                              │
│   Temperature       18.4 °C                                  │
│   Feels Like        17.9 °C                                  │
│   Condition         Clear                                    │
│   Humidity          62%                                      │
│   Pressure          1015 hPa                                 │
│   Wind              3.2 m/s                                  │
│   Wind Direction    NE (45°)                                 │
│   Visibility        10.0 km                                  │
│                                                              │
╰────────────────────── Clear Sky ─────────────────────────────╯
```

</details>

---

## Özellikler

- **Modüler mimari** — `config`, `models`, `api_service` ve `main` katmanları birbirinden ayrılmıştır
- **Asenkron I/O** — `aiohttp` ile bloklamayan HTTP istekleri
- **Tip güvenliği** — Pydantic modelleri ile API yanıtlarının doğrulanması
- **Renkli terminal arayüzü** — `rich` kütüphanesi ile okunabilir panel çıktısı
- **Kapsamlı hata yönetimi** — Yanlış şehir, geçersiz API anahtarı, rate limit ve ağ hataları için anlaşılır mesajlar
- **Güvenli yapılandırma** — API anahtarı `.env` dosyası üzerinden yüklenir; repoya commit edilmez
- **Birim testleri** — `pytest` ile mock HTTP yanıtları kullanan 19 offline test

### Proje Yapısı

```
weather-cli-app/
├── main.py              # CLI giriş noktası (Click + Rich)
├── api_service.py       # Asenkron OpenWeatherMap istemcisi
├── models.py            # Pydantic veri modelleri
├── config.py            # Ayar yönetimi ve .env yükleyici
├── tests/
│   ├── conftest.py
│   ├── test_models.py
│   └── test_api_service.py
├── assets/
│   └── terminal-demo.png   # Terminal ekran görüntüsü (ekleyin)
├── requirements.txt
├── .env.example
└── README.md
```

---

## Kurulum

### Gereksinimler

- Python 3.11+
- [OpenWeatherMap](https://openweathermap.org/api) API anahtarı (ücretsiz plan mevcuttur)

### Adımlar

**1. Repoyu klonlayın**

```bash
git clone https://github.com/kullanici-adi/weather-cli-app.git
cd weather-cli-app
```

**2. Sanal ortam oluşturun ve etkinleştirin**

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

**3. Bağımlılıkları yükleyin**

```bash
pip install -r requirements.txt
```

**4. Ortam değişkenlerini yapılandırın**

```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

`.env` dosyasını düzenleyin:

```env
OPENWEATHER_API_KEY=buraya_api_anahtarinizi_yazin
```

| Değişken | Zorunlu | Varsayılan | Açıklama |
|----------|:-------:|------------|----------|
| `OPENWEATHER_API_KEY` | ✓ | — | OpenWeatherMap API anahtarı |
| `OPENWEATHER_BASE_URL` | | `https://api.openweathermap.org/data/2.5/weather` | API uç noktası |
| `REQUEST_TIMEOUT` | | `10.0` | HTTP zaman aşımı (saniye) |

---

## Kullanım

Şehir adı ile hava durumunu sorgulayın:

```bash
python main.py Istanbul
```

Şehir belirtmeden çalıştırırsanız uygulama interaktif olarak sorar:

```bash
python main.py
```

Yardım ve sürüm bilgisi:

```bash
python main.py --help
python main.py --version
```

---

## Test

Tüm testler mock HTTP yanıtları kullanır; canlı API anahtarı **gerekmez**.

```bash
pytest
```

Ayrıntılı çıktı için:

```bash
pytest -v
```

### Test kapsamı

| Modül | Kontrol edilen senaryolar |
|-------|---------------------------|
| `models.py` | API payload doğrulama, domain model dönüşümü, sınır değer kontrolleri |
| `api_service.py` | Başarılı istek, HTTP 404/401/429/5xx, ağ hatası, bozuk JSON |

---

## Teknolojiler

| Kütüphane | Kullanım |
|-----------|----------|
| [Click](https://click.palletsprojects.com/) | CLI framework |
| [aiohttp](https://docs.aiohttp.org/) | Asenkron HTTP istemcisi |
| [Pydantic](https://docs.pydantic.dev/) | Veri doğrulama |
| [Rich](https://rich.readthedocs.io/) | Terminal biçimlendirme |
| [python-dotenv](https://github.com/theskumar/python-dotenv) | Ortam değişkeni yönetimi |
| [pytest](https://docs.pytest.org/) | Birim testleri |

---

## Lisans

Bu proje [MIT](LICENSE) lisansı altında lisanslanmıştır.
