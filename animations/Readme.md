Die Repository-Struktur zeigt bereits, dass „.ani“ hier nicht einheitlich eine einzelne Animationsdatei meint: überwiegend sind es Verzeichnisse mit Bildfolgen, ergänzt um einige tatsächliche Text-Deskriptoren. Ich prüfe noch die wenigen Deskriptoren und die Zuordnung der Bildserien, damit die Kategorien diese Unterschiede abbilden.


Thought and used 3 tools
Allgemeine Beschreibung
Im Verzeichnis animations/ sind 27 Animations-Bundles abgelegt. .ani bezeichnet dort meist ein Verzeichnis mit Bildmaterial, nicht eine einzelne Animationsdatei. Die Inhalte reichen von nummerierten PNG-Bildfolgen über einzelne BMPs bis zu JPG- und PNG-Bildern für Lade- und Kommunikationsansichten.

Laut README.rst beschreibt eine ANI-Textdatei Bildversatz, Bildanzahl und Zeitabstand sowie die Reihenfolge der Bilder. Die README merkt zugleich an, dass nicht jedes Verzeichnis eine solche Datei enthält. Das trifft auf den aktuellen Bestand deutlich zu: Nur vier der 27 Bundles enthalten tatsächlich einen .ani-Textdeskriptor. Bei den beiden Kommunikationsanimationen sind es 20 Einträge mit wiederholten Bildnamen; die zwei Splash-Deskriptoren verweisen jeweils auf ein einzelnes JPG.

Vorläufige Kategorien
Kategorie	Beispiele	Beobachtung
Effekte für Kampf und Raumschiffe	explosion_aera, explosion_orange, explosion_rlaan, explosion_wave, shield_flicker, shield_ripple, thrust1, warp, streak, mass_driver	Größtenteils nummerierte Bildfolgen; Namen legen Explosionen, Schilde, Antrieb, Warp und Waffen nahe. mass_driver enthält allerdings nur ein BMP.
Blink- und Statusanzeigen	blink, bluelight, greenlight, redlight, whitelight, scan_complete	Farbige Blinkfolgen sowie eine Bildfolge zur Scan-Rückmeldung.
Kommunikations- und Charakterbilder	com_dispute_merchant, com_dispute_socialist, com_tutorial_oswald	Kleine Bildsätze, bei zwei Bundles mit ANI-Datei und zusätzlichen Quelldateien. Die Animationen dürften Kommunikationsdarstellungen dienen; das ist aus Namen und Bestand abgeleitet.
Störungen und Rauschen	static, static_round	Jeweils eine Serie von 20 noise-Bildern; plausibel als Interferenz- oder Statikeffekt.
Lade-, Splash- und Auswahlbilder	load_screen, load_splash, splash_andolian, splash_tumpy, locationselect, locationselect_up	Überwiegend Bildmaterial für Lade-/Splash-Ansichten oder alternative Auswahlzustände; oft Einzelbilder statt animiert

Ja – in Assets-Production und im Engine-Code finden sich deutlich konkretere Hinweise als in der bisherigen Übersicht. Eine aktuelle, vollständige .ani-Spezifikation steht dort aber nicht an einer Stelle: Die Produktions-README ist ausdrücklich als wahrscheinlich veraltet markiert und behandelt Animationen kaum. Das README in Assets-Masters beschreibt den grundsätzlichen Aufbau; die tatsächliche Verarbeitung ist im Engine-Loader zu sehen.

