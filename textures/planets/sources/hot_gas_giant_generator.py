#Wie du Varianten herstellst (Beispiele)

#1. Original Nachbau (Standard - Warm, mit Sturm):

#```bash
#python hot_gas_giant_generator.py --seed 42 --bands 15 --warp 0.1 --storm 0.4
#```

#2. Ein "Jupiter" (Mehr Bänder, mehr Turbulenz):

#```bash
#python hot_gas_giant_generator.py --seed 101 --bands 25 --warp 0.25 --storm 0.2
#```

#3. Ein Gasriese ohne Sturm (Ruhige Atmosphäre):

#```bash
#python hot_gas_giant_generator.py --seed 55 --storm 0.0
#```

#4. Eine giftige, grünliche Atmosphäre:

#```bash
#python hot_gas_giant_generator.py --seed 77 --color-dark "#2e4a1c" --color-base "#6b8e23" --color-light "#bdb76b" --color-highlight "#f5f5dc" --storm 0.5
#```

#5. Ein "Blutgasriese" (Rötliche Töne):

#```bash
#python hot_gas_giant_generator.py --seed 999 --color-dark "#4a0000" --color-base "#8b0000" --color-light "#ff4500" --color-highlight "#ffa07a"
#```

#Technische Besonderheiten dieses Skripts:

#· Die Sturm-Funktion: Der leuchtende Fleck wird durch eine 2D-Gauß-Funktion (np.exp(...)) simuliert. Diese wird einfach zur Textur addiert. Da die Colormap an ihrem oberen Ende (1.0) auf Weiß/Creme eingestellt ist, führt dies zu dem strahlenden, heißen Look in der Mitte links.
#· warp_strength: Ein sehr niedriger Wert (0.1 bis 0.2) ist hier entscheidend. Bei zu starkem Warping würden die horizontalen Bänder komplett zerstört werden. Der Code verschiebt die Y-Koordinaten nur leicht, um die welligen, fadenartigen Strukturen (Wisps) zu erzeugen.
#· blend_mode='overlay': Dies sorgt dafür, dass das Licht die warmen Farben nicht auswäscht, sondern die goldgelben Töne richtig zum Strahlen bringt.

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from matplotlib.colors import LightSource
from scipy.ndimage import gaussian_filter
import argparse

def generate_fractal_noise(width, height, octaves, blur_radius, seed):
    """Generiert nahtloses, fraktales Rauschen."""
    np.random.seed(seed)
    noise = np.zeros((height, width))
    amplitude = 1.0
    for i in range(octaves):
        octave_noise = np.random.rand(height, width)
        # mode='wrap' für nahtlose X-Achse
        smoothed = gaussian_filter(octave_noise, sigma=blur_radius / (i + 1), mode='wrap')
        noise += smoothed * amplitude
        amplitude *= 0.5
    return (noise - np.min(noise)) / (np.max(noise) - np.min(noise))

