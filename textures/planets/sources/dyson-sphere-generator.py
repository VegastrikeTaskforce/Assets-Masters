# Dyson Sphere Exterior Texture Generator – Außenansicht mit Fenstern ins Innere
# Kontinente mattschwarz, Ozeane als Löcher mit Blick auf innere Erde + Sterne + Sonne

import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from scipy.ndimage import gaussian_filter, sobel
import argparse

# =========================================================
# KONFIGURATION
# =========================================================
DEFAULT_OUTPUT_DIR = "/mnt/jailftp/ftp/Produktion/vegastrikejail/Assets-Masters/textures/planets"

# =========================================================
# HILFSFUNKTIONEN
# =========================================================
def generate_fractal_noise(width, height, octaves, blur_radius, seed):
    np.random.seed(seed)
    noise = np.zeros((height, width))
    amplitude = 1.0
    for i in range(octaves):
        octave = np.random.rand(height, width)
        smoothed = gaussian_filter(octave, sigma=blur_radius / (i + 1), mode='wrap')
        noise += smoothed * amplitude
        amplitude *= 0.5
    return (noise - np.min(noise)) / (np.max(noise) - np.min(noise))

def hex_to_rgb(h):
    return np.array(mcolors.to_rgb(h))

def add_stars(rgb, mask, density=0.002, seed=123, color=(0.85, 0.85, 0.9)):
    """Fügt silberne Sternenpunkte in maskierte Bereiche ein."""
    rng = np.random.RandomState(seed)
    height, width = mask.shape
    stars = rng.rand(height, width) < density
    stars &= mask
    rgb[stars] = color
    return rgb

def rim_glow(mask, strength=0.5, sigma=2.0):
    """Erzeugt einen Glow an den Rändern einer Maske (Übergang)."""
    edge = sobel(mask.astype(float))
    edge = np.abs(edge)
    glow = gaussian_filter(edge, sigma=sigma)
    return np.clip(glow * strength, 0, 1)

# =========================================================
# INNERE ERDE (für Fenster)
# =========================================================
def generate_inner_earth(width, height, seed, colors):
    """Erzeugt eine farbige, beleuchtete Erdtextur für die Fenster."""
    terrain = generate_fractal_noise(width, height, octaves=6, blur_radius=12, seed=seed)
    sea_level = 0.45
    land = terrain > sea_level

    c_sea = hex_to_rgb(colors['inner_sea'])
    c_land = hex_to_rgb(colors['inner_land'])
    c_high = hex_to_rgb(colors['inner_highland'])

    rgb = np.zeros((height, width, 3))
    rgb[~land] = c_sea
    elev = np.clip((terrain - sea_level) / max(1.0 - sea_level, 0.001), 0, 1)
    rgb[land] = (c_land * (1 - elev[land, None]) + c_high * elev[land, None])

    # Uniforme Beleuchtung (Sonne im Zentrum)
    rgb = rgb * 1.0
    # leichter warmer Stich
    rgb = rgb * 0.9 + rgb * hex_to_rgb('#fff4e0') * 0.1
    return np.clip(rgb, 0, 1)