Aufbau: Eine .ani liegt meist in einem gleichnamigen Verzeichnis. Nach zwei Kopfzeilen folgen die Frame-Einträge: Anzahl und Zeit pro Frame, dann die Bilddateien in Abspielreihenfolge. Der Engine-Parser unterstützt außerdem Optionen wie interpolateFrames, forceLoop, forceNoLoop, startRandom und video. Ein Beispiel: load_splash.ani enthält 3 30.0 startRandom,video und drei Bildnamen.
Abspielung: Wiederholte Bildnamen sind sinnvoll und halten ein Bild über mehrere Frames. blink.ani etwa hat viele Einträge für das letzte Bild – die Animation verweilt dadurch am Ende, statt einfach bei jedem Frame ein neues Bild zu zeigen. Standardmäßig hängt das Looping bei der Engine-Animation vom Aufruf ab; Optionen im Deskriptor können es überschreiben.
Einbindung in die Engine: AnimatedTexture lädt die .ani als Animations-Textdatei und stellt die darin aufgelisteten Texturen bereit. Die separate Klasse Animation verwendet dieselbe Datei als animierte Fläche im Raum; sie liest die erste Zahlenzeile als Abmessungen. Die erste Zeile ist daher kontextabhängig: Das Assets-Masters-README beschreibt sie als Texturversatz, während die Engine sie bei Animation für die Flächengröße nutzt und AnimatedTexture die Werte einliest, aber nicht weiterverwendet. Sie sollte also nicht pauschal als universelle Offset-Angabe verstanden werden.
Produktionsformate: In Assets-Production liegen viele Frames als .texture, Kommunikationsbilder dagegen als .image. Das README von Assets-Masters beschreibt auch die Umwandlung von PNGs in Produktions-Texturen. Die animations/Makefile.am führt allerdings nur einige Unterverzeichnisse auf und ist keine vollständige Übersicht des Animationsbestands.
Die Engine-Details stehen in ani_texture.cpp und zur räumlichen Animation-Einbindung in animation.cpp


1. Raumschiff- & Cockpit-Animationen

Hierhin verschoben: Alles, was der Spieler im Cockpit sieht oder was direkt am Schiff passiert (ehemals Kampf-Effekte & Blink-Anzeigen).

· HUD & Radar (verschoben aus Basisanimationen):
  · Radar-Sweeps (Der grüne Kreis)
  · Blink- und Statuslichter (blink, bluelight, greenlight, redlight, whitelight)
  · System-Feedback (scan_complete, Schild-Flackern)
· Schiffs-Effekte & Kampf:
  · Triebwerks-Idles (thrust1), Warp (warp), Streifen (streak)
  · Waffen-Effekte (mass_driver), Explosionen (explosion_aera, etc.)

2. Menü- & Interface-Animationen (NEUE Oberkategorie)

Alles, was außerhalb des Gameplays in der Benutzeroberfläche passiert.

· Übergänge & Ladezeiten:
  · Fade-Ins/Outs, Ladebalken, Splash-Screens (splash_andolian, splash_tumpy)
· Auswahl & Interaktion:
  · Button-Hover-Effekte, Auswahlrahmen (locationselect, locationselect_up), Ladeschirme (load_screen, load_splash)

3. Basis- & Stations-Animationen (Base Animations)

Leben, Infrastruktur und Interaktion auf Raumstationen und Planetenbasen.

· Infrastruktur: Andock-Schleusen, Schiebetüren, Aufzüge, Sicherheitsscanner.
· Fahrzeuge & Drohnen: Reparaturdrohnen, Fracht-Gabelstapler, Patrouillen-Drohnen.
· Charaktere & NPCs: Verkäufer hinter Tresen, Auftraggeber in Büros, laufende Computerbildschirme, holografische Missionsauswahl.
· Werft-, Upgrade- & Reparaturräume (NEU):
  · Effekte: Funkensprüher, Schweißbrenner (blaue Lichtbögen), Plasma-Schneider.
  · Montage: Holografischer Bauplan (rotierendes Schiff), Magnetkräne, Andock-Klammern.
  · Atmosphäre: Dampfablass (Steam Vents), Warnlichter, Öl-Lachen.

3. Basis- & Stations-Animationen (Base Animations) – ERWEITERT

3.1 Stationäre Systeme & Infrastruktur (unverändert)

· Andock-Schleusen, Schiebetüren, Aufzüge, Sicherheitsscanner.

3.2 Fahrzeuge & Drohnen (unverändert)

· Reparaturdrohnen, Fracht-Gabelstapler, Patrouillen-Drohnen.

3.3 Charaktere & Interaktion (unverändert)

