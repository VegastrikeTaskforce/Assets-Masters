📘 Vega Strike Animation Framework - Benutzerhandbuch

1. Einleitung

Das Vega Animation Framework ist ein Python-basiertes Tool zur automatisierten Erstellung von Animations-Assets für die Vega Strike Engine. Es nimmt prozedural generierte Bilder (z.B. Partikel, Rauch) oder externe Bilddateien entgegen und erstellt daraus vollständige, spielbereite Animationsordner inklusive der korrekten .ani-Deskriptordateien.

Das Problem, das es löst: Die manuelle Erstellung von Hunderten von Animationsframes, das Umbenennen von Dateien und das Schreiben der .ani-Textdateien (mit spezifischen Optionen wie startRandom oder forceLoop) ist extrem zeitaufwändig und fehleranfällig. Dieses Framework automatisiert den gesamten Prozess.

2. Voraussetzungen

· Python 3.8+
· Pillow (PIL): Die Bibliothek zur Bildbearbeitung.
  ```bash
  pip install Pillow
  ```

3. Die Architektur (Die "Fabrik")

Das Framework besteht aus drei Säulen:

1. Die Basis-Klasse (AnimationBundle): Sie ist der Manager. Sie erstellt Ordner, speichert Bilder ab und schreibt die .ani-Datei.
2. Die Spezial-Klassen (Die Tricks): Sie erben von der Basis-Klasse und fügen der .ani-Datei spezifische Engine-Optionen hinzu.
3. Die Generatoren (Die Maler): Funktionen, die die eigentlichen Bilder (Frames) im Speicher berechnen.

Die verfügbaren Spezial-Klassen im Überblick:

Klasse Engine-Optionen Wofür? Beispiel aus dem Spiel
LoopingEffect forceLoop Endlose Wiederholung. Radar-Sweep, Industrie-Rauch.
OneShotEffect forceNoLoop Spielt einmal, hält das letzte Bild. Explosionen, Türen.
RandomStartEffect startRandom, forceLoop Startet an zufälligen Frames (verhindert Synchronität). Funken in der Werft, Statisches Rauschen.
PingPongEffect forceLoop Spielt vorwärts und rückwärts (A->B->A). Blinkende Lichter, "Atmen" von NPCs.
MenuFadeEffect interpolateFrames Weiche Übergänge zwischen Frames. Ladebildschirme, Menü-Fades.

4. Schritt-für-Schritt-Anleitung

Szenario A: Prozeduralen Effekt erstellen (z.B. Funken)

Du möchtest einen Funken-Effekt für die Werft generieren.

1. Generator-Funktion schreiben: Definiere eine Funktion, die AnimationBundle als Argument nimmt und die Bilder mit Pillow malt.
   ```python
   def generate_sparks(anim_bundle, num_frames=20):
       for f in range(num_frames):
           img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
           # ... Zeichne hier Funken ...
           anim_bundle.add_frame(img, f"spark_{f:03d}.png")
   ```
2. Klasse instanziieren und füttern:
   ```python
   sparks = RandomStartEffect("shipyard_sparks", "./assets/animations", fps=24.0)
   generate_sparks(sparks)
   sparks.compile_ani()
   ```

Szenario B: Externe Bilder (z.B. aus Blender gerendert) einbinden

Du hast 30 PNGs in einem Ordner ./raw_renders/warp/ und willst sie in eine Vega-Strike-Animation umwandeln.

```python
import os
from PIL import Image

# 1. Klasse wählen (z.B. OneShot, weil Warp nur einmal abgespielt wird)
warp_anim = OneShotEffect("warp_jump", "./assets/animations", fps=30.0)

# 2. Bilder sortiert einlesen und füttern
raw_dir = "./raw_renders/warp/"
image_files = sorted([f for f in os.listdir(raw_dir) if f.endswith(".png")])

for i, filename in enumerate(image_files):
    img = Image.open(os.path.join(raw_dir, filename)).convert("RGBA")
    warp_anim.add_frame(img, f"warp_{i:03d}.png")

# 3. Kompilieren
warp_anim.compile_ani()
```

5. Die Ausgabestruktur (Das Master-Format)

Wenn du das Skript ausführst, erstellt es automatisch die perfekte Struktur für den Vega-Strike-Asset-Ordner.

```text
/assets/animations/
│
├── shipyard_sparks/
│   ├── shipyard_sparks.ani   <-- Die generierte Textdatei
│   ├── spark_000.png
│   ├── spark_001.png
│   └── ...
│
├── warp_jump/
│   ├── warp_jump.ani
│   ├── warp_000.png
│   └── ...
```

Was steht in der .ani-Datei?

Die Datei wird automatisch korrekt formatiert. Beispiel für den Funken-Effekt:

```text
20 24.0 startRandom,forceLoop
spark_000.png
spark_001.png
...
spark_019.png
```

· Zeile 1: [Anzahl Frames] [FPS] [Optionen]
· Ab Zeile 2: Die Bilddateien in der richtigen Reihenfolge.

6. Wichtige Hinweise & Tipps (Best Practices)

1. Dateiformate: Das Framework speichert die Frames als .png ab. Für die finale Integration in Vega Strike (Assets-Masters) müssen diese später in .texture-Dateien konvertiert werden. (Das Framework kann bei Bedarf um einen automatischen Konvertierungsschritt via ImageMagick erweitert werden).
2. Die erste Zeile der .ani: Die Vega-Strike-Engine interpretiert die erste Zahl (Anzahl Frames) je nach Kontext unterschiedlich. Für HUD-Animationen (AnimatedTexture) ist sie oft egal, für räumliche Animationen (Animation) definiert sie die Flächengröße. Das Framework schreibt die Anzahl der Frames korrekt hinein, was für 99% der Fälle der richtige Ansatz ist.
3. startRandom ist dein Freund: Nutze RandomStartEffect für alles, was in der Spielwelt mehrfach vorkommt (Rauch aus Schloten, Funken von Schweißrobotern). Sonst blinkt und raucht alles im Takt, was unnatürlich aussieht.
4. Alpha-Kanal: Achte bei deinen prozeduralen Generatoren darauf, dass die Bilder einen transparenten Hintergrund (RGBA mit (0,0,0,0)) haben. Vega Strike legt diese Animationen über 3D-Hintergründe (Stationen, Planeten).