# =========================================================
# HAUPTGENERATOR
# =========================================================
def generate_dyson_exterior(seed, colors, mode='continental_closed',
                            coverage=0.85, city_density=0.4,
                            panel_grid=30, solar_arrays=0.3,
                            pole_hubs=True, equatorial_rings=2,
                            sun_dir=(0.3, 0.4, 0.86),
                            sun_color='#fff4e0', sun_intensity=0.6,
                            ambient=0.08, rim_strength=0.6,
                            star_density=0.002,
                            resolution=(1024, 512)):
    """
    Außenansicht:
    - Land = mattschwarze Außenhaut (schwach beleuchtet)
    - Ozean = Fenster ins Innere (Erde + Sterne + Sonne)
    - Rim-Glow an den Fensterrändern
    """
    width, height = resolution
    np.random.seed(seed)

    # === 1. Terrain / Maske ===
    terrain = generate_fractal_noise(width, height, octaves=6, blur_radius=15, seed=seed)
    sea_level = 1.0 - coverage
    land_mask = terrain > sea_level
    ocean_mask = ~land_mask

    # === 2. Panel-Linien (nur auf Land) ===
    panel_lines = np.zeros((height, width), dtype=bool)
    if mode in ('megastructure', 'hybrid'):
        y_idx, x_idx = np.indices((height, width))
        warp = generate_fractal_noise(width, height, octaves=3, blur_radius=20, seed=seed + 50)
        gx = np.abs(np.sin((x_idx + warp * 10) * np.pi / panel_grid))
        gy = np.abs(np.sin((y_idx + warp * 10) * np.pi / panel_grid))
        panel_lines = ((gx > 0.93) | (gy > 0.93)) & land_mask

    # === 3. Außenhaut (Land) – mattschwarz ===
    c_hull = hex_to_rgb(colors['hull_dark'])
    c_hull_high = hex_to_rgb(colors['hull_highland'])
    rgb = np.zeros((height, width, 3))

    elev = np.clip((terrain - sea_level) / max(1.0 - sea_level, 0.001), 0, 1)
    rgb[land_mask] = (c_hull * (1 - elev[land_mask, None]) +
                      c_hull_high * elev[land_mask, None])

    # Panel-Linien auf Land (leicht heller)
    if mode in ('megastructure', 'hybrid'):
        rgb[panel_lines] = hex_to_rgb(colors['panel_line'])

    # === 4. Fenster (Ozean) – innere Erde + Sterne + Sonne ===
    inner = generate_inner_earth(width, height, seed + 300, colors)
    rgb[ocean_mask] = inner[ocean_mask]

    # Sterne in den Fenstern (wo kein inneres Land ist)
    inner_land = generate_fractal_noise(width, height, octaves=6, blur_radius=12, seed=seed + 300) > 0.45
    star_mask = ocean_mask & ~inner_land
    rgb = add_stars(rgb, star_mask, density=star_density, seed=seed + 400)

    # === 5. Innere Sonne (in einigen Fenstern sichtbar) ===
    sun_pos_y, sun_pos_x = height // 2, width // 2
    yy, xx = np.indices((height, width))
    dist = np.sqrt((yy - sun_pos_y) ** 2 + (xx - sun_pos_x) ** 2)
    sun_radius = min(height, width) * 0.08
    sun_core = dist < sun_radius
    sun_halo = (dist >= sun_radius) & (dist < sun_radius * 2.5)
    sun_rgb = hex_to_rgb(sun_color)
    rgb[sun_core & ocean_mask] = sun_rgb * 1.2
    halo_falloff = np.clip(1.0 - (dist - sun_radius) / (sun_radius * 1.5), 0, 1)
    rgb[sun_halo & ocean_mask] += (halo_falloff[sun_halo & ocean_mask, None] *
                                   sun_rgb[None, :] * 0.5)

    # === 6. Beleuchtung der Außenhaut (schwach, gerichtet) ===
    gy, gx = np.gradient(terrain)
    nx = -gx * 2.0
    ny = -gy * 2.0
    nz = np.ones_like(terrain)
    norm = np.sqrt(nx**2 + ny**2 + nz**2) + 1e-8
    nx, ny, nz = nx / norm, ny / norm, nz / norm

    sx, sy, sz = sun_dir
    slen = np.sqrt(sx**2 + sy**2 + sz**2) + 1e-8
    sx, sy, sz = sx / slen, sy / slen, sz / slen
    ndotl = np.clip(nx * sx + ny * sy + nz * sz, 0, 1)

    light = ambient + (1.0 - ambient) * ndotl * sun_intensity
    rgb[land_mask] *= light[land_mask, None]

    # === 7. Rim-Glow an Fensterrändern ===
    rim = rim_glow(ocean_mask, strength=rim_strength, sigma=2.5)
    rgb = rgb + rim[..., None] * sun_rgb[None, None, :] * 0.8

    # === 8. Pol-Hubs / Ringe (nur auf Land) ===
    if pole_hubs:
        y_norm = np.linspace(0, 1, height)[:, None]
        north_hub = np.broadcast_to(y_norm < 0.05, (height, width)) & land_mask
        south_hub = np.broadcast_to(y_norm > 0.95, (height, width)) & land_mask
        rgb[north_hub] = hex_to_rgb(colors['pole_hub'])
        rgb[south_hub] = hex_to_rgb(colors['pole_hub'])

    if equatorial_rings > 0:
        y_norm = np.linspace(-1, 1, height)[:, None]
        for i in range(equatorial_rings):
            pos = (i - (equatorial_rings - 1) / 2) * 0.35
            ring_mask = np.abs(y_norm - pos) < 0.012
            rgb[np.broadcast_to(ring_mask, (height, width)) & land_mask] = hex_to_rgb(colors['orbital_ring'])

    return np.clip(rgb, 0, 1)