· Verkäufer hinter Tresen, Auftraggeber in Büros, Missionsauswahl-Animationen, laufende Computerbildschirme.

3.4 NEU: Werft-, Upgrade- & Reparaturräume (Shipyard & Repair Bays)

Hier verbringt der Spieler viel Zeit. Diese Animationen müssen das Gefühl von schwerer Mechanik, Hitze und Hochtechnologie vermitteln.

· Schweiß- & Funken-Effekte (Die Klassiker):
  · Funkensprüher (Spark Showers): Zufällige, kleine gelbe/weiße Partikel, die von einer Schweißnaht abprallen und im Bogen zu Boden fallen.
  · Schweißsprüher (Welding Torches): Ein extrem heller, blau-weißer Lichtbogen, der sich langsam an einem Riss in der Hülle entlangbewegt, begleitet von einer kleinen Rauchwolke.
  · Trennschneider (Plasma Cutters): Ein orangeroter Strahl, der eine dicke Metallplatte durchtrennt, während geschmolzenes Metall (Schlacke) herabtropft.
· Schiffs-Upgrade & Montage:
  · Holografischer Bauplan: Ein rotierendes, blaues 3D-Wireframe-Modell des Spielerschiffs, das über einer Plattform schwebt.
  · Magnetkräne / Schwerlast-Drohnen: Große Greifarme, die riesige Triebwerke oder Waffen aus dem Laderaum an das Schiff montieren.
  · Andock-Klammern: Mechanische Arme, die das Schiff festhalten, während es repariert wird (können sich öffnen und schließen).
· Atmosphäre & Umgebung (Die "Schmutzige" Seite):
  · Dampfablass (Steam Vents): Zischende weiße Dampfwolken, die aus Rohrleitungen am Boden austreten, wenn Druck abgelassen wird.
  · Warnlichter: Rotierende, gelbe/orange Warnleuchten an den Wänden (ähnlich einer Werkstatt).
  · Öl-/Schmiermittel-Lachen: Am Boden (statisch, aber kann bei Bedarf mit Blasenwerfen animiert werden).
· Interaktive Terminals (Für das Upgrade-Menü):
  · Holografisches Interface: Ein leuchtendes Panel, das ausklappt, wenn der Spieler interagiert. Zeigt Waffen-, Schild- oder Triebwerksslots an.
  · Fortschrittsbalken (Holografisch): Zeigt an, wie lange der Einbau eines Moduls noch dauert (pulsiert in Aera-Lila oder Konföderations-Grün).


4. Industrieanimationen (Industrial Animations)

Schwerindustrie, Abbau und die schmutzige Seite des Weltraums (passend zur Industrial World).

· Abbau & Bergbau: Bohrlaser-Effekte, Förderbänder (mit Erz), Schürfkrallen.
· Produktion & Fabriken: Rauchschwaden, Roboterarme (Schweißen), Schmelzöfen (glühend), Dampfventile, schwebende Kräne.
· Umwelt & Verschmutzung: Toxische Wolken, Abgas-Fackeln (auf Gasriesen), Schlacke-Abfluss.

5. Kommunikations- & Charakter-Animationen (Comms)

Die Gesichter der NPCs im Funkverkehr.

· com_dispute_merchant, com_dispute_socialist, com_tutorial_oswald

6. Störungen & Rauschen (Interferenzen)

Wichtig für Atmosphäre und beschädigte Systeme.

· static, static_round (20-teilige Bildserien)

7. Umgebung & Sonstiges (Environment)

Für alles, was in keine andere Kategorie passt.

· Sternenfelder, Nebel-Effekte, vorbeiziehende Asteroiden.

Wichtige technische Erkenntnisse für die Asset-Produktion

Deine Analyse der Engine (ani_texture.cpp und animation.cpp) ist Gold wert. Für die Erstellung der neuen Animationen (besonders für die Industrie- und Basis-Animationen) müssen wir beachten:

