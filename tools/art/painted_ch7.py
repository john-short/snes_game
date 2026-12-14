"""Chapter 7 (the Seabed Gate) enemy pictures: recolours of earlier drawings.

The Caustic Ray is the Ch4 Mire Ray in sea-glass: pale, the back lit through
by the held sea above, so it reads as water given a shape."""
from painted_ch2 import recolour
from painted_ch4 import mire_ray

caustic_ray = recolour(mire_ray, ['#04080a',
                                  '#16404a', '#1e5a64', '#2e7a80', '#4ea4a4', '#86d2c8',   # back, sea-glass
                                  '#e4fff6',                                             # underside, lit through
                                  '#06141a', '#fff6a0',                                  # eye dark, eye glow
                                  '#2a8a8a', '#a0f0e0',                                  # barb
                                  '#0c2a30', '#b8e8dc'])                                 # shadow, underside shade

PAINTED_CH7 = {
    'ray:caustic': caustic_ray,
}
