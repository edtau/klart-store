> **Arkiverat 22 december 2026.** Butiken finns nu i KLART OS själv: **Program** i Utforskaren, med kategorier, installation och borttagning i fönstret och KLART:s utseende för programmen. Se [edtau/dev-klart-os](https://github.com/edtau/dev-klart-os) (`desktop/catalog.py`, `desktop/programspage.py`, `desktop/storethemes.py`). Det här förrådet tar inte emot ändringar.

# KLART Programbutik 0.2.0

En fristående programbutik på svenska för KLART OS och Debian 13 på amd64. Den använder GTK 3 och samma färger som [KLART OS](https://github.com/edtau/dev-klart-os/blob/388143bd141a663f594841c06bc4a914153ba58b/desktop/palette.py). Du väljer själv vilka program som hämtas.

[Hämta butiken](https://github.com/edtau/klart-store/raw/main/releases/0.2.0/klart-store_0.2.0-1_amd64.deb) · [Kontrollsummor](releases/0.2.0/SHA256SUMS) · [Testresultat](https://github.com/edtau/klart-store/actions/runs/50665324901) · [Butiken i nattläge](docs/natt.png) · [AI-studion](docs/studio.png)

![Programbutiken i dagläge](docs/dag.png)

## 1. Installera eller uppgradera

Hämta [Debianpaketet](https://github.com/edtau/klart-store/raw/main/releases/0.2.0/klart-store_0.2.0-1_amd64.deb) och öppna en terminal i nedladdningsmappen.

```sh
sudo apt install ./klart-store_0.2.0-1_amd64.deb
```

Tryck **Super + Mellanslag** och skriv **Programbutik**. Välj ett program, läs informationen och tryck på **Installera**. Slutför i Foot och stäng terminalfönstret. Om du befinner dig i ett livesystem kan ändringar försvinna vid omstart.

Butiken har 13 poster inklusive den medföljande AI-studion. Den kan söka, filtrera, installera och öppna program. Den hanterar inte avinstallation eller automatisk uppdatering av externa paket. [Hämtade huvudpaket och kontrollsummor](PAKET.md).

## 2. KLART Luft

Välj **Utseende** i nedre vänstra hörnet. I ett smalt fönster flyttar knappen upp bredvid sökfältet och kategorierna samlas i en meny.

| Val | Resultat |
|---|---|
| Följ KLART | Växlar mellan Dag och Natt efter skrivbordets inställningar |
| Dag eller Natt | Behåller ett fast färgläge för butiken |
| Luft | Visar en mjuk version av skrivbordsbilden bakom listan |
| Mindre genomskinlig | Tonar ned motivet ytterligare |
| Heltäckande | Använder enfärgade ytor utan att läsa in bilden |

Butiken kontrollerar skrivbordets inställningar var 20:e sekund. Den läser den lokala bakgrundsbilden, förminskar den och återanvänder resultatet. Bilden följer fönstrets storlek. Underliggande fönster och deras text syns aldrig igenom. Ett enfärgat skrivbord ger en enfärgad bakgrund. Om bildfilen saknas finns en liten kopia av [Gryning](https://github.com/edtau/dev-klart-os/blob/2575d94805a65ec3592dfc07e81318a338f210c6/desktop/gryning.png) i paketet.

AI-studion läser in utseendet när du öppnar den från butiken. Själva samtalet har en heltäckande läsyta. Externa program har egna teman enligt tabellen nedan.

[Smalt fönster](docs/smal.png) · [Heltäckande](docs/solid.png) · [Wayland med Labwc](docs/wayland.png) · [Designprinciper för KLART OS](https://github.com/edtau/dev-klart-os/blob/2575d94805a65ec3592dfc07e81318a338f210c6/docs/DESIGN.md)

### Sök och spara

Skriv exempelvis **läs pdf** eller **kod felsök**. Alla sökord ska finnas i programmets namn, beskrivning, kategori, kommando eller paketnamn. Antalen vid kategorierna följer sökningen. Välj **Spara** för att hitta programmet under **Sparade** även efter omstart.

| Tangent | Funktion |
|---|---|
| Ctrl + F | Gå till sökfältet |
| Esc | Rensa sökningen |
| Enter eller nedåtpil i sökfältet | Gå till det valda resultatet |
| Enter i listan | Öppna programmet eller visa en fråga om installation |
| Ctrl + D | Lägg till eller ta bort valet under Sparade |
| F5 | Läs av vilka program som finns på datorn igen |

Butikens egna val sparas lokalt i `~/.config/klart-store/utseende.json`. Skrivbordets inställningar läses från `~/.config/klart/preferences.json`. Om du har valt en annan konfigurationsmapp används `$XDG_CONFIG_HOME`.

## 3. KLART Kod

Välj **VSCodium** i butiken. Efter installationen kan du öppna **KLART Kod** direkt från KLART:s sökning. Vanliga **VSCodium** använder sin vanliga profil.

- Dag och Natt har samma färger som skrivbordet. Skrivbordets klockslag läses från `~/.config/klart/preferences.json`. Vid start används valt läge. Stäng editorfönstren och öppna igen för att läsa in en ändring.
- JetBrains Mono, dolda filikoner, ingen minikarta och en tunn markering på aktiv flik. Tryck Alt för menyraden.
- Inställningar och tillägg ligger separat under `$XDG_DATA_HOME/klart-store/editor` eller `~/.local/share/klart-store/editor`. Egna ändringar i inställningsfilen bevaras. Byt då tema manuellt med Ctrl + K följt av Ctrl + T.
- För att använda färgerna i en befintlig editor kan du [hämta tillägget](https://github.com/edtau/klart-store/raw/main/releases/0.2.0/KLART-Editor.vsix) och välja **Extensions: Install from VSIX** i kommandopaletten.

![KLART Kod i VSCodium med nattläget](docs/editor-dark.png)

[Visa editorn i dagläge](docs/editor-light.png)

## 4. Apparnas teman

| Program | Anpassning |
|---|---|
| VSCodium | Tillägg med två kompletta färgteman och syntaxfärger |
| KLART AI-studio | KLART Luft runt modellval och samtal |
| Galculator, Xarchiver, LXTask, GNOME Diskar | KLART:s installerade GTK 3-tema |
| Zathura | Separata profiler för sökning, statusrad och menyer. PDF-sidans färger bevaras |
| GIMP, Audacity | GTK-delar. Apparnas egna färger kan ta över |
| KeePassXC | Qt-stilmall vid start från butiken. Prova systemtemat i appen |
| Git | Egna färger för Git i terminalen som öppnas från butiken |
| Thunderbird | Välj **Visa temafiler** och installera önskad XPI från fil i Thunderbirds tilläggshanterare |
| Pika Backup | Välj **Använd tema** och starta om appen. GTK 4-stilmallen läggs bara i appens egen profil. Egna filer bevaras. Utseendet beror på libadwaita |

Använd **Öppna** i butiken för programspecifika startval. GTK 3-program hämtar KLART:s tema från operativsystemet. På vanlig Debian använder de det befintliga temat. Thunderbird och Pika Backup kräver ett aktivt val.

## 5. Källor och uppdateringar

- APT hämtar Debianpaket och beroenden via datorns paketkällor. Installationen använder `sudo apt-get` i Foot. Butiken begär aldrig att du skriver lösenord i ett eget formulär. APT får inte ta bort andra paket.
- VSCodium 1.143.17232 för amd64 hämtas från projektets GitHub-utgåva. SHA-256 måste stämma med den fastställda summan i `store/core.py`. Ingen ny APT-källa läggs till av butiken. Kontrollera nya [VSCodium-utgåvor](https://github.com/VSCodium/vscodium/releases) separat.
- Pika Backup använder Flathub med installation per användare. Flatpak frågar om källa och körmiljö när det behövs. Använd `flatpak update --user` för uppdateringar.
- AI-studion behöver Ollama. Modeller hämtas via KLART AI med Super + A. Studion kontaktar 127.0.0.1 på port 11434 och startar vid behov en lokal Ollama-tjänst. Den filtrerar bort modeller markerade som fjärrmodeller och håller samtalet i minnet. Vid modellbyte eller **Läs in** börjar ett nytt samtal.

## 6. Bygg och testa

Kör i projektets rot med Python 3, PyGObject, python3-gi-cairo, GTK 3, dpkg-deb, Xvfb och xauth. Byggsteget skapar även VSIX- och XPI-filerna.

```sh
./build.sh
/usr/bin/python3 -B -m unittest discover -s tests -v
xvfb-run -a /usr/bin/python3 -B tests/gui.py
/usr/bin/python3 -B store/main.py --list
```

I [GitHub Actions](https://github.com/edtau/klart-store/actions) körs enhetstester, ett gränssnittsprov med Xvfb och ett separat editorprov. Det installerade paketet startas också i en virtuell Wayland-session med Labwc. Skärmbilder från den virtuella skärmen finns bland körningens artefakter. Prov på en fysisk KLART-dator, fullständig säkerhetskopiering och modellkörning kräver separat verifiering.