1. Die erste Zeile ist kontextabhängig: Bei HUD-Elementen (AnimatedTexture) wird sie oft ignoriert, bei 3D-Flächen (Animation) definiert sie die Größe. Wir sollten uns an das Assets-Masters-README halten und sie als Texturversatz deklarieren, um auf der sicheren Seite zu sein.
2. Dateiformate: In der Produktion (Assets-Production) werden .texture für Frames und .image für Comms genutzt. Wir müssen unsere PNGs also später konvertieren.
3. forceLoop vs. forceNoLoop: Für Industrie-Rauchschwaden brauchen wir forceLoop. Für Explosionen oder scan_complete brauchen wir forceNoLoop (damit sie nicht endlos weiterlaufen, wenn sie einmal fertig sind).
4. Wiederholte Frames: Um die Framerate zu sparen, können wir in der .ani-Datei das letzte Bild (z.B. das fertige Scan-Ergebnis oder das Endstadium einer Explosion) einfach 10-mal hintereinander auflisten. Die Engine bleibt dann für 10 Frames auf diesem Bild stehen.


Hier ist die Klassifizierung nach Bildanzahl (Frames), Alpha-Kanal (Transparenz) und Animationstricks (Engine-Optionen), gefolgt von einem objektorientierten Python-Klassen-Design, das genau diese Logik abbildet.

---

1. Die Klassifizierungs-Matrix

Kategorie (aus der Struktur) Typische Frames Alpha benötigt? Animationstricks / Engine-Optionen Beispiel
1. Cockpit & Raumschiff 10 - 40 Ja (zwingend) forceLoop (Radar), forceNoLoop (Explosionen), Ping-Pong (Blinken) radar_sweep, explosion_aera
2. Menü & Interface 2 - 30 Teils (Buttons ja, Splashscreens nein) interpolateFrames (für weiche Fades), forceNoLoop load_screen, button_hover
3. Basis & Stationen 10 - 60 Ja (für Effekte über 3D-Hintergrund) startRandom (Rauch/Funken), Loop für Idles, forceNoLoop für Türen sparks, hologram
4. Industrie 20 - 60 Ja (Rauch, Funken) startRandom (damit nicht alles synchron raucht), Loop smoke_vent, conveyor_belt
5. Comms (NPCs) 2 - 10 Ja Ping-Pong (Atmen), Halten des letzten Frames (Sprechen) com_dispute_merchant
6. Störungen (Static) 20 Ja startRandom, forceLoop (Endlosschleife) static, static_round
7. Umgebung 30+ Ja forceLoop, langsames Scrollen (Offset in .ani) starfield, nebula

Die Tricks im Detail:

· Ping-Pong (Hin und Zurück): Wird in der .ani-Datei simuliert, indem man die Frames vorwärts und dann rückwärts auflistet (z.B. 1, 2, 3, 2, 1). Perfekt für blinkende Lichter oder atmende NPCs.
· Frame-Hold (Verweildauer): Ein Bild wird in der .ani mehrfach hintereinander aufgerufen, um es länger stehen zu lassen (z.B. das Ende einer Explosion).
· startRandom: Die Engine startet die Animation an einem zufälligen Frame. Extrem wichtig für Rauch, Funken und Static, damit nicht alle Effekte im Raum synchron blinken.


2. Das Python-Klassen-Design (Das Framework)

Wir bauen ein Framework, bei dem du die Bilder (oder prozedurale Generatoren) in eine Klasse fütterst, und diese Klasse erledigt das Speichern, Benennen und Schreiben der .ani-Datei.

