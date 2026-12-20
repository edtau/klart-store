# KLART Programbutik

En fristående programbutik på svenska för KLART OS och Debian 13 på amd64. Den använder GTK 3 och samma färger som [KLART OS](https://github.com/edtau/dev-klart-os/blob/388143bd141a663f594841c06bc4a914153ba58b/desktop/palette.py). Du väljer själv vilka program som hämtas.

[Hämta butiken](https://github.com/edtau/klart-store/raw/main/releases/0.1.0/klart-store_0.1.0-1_amd64.deb) · [Testresultat](https://github.com/edtau/klart-store/actions/runs/50660716644) · [Butiken i nattläge](docs/natt.png) · [AI-studion](docs/studio.png)

![Programbutiken i dagläge](docs/dag.png)

## 1. Installera

Hämta [Debianpaketet](https://github.com/edtau/klart-store/raw/main/releases/0.1.0/klart-store_0.1.0-1_amd64.deb) och öppna en terminal i nedladdningsmappen.

```sh
sudo apt install ./klart-store_0.1.0-1_amd64.deb
```

Tryck **Super + Mellanslag** och skriv **Programbutik**. Välj ett program, läs informationen och tryck på **Installera**. Slutför i Foot och stäng terminalfönstret. Om du befinner dig i ett livesystem kan ändringar försvinna vid omstart.

Butiken har 13 poster inklusive den medföljande AI-studion. Den kan söka, filtrera, installera och öppna program. Den hanterar inte avinstallation eller automatisk uppdatering av externa paket. [Hämtade huvudpaket och kontrollsummor](PAKET.md).

## 2. KLART Kod

Välj **VSCodium** i butiken. Efter installationen kan du öppna **KLART Kod** direkt från KLART:s sökning. Vanliga **VSCodium** använder sin vanliga profil.

- Dag och Natt har samma färger som skrivbordet. Skrivbordets klockslag läses från `~/.config/klart/preferences.json`. Vid start används valt läge. Stäng editorfönstren och öppna igen för att läsa in en ändring.
- JetBrains Mono, dolda filikoner, ingen minikarta och en tunn markering på aktiv flik. Tryck Alt för menyraden.
- Inställningar och tillägg ligger separat under `$XDG_DATA_HOME/klart-store/editor` eller `~/.local/share/klart-store/editor`. Egna ändringar i inställningsfilen bevaras. Byt då tema manuellt med Ctrl + K följt av Ctrl + T.
- För att använda färgerna i en befintlig editor kan du [hämta tillägget](https://github.com/edtau/klart-store/raw/main/releases/0.1.0/KLART-Editor.vsix) och välja **Extensions: Install from VSIX** i kommandopaletten.

![KLART Kod i VSCodium med nattläget](docs/editor-dark.png)

[Visa editorn i dagläge](docs/editor-light.png)

## 3. Apparnas teman

| Program | Anpassning |
|---|---|
| VSCodium | Tillägg med två kompletta färgteman och syntaxfärger |
| KLART AI-studio | Dag och Natt för modellval och samtal |
| Galculator, Xarchiver, LXTask, GNOME Diskar | KLART:s installerade GTK 3-tema |
| Zathura | Separata profiler för sökning, statusrad och menyer. PDF-sidans färger bevaras |
| GIMP, Audacity | GTK-delar. Apparnas egna färger kan ta över |
| KeePassXC | Qt-stilmall vid start från butiken. Prova systemtemat i appen |
| Git | Egna färger för Git i terminalen som öppnas från butiken |
| Thunderbird | Välj **Visa temafiler** och installera önskad XPI från fil i Thunderbirds tilläggshanterare |
| Pika Backup | Välj **Använd tema** och starta om appen. GTK 4-stilmallen läggs bara i appens egen profil. Egna filer bevaras. Utseendet beror på libadwaita |

Använd **Öppna** i butiken för programspecifika startval. GTK 3-program hämtar KLART:s tema från operativsystemet. På vanlig Debian använder de det befintliga temat. Thunderbird och Pika Backup kräver ett aktivt val.

## 4. Källor och uppdateringar

- APT hämtar Debianpaket och beroenden via datorns paketkällor. Installationen använder `sudo apt-get` i Foot. Butiken begär aldrig att du skriver lösenord i ett eget formulär. APT får inte ta bort andra paket.
- VSCodium 1.143.17232 för amd64 hämtas från projektets GitHub-utgåva. SHA-256 måste stämma med den fastställda summan i `store/core.py`. Ingen ny APT-källa läggs till av butiken. Kontrollera nya [VSCodium-utgåvor](https://github.com/VSCodium/vscodium/releases) separat.
- Pika Backup använder Flathub med installation per användare. Flatpak frågar om källa och körmiljö när det behövs. Använd `flatpak update --user` för uppdateringar.
- AI-studion behöver Ollama. Modeller hämtas via KLART AI med Super + A. Studion kontaktar 127.0.0.1 på port 11434 och startar vid behov en lokal Ollama-tjänst. Den filtrerar bort modeller markerade som fjärrmodeller och håller samtalet i minnet. Vid modellbyte eller **Läs in** börjar ett nytt samtal.

## 5. Bygg och testa

Kör i projektets rot med Python 3, PyGObject, GTK 3, dpkg-deb, Xvfb och xauth. Byggsteget skapar även VSIX- och XPI-filerna.

```sh
./build.sh
/usr/bin/python3 -B -m unittest discover -s tests -v
xvfb-run -a /usr/bin/python3 -B tests/gui.py
/usr/bin/python3 -B store/main.py --list
```

I [GitHub Actions](https://github.com/edtau/klart-store/actions) körs Debianprovet och ett separat editorprov. Skärmbilder från den virtuella skärmen finns bland körningens artefakter. Prov på en fysisk KLART-dator, fullständig säkerhetskopiering och modellkörning kräver separat verifiering.