# =========================================================
# HAUPTPROGRAMM
# =========================================================
def main():
    parser = argparse.ArgumentParser(
        description="Dyson Sphere Exterior Texture Generator (Außenansicht mit Fenstern)",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--mode', choices=['continental_closed', 'megastructure', 'hybrid'],
                        default='continental_closed')
    parser.add_argument('--coverage', type=float, default=0.85)
    parser.add_argument('--cities', type=float, default=0.4)
    parser.add_argument('--pole-hubs', action='store_true', default=True)
    parser.add_argument('--no-pole-hubs', dest='pole_hubs', action='store_false')
    parser.add_argument('--rings', type=int, default=2)
    parser.add_argument('--panel-grid', type=int, default=30)
    parser.add_argument('--solar-arrays', type=float, default=0.3)
    parser.add_argument('--resolution', type=int, nargs=2, default=[1024, 512])
    parser.add_argument('--output-dir', type=str, default=DEFAULT_OUTPUT_DIR)

    # Beleuchtung
    parser.add_argument('--sun-dir', type=float, nargs=3, default=[0.3, 0.4, 0.86])
    parser.add_argument('--sun-color', type=str, default='#fff4e0')
    parser.add_argument('--sun-intensity', type=float, default=0.6)
    parser.add_argument('--ambient', type=float, default=0.08)
    parser.add_argument('--rim-strength', type=float, default=0.6)
    parser.add_argument('--star-density', type=float, default=0.002)

    # Farben Außenhaut
    parser.add_argument('--color-hull-dark', type=str, default='#0a0a0a')
    parser.add_argument('--color-hull-highland', type=str, default='#1a1a1a')
    parser.add_argument('--color-panel', type=str, default='#222222')
    parser.add_argument('--color-hub', type=str, default='#333333')
    parser.add_argument('--color-ring', type=str, default='#222222')

    # Farben innere Erde
    parser.add_argument('--color-inner-sea', type=str, default='#1a3a6a')
    parser.add_argument('--color-inner-land', type=str, default='#4a6741')
    parser.add_argument('--color-inner-highland', type=str, default='#8b7355')

    args = parser.parse_args()

    colors = {
        'hull_dark': args.color_hull_dark,
        'hull_highland': args.color_hull_highland,
        'panel_line': args.color_panel,
        'pole_hub': args.color_hub,
        'orbital_ring': args.color_ring,
        'inner_sea': args.color_inner_sea,
        'inner_land': args.color_inner_land,
        'inner_highland': args.color_inner_highland,
    }

    print(f"Generiere Dyson-Sphäre (Außenansicht mit Fenstern): seed={args.seed}, coverage={args.coverage}")

    texture = generate_dyson_exterior(
        seed=args.seed, colors=colors, mode=args.mode,
        coverage=args.coverage, city_density=args.cities,
        pole_hubs=args.pole_hubs, equatorial_rings=args.rings,
        panel_grid=args.panel_grid, solar_arrays=args.solar_arrays,
        sun_dir=tuple(args.sun_dir), sun_color=args.sun_color,
        sun_intensity=args.sun_intensity, ambient=args.ambient,
        rim_strength=args.rim_strength, star_density=args.star_density,
        resolution=tuple(args.resolution)
    )

    fig, ax = plt.subplots(figsize=(16, 8), facecolor='black')
    ax.imshow(texture, interpolation='lanczos')
    ax.axis('off')
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    plt.title(f"Dyson Sphere EXTERIOR | {args.mode} | cov={args.coverage} | seed={args.seed}",
              color='white', loc='right', fontsize=10, alpha=0.7)

    os.makedirs(args.output_dir, exist_ok=True)
    filename = os.path.join(args.output_dir,
                            f"dyson_sphere_exterior_{args.mode}_seed_{args.seed}.png")
    plt.savefig(filename, dpi=300, bbox_inches='tight', pad_inches=0)
    print(f"Gespeichert: {filename}")

if __name__ == "__main__":
    main()