```python
import os
import shutil

class AnimationBundle:
    """
    Basis-Klasse für alle Animationen.
    Verwaltet das Ausgabeverzeichnis, die Frames und schreibt die .ani Datei.
    """
    def __init__(self, name, out_dir, fps=30.0):
        self.name = name
        self.out_dir = os.path.join(out_dir, name)
        self.fps = fps
        self.frames = [] # Liste von Dateinamen (z.B. ["frame_01.png", ...])
        
        # Erstelle das Animationsverzeichnis (wie im Vega Strike Asset-Format)
        if not os.path.exists(self.out_dir):
            os.makedirs(self.out_dir)

    def add_frame(self, image_path_or_pil, frame_name):
        """Fügt einen Frame hinzu (kopiert das Bild in den Ordner)."""
        target_path = os.path.join(self.out_dir, frame_name)
        if hasattr(image_path_or_pil, 'save'): # Wenn es ein PIL Image-Objekt ist
            image_path_or_pil.save(target_path)
        else: # Wenn es ein Dateipfad ist
            shutil.copy(image_path_or_pil, target_path)
        self.frames.append(frame_name)

    def compile_ani(self, options=None):
        """
        Schreibt die .ani Textdatei nach Vega Strike Spezifikation.
        Format:
        [Anzahl Frames] [FPS] [Optionen]
        [Frame1]
        [Frame2]
        ...
        """
        ani_path = os.path.join(self.out_dir, f"{self.name}.ani")
        with open(ani_path, "w") as f:
            # Kopfzeile (Zeile 1)
            opt_str = ",".join(options) if options else ""
            f.write(f"{len(self.frames)} {self.fps} {opt_str}\n")
            
            # Frame-Liste (Ab Zeile 2)
            for frame in self.frames:
                f.write(f"{frame}\n")
                
        print(f"[{self.name}] .ani Datei erfolgreich erstellt: {ani_path}")


# --- SPEZIALISIERTE KLASSEN FÜR DIE VERSCHIEDENEN TRICKS ---

class LoopingEffect(AnimationBundle):
    """Für Radar, Rauch, Static: Endlose Wiederholung."""
    def compile_ani(self):
        super().compile_ani(options=["forceLoop"])

class OneShotEffect(AnimationBundle):
    """Für Explosionen, Türen: Spielt einmal ab und bleibt auf dem letzten Frame stehen."""
    def compile_ani(self):
        # Trick: Den letzten Frame mehrfach anhängen, damit er "hält"
        if self.frames:
            self.frames.extend([self.frames[-1]] * 5) 
        super().compile_ani(options=["forceNoLoop"])

class RandomStartEffect(AnimationBundle):
    """Für Funken, Rauch: Jeder Effekt im Raum startet an einem anderen Frame."""
    def compile_ani(self):
        super().compile_ani(options=["startRandom", "forceLoop"])

class SpriteSheetAnimation(AnimationBundle):
    """Für NPCs oder Menüs: Schneidet ein großes Bild in Einzelbilder."""
    def __init__(self, name, out_dir, sheet_path, cols, rows, fps=30.0):
        super().__init__(name, out_dir, fps)
        self.sheet_path = sheet_path
        self.cols = cols
        self.rows = rows
        self._extract_frames()

    def _extract_frames(self):
        # Hier würde die Pillow-Logik stehen, die das Spritesheet in
        # einzelne Bilder zerschneidet und in self.frames speichert.
        # (Platzhalter für die eigentliche Bildverarbeitung)
        pass 

# --- BEISPIELHAFTE ANWENDUNG ---
if __name__ == "__main__":
    # Angenommen, wir haben 20 Bilder für einen Rauch-Effekt generiert
    smoke = RandomStartEffect(name="industry_smoke", out_dir="./assets/animations", fps=15.0)
    # Hier würden wir in einer Schleife smoke.add_frame(...) aufrufen
    # smoke.compile_ani()
```

---

3. Wie die Skripte die Ordnerstruktur für das "Master" erstellen

Wenn du dieses Framework nutzt, generiert dein Python-Skript am Ende exakt die Struktur, die die Vega Strike Engine erwartet:

```text
/mein_asset_ordner/animations/
│
├── explosion_aera/          <-- Ordner (erstellt von AnimationBundle)
│   ├── explosion_aera.ani   <-- Deskriptor (erstellt von compile_ani)
│   ├── frame_01.png
│   ├── frame_02.png
│   └── frame_03.png
│
├── industry_smoke/          <-- Ordner
│   ├── industry_smoke.ani
│   ├── smoke_01.png
│   ├── smoke_02.png
│   └── ...
│
└── radar_sweep/
    ├── radar_sweep.ani
    └── ...

