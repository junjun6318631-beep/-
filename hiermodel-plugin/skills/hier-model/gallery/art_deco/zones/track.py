"""Zone: track - art deco streamliner track bed: stepped ballast, sleepers, chrome-inlaid rails."""
from hmlib import detail as D

YC = -0.3          # centre of the bed along Y
LEN = 14.8
GAUGE_X = 1.2      # rail centre line (matches wheel centres)


def build(ctx):
    # --- 1. primary forms: stepped (ziggurat) ballast bed
    ctx.box((0, YC, 0.08), (3.6, LEN, 0.16), mat="body2", name="ballast_base")
    ctx.box((0, YC, 0.18), (3.1, LEN - 0.2, 0.08), mat="body", name="ballast_step")
    # raised crown of fine gravel under the rails, ivory-toned
    for s in ctx.sides():
        ctx.box((s * GAUGE_X, YC, 0.215), (0.8, LEN - 0.4, 0.05), mat="cream",
                name="ballast_crown")
        # chrome kerb band along the outer lip of the lower step
        ctx.box((s * 1.78, YC, 0.145), (0.05, LEN - 0.1, 0.04), mat="chrome",
                name="kerb_band")
        # slim gold line on the upper step edge
        ctx.box((s * 1.53, YC, 0.225), (0.03, LEN - 0.3, 0.02), mat="accent",
                name="step_line")

    # --- 2. sleepers with tie plates, built once and arrayed
    n = 23
    y0 = -7.4
    step = 0.64
    with ctx.group() as unit:
        ctx.box((0, y0, 0.195), (3.2, 0.24, 0.09), mat="wood", name="sleeper")
        for s in ctx.sides():
            ctx.box((s * GAUGE_X, y0, 0.255), (0.34, 0.2, 0.02), mat="chrome",
                    name="tie_plate")
    ctx.array(unit, n, move=(0, step, 0))

    # --- rails: foot, web, head, chrome inlay
    ry = YC
    rl = LEN - 0.3
    for s in ctx.sides():
        x = s * GAUGE_X
        ctx.box((x, ry, 0.27), (0.22, rl, 0.025), mat="rail", name="rail_foot")
        ctx.box((x, ry, 0.30), (0.07, rl, 0.04), mat="rail", name="rail_web")
        ctx.box((x, ry, 0.332), (0.16, rl, 0.028), mat="rail", name="rail_head")
        ctx.box((x, ry, 0.347), (0.1, rl, 0.006), mat="chrome", name="rail_inlay")

    # --- 3. fishplates at rail joints (chrome bars both sides of the web)
    for s in ctx.sides():
        x = s * GAUGE_X
        for jy in (-4.2, 0.0, 4.2):
            for o in (-1, 1):
                ctx.box((x + o * 0.045, jy, 0.30), (0.02, 0.5, 0.04), mat="chrome",
                        name="fishplate")
    # sunburst emblem plaque on the buffer-end sleeper cap, kit-made
    f = ctx.frame((0, 7.1, 0.235), dir=(0, 1, 0), w=0.5, h=0.1)
    ctx.kit.emblem(f)
