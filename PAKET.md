# Hämtade huvudpaket

Kontroll i byggmiljön den 20 december 2026 för Debian 13 på amd64. Tabellen dokumenterar vad som hämtades. Vid installation hämtar APT aktuella kandidater från datorns egna paketkällor och löser beroenden.

Debians signerade InRelease kontrollerades med sqv och systemets Debian-nyckelring. SHA-256 för Packages.xz och varje Debianfil jämfördes med tillhörande index. VSCodium jämfördes med kontrollsumman i projektets GitHub-utgåva.

| Paket | Version | MiB | SHA-256 |
|---|---|---:|---|
| [codium](https://github.com/VSCodium/vscodium/releases/tag/1.143.17232) | 1.143.17232 | 144.98 | `988330df203f4d2dbfb9ee0052a0356a27af7c0a2a7ff606424c531ae4a7b538` |
| [zathura](https://packages.debian.org/trixie/zathura) | 0.5.11-1 | 0.21 | `68df1f5f94aa7097631f34c6098460ed2cfe15dd746498296d464dd7be18e1bb` |
| [zathura-pdf-poppler](https://packages.debian.org/trixie/zathura-pdf-poppler) | 0.3.3-1 | 0.01 | `01040324c6a51a893867a28eebbceadecb2a2ad3ec2969aa0077a63e3ff3ae98` |
| [galculator](https://packages.debian.org/trixie/galculator) | 2.1.4-2 | 0.16 | `bd80f82dd1f505c23efb2be6e8810e5b4e2791d71a1dbd758a87ef7ab0fa9122` |
| [xarchiver](https://packages.debian.org/trixie/xarchiver) | 1:0.5.4.25-2 | 0.46 | `50ddf47d4e0b116a69d293d5b06a933db22f548a5f252d7d66fc9cdc48db65b1` |
| [lxtask](https://packages.debian.org/trixie/lxtask) | 0.1.12-1 | 0.06 | `dca4cf85013a1243d1b9b90eb3594bc1538e7e74d61e4d9884dd01fa74efca5b` |
| [gnome-disk-utility](https://packages.debian.org/trixie/gnome-disk-utility) | 46.1-2+b1 | 0.98 | `9278fcc7912078558815718f0280ead33692b47ede1001a40061ff4a0edbf6d2` |
| [flatpak](https://packages.debian.org/trixie/flatpak) | 1.16.6-1~deb13u3 | 1.48 | `7a66bc94d8357cf378e6cb102c4eec44b33f309405664fc14d953cfe7d121e04` |
| [thunderbird](https://packages.debian.org/trixie/thunderbird) | 1:140.12.0esr-1~deb13u1 | 66.90 | `7882bb28938dcddbf812bf3acc40416cc285200b8363d3a7164e3fab48a886b9` |
| [thunderbird-l10n-sv-se](https://packages.debian.org/trixie/thunderbird-l10n-sv-se) | 1:140.12.0esr-1~deb13u1 | 0.45 | `469f7572cd0dbecd8485a873ef91e0d6cc18b001172d404f57d1fd9db8f459f0` |
| [keepassxc-full](https://packages.debian.org/trixie/keepassxc-full) | 2.7.10+dfsg1-1 | 7.95 | `79c2f771272ff696e7b2ea85806c20cc827d6f9a433f84abb3816fd35632c069` |
| [gimp](https://packages.debian.org/trixie/gimp) | 3.0.4-3+deb13u11 | 6.25 | `6756d35005fe545f9335f813de06bcefc872ec138e8b31a2ef28938ebc783107` |
| [audacity](https://packages.debian.org/trixie/audacity) | 3.7.3+dfsg-1 | 6.67 | `9070f522a363812818bd34a87d092a25b6156a4a3620675d78765a0dd7a24b53` |
| [git](https://packages.debian.org/trixie/git) | 1:2.47.3-0+deb13u1 | 8.45 | `3e35662fd5c46add561703e54031a1d8ad9df45811927689f0a51122b13be722` |

## Pika Backup

[Flathub](https://flathub.org/apps/org.gnome.World.PikaBackup) · `app/org.gnome.World.PikaBackup/x86_64/stable`

Signerad revision `205af1fb24f0208e95fb3b5f28344d6d526682f43ccc1465b403a78a77ec8c19`. Signaturen kontrollerades mot nyckeln i Flathubs källbeskrivning. Appens deltapaket och tre separata filobjekt hämtades. Körmiljön och en fullständig Flatpak-installation ingick inte i kontrollen.

## KLART AI-studio

Ingår i källkoden och använder datorns lokala Ollama. Inga modeller ingår.