def generate_hot_gas_giant(seed, colors, bands, warp_strength, storm_intensity, resolution=(1024, 512)):
    """Generiert eine warme Gasriesen-Textur mit Sturm."""
    width, height = resolution
    
    # 1. Koordinaten-Gitter
    y_coords = np.linspace(0, 1, height)[:, np.newaxis]
    x_coords = np.linspace(0, 1, width)[np.newaxis, :]
    
    # 2. Basis-Bänder erzeugen (Sinuswelle)
    # Mehr Bänder = höhere Frequenz
    base_bands = np.sin(y_coords * np.pi * bands) * 0.5 + 0.5
    
    # 3. Feines Rauschen für die Textur (Wisps)
    noise = generate_fractal_noise(width, height, octaves=4, blur_radius=3, seed=seed)
    
    # 4. Domain Warping (Verwirbelung der Bänder)
    # Wir erzeugen Rauschen für die X- und Y-Verschiebung
    warp_x = generate_fractal_noise(width, height, octaves=3, blur_radius=5, seed=seed + 1)
    warp_y = generate_fractal_noise(width, height, octaves=3, blur_radius=5, seed=seed + 2)
    
    # Verzerrung anwenden
    # Wir verschieben die Y-Koordinaten leicht, um wellige Bänder zu bekommen
    warped_y = np.clip(y_coords + (warp_y - 0.5) * warp_strength, 0, 1)
    
    # Da wir warped_y nutzen, müssen wir die Bänder neu berechnen
    warped_bands = np.sin(warped_y * np.pi * bands) * 0.5 + 0.5
    
    # Kombiniere Bänder mit Rauschen und X-Warping für feine Details
    texture = warped_bands * 0.7 + noise * 0.3
    
    # X-Warping (horizontal)
    # Einfacher Shift, um die Fäden zu ziehen
    shift_x = ((warp_x - 0.5) * width * warp_strength * 0.1).astype(int)
    texture = np.take_along_axis(texture, (np.indices(texture.shape)[1] + shift_x) % width, axis=1)

    # 5. Sturm-Feature hinzufügen (Der leuchtende Fleck)
    if storm_intensity > 0:
        # Position des Sturms (Links, mittig)
        cx, cy = 0.3, 0.45
        sigma = 0.08 # Größe des Sturms
        
        # 2D Gauß-Funktion
        X, Y = np.meshgrid(x_coords, y_coords)
        storm = np.exp(-((X - cx)**2 + (Y - cy)**2) / (2 * sigma**2))
        
        # Sturm zur Textur addieren (hellt auf)
        texture = texture + storm * storm_intensity
        
    # Normalisieren
    texture = (texture - np.min(texture)) / (np.max(texture) - np.min(texture))

    # 6. Farb-Mapping
    def hex_to_rgb(hex_str): return mcolors.to_rgb(hex_str)
    
    # Colormap erstellen (warme Töne)
    color_points = [
        (0.0, hex_to_rgb(colors['dark'])),     # Dunkles Braun/Orange
        (0.4, hex_to_rgb(colors['base'])),     # Ocker
        (0.7, hex_to_rgb(colors['light'])),    # Goldgelb
        (1.0, hex_to_rgb(colors['highlight'])) # Creme/Weiß (für den Sturm)
    ]
    cmap = mcolors.LinearSegmentedColormap.from_list("hot_gas_giant", color_points)

    # 7. 3D-Beleuchtung
    ls = LightSource(azdeg=315, altdeg=45)
    rgb_image = cmap(texture)
    # Overlay sorgt für kräftige Farben und weiche Schatten
    shaded_rgb = ls.shade_rgb(rgb_image, texture, vert_exag=2, blend_mode='overlay')

    # 8. Plotten und Speichern
    fig, ax = plt.subplots(figsize=(16, 8), facecolor='#0a0a0a')
    ax.imshow(shaded_rgb, interpolation='lanczos')
    ax.axis('off')
    
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    plt.title(f"2:1 Hot Gas Giant | Seed: {seed} | Bands: {bands} | Storm: {storm_intensity}", 
              color='white', loc='right', fontsize=10, alpha=0.7)
    
    filename = f"hot_gas_giant_seed_{seed}.png"
    plt.savefig(filename, dpi=300, bbox_inches='tight', pad_inches=0)
    print(f"Textur gespeichert als: {filename}")
    
    plt.show()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generiere eine 2:1 warme Gasriesen-Textur.")
    
    parser.add_argument('--seed', type=int, default=42, help='Zufalls-Seed')
    parser.add_argument('--bands', type=int, default=12, help='Anzahl der horizontalen Bänder')
    parser.add_argument('--warp', type=float, default=0.15, help='Stärke der Verwirbelung')
    parser.add_argument('--storm', type=float, default=0.3, help='Intensität des Sturms (0 = aus)')
    
    # Farben (Standardwerte passend zum Bild)
    parser.add_argument('--color-dark', type=str, default='#8B4513', help='Dunkle Bänder (Braun)')
    parser.add_argument('--color-base', type=str, default='#D2691E', help='Grundfarbe (Ocker/Orange)')
    parser.add_argument('--color-light', type=str, default='#F4D03F', help='Helle Bänder (Goldgelb)')
    parser.add_argument('--color-highlight', type=str, default='#FFF8DC', help='Sturm-Highlight (Creme)')

    args = parser.parse_args()

    color_config = {
        'dark': args.color_dark,
        'base': args.color_base,
        'light': args.color_light,
        'highlight': args.color_highlight
    }

    generate_hot_gas_giant(
        seed=args.seed, 
        colors=color_config, 
        bands=args.bands, 
        warp_strength=args.warp, 
        storm_intensity=args.storm
    )
