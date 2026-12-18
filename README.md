# Quiz-Arena

Ein Quiz-Spiel für Freunde im Stil einer TV-Quizshow. Es gibt ein Kategorien-Board mit Punktekarten und einen Buzzer am Handy oder PC. Dazu kommen eine Arena mit Figuren, Applaus, Runde 2 mit doppelten Punkten und ein Siegerpodest.

**Jetzt spielen:** https://raid-go.github.io/quiz-arena/

## So geht's

1. Alle öffnen **denselben Link**: https://raid-go.github.io/quiz-arena/ – kein Code, kein Konto.
2. Wer das Spiel leitet, klickt auf **„Ich bin der Caster“**. Der Knopf erscheint, solange noch niemand Caster ist.
3. Die Spieler geben ihren Namen ein und wählen ein Team (4 Solospieler oder 4 Duo-Teams).
4. Der Caster drückt **„Spiel starten“**.

Buzzern geht mit dem roten Knopf am Handy oder PC, am PC auch mit der Leertaste. Am Gerät des Casters gibt es zusätzlich die Tasten Q, R, U und P. Der Caster kann die Rolle in der Lobby an einen Spieler abgeben.

## Gut zu wissen

- Die Geräte verbinden sich über einen **kostenlosen öffentlichen MQTT-Server**: EMQX, als Ausweich HiveMQ oder Mosquitto. Wer den Raum-Code kennt, kann beitreten. Gib deshalb keine privaten Infos in Namen oder Fragen ein.
- Die Fragen bleiben **nur im Browser des Casters** gespeichert. Mit „Alle Fragen als Text kopieren“ im Fragen-Editor kannst du sie sichern oder auf ein anderes Gerät übertragen.
- Antwortet ein Server nicht, wechseln alle Geräte nach einigen Sekunden automatisch zum nächsten.
- Alle, die den Link öffnen, landen im selben Spiel.

## Entwicklung

- `entwicklung/artifact.html`: die Quelle, also die Version, die als claude.ai-Artifact läuft.
- `entwicklung/build_online.py`: baut daraus `index.html` mit eingebetteter MQTT-Bibliothek ([mqtt.js](https://github.com/mqttjs/MQTT.js) 5.17.0, MIT-Lizenz).

```bash
npm pack mqtt@5.17.0 && tar xzf mqtt-5.17.0.tgz
```

```bash
python3 entwicklung/build_online.py package/dist/mqtt.min.js
```
