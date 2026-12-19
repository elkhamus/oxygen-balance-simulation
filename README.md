# Su hövzəsində oksigen balansının riyazi modelləşdirilməsi

**Tələbə** — Elxan Mustafayev, M416a5  
**Müəllim** — Əbilova Ülviyyə  
AzTU, Bakı, 2026.

## Materiallar

[Hesabat (PDF)](docs/Serbest_is.pdf) · [Word](docs/Serbest_is.docx) · [Təqdimat](docs/Teqdimat.pptx) · [Nəticələr](docs/Results.xlsx) · [Müdafiə](docs/Mudafie.pdf)

![Beş ssenari üzrə həll olmuş oksigen](results/cases.png)

## Sürətli nümayiş

Simulation.html faylını yükləyib Chrome, Firefox və ya Edge ilə açın. HTML daxilində Plotly kitabxanası və 5 000 sınağın nəticələri var. İnternetə və ayrıca serverə ehtiyac yoxdur. 3D səth üçün WebGL aktiv olmalıdır.

II ssenarini seçin. Temperatur 20 °C-də olarkən minimum DO 5,043 mq/L-dir. Temperaturu 28 °C-yə qaldırın. Minimum 3,716 mq/L olur. Sürəti 0,50 m/s edin və məsafə görünüşündə minimumun 98,52 km-ə keçdiyini göstərin. İlkin vəziyyətə qayıtmaq üçün “Ssenarini bərpa et” düyməsini basın.

## Python layihəsi

Repozitoriyanı klonlayın və terminalda model.py faylının olduğu qovluğa keçin. Python 3.12 ilə sınaqdan keçirilib. Asılılıqların ilk quraşdırılması üçün internet lazımdır.

Windows PowerShell üçün əmrlər

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe cli.py --case 4
.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --browser.serverAddress localhost --browser.gatherUsageStats false
```

Linux və macOS üçün əmrlər

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python cli.py --case 4
python -m streamlit run app.py --server.address 127.0.0.1 --browser.serverAddress localhost --browser.gatherUsageStats false
```

Tətbiqi terminalda göstərilən lokal ünvanda açın. Dayandırmaq üçün Ctrl+C basın.

## Hesablamaları təkrarlamaq

Aşağıdakı əmrlərdə python virtual mühitin interpretatorudur. Windows-da onu .venv\Scripts\python.exe ilə əvəz etmək olar.

```bash
python cli.py --case 2 --svg orta.svg
python cli.py --case 2 --temp 28 --load 14
python analysis.py
python build_html.py
```

analysis.py results qovluğundakı CSV və PNG fayllarını, build_html.py isə Simulation.html faylını yenidən yaradır. Excel cədvəli ayrıca təqdim edilmiş hesablama nəticələrini əks etdirir. Girişləri dəyişdikdən sonra yeni CSV fayllarını həmin qovluqdan götürün.

## Məlumat lüğəti

| Sütun | İzah |
|---|---|
| day, km | Zaman (gün) və qarışmadan sonrakı məsafə (km) |
| L, DO, D | Qalan tam karbon tələbatı, həll olmuş oksigen və defisit (mq/L) |
| L_RK, DO_RK | RK45 üsulunun nəticələri (mq/L) |
| error | DO üçün mütləq fərq (mq/L) |
| consumption, reaeration | Oksigen sərfi və atmosferdən keçid (mq/L/gün) |
| start, end, duration | 5 mq/L həddindən aşağı intervalın başlanğıcı, sonu və müddəti (gün) |
| load, oxygen, temp | L₀, DO₀ (mq/L) və temperatur (°C) |
| kd, kr | 20 °C-də k₁ və k₂ əmsalları (gün⁻¹) |

Keçid olmayanda start və end boş, duration sıfırdır. Minimum axtarışı seçilən intervalla məhdudlaşır. Mənfi DO riyazi modelin aerob tətbiq sahəsindən çıxması deməkdir.

## Təcrübənin sərhədləri

Bütün ssenarilər şərtidir. Temperatur hər sınaq boyunca sabitdir. II ssenarinin Monte-Karlo təcrübəsi seed=2026 ilə təkrarlanır. İnteraktiv müqayisə və Monte-Karlo bölmələri sabit istinad hallarını saxlayır. Digər bölmələr cari girişləri izləyir. İstinadlar hesabatın 28-ci səhifəsindədir.
